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
