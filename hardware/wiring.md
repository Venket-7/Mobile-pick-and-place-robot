# Hardware wiring and power notes

This is the wiring architecture used by the main repository code: Raspberry Pi GPIO drives the arm servos; Arduino Uno drives the mobile base and reads the IR sensors.

## 1. Arduino Uno and BTS7960 drivers

| Signal | Arduino Uno pin | Connection |
|---|---:|---|
| Left IR digital output | A0 | Left IR sensor OUT |
| Right IR digital output | A1 | Right IR sensor OUT |
| Front BTS7960 RPWM | D9 | Front motor driver RPWM |
| Front BTS7960 LPWM | D10 | Front motor driver LPWM |
| Rear BTS7960 RPWM | D11 | Rear motor driver RPWM |
| Rear BTS7960 LPWM | D6 | Rear motor driver LPWM |
| Serial | USB | Raspberry Pi ↔ Arduino, 9600 baud |

For each BTS7960 board, connect motor supply B+ / B− to the battery-side motor supply, motor outputs M+ / M− to the relevant motor pair, VCC to regulated 5 V logic, and GND to the common ground. Connect R_EN and L_EN high as required by the module wiring. Check the specific BTS7960 board variant before powering it.

**D12 correction:** one of the uploaded base sketches assigned a motor PWM signal to D12. D12 is a digital-only pin on the Arduino Uno, not a hardware PWM pin. The cleaned code moves rear LPWM to D6. Rewire that signal before uploading this sketch. The direction logic and motor polarity may need adjustment to match the way the motors are mounted.

## 2. IR sensors

- Sensor VCC → regulated Arduino 5 V.
- Sensor GND → Arduino GND.
- Left signal → A0.
- Right signal → A1.
- The sketch defaults to `BLACK_LEVEL = HIGH`, matching the integrated `arduino cv pi` script. A separate uploaded movement sketch assumed LOW. Test each sensor over black and white and set the correct polarity in the sketch.

## 3. Raspberry Pi and arm servos

| Joint | Raspberry Pi BCM GPIO | Signal |
|---|---:|---|
| Base MG996R | GPIO17 | Servo signal |
| Link 1 MG996R | GPIO27 | Servo signal |
| Link 2 MG996R | GPIO22 | Servo signal |
| SG90 gripper | GPIO23 | Servo signal |

Power the MG996R servos from a separate regulated supply suitable for the servo current and voltage (the saved wiring note specifies approximately 6.1 V). Power the SG90 from a suitable regulated 5 V supply. Do not draw servo motor current from Pi GPIO pins or assume the Pi 5 V rail can safely supply all servos. Join the external servo supply ground to Raspberry Pi GND so the control signals have a common reference.

The above Pi GPIO pin map is the selected version for this repository. Your saved files also contain a gpiozero/PiGPIOFactory experiment on BCM 2, 3, 4, and 17, and an Arduino-servo experiment on D3, D5, D6, and D9. Those are alternative wiring attempts; do not mix them with this pin map.

## 4. Power architecture

- 12 V battery → BTS7960 motor power terminals (observe polarity and current ratings).
- A regulated 5 V supply with adequate current → Raspberry Pi 4 through its supported power input.
- Regulated 5 V logic → Arduino and IR modules where appropriate.
- Separate regulated servo supply → MG996R/SG90 power rails at their specified voltages.
- **Common ground:** battery-side driver ground, Arduino ground, Raspberry Pi ground, and servo-supply ground must share a common reference. Use suitable wire gauge, fusing, and secure connectors.

Do not connect the 12 V battery directly to the Pi, Arduino 5 V pin, or servo VCC. Verify all buck-converter outputs with a multimeter before connecting electronics.

## 5. Initial test order

1. Disconnect motor power and test the Pi camera preview.
2. Test each servo individually with the arm mechanically unloaded; confirm angle direction and hard stops.
3. Upload `arduino/motor_test/motor_test.ino` with wheels raised and verify motor direction at low speed.
4. Confirm IR polarity on the actual floor and update `BLACK_LEVEL`.
5. Upload `mobile_base.ino`, test serial START/STOP, then test line following with the robot restrained.
6. Only after these checks, test the integrated pick-and-place flow with a lightweight object and an accessible emergency power switch.
