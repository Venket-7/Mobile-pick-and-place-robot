\
# Recovered source-file map

The following files were found in your ChatGPT Library and used as the starting point for this repository:

| Recovered file | What it contributed |
|---|---|
| `raspi py code.txt` | Raspberry Pi GPIO servo control, colour detection, 4 cm distance decision, Arduino serial link, pick logic |
| `raspi python code working.txt` | Picamera2 preview, latest saved link dimensions (16 cm / 15.5 cm), arm IK structure, GPIO servo experiment |
| `final opencv code camera object detection.txt` | Latest camera/OpenCV object-centre detection and visual overlay |
| `picamera just camera work.txt` | Earlier Picamera2 + Raspberry Pi GPIO servo experiment |
| `yolo based pi code.txt` | YOLOv5 person-class experiment; retained as development history, not used in the final controller |
| `arduino cv pi code.txt` | Arduino two-IR line-following and BTS7960 motor-control structure |
| `base movement.txt` | Base motor pin assignments and alternate LOW-on-black sensor logic |
| `motor test.txt` | Forward/stop/reverse motor diagnostic sequence |
| `arm connection.txt` | MG996R/SG90 power and alternate Arduino servo wiring |
| `base connection.txt` | BTS7960, IR sensor, battery and buck-converter wiring notes |
| `camera code.txt` and `open cv working.txt` | Separate QR-code and MySQL product-inventory prototype |
| `chatpgt ref.txt` | Requested end-to-end task sequence and recorded 4 cm threshold / servo constraints |

The repository is a refactor, not a byte-for-byte copy. It standardizes the serial protocol, keeps QR/MySQL separate, chooses the Pi-driven servo wiring, changes rear LPWM from Uno D12 to PWM-capable D6, and centralizes calibration values in `raspberry_pi/config.py`.
