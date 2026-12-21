"""Camera + arm-only demonstration; does not drive the mobile base.

Run from the repository root with: python -m raspberry_pi.arm_only_demo
"""
import time
import cv2

from .arm_controller import ArmController
from .config import CONFIG
from .vision import ObjectVision


def main():
    vision = None
    arm = None
    last_attempt = 0.0
    try:
        vision = ObjectVision(CONFIG)
        arm = ArmController(CONFIG)
        arm.open_gripper()
        print("Arm-only demo active. Mobile base is not controlled by this program.")
        while True:
            frame, detection = vision.read_detection()
            if detection is not None and detection.distance_cm <= CONFIG.reach_distance_cm:
                if time.monotonic() - last_attempt > 3.0:
                    last_attempt = time.monotonic()
                    if arm.pick(detection):
                        time.sleep(1.0)
                        arm.place()
            cv2.imshow("Arm-only camera demo", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        if vision is not None:
            vision.close()
        if arm is not None:
            arm.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
