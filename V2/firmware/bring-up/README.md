# CoryDora V2 nRF52840 bring-up and flashing guide

This guide covers the board-specific bootloader, terminal flashing over SWD, the BLE UART LED sketch, USB keyboard HID checks, and expected outputs. The four complete sketches are included at the end and also live in their own folders beside this README.

## 1. Board pin map and probe wiring

| Function | CoryDora V2 signal | nRF52840 GPIO | Module pad |
|---|---|---|---:|
| D2 | LED_A | P0.16 | 55 |
| D3 | LED_B | P0.13 | 54 |
| D4 | LED_C | P0.14 | 53 |
| D5 | LED_D | P0.17 | 51 |
| Switch 1 | SWITCH_1 | P1.11 | 2 |
| Switch 2 | SWITCH_2 | P1.10 | 3 |
| Switch 3 | SWITCH_3 | P1.13 | 4 |
| Switch 4 | SWITCH_4 | P1.15 | 5 |
| Switch 5 | SWITCH_5 | P0.03 | 6 |
| Switch 6 | SWITCH_6 | P0.28 | 8 |
| Switch 7 | SWITCH_7 | P0.29 | 9 |
| Encoder A | ENCODER_A | P0.26 | 46 |
| Encoder B | ENCODER_B | P0.27 | 43 |
| Encoder push switch | ENCODER_SW | P0.11 | 41 |

The V2 schematic programming header is TP1=SWDCLK, TP2=SWDIO, TP3=RESET, TP4=3V3, and TP5=GND. The encoder and switches use pull-ups and are active low.

The adapter used during bring-up appears as CMSIS-DAP (`CMSIS-DAP_LU`, serial `LU_2022_8888`). SEGGER J-Link software did not detect it, so the tested flashing commands use pyOCD. A genuine SEGGER J-Link can use the J-Link Commander commands below.

On one board, adapter VCC/VTref measured about 2.1 V with the target unpowered. Testing other boards is pending. Power the target from its USB port while flashing. Connect adapter VCC/VTref to target 3V3 only when it is a reference input; do not join two power outputs. Keep common GND, SWDIO, and SWDCLK connected. Do not apply 5 V to TP4.

## 2. Install terminal tools on macOS

```sh
brew install pipx arduino-cli
pipx ensurepath
pipx install pyocd
pipx runpip pyocd install "prettytable==3.11.0"

arduino-cli config init
arduino-cli config set board_manager.additional_urls https://adafruit.github.io/arduino-board-index/package_adafruit_index.json
arduino-cli core update-index
arduino-cli core install adafruit:nrf52
```

Open a new Terminal after `pipx ensurepath`. The PrettyTable pin fixes the pyOCD `Invalid value for hrules. Must be HRuleStyle` error.

Expected installed core check:

```sh
arduino-cli core list
```

Example output:

```text
ID              Installed  Latest  Name
adafruit:nrf52  1.7.0      1.7.0   Adafruit nRF52
```

## 3. Prepare the debug probe

Close nRF Connect Programmer and J-Flash before using pyOCD; they can hold the probe. Stop a stale pyOCD process only if it is still running, then list probes:

```sh
pkill -9 -f "nRF Connect" 2>/dev/null || true
pkill -9 -f JFlashExe 2>/dev/null || true
pkill -9 -f pyocd 2>/dev/null || true
pyocd list
```

Expected entry for the adapter used during bring-up:

```text
#  Probe/Board              Unique ID      Target
0  jixin.pro CMSIS-DAP_LU   LU_2022_8888   n/a
```

The target column may say `n/a` until pyOCD connects to the chip. If pyOCD reports no probe, reconnect the adapter directly to the Mac and check its cable/USB connection. If it reports `Error: already open`, quit the other programmer app and reconnect the probe.

## 4. Download and flash the CoryDora V2 bootloader

Use the **CoryDora-specific** merged image. It is built for the IndieSemi ISC-nRF52840-A and includes the MBR and S140 6.1.1. The generic `adm_b_nrf52840_1_bootloader-0.11.0_s140_6.1.1.hex` in the nrf folder is for a different board definition; it programmed in an earlier test but the target USB did not enumerate afterward. Do not use the separate S140 7.3.0 file with this image.

Download the repository branch containing the image and verify its checksum:

