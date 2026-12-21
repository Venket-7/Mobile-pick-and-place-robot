"""Integrated Raspberry Pi + Arduino mobile pick-and-place controller.

Run from the repository root with: python -m raspberry_pi.main
"""
import time

import cv2

from .arm_controller import ArmController
from .arduino_link import ArduinoLink
from .config import CONFIG
from .vision import ObjectVision


def main():
    config = CONFIG
    vision = None
    arm = None
    arduino = None
    holding_object = False
    last_pick_attempt = 0.0
    pick_cooldown_seconds = 2.0

    try:
        vision = ObjectVision(config)
        arm = ArmController(config)
        arduino = ArduinoLink(config)
        arm.open_gripper()
        arduino.send("START")
        print("Robot started. Press 'q' in the camera window to quit.")

        while True:
            # Handle asynchronous events from the Arduino first.
            for message in arduino.read_messages():
                print(f"Arduino: {message}")
                if message == "EVENT:LINE_LOST":
                    if holding_object:
                        print("Line lost while carrying an object: placing object.")
                        arm.place()
                        holding_object = False
                        arduino.send("START")
                        print("Placement routine complete; line following resumed.")
                    else:
                        print("Line lost while not carrying an object. Base remains stopped.")

            frame, detection = vision.read_detection()
            if detection is not None:
                print(
                    f"Object centre=({detection.center_x_px}, {detection.center_y_px}) px; "
                    f"mapped=({detection.x_cm:.1f}, {detection.y_cm:.1f}) cm; "
                    f"estimated distance~{detection.distance_cm:.1f} cm"
                )

                if (
                    not holding_object
                    and detection.distance_cm <= config.reach_distance_cm
                    and time.monotonic() - last_pick_attempt >= pick_cooldown_seconds
                ):
                    print("Object is within the configured reach threshold. Stopping base.")
                    arduino.send("STOP")
                    time.sleep(0.25)
                    last_pick_attempt = time.monotonic()
                    if arm.pick(detection):
                        holding_object = True
                        print("Pick command completed. Resuming line following.")
                        arduino.send("START")
                    else:
                        print(
                            "Pick was not executed because IK/servo limits rejected the target. "
                            "The base remains stopped for manual inspection."
                        )

            cv2.imshow("Mobile Pick-and-Place Robot", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            time.sleep(0.03)

    except KeyboardInterrupt:
        print("Interrupted by user.")
    finally:
        if arduino is not None:
            try:
                arduino.send("STOP")
            except Exception as exc:
                print(f"Could not send final STOP command: {exc}")
        if vision is not None:
            vision.close()
        if arm is not None:
            arm.close()
        if arduino is not None:
            arduino.close()
        cv2.destroyAllWindows()
        print("Robot software shut down.")


if __name__ == "__main__":
    main()
