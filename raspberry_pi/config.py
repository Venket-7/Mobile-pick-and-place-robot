"""Central hardware and calibration settings.

Edit these values for the actual robot before operating it.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class RobotConfig:
    # Camera
    camera_width: int = 640
    camera_height: int = 480
    min_contour_area_px: float = 500.0

    # Red-object HSV thresholds. OpenCV hue range is 0..179.
    red_hsv_low_1: tuple = (0, 100, 100)
    red_hsv_high_1: tuple = (10, 255, 255)
    red_hsv_low_2: tuple = (160, 100, 100)
    red_hsv_high_2: tuple = (179, 255, 255)

    # Approximate calibration values; measure these for your camera.
    object_width_cm: float = 3.8
    distance_focal_length_px: float = 100.0
    pixels_per_cm: float = 25.0
    reach_distance_cm: float = 4.0

    # Arm geometry (cm). Your saved working script says 16 and 15.5 cm.
    link1_length_cm: float = 16.0
    link2_length_cm: float = 15.5
    # A separate saved development note says Z=30 cm; an earlier script says 11.5 cm.
    # Confirm the actual tool/object height before enabling real pick-and-place.
    z_fixed_cm: float = 30.0

    # Servo mechanical limits (degrees)
    base_min_deg: float = 100.0
    base_max_deg: float = 140.0
    link1_min_deg: float = 10.0
    link1_max_deg: float = 40.0
    link2_min_deg: float = 30.0
    link2_max_deg: float = 50.0
    gripper_open_deg: float = 50.0
    gripper_close_deg: float = 10.0

    # Calibration offsets. With the target directly in front, base servo aims at 120°.
    base_yaw_offset_deg: float = 120.0
    place_base_angle_deg: float = 140.0

    # Raspberry Pi BCM pin numbering for the primary Pi-driven arm version.
    servo_base_bcm: int = 17
    servo_link1_bcm: int = 27
    servo_link2_bcm: int = 22
    servo_gripper_bcm: int = 23
    servo_frequency_hz: int = 50
    servo_duty_min_percent: float = 2.0
    servo_settle_seconds: float = 0.35

    # Arduino connection
    serial_port: str = "/dev/ttyACM0"
    serial_baud: int = 9600
    serial_timeout_seconds: float = 0.05


CONFIG = RobotConfig()
