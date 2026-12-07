# Schematic review — feat/corydora-v2 — 2026-09-09

**Verdict: partly improved, but still needs electrical corrections before layout/manufacturing.**

Reviewed the saved working copy on `feat/corydora-v2` (HEAD `ecc3441`), including the maintainer's uncommitted schematic/project changes. This is not the corrected `fix/v2-schematic-review` schematic. Unsaved editor changes are outside this review. No design files were modified. This review does not validate the PCB.

## Checks

KiCad 10.0.1 native ERC, XML netlist, whole-sheet SVG and enlarged charger/battery renders were inspected. ERC reports **49 errors and 16 warnings**.

| ERC category | Count | Interpretation |
| --- | ---: | --- |
| Unconnected U2 GPIOs | 45 errors | Controls are unfinished; mark genuinely unused pins only after assigning the controls. |
| Undefined `differential` netclass | 2 errors | USB directives refer to a class missing from this project. |
| Power-output conflicts | 2 errors | Redundant PWR_FLAGs on +3.3V and +BATT, not two confirmed physical supplies fighting each other. |
| Unspecified pin types | 5 warnings | Module symbol weakens electrical checking. |
| Missing resistor-symbol library | 4 warnings | R11, R12, R16, R17 use unavailable `RES 0.1W 0603`. |
| Conflicting net names | 3 warnings | USB aliases and +BATT/Bat_PWR. |
| Symbol/library mismatch | 2 warnings | J4 and JP1. |
| Missing footprint library | 1 warning | U2's `ISC-nRF52840-MODULE-F`. |
| Isolated battery-sense label | 1 warning | Functional missing connection, detailed below. |

Existing ignored ERC categories were retained; no checks were suppressed. Evidence: `erc.json`, `netlist.xml`, `connectivity.json`, `source-hashes.json` and rendered images.

## Fix first

### 1. Charger bypass values are unfinished

C1 is still `C` with no footprint. C4 is only 1 µF and is the sole capacitor on VSYS, which includes U1 OUT pins 10/11. TI specifies 1–10 µF at IN and 4.7–47 µF at OUT. Specify C1 and increase/add OUT capacitance; 10 µF is a practical starting value, subject to effective capacitance and placement. C3=10 µF is on BAT, so it does not replace OUT bypassing. [TI BQ24075, pin functions](https://www.ti.com/lit/gpn/bq24075#page=8).

### 2. Battery measurement cannot work yet

`/BATT_SENSE` contains only JP1 pin 1. No MCU pin connects to it. JP1 is also specified as normally open. Connect this signal to an ADC input (the supplied module datasheet identifies U2 pin 7 as P0.02/AIN0) and define the default jumper state.

R16/R17 are both 200 kΩ: 4.2 V at the cell produces 2.1 V at the divider. The divider draws 10.5 µA continuously; opening JP1 does not turn it off. C6=10 µF gives a nominal 1-second RC time constant with the 100 kΩ Thevenin resistance. That filter may be intentional for slow battery readings; it is not inherently wrong. Specify ADC acquisition time/reference and any desired faster settling.

### 3. Clean USB naming and rules

The actual paths are correct:

- J4 A7/B7 → U4 pins 3/4 → U2 pin 23: physical D−, exported as `/DD+`.
- J4 A6/B6 → U4 pins 1/6 → U2 pin 24: physical D+, exported as `/DD-`.
- U4 pin 2 is GND; pin 5 is VBUS.
- CC1 and CC2 each have their own 5.1 kΩ pull-down.

Remove the contradictory DD aliases and keep `USB_D+` / `USB_D-`. Define the referenced netclass and its pair parameters. A schematic directive alone does not prove controlled impedance. Do not swap the physical D+/D− connections to fix the labels. [ST USBLC6-2 datasheet](https://www.st.com/resource/en/datasheet/usblc6-2.pdf).

J4 shield remains explicitly unconnected. Choose the shield connection and reconcile symbol S1 with the assigned footprint's shield-pad numbering before PCB synchronization.

### 4. Charger behavior needs a deliberate choice

The netlist has U1 CE, SYSOFF, EN1 and TMR grounded; EN2 is tied to VSYS. This selects permanent charge enable and resistor-programmed input limiting. Grounded TMR disables charge safety timers; floating TMR selects defaults. R3=10 kΩ is a supported fixed TS bias, but does not measure cell temperature. [TI](https://www.ti.com/lit/gpn/bq24075#page=9).

Using the electrical-table factors, R2=1.98 kΩ gives approximately 449 mA charging (about 0.5C for the specified 900 mAh pack), and R1=3.09 kΩ gives approximately 521 mA nominal input limiting. These are settings, not confirmation of the pack's charge rating or USB source entitlement. No MCU-controlled charge enable, input-current mode selection or suspend control is connected here. [TI electrical characteristics](https://www.ti.com/lit/gpn/bq24075#page=12).

The two-wire pack's protection status and permitted charging current remain unknown. No separate cell-protection circuit is shown. J7 pin 2 is positive and pin 1 is ground; confirm the purchased pack's polarity.

## Finish before PCB work

- Add module-local supply bypassing. +3.3V currently connects C5, TP4, U2.14 and U3.5 only. The supplied module devkit shows local 100 nF/10 nF bypassing; U2 VBUS also has no local bypass components in this schematic. The distant drawing of a capacitor is not proof of physical distance, so placement itself is not judged here.
- Resolve **11 missing footprints**: C1, D1, R1–R4, TP1–TP5. Restore U2's footprint-library link and give U2 its exact module value/MPN.
- Specify F1's actual hold/trip current and resistance; `Polyfuse` plus an 0805 footprint is not a selected device. Component capacitor voltage ratings and LED specification remain incomplete.
- Add the seven switches, encoder and four configurable status LEDs. They are absent from the current electrical design.
- Improve readability: U4 reference/value overlap its symbol; U2 is very large compared with the rest; supply symbols point in mixed directions. These are presentation issues, separate from the electrical fixes.

## What is correct / improved

U4's ESD pin wiring is correct, D8 has been removed from the USB supply path, and the system rail is now named VSYS. The charger BAT and OUT pin pairs are connected. AP2112 VIN/EN/GND/VOUT mapping is correct; its output is the +3.3V rail. SWDCLK, SWDIO, RESET, target voltage and ground are available at test points. The supplied module's power/USB/SWD/ADC pin table agrees with those reviewed pin assignments.

The AP2112 is an LDO: maintaining exactly 3.3 V near cell depletion depends on load and available headroom. This is an architecture consideration, not a newly discovered short. See the project-local AP2112 datasheet.

## Recommended order

1. Specify C1 and fix OUT capacitance.
2. Connect battery sensing and settle the jumper/filter behavior.
3. Decide the charger-control, timer and battery-protection requirements.
4. Add local bypassing, repair USB naming/library links and assign remaining footprints.
5. Add controls, then rerun ERC before PCB work.

The complete changes on `fix/v2-schematic-review` have not been transferred into this branch. Copying selected blocks is fine, but recheck net connectivity and project/library definitions after each transfer.
