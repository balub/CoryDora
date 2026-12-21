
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
