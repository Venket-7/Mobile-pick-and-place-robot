/*
  BTS7960 motor direction test for Arduino Uno.
  Raise the wheels and keep the robot restrained before running this sketch.
  Uses the same PWM pin map as mobile_base.ino (rear LPWM is D6, not D12).
*/
const uint8_t FRONT_RPWM = 9;
const uint8_t FRONT_LPWM = 10;
const uint8_t REAR_RPWM = 11;
const uint8_t REAR_LPWM = 6;
const uint8_t TEST_SPEED = 100;

void allStop() {
  analogWrite(FRONT_RPWM, 0);
  analogWrite(FRONT_LPWM, 0);
  analogWrite(REAR_RPWM, 0);
  analogWrite(REAR_LPWM, 0);
}

void setup() {
  pinMode(FRONT_RPWM, OUTPUT);
  pinMode(FRONT_LPWM, OUTPUT);
  pinMode(REAR_RPWM, OUTPUT);
  pinMode(REAR_LPWM, OUTPUT);
  allStop();
  delay(3000);

  // Forward for 2 seconds
  analogWrite(FRONT_RPWM, TEST_SPEED);
  analogWrite(REAR_RPWM, TEST_SPEED);
  delay(2000);
  allStop();
  delay(1500);

  // Reverse for 2 seconds
  analogWrite(FRONT_LPWM, TEST_SPEED);
  analogWrite(REAR_LPWM, TEST_SPEED);
  delay(2000);
  allStop();
}

void loop() {
  allStop();
}
