# Peripheral pin map

Branch: `feat/corydora-v2`. Module pin numbers verified against the local ISC-nRF52840-A V2.1 datasheet, pages 8–9.

| Signal | GPIO | Module pad |
|---|---|---|
| SWITCH_1 | P1.11 | 2 |
| SWITCH_2 | P1.10 | 3 |
| SWITCH_3 | P1.13 | 4 |
| SWITCH_4 | P1.15 | 5 |
| SWITCH_5 | P0.03 | 6 |
| SWITCH_6 | P0.28 | 8 |
| SWITCH_7 | P0.29 | 9 |
| LED_A | P0.16 | 55 |
| LED_B | P0.13 | 54 |
| LED_C | P0.14 | 53 |
| LED_D | P0.17 | 51 |
| ENCODER_A | P0.26 | 46 |
| ENCODER_B | P0.27 | 43 |
| ENCODER_SW | P0.11 | 41 |

## Firmware configuration

- Seven keys: input with internal pull-up; pressed = low. Apply software debounce.
- Encoder A/B and push switch: inputs with internal pull-ups. Common C and S2 connect to GND. Use QDEC or software quadrature decoding; debounce the push switch. Disable parallel trace if using P0.11 as the encoder switch.
- LEDs: active high, GPIO -> 1 kOhm -> anode; cathode -> GND. Initialize outputs low. Use high-drive-high (S0H1 or H0H1) on these LED GPIOs; standard-drive voltage specifications are given at only 0.5 mA. Low-frequency PWM can control brightness.
- USB, SWD, reset, battery ADC, and NFC pins were not reassigned.

Nordic GPIO reference: https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/gpio.html

## Verification

All 14 signal nets, all four resistor/LED series paths, switch/encoder grounds, and unchanged non-peripheral connectivity verified from the KiCad netlist.
ERC: 34 errors, 13 warnings. No isolated peripheral labels remain. Errors are 30 unused GPIO pins, two undefined differential netclass directives, and two existing power-output conflicts. Remaining warnings are existing library/pin-type and battery net-alias issues.
PCB layout was not changed. Footprint assignment and remaining ERC cleanup are separate outstanding work.
