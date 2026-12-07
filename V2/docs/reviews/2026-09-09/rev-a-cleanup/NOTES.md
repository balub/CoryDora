# Rev A schematic cleanup — 2026-09-09

Branch: `feat/corydora-v2`. PCB layout was not modified.

## Completed

- U1 EN1 (pin 6) connects to U2 P0.20 (module pad 50), net `CHG_EN1`.
- U1 EN2 (pin 5) connects to U2 P0.24 (module pad 49), net `CHG_EN2`.
- R9 and R10 are 100k external pull-downs in 0603, respectively. Both inputs default low while the nRF GPIOs are high impedance at reset. This selects USB100 mode.
- Removed the former EN1 ground tie and EN2 VSYS tie. CE and SYSOFF remain grounded.
- U2 footprint now uses the registered local library: `ISC-nRF52840-A-S&F:ISC-nRF52840-MODULE-F`. All 55 module pad numbers match.
- J4 was refreshed from the current KiCad connector symbol. Shield pin `SH` now matches all four `SH` pads of `Connector_USB:USB_C_Receptacle_Palconn_UTC16-G`. Shield remains intentionally unconnected, as before.
- Replaced missing resistor-library references for R11/R12/R16/R17 with `Device:R`, preserving values and pin positions.
- Assigned 0603 footprints to C1/C7, R1–R10 and D1–D5; 1.5mm test pads to TP1–TP5; Gateron KS-33 solderable 1U switch footprints to SW1–SW7. Switch value is `KS-33`; keycap/stabilizer arrangement remains a later mechanical layout decision.
- Added manufacturer/MPN fields for the module and fuse.

## F1 selection

Yageo **SMD0805B075TF**, 0805, **0.75 A hold / 1.5 A trip / 6 V maximum**, with existing `Fuse:Fuse_0805_2012Metric` footprint. Schematic value is `750mA`; voltage and exact MPN are separate fields.

Manufacturer specifications: hold current at 23°C, 0.63 A at 40°C, 0.53 A at 60°C. Maximum post-trip/reflow resistance is 0.35 ohm. This gives more operating-temperature margin than a 0.5 A hold fuse for a 0.5 A USB input budget. At 0.5 A, the specified maximum resistance corresponds to 0.175 V drop. Verify temperature and voltage drop on Rev A hardware. The PTC is fault protection; BQ24075 mode selection sets the USB input limit.

[Manufacturer datasheet, mirrored by Evelta](https://evelta.com/content/datasheets/039-SMD0805B075TF.pdf), also saved as `V2/datasheets/Yageo-SMD0805-series.pdf`.

[L1 Evelta listing](https://evelta.com/resettable-fuse-ptc-6v-0-75a-smd-0805-smd0805b075tf/): exact part listed, but live structured product data reports **OutOfStock** as checked on this date. Procurement availability remains unresolved; no order was placed. Do not treat this as an in-stock sourcing approval.

## Firmware contract

[TI BQ24075 family datasheet](https://www.ti.com/lit/gpn/bq24075), Table 7-2:

| EN1 / P0.20 | EN2 / P0.24 | Input mode |
| --- | --- | --- |
| 0 | 0 | 100 mA USB startup |
| 1 | 0 | 500 mA USB |
| 0 | 1 | Existing ILIM resistor setting |
| 1 | 1 | Standby / USB suspend |

Initialize both GPIO output latches low before enabling outputs. Increase the USB current budget only when permitted by the host/power source. R2 remains 1.98k, targeting approximately 450 mA charging; actual charging is limited by the selected input budget and system load. The 100 mA setting describes the charger IN path, not a measured whole-device USB current guarantee.

## Verification

- Fresh KiCad ERC: **0 errors, 7 warnings**; see `erc.json`.
- Netlist export completes without annotation warnings. Duplicate internal power references introduced by the tool were corrected.
- Automated node-by-node comparison against the pre-change netlist passes after allowing only EN1/EN2 changes and the USB shield pin rename.
- All 55 assigned footprints resolve on disk; every exported schematic pin has a matching footprint pad number.
- PCB file is byte-for-byte unchanged from the branch version.
- Schematic render reviewed; see `schematic.png`.
- These checks establish schematic connectivity/library consistency, not a tested physical board.

The seven remaining ERC warnings are five ISC symbol unspecified-pin-type warnings, the existing JP1 library-copy mismatch, and the existing +BATT/Bat_PWR alias warning. They were not suppressed or expanded into further Rev A circuit changes.

## Mechanical footprints completed

User confirmed SW8 as `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm` and M2 case screws. H1–H4 now use `MountingHole:MountingHole_2.2mm_M2` (2.2mm non-plated clearance holes). All 55 components have resolving footprints, with matching electrical pad numbers. Fresh ERC remains 0 errors and 7 warnings. No schematic footprint assignments remain pending. PCB layout is unchanged; fuse procurement availability remains open as noted above.

## Retained Rev A decisions

450 mA charging target; TS fixed at 10k; AP2112 dropout behavior; 200k/200k battery divider; USBLC6-2SC6; open TMR; direct 5V to ISC VBUS (manufacturer confirmation supplied by the user); manually soldered JP1 bridge. All retained.
