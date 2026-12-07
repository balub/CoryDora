# CoryDora V2 schematic review — 2026-09-06

Verdict: corrections required before PCB layout. The overall USB/battery power-path architecture is plausible, but this is an incomplete schematic and an empty PCB, not a validated board.

Scope: saved `V2/CoryDoraV2.kicad_sch` and `.kicad_pcb`, KiCad 10.0.1. No source changes were made. Unsaved editor changes are outside this review. Source hashes accompany the reports.

## Checks run

| Check | Result |
| --- | --- |
| ERC | 49 errors, 16 warnings |
| PCB DRC | 1 error: no Edge.Cuts outline |
| Schematic/PCB parity | 28 missing-footprint warnings: every schematic component is absent from the PCB |
| Net tracing | Checked actual KiCad-exported pin connectivity against datasheets |
| Schematic inspection | Reviewed the exported schematic visually |

ERC breakdown: 45 unconnected U2 GPIO pins; two undefined `differential` netclass directives; two power-output/PWR_FLAG conflicts. Warnings comprise five unspecified-pin-type conflicts, four unavailable resistor-symbol-library links, three conflicting net names, two embedded/library symbol mismatches, one missing module footprint-library link, and one isolated battery-sense label.

The raw reports retain the project's ignored-check lists; no project settings were changed. Zero unrouted items on this empty board is not a routing pass. Placement, antenna clearance, return paths, thermal copper, USB impedance, and mechanical fit cannot yet be checked.

Konnect MCP ERC, DRC, short-net, orphan, and single-pin checks were run. Its heuristic orphan scan reported 106 candidates, including connected wire/power-symbol endpoints. These are not 106 confirmed electrical defects. Its net summary also omitted some power connectivity; findings here use the native KiCad XML netlist and rendered schematic for confirmation. Its two alleged shorts are the conflicting USB aliases below, not a D+ to D− electrical short. Native CLI reports were additionally retained for original coordinates, ignored checks, and schematic/PCB parity.

## Corrections and decisions

### 1. Charger capacitors — fix before layout

C1 has value `C` and no footprint. Specify 1–10 µF at U1 IN. C4 is the only capacitor on U1 OUT and is just 1 µF; use 4.7–47 µF there. C3's 10 µF BAT value is appropriate. Select actual ceramic parts and check effective capacitance under bias. [TI, pin functions](https://www.ti.com/lit/ds/symlink/bq24075.pdf#page=8).

### 2. Battery sensing — incomplete

JP1.1 connects only to `D1/BATT_MSR`; no ADC pin shares that net. JP1 is also open by default. Assign an ADC-capable U2 pin and define whether JP1 is populated closed. R16/R17 divide the battery by two: 4.2 V becomes 2.1 V. Their 100 kΩ Thevenin resistance with C6=10 µF gives a nominal 1-second time constant. That is slow filtering, not a short; decide whether that response is intended. The divider continuously draws about 10.5 µA at 4.2 V even with JP1 open.

### 3. Add module-side decoupling

U2 VDD pin 14 currently shares only U3's C5=1 µF output capacitor. The supplied IndieSemiC devkit explicitly places 100 nF and 10 nF near module pin 14, and shows local VBUS bypassing. Include module-local bypass components rather than depending on a remotely placed regulator capacitor. Exact placement cannot be verified before layout. These are external module supply caps, not a request to duplicate every bare-nRF52840 internal-regulator component.

### 4. Charging protections — explicit decision needed