```sh
cd ~/Downloads/nrf
git clone --depth 1 --branch feat/corydora-v2-pr https://github.com/balub/CoryDora.git CoryDora-source
cd CoryDora-source/V2/firmware/bootloader/dist
shasum -a 256 -c SHA256SUMS
```

Expected checksum output:

```text
corydora_v2_bootloader-0.9.2-corydora-v2.1_s140_6.1.1.hex: OK
```

With the target powered over USB and wired to SWD, flash the image with the tested CMSIS-DAP adapter:

```sh
pyocd flash --target nrf52840 -f 1000000 \
  corydora_v2_bootloader-0.9.2-corydora-v2.1_s140_6.1.1.hex
pyocd reset --target nrf52840
```

Expected pyOCD output includes the image path, erase/program progress reaching 100%, and a final `Erased ... bytes, programmed ... pages` line with no error. Byte counts can differ by image. Do not use `pyocd erase --chip` for normal application updates; a chip erase removes the bootloader and application.

### Genuine SEGGER J-Link alternative

Use this only with a genuine SEGGER J-Link that J-Link Software detects. The CMSIS-DAP adapter above is not detected by J-Link Software. Keep the target powered over USB, then run from the bootloader `dist` folder:

```sh
JLinkExe -device nRF52840_xxAA -if SWD -speed 1000 -autoconnect 1
```

At the `J-Link>` prompt:

```text
loadfile corydora_v2_bootloader-0.9.2-corydora-v2.1_s140_6.1.1.hex
r
g
exit
```

Do not issue `erase` for routine updates.

### Verify the bootloader

```sh
pyocd commander --target nrf52840
```

At the `pyocd>` prompt, read the UICR bootloader address and bootloader vector table:

```text
read32 0x10001014
read32 0x000F4000
read32 0x000F4004
exit
```

Expected key values:

```text
10001014: 000f4000
000f4000: 20040000
000f4004: <odd reset-handler address in the bootloader region>
```

`0x20040000` is the expected initial stack pointer. Do not write UICR by hand; the CoryDora HEX sets it.

## 5. Compile and flash application sketches

The Adafruit nRF52 core compiles these sketches for the Feather nRF52840 target; the resulting HEX is programmed through SWD. Connect target USB power and the probe, then compile and flash **one sketch at a time**. Each flash replaces the currently running application while preserving the bootloader.

### LED blink smoke test

```sh
cd ~/Downloads/nrf
arduino-cli compile --fqbn adafruit:nrf52:feather52840 --output-dir build blink
ls build/blink.ino.hex
pyocd flash --target nrf52840 -f 1000000 build/blink.ino.hex
pyocd reset --target nrf52840
```

D3/P0.13 should blink. Compile output ends with `Sketch uses ... bytes` and `Global variables use ... bytes`; the HEX path should be listed. Flash output should finish programming at 100% with no error.

### BLE UART LED test

```sh
arduino-cli compile --fqbn adafruit:nrf52:feather52840 --output-dir build cory_ble
ls build/cory_ble.ino.hex
pyocd flash --target nrf52840 -f 1000000 build/cory_ble.ino.hex
pyocd reset --target nrf52840
```

Commands accepted from the phone BLE UART app or serial monitor:

| Command | Result |
|---|---|
| `D2 ON` / `D2 OFF` | Set D2 / P0.16 |
| `D3 ON` / `D3 OFF` | Set D3 / P0.13 |
| `D4 ON` / `D4 OFF` | Set D4 / P0.14 |
| `D5 ON` / `D5 OFF` | Set D5 / P0.17 |
| `ALL ON` / `ALL OFF` | Set all four outputs |
| `STATUS` | Report each GPIO output latch |
| `HELP` | Print the command syntax |

The sketch advertises as `CoryDora V2` with BLE UART. Expected startup serial output ends with `Step 7: Advertising started` and `--- waiting for phone ---`. On phone connect, serial prints `BLE: phone connected`. A command such as `D3 ON` prints `RX: D3 ON` and `LED D3 ON`.

Find the module serial port (not the probe port containing `LU_2022`) and open 115200 baud:

```sh
arduino-cli board list
arduino-cli monitor -p /dev/cu.usbmodemXXXX -c baudrate=115200
```

Replace `XXXX` with the module port. The serial monitor can also send the BLE sketch's commands.

