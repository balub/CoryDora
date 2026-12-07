# Full schematic review

Reviewed saved feat/corydora-v2 schematic after the peripheral wiring and four ERC fixes. Fresh ERC: 0 errors, 13 warnings. Review is a schematic/netlist/datasheet inspection; hardware operation, PCB routing, thermal performance, RF performance and USB signal integrity are not experimentally verified.

## Verdict

The key, encoder, LED, ADC, SWD, USB data and basic power-path connections are coherent. Do not treat this as manufacturing sign-off: USB input-current control needs a design decision, battery specification remains unconfirmed, and footprint/BOM work is incomplete.

## Electrical findings

1. USB power control needs correction for operation as an ordinary USB 2.0 computer peripheral. BQ24075 EN2 is tied to VSYS, EN1 and CE to ground. R1=3.09k programs about 520mA nominal total input current, including charging. This is neither the part's guaranteed 500mA USB mode nor a configuration which can respond to enumeration/suspend. A depleted battery can cause substantial current draw before host configuration. Provide EN1/EN2 control with an appropriate default state and firmware handling of host configuration/suspend, or implement suitable source detection. Merely changing R1 does not solve suspend handling. USB-C CC pull-downs establish sink attachment; they do not by themselves implement source-current detection.
2. Charging: R2=1.98k programs about 450mA nominal (0.5C for 900mAh). TMR open retains default safety timers. R3=10k provides valid fixed TS bias but no actual cell-temperature monitoring. Two wires do not establish whether the pack is protected. Confirm a 4.2V Li-ion/LiPo chemistry, allowed charge current including tolerances, protection, and connector polarity. J7 pin 2 is positive and pin 1 is ground. No separate cell-protection IC is present.
3. Battery operation uses an AP2112-3.3 LDO: output falls below 3.3V when the battery/power-path voltage lacks dropout headroom. This is not automatically a module failure because its stated operating range extends below 3.3V, but blue/white LED brightness is not guaranteed without actual LED specifications. Firmware should handle low battery. The BQ24075 does not boost a discharged battery to 5V.
4. USB connector mapping: signal and supply pads match the selected Palconn footprint, but schematic shield pin S1 does not match footprint pads SH. Resolve the symbol/footprint pad naming and choose the intended shield connection. D-/D+ connections themselves are correct; U4 pin pairs 3/4 and 1/6, GND 2 and VBUS 5 are correct.
5. F1 is still only 'Polyfuse', with no selected hold/trip rating or resistance. Capacitor voltage ratings/effective capacitance, exact LEDs, encoder and switch parts must be finalized. 32 symbols have no footprint, including four mounting holes. U2 points at an unavailable footprint library. These prevent a reliable schematic-to-PCB transfer.

## Checks that passed

- Seven switches each connect a unique module GPIO to ground. Use internal pull-ups, active-low input handling and debounce. This direct wiring does not require matrix diodes.
- Encoder A/B connect to P0.26/P0.27, its press to P0.11, common C and S2 to GND. Configure pull-ups and decoding/debounce; do not enable parallel trace on P0.11.
- Four LEDs are active high with separate 1k series resistors. Configure the LED pins for high-drive-high; exact brightness depends on selected LED forward voltage and GPIO output voltage. Four independent outputs permit brightness/blink control, not colour changes.
- Battery divider is 200k/200k: 4.2V cell gives 2.1V ADC input. C6=100nF with 100k Thevenin resistance gives a nominal 10ms RC time constant. JP1 must be manually bridged as intended. Select an ADC gain/reference covering at least 2.1V and allow adequate acquisition/settling time.
- Charger C1=1uF IN, C7=4.7uF OUT, C3=10uF BAT; regulator C4/C5=1uF and module local C8-C11 bypasses are present. Verify effective capacitance and placement in PCB/BOM review.
- USB D+ and D- are consistent end to end. CC1 and CC2 each have independent 5.1k pull-downs. Defined differential netclass resolves ERC but routing geometry still requires the actual stackup.
- SWDCLK, SWDIO, reset, 3.3V and ground test points are connected correctly. All unused GPIOs are marked no-connect.

## Datasheet caveat

The local ISC-nRF52840-A V2.1 table groups VCC and VBus under a 3.9V absolute maximum, whereas its supplied development-board reference uses USB VBUS. This is inconsistent documentation. The design follows the USB reference; obtain clarification from the module vendor on pin 22's permitted USB voltage before production rather than treating the generic VCC table as definitive for VBUS.

## Remaining ERC warnings

Four unavailable resistor-library warnings; five unspecified-pin-type warnings on U2 power/USB pins; one unavailable U2 footprint-library warning; J4 and JP1 library-symbol mismatches; one +BATT/Bat_PWR duplicate-net-name warning. A zero error count does not validate exact parts or PCB pin mapping.

## First-unit verification

1. Check assembly polarity and shorts, then bring up USB power with current measurement. Measure VBUS, VSYS and module supply before connecting the battery.
2. With the specified battery, verify charge current and temperatures, battery-to-USB transitions, and low-battery operation.
3. Program through SWD; test all seven keys, encoder rotation/press, all four LED outputs and ADC calibration.
4. Test USB enumeration, suspend/resume and unplug/replug through both USB-C orientations and a USB-A-to-C cable; measure input current in each state.

## Sources

- Local ISC-nRF52840-A V2.1 datasheet, pages 8-10, and supplied development-board schematic.
- TI BQ24075 Rev N: https://www.ti.com/lit/gpn/bq24075
- Diodes AP2112: https://www.diodes.com/assets/Datasheets/AP2112.pdf
- ST USBLC6-2: https://www.st.com/resource/en/datasheet/usblc6-2.pdf
- Nordic GPIO: https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/gpio.html
- USB-IF current measurement requirements: https://www.usb.org/sites/default/files/3.2%20Interoperability%20Testing%20v0.99%20w%20USB%20Type-C.pdf
