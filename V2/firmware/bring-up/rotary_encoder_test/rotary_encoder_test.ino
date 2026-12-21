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