### USB HID test for all seven buttons

```sh
arduino-cli compile --fqbn adafruit:nrf52:feather52840 --output-dir build usb_hid_test
ls build/usb_hid_test.ino.hex
pyocd flash --target nrf52840 -f 1000000 build/usb_hid_test.ino.hex
pyocd reset --target nrf52840
```

Connect the board's USB data cable to the computer, open a blank text editor, and press SW1 through SW7. Each switch types its matching digit 1 through 7. HID output is sent only on a press, once per press.

### USB HID rotary encoder test

```sh
arduino-cli compile --fqbn adafruit:nrf52:feather52840 --output-dir build rotary_encoder_test
ls build/rotary_encoder_test.ino.hex
pyocd flash --target nrf52840 -f 1000000 build/rotary_encoder_test.ino.hex
pyocd reset --target nrf52840
```

Open a blank text editor. A complete encoder detent types `R` or `L`; pressing the encoder types `B`. If clockwise rotation types `L`, swap the `R` and `L` keycodes in the sketch. The decoder waits for four quadrature transitions per output character.

Expected application readback (for an app built with this memory layout):

```sh
pyocd commander --target nrf52840
```

```text
read32 0x00026000     # expected initial stack pointer: 20040000
read32 0x00026004     # expected odd reset-handler address in the app region
exit
```

## 6. Errors encountered and fixes

| Error or symptom | Fix |
|---|---|
| `externally-managed-environment` from `pip3 install pyocd` | Install pyOCD with `pipx`. |
| `Invalid value for hrules. Must be HRuleStyle` | Run `pipx runpip pyocd install "prettytable==3.11.0"`. |
| `No available debug probes are connected` | Reconnect the CMSIS-DAP adapter directly to the Mac; check cable/port and rerun `pyocd list`. |
| `Error: already open` or `Unable to open device` | Quit nRF Connect Programmer and J-Flash, stop stale pyOCD, then reconnect the adapter. |
| J-Link says `No probes connected via USB` | The observed adapter is CMSIS-DAP. Use pyOCD or attach a genuine SEGGER J-Link. |
| `UNKNOWN_FAMILY` or no target operation possible | Check target USB power, target-voltage reference, common GND, and SWDIO/SWCLK wiring. |
| Adapter VCC/VTref reads about 2.1 V with target off | Seen on one board only. Power the target over USB; other boards are not yet measured. |
| Flash stops around 53% | Close other programmer apps, reconnect the probe, confirm target USB power, then retry at 1 MHz. |
| `arduino-cli upload` cannot open a serial port | Compile with Arduino CLI and flash the HEX over SWD with pyOCD or J-Link Commander. |
| `uf2families.json not found` | UF2 conversion is not used in this SWD guide. |
| UICR read at `0x10001014` is `ffffffff` | Reflash the matching CoryDora bootloader HEX; do not guess or write the value manually. |
| App address `0x00026000` reads `ffffffff` | Recompile and flash the application HEX without chip erase. |
| D2 output changes but LED does not light | `STATUS` reports GPIO output state, not visible light. Check D2 LED orientation and its R5 path with power removed. |

## 7. Important flashing notes

- The correct CoryDora bootloader HEX includes the MBR and S140 6.1.1. Do not flash the separate S140 7.3.0 SoftDevice over it.
- Use the repository's CoryDora-specific bootloader, not the generic ADM_B_NRF52840 bootloader in the Downloads folder.
- Use USB to power the target during SWD flashing as observed on the tested adapter. The adapter's 2.1 V reading was from one board only.
- Do not run `pyocd erase --chip` for ordinary application updates.
- Do not flash a HEX with `arduino-cli upload`; use SWD for these app builds.

## 8. Full sketch sources

The following blocks are copied from the `.ino` files in this folder. Flash one sketch at a time using the matching commands above.


### D3 blink smoke test

Source file: `blink/blink.ino`.

```cpp
#define LED_BIT (1UL << 13)   // D3 = P0.13

void setup() {
  NRF_P0->DIRSET = LED_BIT;
}

void loop() {
  NRF_P0->OUTSET = LED_BIT;
  for (volatile unsigned long i = 0; i < 2000000; i++);
  NRF_P0->OUTCLR = LED_BIT;
  for (volatile unsigned long i = 0; i < 2000000; i++);
}
```


