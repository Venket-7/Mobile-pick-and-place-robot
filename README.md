# Mobile Pick-and-Place Robot

A low-cost mobile pick-and-place prototype built around a Raspberry Pi 4, Raspberry Pi Camera Module V2, Arduino Uno, two BTS7960 motor drivers, two IR line sensors, and a 3-DOF servo arm with an SG90 gripper.

> **Repository status:** This repository is a cleaned and modular reconstruction of the Python and Arduino source files you previously uploaded. The original source notes contained several iterations and inconsistent pin maps. The main program below selects one consistent architecture; it has not been compiled against your exact hardware or physically re-tested in this session. Calibrate the values in `raspberry_pi/config.py` before powering the robot.

## What the robot is designed to do

1. The Arduino follows a prepared black line using two IR sensors and drives the four-wheel base through two BTS7960 drivers.
2. The Raspberry Pi captures frames from the Camera Module V2 and detects a coloured object using OpenCV/HSV thresholding.
3. The Pi estimates the object's image position and an approximate distance from its apparent width. When the estimated distance is at or below the configured 4 cm reach threshold, it stops the base.
4. The Pi calculates the arm's base, Link 1, and Link 2 targets using inverse kinematics, checks the joint limits, and closes the gripper after a valid pick.
5. The Pi restarts line following. When the Arduino loses the line, it stops the base and sends a `LINE_LOST` event. If the Pi is carrying an object, it moves the arm to the configured placement-side base angle and opens the gripper.

This is a prototype for a controlled indoor track and lightweight objects. It is not a general-purpose warehouse navigation or safety system.

## Hardware used

| Subsystem | Components |
|---|---|
| Compute / vision | Raspberry Pi 4 Model B (2 GB), Camera Module V2 |
| Mobile base | 4 × 12 V DC gear motors, 2 × BTS7960 drivers |
| Line sensing | 2 × digital IR sensors |
| Arm | 3 × MG996R positioning servos |
| Gripper | 1 × SG90 servo |
| Power | 12 V battery, regulated logic/servo supplies, common ground |

## Repository layout

```text
mobile-pick-and-place-robot/
├── README.md
├── requirements-pi.txt
├── .gitignore
├── raspberry_pi/
│   ├── config.py
│   ├── vision.py
│   ├── inverse_kinematics.py
│   ├── arm_controller.py
│   ├── arduino_link.py
│   ├── main.py
│   └── arm_only_demo.py
├── arduino/
│   ├── mobile_base/mobile_base.ino
│   └── motor_test/motor_test.ino
├── hardware/wiring.md
├── docs/calibration-and-known-issues.md
├── experiments/qr_inventory.py
├── scripts/install_pi_dependencies.sh
└── tests/test_inverse_kinematics.py
```

## Important configuration before running

Open `raspberry_pi/config.py` and verify:

- HSV colour thresholds match the object you want to detect.
- `PIXELS_PER_CM` and `DISTANCE_FOCAL_LENGTH_PX` are measured for your camera position and resolution. The defaults reproduce the rough scaling used in your uploaded experiments; they are not calibrated measurements.
- `LINK1_LENGTH_CM`, `LINK2_LENGTH_CM`, and `Z_FIXED_CM` match the assembled arm.
- `BASE_YAW_OFFSET_DEG` and all joint limits match the servo horn orientation and physical stops.
- `PLACE_BASE_ANGLE_DEG` is a placement pose within the base servo's 100–140° range.
- The Arduino serial port is correct (`/dev/ttyACM0` or `/dev/ttyUSB0`).

Your uploaded working Python script uses 16 cm and 15.5 cm links and a fixed Z of 11.5 cm. A separate development note says Z is 30 cm. This repository sets `Z_FIXED_CM = 30.0` to reflect that later explicit target, but you must measure the actual camera-to-object/arm coordinate frame before attempting a pick. Use 11.5 only if that is the actual calibrated height in your build.

## Wiring choice used by the main code

The main version uses **Raspberry Pi GPIO for all four arm servos** and **Arduino for the mobile base only**. This avoids mixing two different servo-control experiments.

See [`hardware/wiring.md`](hardware/wiring.md) before connecting power. In particular:

