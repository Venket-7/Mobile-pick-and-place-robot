"""Raspberry Pi GPIO servo controller for the 3-DOF arm and gripper."""
import time

from .inverse_kinematics import solve_inverse_kinematics


class ArmController:
    def __init__(self, config):
        try:
            import RPi.GPIO as GPIO
        except ImportError as exc:
            raise RuntimeError(
                "RPi.GPIO is required on the Raspberry Pi. Install with: sudo apt install python3-rpi.gpio"
            ) from exc

        self.config = config
        self.gpio = GPIO
        self.gpio.setmode(self.gpio.BCM)
        self.gpio.setwarnings(False)
        self.pin_by_joint = {
            "base": config.servo_base_bcm,
            "link1": config.servo_link1_bcm,
            "link2": config.servo_link2_bcm,
            "gripper": config.servo_gripper_bcm,
        }
        self.pwm = {}
        for joint, pin in self.pin_by_joint.items():
            self.gpio.setup(pin, self.gpio.OUT)
            pwm = self.gpio.PWM(pin, config.servo_frequency_hz)
            pwm.start(0)
            self.pwm[joint] = pwm
        self.closed = False

    def _move(self, joint: str, angle_deg: float):
        if self.closed:
            raise RuntimeError("Arm controller is already closed")
        angle = max(0.0, min(180.0, float(angle_deg)))
        duty = self.config.servo_duty_min_percent + (angle / 18.0)
        self.pwm[joint].ChangeDutyCycle(duty)
        time.sleep(self.config.servo_settle_seconds)
        self.pwm[joint].ChangeDutyCycle(0)

    def open_gripper(self):
        self._move("gripper", self.config.gripper_open_deg)

    def close_gripper(self):
        self._move("gripper", self.config.gripper_close_deg)

    def pick(self, detection) -> bool:
        cfg = self.config
        angles = solve_inverse_kinematics(
            detection.x_cm,
            detection.y_cm,
            cfg.z_fixed_cm,
            cfg.link1_length_cm,
            cfg.link2_length_cm,
            cfg.base_yaw_offset_deg,
        )
        if angles is None:
            print("IK rejected the target: it is outside the arm's geometric reach.")
            return False

        limits = (
            cfg.base_min_deg <= angles.base_deg <= cfg.base_max_deg
            and cfg.link1_min_deg <= angles.link1_deg <= cfg.link1_max_deg
            and cfg.link2_min_deg <= angles.link2_deg <= cfg.link2_max_deg
        )
        print(
            "IK angles: "
            f"base={angles.base_deg:.1f}°, "
            f"link1={angles.link1_deg:.1f}°, link2={angles.link2_deg:.1f}°"
        )
        if not limits:
            print("IK rejected the target: one or more servo limits would be exceeded.")
            return False

        self.open_gripper()
        self._move("base", angles.base_deg)
        self._move("link1", angles.link1_deg)
        self._move("link2", angles.link2_deg)
        self.close_gripper()
        time.sleep(0.6)
        return True

    def place(self):
        """Move to the configured placement-side pose and release the object.

        The recorded base servo range is 100–140 degrees, so this is a move to
        the configured endpoint, not an additional 100-degree rotation.
        """
        target = self.config.place_base_angle_deg
        if not self.config.base_min_deg <= target <= self.config.base_max_deg:
            raise ValueError("Placement base angle is outside the configured servo limits")
        self._move("base", target)
        self.open_gripper()
        time.sleep(0.5)

    def close(self):
        if self.closed:
            return
        for pwm in self.pwm.values():
            pwm.stop()
        self.gpio.cleanup(list(self.pin_by_joint.values()))
        self.closed = True