### BLE UART LED test

Source file: `cory_ble/cory_ble.ino`.

```cpp

#include <bluefruit.h>

// LEDs from your schematic: D2=P0.16, D3=P0.13, D4=P0.14, D5=P0.17
#define LED_D2  (1UL << 16)
#define LED_D3  (1UL << 13)
#define LED_D4  (1UL << 14)
#define LED_D5  (1UL << 17)
#define LED_ALL (LED_D2 | LED_D3 | LED_D4 | LED_D5)

BLEUart bleuart;
String rxLine = "";

void ledWrite(unsigned long mask, bool on) {
  if (on) NRF_P0->OUTSET = mask;
  else    NRF_P0->OUTCLR = mask;
}

void printAndSend(const String &msg) {
  Serial.println(msg);
  bleuart.println(msg);
}

void connect_callback(uint16_t conn_handle) {
  (void)conn_handle;
  Serial.println("BLE: phone connected");
}

void disconnect_callback(uint16_t conn_handle, uint8_t reason) {
  (void)conn_handle;
  (void)reason;
  Serial.println("BLE: phone disconnected, advertising again");
}

void handleCommand(String cmd) {
  cmd.trim();
  cmd.toUpperCase();
  Serial.println("RX: " + cmd);

  if (cmd == "HELP") {
    printAndSend("Commands: D2|D3|D4|D5|ALL ON|OFF, STATUS, HELP");
    return;
  }

  if (cmd == "STATUS") {
    unsigned long out = NRF_P0->OUT;
    printAndSend(String("D2=") + ((out & LED_D2) ? "ON" : "OFF") +
                 " D3=" + ((out & LED_D3) ? "ON" : "OFF") +
                 " D4=" + ((out & LED_D4) ? "ON" : "OFF") +
                 " D5=" + ((out & LED_D5) ? "ON" : "OFF"));
    return;
  }

  int sp = cmd.indexOf(' ');
  if (sp < 0) {
    printAndSend("Usage: D2 ON   (LEDs: D2, D3, D4, D5, ALL)");
    return;
  }

  String target = cmd.substring(0, sp);
  String action = cmd.substring(sp + 1);
  action.trim();

  unsigned long mask = 0;
  if (target == "D2")       mask = LED_D2;
  else if (target == "D3")  mask = LED_D3;
  else if (target == "D4")  mask = LED_D4;
  else if (target == "D5")  mask = LED_D5;
  else if (target == "ALL") mask = LED_ALL;

  if (mask == 0) {
    printAndSend("Unknown LED: " + target);
    return;
  }
  if (action != "ON" && action != "OFF") {
    printAndSend("Use ON or OFF");
    return;
  }

  ledWrite(mask, action == "ON");
  printAndSend("LED " + target + " " + action);
}

void collectChar(char c) {
  if (c == '\n' || c == '\r') {
    if (rxLine.length() > 0) {
      handleCommand(rxLine);
      rxLine = "";
    }
  } else {
    rxLine += c;
  }
}

void setup() {
  Serial.begin(115200);
  unsigned long t = millis();
  while (!Serial && millis() - t < 5000);   // wait up to 5 s for the serial monitor

  Serial.println();
  Serial.println("=== CoryDora V2 BLE test ===");

  Serial.println("Step 1: Serial ready");

  NRF_P0->DIRSET = LED_ALL;
  NRF_P0->OUTCLR = LED_ALL;
  Serial.println("Step 2: LED pins D2, D3, D4, D5 set as outputs, all OFF");

  Bluefruit.begin();
  Serial.println("Step 3: Bluefruit BLE started");

  Bluefruit.setName("CoryDora V2");
  Serial.println("Step 4: Device name set to CoryDora V2");

  Bluefruit.Periph.setConnectCallback(connect_callback);
  Bluefruit.Periph.setDisconnectCallback(disconnect_callback);
  Serial.println("Step 5: Connect/disconnect callbacks registered");

  bleuart.begin();
  Serial.println("Step 6: BLE UART service started");

  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower();
  Bluefruit.Advertising.addService(bleuart);
  Bluefruit.ScanResponse.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setInterval(32, 244);
  Bluefruit.Advertising.setFastTimeout(30);
  Bluefruit.Advertising.start(0);
  Serial.println("Step 7: Advertising started");
  Serial.println("Open your phone's BLE app and look for CoryDora V2");
  Serial.println("--- waiting for phone ---");
}

void loop() {
  while (bleuart.available()) {
    collectChar((char)bleuart.read());
  }
  while (Serial.available()) {
    collectChar((char)Serial.read());
  }
  delay(10);
}
```


