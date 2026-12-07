# CoryDora V2 design review — 15 September 2026

## Verdict

The saved schematic and PCB have no detected electrical-rule errors, unrouted connections, or schematic/PCB connectivity discrepancies. I found no obvious reversed IC power pins or missing peripheral connections. The basic design is coherent.

This is **a plausible Rev A prototype, not a production sign-off**. The main weaknesses are USB/ESD layout, assembly details around the charger, and incomplete reconciliation of purchased parts with the manufacturing BOM. Radio performance, battery behavior, connector fit and enclosure clearances still need physical verification. None of the risks below is presented as proof that the board will not work.

Reviewed branch: `feat/corydora-v2`, HEAD `f0549e5d10dfdddb71c47b57c6dfa8579615e6e3`, including saved working-tree changes. No schematic, PCB, library or project settings were changed for this review. Unsaved editor changes, if any, are outside this review.

## Fresh checks and evidence

| Check | Result |
|---|---|
| KiCad 10.0.1 ERC | **0 errors; 7 warnings** |
| DRC, with zone refill, all track errors and schematic parity | **0 errors; 25 warnings** |
| Unconnected PCB items | **0** |
| Schematic-to-PCB parity issues | **0** |
| PCB outline | **72.2 × 77.2 mm**, four **4 mm radius** corners |
| Stackup | Two copper layers, 1.6 mm total thickness |
| Footprints | All 55 placed parts/mechanical items resolve; no missing-library warnings |
| 3D models | All 45 assigned model paths resolve; the 10 items without bodies are holes, test pads and the solder bridge |
| Fabrication comparison | All nine existing Gerber layers match fresh exports after removing timestamp/checksum metadata |
| Drill comparison | Existing drill file matches fresh export using the same routed-slot format, apart from timestamps |
| Existing `fab/v1.zip` | Manufacturing file payloads match the files in `fab/`; extra `__MACOSX` metadata is unnecessary |

DRC initially stalled reading unrelated third-party libraries in the global KiCad configuration. It completed using an isolated temporary configuration with the stock KiCad libraries and the project's local libraries. This did not change the user's configuration or board. Refilled Gerber exports also match the existing saved fabrication copper.

Evidence: [ERC](erc.json), [DRC](drc.json), [exported netlist](schematic.net.xml), [board geometry](board-geometry.json), [schematic image](schematic/CoryDoraV2.png), [front view](board-top.png), [back view](board-bottom.png), [copper layers](layers/), [fabrication comparison exports](fab-check/).

## Findings worth acting on

### 1. USB routing is connected correctly but needs better pairing — medium priority

The path from J4.A6 to U2.24 is approximately **43.38 mm of PCB copper with four vias**. J4.A7 to U2.23 is approximately **37.22 mm with two vias**. The measured difference is **6.16 mm**. These are routed copper-path measurements, excluding package-internal paths and vertical via barrel length; they are not a signal-integrity simulation or exact propagation-delay calculation. Alternate connector contact paths differ slightly.

The long module-side section runs alongside its partner, but the connector/ESD section separates substantially. D+ makes an extra two-via detour around U4. Width changes between 0.20 and 0.25 mm. The differential-pair net class is present, but neither the manufacturer stackup nor an impedance/length-skew constraint establishes a verified 90-ohm pair. Naming a class “differential” does not verify the finished routing.

**Change:** shorten the connector-to-ESD paths and route both signals together through the protection area, preferably with matching layer transitions and a continuous ground reference. Eliminate the detour rather than adding a matching serpentine to D−. Check the final geometry against the actual fabrication stackup.

The nRF52840 uses **12 Mbps full-speed USB**, so this is not automatically a functional failure; the imbalance should not be exaggerated into a high-speed USB failure prediction. Source: [Nordic specification](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/keyfeatures_html5.html).

![USB routing extracted from PCB geometry](usb-routing.png)

### 2. ESD return layout and floating USB shell — medium priority

U4 is wired with the correct signal pairs, GND and VBUS. However, its VBUS pin takes a routed path toward the fuse/power network without a nearby VBUS-to-ground bypass capacitor. C2 is on the raw connector side of F1, and C10/C11 are at the module. Those are not equivalent to a short local bypass at U4. The D+ detour also adds inductance ahead of protection.

All four J4 shell pads are intentionally unconnected in the schematic/PCB; the physical shell will join them, but there is no deliberate shell-to-ground/chassis connection. This does not prevent enumeration. It leaves ESD/EMC performance less controlled, especially with exposed hardware.

**Change:** optimize U4's connector, ground and VBUS paths; place a local bypass where appropriate; choose an explicit shell-grounding strategy rather than leaving it accidental. Keep the selected USBLC6-2SC6. ST explicitly emphasizes short return paths and shows a 100 nF VBUS bypass in its layout example. Source: [ST USBLC6-2 datasheet, sections 2.3 and Figure 17](https://www.st.com/resource/en/datasheet/usblc6-2.pdf).

### 3. Charger thermal-pad assembly needs a deliberate process — medium priority