- The Pi and external servo supply must share a common ground.
- Do not power MG996R servos from a Raspberry Pi GPIO or the Pi 5 V rail.
- The Arduino Uno's pin D12 is not PWM-capable. The main sketch assigns the rear driver's second PWM input to D6 instead; rewire that BTS7960 input accordingly.
- The separate Arduino-servo wiring note used D9 for the SG90, but D9 is already used by the front BTS7960 in the base sketch. Do not combine those two pin maps.

## Install on Raspberry Pi OS

Use Raspberry Pi OS with the Camera Module enabled and a supported Picamera2 installation.

```bash
sudo apt update
sudo apt install -y python3-picamera2 python3-opencv python3-rpi.gpio python3-serial python3-venv libzbar0

cd mobile-pick-and-place-robot
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements-pi.txt
```

`Picamera2`, OpenCV, and `RPi.GPIO` are installed from the OS packages above. The optional QR/MySQL experiment also needs `pyzbar`, `mysql-connector-python`, and a local or reachable MySQL server.

## Upload Arduino firmware

1. Open `arduino/mobile_base/mobile_base.ino` in Arduino IDE.
2. Select **Arduino Uno** and the correct port.
3. Upload the sketch.
4. Confirm the IR sensor output polarity. The default is `BLACK_LEVEL = HIGH`; change it to `LOW` if your modules output LOW on the black strip.
5. Use the wiring table in `hardware/wiring.md`. Rewire rear BTS7960 LPWM to D6 rather than D12.

The serial protocol is line-based at 9600 baud:

| Pi → Arduino | Meaning |
|---|---|
| `START` | Enable line following |
| `STOP` | Stop both motor drivers |

| Arduino → Pi | Meaning |
|---|---|
| `READY` | Firmware started |
| `EVENT:LINE_LOST` | Both IR sensors no longer see the configured black-line state; motors are stopped |
| `STATUS:...` | Optional diagnostic status |

## Run the integrated robot

With the Arduino connected and the robot safely raised for an initial motor-direction check:

```bash
source .venv/bin/activate
python -m raspberry_pi.main
```

Press `q` in the camera window or `Ctrl+C` in the terminal to stop. The program sends `STOP` to the Arduino and cleans up the Pi GPIO and camera resources.

## Run the arm/camera demo without Arduino

`raspberry_pi/arm_only_demo.py` is a separate camera-and-arm test. It does **not** control the mobile base or line-following motors. Use it only when the chassis is disabled or safely supported.

```bash
python -m raspberry_pi.arm_only_demo
```

## Optional QR + MySQL inventory experiment

The QR/MySQL path in your uploads was a separate experiment, not a single fully integrated loop with the camera-to-IK controller. The cleaned optional script is in `experiments/qr_inventory.py`.

Set environment variables before running:

```bash
export MYSQL_HOST=localhost
export MYSQL_USER=your_mysql_user
export MYSQL_PASSWORD='your_mysql_password'
export MYSQL_DATABASE=warehouse_db
python experiments/qr_inventory.py
```

QR payload example:

```text
ProductID=101,Name=Widget,Size=Small,Quantity=5
```

Do not commit database passwords or other credentials.

## Run software-only tests

```bash
python -m unittest discover -s tests -v
```

These tests cover mathematical reachability only. They do not validate camera calibration, servo direction, motor direction, grip force, or physical safety.

## Known limitations

- The object-distance calculation is a rough apparent-width estimate, not a calibrated depth measurement.
- Image pixels are mapped to approximate planar centimetres using a single scale factor. Calibrate the camera relative to the robot base and arm origin.
- The arm IK coordinate convention and servo horn offsets must be calibrated for the physical geometry.
- The 100–140° base constraint permits only a 40° travel range. The placement routine moves to a configured endpoint; it does not add a literal 100° rotation. A 100° extra rotation would violate the recorded servo limits.
- Two-sensor line following requires a prepared path and sensor-polarity calibration.
- The QR/MySQL module is optional and separate from the integrated control loop.

## Source history

The repository was assembled from your saved project files: `raspi py code.txt`, `raspi python code working.txt`, `final opencv code camera object detection.txt`, `arduino cv pi code.txt`, `base movement.txt`, `motor test.txt`, `camera code.txt`, `open cv working.txt`, and the associated arm/base wiring notes. Earlier code used 10 cm placeholder links, different GPIO assignments, different IR polarity assumptions, and different serial messages; the cleaned version centralizes configuration and documents those differences.