### Seven-button USB HID test

Source file: `usb_hid_test/usb_hid_test.ino`.

```cpp
// CoryDora V2 USB HID keyboard check.
// Connect the board's USB data port to a computer and open a blank text editor.
// Press SW1-SW7 to type the matching digit 1-7.

#include <Adafruit_TinyUSB.h>
#include <nrf_gpio.h>

static constexpr uint8_t BUTTON_COUNT = 7;

// CoryDora V2 switches are active low and use internal pull-ups.
static const uint32_t buttonPins[BUTTON_COUNT] = {
  NRF_GPIO_PIN_MAP(1, 11), // SW1 -> P1.11 -> type 1
  NRF_GPIO_PIN_MAP(1, 10), // SW2 -> P1.10 -> type 2
  NRF_GPIO_PIN_MAP(1, 13), // SW3 -> P1.13 -> type 3
  NRF_GPIO_PIN_MAP(1, 15), // SW4 -> P1.15 -> type 4
  NRF_GPIO_PIN_MAP(0, 3),  // SW5 -> P0.03 -> type 5
  NRF_GPIO_PIN_MAP(0, 28), // SW6 -> P0.28 -> type 6
  NRF_GPIO_PIN_MAP(0, 29)  // SW7 -> P0.29 -> type 7
};

static const uint8_t buttonKeycodes[BUTTON_COUNT] = {
  HID_KEY_1, HID_KEY_2, HID_KEY_3, HID_KEY_4,
  HID_KEY_5, HID_KEY_6, HID_KEY_7
};

uint8_t const hidReportDescriptor[] = {
  TUD_HID_REPORT_DESC_KEYBOARD()
};

Adafruit_USBD_HID usbHid;

static bool rawPressed[BUTTON_COUNT] = {};
static bool stablePressed[BUTTON_COUNT] = {};
static uint32_t rawChangedAt[BUTTON_COUNT] = {};

void sendKey(uint8_t keycode) {
  uint8_t keys[6] = { keycode, 0, 0, 0, 0, 0 };

  while (!usbHid.ready()) {
    delay(1);
  }
  usbHid.keyboardReport(0, 0, keys);
  delay(12);
  usbHid.keyboardRelease(0);
  delay(12);
}

void setup() {
  for (uint8_t i = 0; i < BUTTON_COUNT; i++) {
    nrf_gpio_cfg_input(buttonPins[i], NRF_GPIO_PIN_PULLUP);
  }

  if (!TinyUSBDevice.isInitialized()) {
    TinyUSBDevice.begin(0);
  }

  usbHid.setBootProtocol(HID_ITF_PROTOCOL_KEYBOARD);
  usbHid.setPollInterval(2);
  usbHid.setReportDescriptor(hidReportDescriptor, sizeof(hidReportDescriptor));
  usbHid.setStringDescriptor("CoryDora V2 USB HID");
  usbHid.begin();

  // Re-enumerate if the host attached before the HID interface was ready.
  if (TinyUSBDevice.mounted()) {
    TinyUSBDevice.detach();
    delay(10);
    TinyUSBDevice.attach();
  }
}

void loop() {
  uint32_t now = millis();

  for (uint8_t i = 0; i < BUTTON_COUNT; i++) {
    bool pressed = (nrf_gpio_pin_read(buttonPins[i]) == 0);

    if (pressed != rawPressed[i]) {
      rawPressed[i] = pressed;
      rawChangedAt[i] = now;
    }

    // Debounce each switch and type its digit once per press.
    if ((now - rawChangedAt[i] >= 25) && (stablePressed[i] != rawPressed[i])) {
      stablePressed[i] = rawPressed[i];

      if (stablePressed[i] && TinyUSBDevice.mounted()) {
        sendKey(buttonKeycodes[i]);
      }
    }
  }

  delay(1);
}
```


### Rotary encoder USB HID test

Source file: `rotary_encoder_test/rotary_encoder_test.ino`.