U1 TMR pin 14 is grounded, disabling safety timers. R3=10 kΩ fixes TS at a valid value instead of sensing battery temperature. Restore default/programmed timing and decide on battery-temperature monitoring. SYSOFF and CE low are valid for normal enabled operation. [TI, pin functions](https://www.ti.com/lit/ds/symlink/bq24075.pdf#page=8).

No separate cell-protection circuit is shown. The intended battery is 900 mAh, confirmed during review. Its permitted charge current, protection status, and connector lead polarity were not supplied, so battery compatibility is not approved. J7 pin 2 is battery positive; pin 1 is ground. Match the actual pack, not wire-color assumptions.

### 5. Input-current mode and charge setting

EN2=high, EN1=low selects resistor-programmed input limiting. R1=3.09 kΩ implies roughly 0.52 A using Rev. N's electrical table, potentially 0.562 A with its maximum factor and a 1% resistor. R2=1.98 kΩ sets approximately 0.449 A charging. Verify cell suitability and implement the intended USB current/suspend policy; fixed resistor mode does not negotiate USB power. [TI, electrical characteristics and operating modes](https://www.ti.com/lit/ds/symlink/bq24075.pdf#page=12).

For the confirmed 900 mAh battery, nominal charging is approximately 0.5C; capacity alone does not establish the permitted rate. R1's tolerance is not specified in the schematic; the 1% bound above is conditional. MCU VBUS consumption is outside the charger's input-current limit. Prefer the charger's USB current modes with appropriate control for a host-connected device, or substantiate another source-current scheme.

### 6. D8 headroom and rail naming

D8 is forward-oriented, but its drop reduces charging headroom. U1 requires at least 4.35 V at IN. Evaluate D8 and F1 with the worst intended cable/source; justify D8 or remove it after reviewing reverse-current requirements. Rename `5.5V` to `VSYS`: this path does not boost USB or battery voltage. [TI](https://www.ti.com/lit/ds/symlink/bq24075.pdf#page=8).

### 7. USB naming and protection

Actual wiring is correct:

- J4 A7/B7 (D−) → U2 pin 23 (D−).
- J4 A6/B6 (D+) → U2 pin 24 (D+).
- Each CC pin has its own 5.1 kΩ pull-down.
- U2 pin 22 receives VBUS upstream of D8, separately from its 3.3 V supply.

But `DD+` aliases `USB_D-`, and `DD-` aliases `USB_D+`. Remove the contradictory aliases; do not swap the physical connections. Define the missing differential netclass and use KiCad-compatible pair naming/constraints before routing.

No external USB ESD protection is shown and the shield is explicitly unconnected. Add an appropriate connector ESD/grounding plan for the exposed product. F1 is only `Polyfuse`: select a real part with hold/trip ratings, resistance, and voltage rating. Its footprint alone does not specify electrical behavior.

### 8. Library and manufacturing completeness

Eleven components lack footprints: C1, D1, R1–R4, TP1–TP5. U2's assigned footprint library `ISC-nRF52840-MODULE-F` is not available to ERC. The `RES 0.1W 0603` symbol library is unavailable for R11, R12, R16, R17. J4 and JP1 differ from their library versions; review those differences before any library update.

U2 has unspecified electrical pin types, weakening ERC. Correct the library types after checking the vendor pinout. U2 also has no useful value/part identification in the exported BOM. Resolve these before importing the schematic into the board.

Remove redundant PWR_FLAGs driving already-declared power-output nets. Keep legitimate flags for external supplies where necessary. Connect GPIOs as the controls are added, then mark only intentionally unused pins with no-connects; do not silence all 45 prematurely.

## What checks out

The U1 pin mapping agrees with BQ24075, including BAT pins 2/3 and grounds 8/17. U2 supply, USB, three grounds, SWDCLK 31, SWDIO 32, and RESET/P0.18 21 agree with the supplied module pin table. TP1–TP5 provide clock, data, reset, target voltage, and ground. Reset functionality needs the matching firmware configuration.

U3 AP2112K-3.3 uses the correct SOT-23-5 pins; EN is tied high, NC is left unconnected, and its 1 µF input/output topology matches its datasheet. C4 still needs increasing for the upstream charger requirement. As a linear regulator it cannot hold 3.3 V once its input falls below the necessary headroom; the final peripheral voltage requirements determine the useful battery range. [AP2112 datasheet](https://www.diodes.com/datasheet/download/AP2112.pdf).

## Datasheets inspected

- Local `BQ24072 (1).pdf` is a shared-family **Rev. A (2008)** document that also covers BQ24075; its filename is not a part mismatch. Checked against current [TI BQ2407x Rev. N](https://www.ti.com/lit/ds/symlink/bq24075.pdf). Rev. N's electrical-table current-limit factors differ from the old copy; an application example still uses an older factor, so calculations above use the electrical table.
- Local `AP2112.pdf`, DS39724 Rev. 2-2.
- Local `ISC-nRF52840-A-DS-V2.1 (1).pdf`, including pin table and programming guidance.
- Local `ISC_nRF52840_Devkit_V01 (1).pdf`, visually checked for external bypass/reference wiring.
- Local `Download (2).pdf`, the older module V0.3 datasheet, checked for context.

The module V2.1 PDF is internally inconsistent: its feature text allows VBUS up to 5.5 V, but the absolute-maximum table groups VCC/VBUS at 3.9 V. Its devkit uses USB VBUS and [Nordic's specification](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/power.html) specifies 4.35–5.5 V for VBUS. This looks like a vendor documentation error; confirm it with the supplier rather than treating VDD and VBUS as interchangeable.

The battery and several generic parts have no exact MPN/datasheet, so their ratings remain unverified. No hardware was powered, no source files changed, and no fabrication approval is implied.

## Suggested order

1. Resolve C1/C4, module bypassing, battery/protection choices, and input-current policy.
2. Finish ADC and control connections, clean net names and libraries, then rerun ERC.
3. Import the complete schematic, place components/outline, then review the PCB and rerun DRC/parity.

Evidence: [ERC](erc-raw.json), [DRC and parity](drc-parity.json), [netlist](netlist.xml), [schematic PDF](schematic.pdf), [source hashes](source-hashes.json).