U1 has a 1.6 × 1.6 mm ground pad, four 0.64 mm square paste apertures and four 0.30 mm drill thermal vias centered beneath those apertures. Thermal connection is present, which is good. These vias can draw solder away during reflow. Board-wide tenting is enabled, but that does not establish filled/plugged vias or close the component-side solder-mask opening over the thermal pad.

The current TI RGT0016C drawing supplied with the datasheet specifies a nominal **1.68 mm** exposed pad; the PCB uses **1.60 mm**. That modest difference alone is not proof of an unusable footprint. The attached representative STEP model has a different pad size again and should not be used to validate the solder land.

**Resolve with assembly:** confirm the actual supplied package drawing, stencil and thermal-via treatment. Avoid relying on an untreated open via directly under each paste deposit. Review the land/paste pattern before a production stencil order. Source: [TI datasheet/package drawings](https://www.ti.com/lit/ds/symlink/bq24075.pdf).

C1's VBUS pad is about 5.1 mm straight-line from U1.IN, with roughly 5.3 mm of copper between them. It is connected, but I would move the input bypass closer during a layout cleanup. C3 and C7 are closer to their respective battery/output pins. C4/C5 and the module bypass capacitors are present.

### 4. Purchased parts and manufacturing data are not fully reconciled — medium priority

| Item | Saved design/BOM | Purchasing discussion | Action |
|---|---|---|---|
| R2 | 1.98 kΩ | 2.00 kΩ, 1% | Record the substitution in the assembly BOM; typical charge setting changes only from about 449 to 445 mA |
| J4 | Palconn UTC16-G footprint; GCT USB4105-GF-A metadata | Ktron KSTC0844 | Replace contradictory BOM identity with the actual purchased part and its drawing |
| F1 | 750 mA, 0805; Yageo datasheet | Another selected 750 mA 0805 part | Record its exact MPN and confirm hold/trip/voltage ratings, not only “0805” |
| SW8 | Generic rotary switch; EC11E H20 footprint | Exact bought encoder not established here | Confirm pin spacing, mounting legs, shaft and knob before enclosure manufacture |
| Capacitors | Values and 0603 footprints | Final exact capacitor choices not established | Specify voltage rating, dielectric and effective capacitance under DC bias |

The Ktron drawing's electrical contact arrangement is consistent with the intended USB 2.0 connection. Mechanical fit still does not follow from “16 pins.” In particular, its drawing recommends Ø0.65 mm locating holes versus Ø0.60 mm on the PCB; shell-slot spacing is also not numerically identical (4.15 versus 4.17 mm). The latter is small, while peg fit needs the actual part/tolerances. This remains a fit check, not a claim that the connector definitely cannot mount. [Ktron drawing](https://www.ktron.in/wp-content/uploads/2021/10/KSTC0844-USB-Type-C-16pin-Datasheet.pdf).

There is no need to change all passive footprints. Resistors, capacitors and LEDs are 0603; the fuse is 0805 and the regulator is SOT-23-5 as requested.

### 5. RF clearance is present, but not enforced or enclosure-validated — verification item

Both ground pours have a notch under the antenna end of U2, spanning X=105–128.5 mm and extending inward to Y=52.8 mm. The module is at the top edge, and the copper renders show an intentional antenna clearance. I did not establish a definite antenna short or trace crossing that cleared strip.

There is **no explicit KiCad antenna rule area**, so later tracks/zones can invalidate the clearance without a dedicated keepout violation. The module datasheet drawing and the library/model are not a full enclosure RF specification.

**Improve:** encode the vendor-approved antenna clearance as a rule area. Keep the battery, screws, conductive decoration and cables out of the required antenna volume. Test BLE with the final case and battery installed. Do not assume a good bare-board radio result proves the finished enclosure is equally good.

### 6. D1 does not indicate general power — confirmed behavior

D1 is driven from the charger's CHG output through R4 from VSYS. It is a **charge-status LED**, not an always-on or firmware-controlled power indicator. It will not simply remain lit whenever the board is running from battery. If that was the intended purpose, the present wiring is fine; otherwise the behavior needs changing. At R4=10 kΩ, brightness also depends on the actual LED.

### 7. Library and silkscreen warnings — low priority, with assembly consequences

DRC warnings: **10 silkscreen-over-copper**, **7 silkscreen-edge-clearance**, **6 silkscreen-overlap**, and **2 library-footprint mismatches** (U1 and J4). These are warnings, not hidden shorts or unrouted nets. Move/trim silkscreen near pads and edges so labels and polarity marks survive fabrication. This matters on the exposed board and during hand assembly.

U1's pad sizes/numbers agree with the installed library footprint; its mismatch should not be interpreted as an electrical fault without inspecting other attributes. J4 is also customized. Preserve reviewed customizations in a project library rather than blindly updating either footprint from the global library.

ERC warnings: five unspecified module-pin electrical types (three grounds and the two USB signals), a JP1 library-symbol mismatch, and competing names on the battery power net. Correcting symbol pin types would make future ERC more useful; zero ERC errors with unspecified types is not proof those pins were meaningfully checked.

## What checked out electrically

- USB D+/D− map to the correct module pads, connector duplicates and U4 signal pairs. CC1 and CC2 each have their own 5.1 kΩ pull-down. SBU pins are unused.
- USB input passes through F1 to the charger and VBUS net. U1 OUT feeds the regulator/system rail. Battery and system connections are distinct as intended.
- U1 EN1/EN2 reach nRF GPIOs with 100 kΩ pull-downs. CE and SYSOFF are grounded; TMR is open. The requested hardware startup state is retained.
- AP2112 pin mapping is correct: input, ground, enable and 3.3 V output; its NC is unused. Both bypass capacitors are present.
- U2 VDD and grounds are connected; VBUS and VDD have local bypass capacitors. The used GPIO mapping agrees with the supplied IndieSemiC pin tables.
- All seven switches, encoder A/B/push and four status LED resistor paths are connected to distinct intended GPIOs. Switch and encoder contacts go to ground; firmware must enable pull-ups and debounce them.
- SWD clock/data, reset, target 3.3 V and ground are available on TP1–TP5. These are 1.5 mm pads on 3 mm spacing: use a matching fixture, not an assumed standard debug-header cable.
- The 200 kΩ/200 kΩ battery divider and 100 nF filter reach the ADC through JP1. With the manually soldered bridge, the nominal ADC voltage is half battery voltage; with it open, sensing is disconnected.
- J7 pin 2 is battery positive and pin 1 is ground. Verify the actual battery cable polarity before plugging it in; connector family alone does not establish wire polarity.

## Accepted Rev A choices and their remaining tests

These were explicitly accepted and are **not being reopened as mandatory redesigns**: approximately 450 mA charging, fixed 10 kΩ TS, AP2112 dropout, 200 kΩ divider, USBLC6-2SC6, TMR open and direct 5 V to module VBUS confirmed by IndieSemiC.

- A fixed TS resistor means battery-temperature sensing is absent. Charger die-temperature protection is not cell-temperature monitoring.
- A 900 mAh capacity and two wires do not establish pack protection or permitted charge current. Confirm those battery specifications before production; the board does not provide a separate cell-protection IC/MOSFET stage.
- The 3.3 V rail will fall below nominal as battery voltage approaches regulator dropout. Check firmware brownout behavior and the usable discharge range.
- With SYSOFF grounded and regulator enable tied high, there is no hardware shipping/off control. Measure complete-board sleep current. The divider alone draws about 10.5 µA at 4.2 V.
- The charger input limit does not include current in the direct module-VBUS branch. Check total connector current rather than assuming the charger's mode guarantees whole-device USB current compliance.
- Thermal performance and capacitor DC-bias derating need verification with the actual assembled parts. Nominal capacitor values in the schematic cannot prove effective capacitance.

## Mechanical and fabrication review

The control arrangement matches the requested seven-key/encoder layout. The left action-key grid uses 19.05 mm pitch. The talk switch is centered between the left columns for a 2U cap. The encoder shaft center aligns with the top row/right column. USB is centered at X=136.1 mm. Four Ø2.2 mm M2 mounting holes and rounded corners are present. D2–D5 are on top; most support circuitry and D1 are below.

Top/bottom renders reveal no obvious component-body collision, but this was **visual inspection, not a tolerance-qualified solid-intersection test**. Exact keycaps, 2U stabilization, encoder/knob, battery, acrylic case and screw stack are not all represented. The talk key has one switch and no separate stabilizer footprint. Confirm that the chosen cap works acceptably on it. Verify mounting hardware cannot touch exposed bottom-side pads or traces.

The drill file combines 120 plated holes/slots and 13 non-plated holes using plating attributes. Confirm the fabricator preserves that distinction, including USB/encoder plated slots and M2/switch non-plated holes. Separate PTH/NPTH files are an alternative if the fabricator prefers them. The Gerbers and drill are current; the ZIP's macOS metadata can be omitted on the next packaging pass.

## First-board validation sequence

1. Before power, verify battery cable polarity, resistance to ground on VBUS/VSYS/3.3 V, connector seating and solder bridges. Inspect U1's exposed-pad joint and fine USB pads.
2. Power from a current-limited USB supply without the battery. Measure VBUS, VSYS and 3.3 V; confirm startup EN levels and check for heat or excessive current.
3. Attach the SWD fixture with target-voltage reference and common ground. Program one board, then test each switch, LED and encoder channel independently.
4. Test USB with both plug orientations, different cables/hosts, repeated insertion and suspend/resume. Measure total input current in the relevant charger modes.
5. Attach the verified battery. Check charge current, termination, USB removal/insertion, regulator dropout, ADC readings and low-battery recovery. Monitor charger and battery temperatures through a full charge.
6. Measure sleep current and test BLE range/reliability with the intended battery and enclosure. Check 2U key feel, knob clearance and USB cable insertion with the case fitted.
7. Perform appropriate ESD/EMC testing before production claims. A clean DRC does not establish immunity or USB compliance.

The highest-value layout work would be the USB/ESD area and closer charger input decoupling. The highest-value non-layout work is an exact assembly BOM plus a defined charger thermal-pad assembly process. No changes were applied as part of this review.