```cpp
// CoryDora V2 USB HID rotary encoder check.
// Connect USB to a computer and open a blank text editor.
// Rotate the knob to type R/L; press the knob to type B.

#include <Adafruit_TinyUSB.h>
#include <nrf_gpio.h>

// CoryDora V2 encoder pins from the board pin map.
static constexpr uint32_t ENCODER_A_PIN = NRF_GPIO_PIN_MAP(0, 26);
static constexpr uint32_t ENCODER_B_PIN = NRF_GPIO_PIN_MAP(0, 27);
static constexpr uint32_t ENCODER_SW_PIN = NRF_GPIO_PIN_MAP(0, 11);

uint8_t const hidReportDescriptor[] = {
  TUD_HID_REPORT_DESC_KEYBOARD()
};

Adafruit_USBD_HID usbHid;

// State transition table for quadrature inputs, with state encoded as A:B.
// A complete four-edge turn emits one character. Swap R and L below if the
// physical clockwise direction is reported as L.
static const int8_t encoderTransition[16] = {
   0, -1,  1,  0,
   1,  0,  0, -1,
  -1,  0,  0,  1,
   0,  1, -1,  0
};

static uint8_t previousEncoderState = 0;
static int8_t encoderSteps = 0;

static bool rawButtonPressed = false;
static bool stableButtonPressed = false;
static uint32_t buttonChangedAt = 0;

uint8_t readEncoderState() {
  uint32_t gpio = NRF_P0->IN;
  uint8_t a = (gpio & (1UL << 26)) ? 1 : 0;
  uint8_t b = (gpio & (1UL << 27)) ? 1 : 0;
  return (a << 1) | b;
}

void sendKey(uint8_t keycode) {
  uint8_t keys[6] = { keycode, 0, 0, 0, 0, 0 };

  while (!usbHid.ready()) {
    delay(1);
  }
  usbHid.keyboardReport(0, 0, keys);
  delay(12);
  usbHid.keyboardRelease(0);
  delay(12);
}

void setup() {
  nrf_gpio_cfg_input(ENCODER_A_PIN, NRF_GPIO_PIN_PULLUP);
  nrf_gpio_cfg_input(ENCODER_B_PIN, NRF_GPIO_PIN_PULLUP);
  nrf_gpio_cfg_input(ENCODER_SW_PIN, NRF_GPIO_PIN_PULLUP);
  previousEncoderState = readEncoderState();

  if (!TinyUSBDevice.isInitialized()) {
    TinyUSBDevice.begin(0);
  }

  usbHid.setBootProtocol(HID_ITF_PROTOCOL_KEYBOARD);
  usbHid.setPollInterval(2);
  usbHid.setReportDescriptor(hidReportDescriptor, sizeof(hidReportDescriptor));
  usbHid.setStringDescriptor("CoryDora V2 Encoder HID Test");
  usbHid.begin();

  if (TinyUSBDevice.mounted()) {
    TinyUSBDevice.detach();
    delay(10);
    TinyUSBDevice.attach();
  }
}

void loop() {
  uint8_t currentEncoderState = readEncoderState();

  if (currentEncoderState != previousEncoderState) {
    uint8_t transition = (previousEncoderState << 2) | currentEncoderState;
    encoderSteps += encoderTransition[transition];
    previousEncoderState = currentEncoderState;

    if (encoderSteps >= 4) {
      encoderSteps = 0;
      if (TinyUSBDevice.mounted()) sendKey(HID_KEY_R);
    } else if (encoderSteps <= -4) {
      encoderSteps = 0;
      if (TinyUSBDevice.mounted()) sendKey(HID_KEY_L);
    }
  }

  // Encoder push switch is active low. Debounce and emit one B per press.
  bool buttonPressed = (nrf_gpio_pin_read(ENCODER_SW_PIN) == 0);
  uint32_t now = millis();

  if (buttonPressed != rawButtonPressed) {
    rawButtonPressed = buttonPressed;
    buttonChangedAt = now;
  }

  if ((now - buttonChangedAt >= 25) &&
      (stableButtonPressed != rawButtonPressed)) {
    stableButtonPressed = rawButtonPressed;
    if (stableButtonPressed && TinyUSBDevice.mounted()) {
      sendKey(HID_KEY_B);
    }
  }

  delay(1);
}
```
