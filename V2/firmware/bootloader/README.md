# CoryDora V2 prototype bootloader

Built from Adafruit nRF52 Bootloader 0.9.2, commit
`eefbe6bda98b80cb296e2f1bb1c982d58fe4c12d`, for the IndieSemiC
ISC-nRF52840-A module. Board configuration and flash-pad mapping were checked
against `V2/docs/reviews/2026-09-15/schematic.net.xml`.

## Status / handoff

Build and file validation passed. No programmer connection, target reads,
erases, or flashing were performed. The maintainer will connect and flash
manually. Next step: run the detection command below and check its output.

The image contains the bootloader plus S140 6.1.1 (including MBR). It does not
contain the CoryDora keyboard application. Application firmware must use the
matching memory layout; the S140 6.1.1 application region starts at 0x26000,
and the bootloader begins at 0xF4000. Preserve the bootloader/reserved regions.

## Board configuration

- USB product: CoryDora V2; UF2 volume: CORYDORA.
- D2 / LED_A: P0.16, active high, high-drive sourcing through the fitted 1 kOhm resistor.
- P0.18: reset (TP3), with upstream double-reset bootloader entry.
- P0.19: unused pulled-up input, inherited factory/OTA selection input.
- Internal low-frequency RC clock; DC/DC converters left disabled.
- Prototype retains upstream nice!nano VID/PID 0x239A/0x00B3. This is not a
  separately allocated USB identity for CoryDora production devices.
- Seven keys, encoder, battery ADC, and charger-control pins are not configured
  as application peripherals by this bootloader.

## Manual first-board flashing on macOS

1. Disconnect USB-C and battery. With the programmer unplugged, connect:

   | DAPLink | CoryDora |
   | --- | --- |
   | SWCLK | TP1 |
   | SWDIO | TP2 |
   | nRESET, if available | TP3 |
   | 3.3 V output | TP4 |
   | GND | TP5 |

   Plug the programmer into the Mac. Check approximately 3.3 V between TP4
   and TP5. Never apply 5 V to TP4. This procedure assumes DAPLink supplies
   target power; do not connect USB-C power at the same time.

2. OpenOCD 0.12.0 is already installed on the current Mac. If needed elsewhere:

   ```sh
   brew install openocd
   ```

3. Detect the target without erasing or writing flash:

   ```sh
   openocd \
     -f interface/cmsis-dap.cfg \
     -c "transport select swd" \
     -f target/nrf52.cfg \
     -c "adapter speed 100" \
     -c "init; halt; flash info 0; shutdown"
   ```

   Expect a Cortex-M4 / nRF52840 and 1024 KiB flash. If detection fails or
   AP protection is reported, stop and inspect the output before recovery.
   Do not use an erase command to troubleshoot a basic wiring failure.

4. After successful detection, verify the local file and program it:

   ```sh
   cd /Users/balubabu/projects/hardware/CoryDora/V2/firmware/bootloader/dist
   shasum -a 256 -c SHA256SUMS
   openocd \
     -f interface/cmsis-dap.cfg \
     -c "transport select swd" \
     -f target/nrf52.cfg \
     -c "adapter speed 100" \
     -c "program corydora_v2_bootloader-0.9.2-corydora-v2.1_s140_6.1.1.hex verify reset exit"
   ```

   Proceed only if the checksum passes and OpenOCD reports Verified OK and
   exits successfully. Save errors for diagnosis; don't repeatedly erase.

5. Unplug DAPLink and disconnect its wires. Connect CoryDora USB-C with a data
   cable. With no valid application, expect the CORYDORA volume and the
   bootloader LED indication on D2. Inspect INFO_UF2.TXT on that volume.
   If necessary after application installation, momentarily connect TP3 to
   TP5 twice within 500 ms to request the bootloader; do not touch TP4.

6. Record actual detection, flash verification, USB enumeration, and LED
   observations here. Keyboard functionality requires separate CoryDora
   application firmware; do not load a generic nice!nano application.

## Rebuild

The board source is in `board/`. The merged HEX and checksum are in `dist/`.
`build-manifest.json` records provenance and validations, and `build.log`
records compilation. The upstream MIT license is retained in LICENSE-upstream;
upstream components including Nordic SoftDevice retain their own licenses.

The successful build used ARM GCC 8.5.0_2 and IntelHex 2.3.0. On a machine with
that compiler on PATH, run:

```sh
cd /Users/balubabu/projects/hardware/CoryDora/V2/firmware/bootloader
mkdir -p .build
git clone --branch 0.9.2 --depth 1 https://github.com/adafruit/Adafruit_nRF52_Bootloader.git .build/source
git -C .build/source submodule update --init --depth 1
cp -R board .build/source/src/boards/corydora_v2
python3 -m venv .build/venv
.build/venv/bin/python3 -m pip install intelhex==2.3.0
export PATH="$PWD/.build/venv/bin:$PATH"
cd .build/source
make -j4 BOARD=corydora_v2 GIT_VERSION=0.9.2-corydora-v2.1 \
  _build/build-corydora_v2/corydora_v2_bootloader-0.9.2-corydora-v2.1_s140_6.1.1.hex
```

The build target deliberately produces the complete SWD HEX without requiring
DFU packaging utilities. Future rebuilds should use an empty build directory
and compare build settings and generated artifacts before replacing dist/.
