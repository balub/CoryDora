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
