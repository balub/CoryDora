# USB non-detection investigation — 7 October 2026

Reported symptom: bootloader flashed, but connecting the assembled PCB to a Mac does not detect it. Actual flashing output, cable type, LED behavior and rail measurements have not yet been supplied.

## Verified design evidence

SHA-256 hashes of the current schematic, PCB and project exactly match `../2026-09-15/reviewed-files-sha256.json`. The existing review therefore applies to the current saved design: ERC 0 errors / 7 warnings; DRC 0 errors / 25 warnings; no unconnected PCB items or schematic parity discrepancies. These are existing checks against identical files, not freshly rerun checks. Konnect toolset loading succeeded, but the newly loaded analysis/check tools were not exposed to this session; PCB IPC was also unavailable. No KiCad sources or settings were changed.

The exported netlist and USB copper-path evidence confirm:

| Signal | Intended connection |
| --- | --- |
| D+ | J4 A6/B6 → U4 pins 1/6 → U2 module pad 24 |
| D− | J4 A7/B7 → U4 pins 3/4 → U2 module pad 23 |
| CC1 | J4 A5 → R11, 5.1 kΩ → GND |
| CC2 | J4 B5 → R12, 5.1 kΩ → GND |
| USB power | J4 VBUS contacts → F1 → U2 module pad 22, U4 pin 5 and charger input |
| MCU supply | Charger OUT / VSYS → U3 AP2112 → U2 module pad 14 / TP4 |

Module pad numbers are the module's external pads, not the bare nRF52840 package pins. USB paths are approximately 43.38 mm / four vias for D+ and 37.22 mm / two vias for D−. Unequal routing and the floating USB shell remain layout weaknesses; neither is established as the cause of non-detection.

## Bootloader evidence

The local merged HEX passes Intel HEX record checksums and matches the manifest SHA-256 `2b06bb46e15dfa55888a90e86791894ce1090d1042536944d11cf4197e193c4c`. It contains an MBR reset vector, bootloader stack/reset vectors at 0xF4000, UICR bootloader pointer 0xF4000 and MBR parameter pointer 0xFE000. This validates the local file only; target flash contents and execution are unverified.

The pinned upstream source uses the internal LF RC clock and defaults both DC/DC converters off, agreeing with this board configuration. USB initialization checks VBUS detection. No valid application causes USB DFU entry; double reset requests DFU when an application is present. A bootloader-only board should expose the CORYDORA UF2 volume, not keyboard functionality.

Sources: [pinned main.c](https://github.com/adafruit/Adafruit_nRF52_Bootloader/blob/eefbe6bda98b80cb296e2f1bb1c982d58fe4c12d/src/main.c), [boards.c](https://github.com/adafruit/Adafruit_nRF52_Bootloader/blob/eefbe6bda98b80cb296e2f1bb1c982d58fe4c12d/src/boards/boards.c), [USB initialization](https://github.com/adafruit/Adafruit_nRF52_Bootloader/blob/eefbe6bda98b80cb296e2f1bb1c982d58fe4c12d/src/usb/usb.c), [Nordic power/USB supply specification](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/power.html).

## Next physical checks

1. Disconnect programmer and battery. Use a known data cable; try both USB-C plug orientations and an A-to-C data cable through a known working adapter if available. Observe D2 (bootloader LED); D1 is only charge status.
2. With USB as the only power source, measure against TP5: both F1 pads approximately 5 V, U2 pad 22 approximately 5 V, TP4 and U2 pad 14 approximately 3.3 V. Working under programmer power does not verify USB-powered startup or the separate USB supply.
3. With all power disconnected, check continuity along the D+/D− paths in the table, connector ground to TP5, and inspect J4/U4/U2 solder joints. Look for persistent shorts between data lines or to power/ground. In-circuit protection diodes affect resistance readings; a momentary continuity beep alone is not proof of a short. Confirm U4 part and pin-1 orientation.
4. With USB power restored, momentarily connect TP3 to TP5 twice within 500 ms, then release. Never short TP4. Inspect Mac enumeration with `system_profiler SPUSBDataType` and mounted disks with `diskutil list`.
5. Obtain the exact flashed HEX filename and the programmer's verification output. If rails and data continuity pass but USB still fails, inspect actual flash/UICR and CPU execution over SWD before changing firmware or erasing. Do not connect the programmer's 3.3 V output while USB is powering this board.

Working hypothesis, not a confirmed diagnosis: cable/connector or assembly fault, missing USB VBUS or MCU supply, or target not executing the expected bootloader. Pending evidence: USB-only D2 behavior, power measurements, cable type, exact HEX and flash verification log.
