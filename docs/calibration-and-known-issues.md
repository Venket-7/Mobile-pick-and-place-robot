# Calibration and known issues

The saved project files contain several iterations. This document records how the GitHub version resolves them.

## Camera calibration

The original experiments used 640×480 images, HSV thresholding, and a simple pixel-to-centimetre conversion. The saved formula `distance = 3.8 * 100 / width_px` is retained as a configurable approximation in `vision.py`.

For a real calibration, place the known 3.8 cm wide object at several measured distances, record its pixel width, and estimate the scale/focal-length constant from the measurements. Repeat after changing camera focus, resolution, or mounting angle. The pixel-to-cm mapping also requires a known relationship between the camera frame and the robot/arm coordinate origin.

The default HSV thresholds detect red hues. If the target object is a different colour, adjust all four HSV bound tuples in `raspberry_pi/config.py` using a live HSV calibration tool.

## Arm dimensions and fixed height

- Latest saved working camera script: Link 1 = 16 cm, Link 2 = 15.5 cm, Z fixed = 11.5 cm.
- Another saved request note says Z fixed = 30 cm.
- This repository selects 16 cm, 15.5 cm, and 30 cm as the explicit target configuration. Confirm the actual physical measurement and edit `Z_FIXED_CM` before motion.
- Earlier scripts used 10 cm placeholder links. Those values are not used by this repository.

## Servo controller and pin-map conflicts

The uploads describe three alternatives:

1. Raspberry Pi software PWM on BCM 17/27/22/23.
2. Raspberry Pi gpiozero/PiGPIOFactory on BCM 2/3/4/17.
3. Arduino servo signals on D3/D5/D6/D9.

The main code uses option 1. The Arduino base firmware uses D9/D10/D11/D6 for BTS7960 PWM. In the Arduino-servo option, D9 overlaps with the front motor driver's RPWM. Do not combine option 3 with the provided base sketch without redesigning the pin assignments.

## Base servo placement angle versus 100-degree turn

The saved servo constraint is 100–140 degrees. That permits a maximum 40-degree movement in the recorded range. A request to add 100 degrees to the current angle conflicts with that limit. The repository therefore moves the base to `PLACE_BASE_ANGLE_DEG` (default 140°), then opens the gripper. Change this pose only after checking the mechanical clearance and calibration.

## Arduino motor PWM pins

The original notes use D9/D10 for the front BTS7960 and D11/D12 for the rear BTS7960. On Arduino Uno, D12 is not a PWM output. The cleaned firmware moves the rear driver's LPWM input to D6. Update the physical wire to match.

## Line-sensor polarity

The integrated Arduino sketch in the saved notes treats HIGH as black; another movement test treats LOW as black. The repository defaults to HIGH and exposes `BLACK_LEVEL` at the top of the Arduino sketch. Confirm using Serial Monitor or a multimeter on the sensor output.

## Serial protocols

Older Pi/Arduino experiments used `MOVE`, `LOST`, `S`, `X`, and `STOP`. The repository standardizes the primary controller to newline-terminated `START` and `STOP` commands and the Arduino event `EVENT:LINE_LOST` at 9600 baud. Keep both ends on this protocol.

## Testing boundary

The Python unit tests validate IK arithmetic only. This repository has not been physically tested on your assembled robot. Bench-test with wheels raised, servos disconnected from their mechanical load where possible, low motor speed, a secured power supply, and an accessible emergency stop.
