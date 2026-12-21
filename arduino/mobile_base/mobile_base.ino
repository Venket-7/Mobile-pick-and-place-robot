/*
  Mobile Pick-and-Place Robot - Arduino Uno base controller

  Controller responsibilities:
  - Read two digital IR line sensors.
  - Drive the front and rear BTS7960 motor drivers.
  - Accept START / STOP from the Raspberry Pi over USB serial (9600 baud).
  - Stop and report EVENT:LINE_LOST when both sensors lose the configured line.

  IMPORTANT: D12 is not PWM-capable on an Arduino Uno. The rear driver's
  LPWM signal is assigned to D6 in this cleaned sketch. Rewire it from D12 to D6.
*/

const uint8_t IR_LEFT = A0;
const uint8_t IR_RIGHT = A1;

// Front BTS7960
const uint8_t FRONT_RPWM = 9;
const uint8_t FRONT_LPWM = 10;
// Rear BTS7960 (rear LPWM moved from D12 to PWM-capable D6)
const uint8_t REAR_RPWM = 11;
const uint8_t REAR_LPWM = 6;

// Set to LOW if your IR module outputs LOW when it sees the black track.
const uint8_t BLACK_LEVEL = HIGH;
const uint8_t MOTOR_SPEED = 150;  // 0..255; tune after lifting wheels clear of floor.
const unsigned long SERIAL_TIMEOUT_MS = 20;

bool lineFollowingEnabled = false;

void stopMotors() {
  analogWrite(FRONT_RPWM, 0);
  analogWrite(FRONT_LPWM, 0);
  analogWrite(REAR_RPWM, 0);
  analogWrite(REAR_LPWM, 0);
}

void moveForward() {
  analogWrite(FRONT_RPWM, MOTOR_SPEED);
  analogWrite(FRONT_LPWM, 0);
  analogWrite(REAR_RPWM, MOTOR_SPEED);
  analogWrite(REAR_LPWM, 0);
}

void turnLeft() {
  analogWrite(FRONT_RPWM, 0);
  analogWrite(FRONT_LPWM, MOTOR_SPEED);
  analogWrite(REAR_RPWM, MOTOR_SPEED);
  analogWrite(REAR_LPWM, 0);
}

void turnRight() {
  analogWrite(FRONT_RPWM, MOTOR_SPEED);
  analogWrite(FRONT_LPWM, 0);
  analogWrite(REAR_RPWM, 0);
  analogWrite(REAR_LPWM, MOTOR_SPEED);
}

void readSerialCommands() {
  while (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    command.toUpperCase();

    if (command == "START") {
      lineFollowingEnabled = true;
      Serial.println("STATUS:LINE_FOLLOWING_STARTED");
    } else if (command == "STOP") {
      lineFollowingEnabled = false;
      stopMotors();
      Serial.println("STATUS:MOTORS_STOPPED");
    }
  }
}

void setup() {
  pinMode(FRONT_RPWM, OUTPUT);
  pinMode(FRONT_LPWM, OUTPUT);
  pinMode(REAR_RPWM, OUTPUT);
  pinMode(REAR_LPWM, OUTPUT);
  pinMode(IR_LEFT, INPUT);
  pinMode(IR_RIGHT, INPUT);

  Serial.begin(9600);
  Serial.setTimeout(SERIAL_TIMEOUT_MS);
  stopMotors();
  delay(1000);
  Serial.println("READY");
}

void loop() {
  readSerialCommands();

  if (!lineFollowingEnabled) {
    stopMotors();
    return;
  }

  const bool leftOnBlack = (digitalRead(IR_LEFT) == BLACK_LEVEL);
  const bool rightOnBlack = (digitalRead(IR_RIGHT) == BLACK_LEVEL);

  if (leftOnBlack && rightOnBlack) {
    moveForward();
  } else if (leftOnBlack && !rightOnBlack) {
    turnLeft();
  } else if (!leftOnBlack && rightOnBlack) {
    turnRight();
  } else {
    stopMotors();
    lineFollowingEnabled = false;  // Wait for Pi to explicitly resume.
    Serial.println("EVENT:LINE_LOST");
  }
}
