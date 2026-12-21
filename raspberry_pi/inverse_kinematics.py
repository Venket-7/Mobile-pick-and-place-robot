"""Planar two-link inverse kinematics plus base-yaw mapping."""
from dataclasses import dataclass
import math
from typing import Optional


@dataclass(frozen=True)
class JointAngles:
    base_deg: float
    link1_deg: float
    link2_deg: float


def solve_inverse_kinematics(
    x_cm: float,
    y_cm: float,
    z_cm: float,
    link1_cm: float,
    link2_cm: float,
    base_yaw_offset_deg: float = 120.0,
) -> Optional[JointAngles]:
    """Return geometric joint angles, or None when the target is unreachable.

    x/y are measured in the robot's horizontal plane and z is height above the
    arm's chosen origin. The base-yaw offset must be calibrated for the servo horn.
    """
    values = (x_cm, y_cm, z_cm, link1_cm, link2_cm, base_yaw_offset_deg)
    if not all(math.isfinite(float(v)) for v in values):
        raise ValueError("IK inputs must be finite numbers")
    if link1_cm <= 0 or link2_cm <= 0:
        raise ValueError("Arm link lengths must be positive")

    radial = math.hypot(x_cm, y_cm)
    distance = math.hypot(radial, z_cm)
    outer_reach = link1_cm + link2_cm
    inner_reach = abs(link1_cm - link2_cm)
    if distance > outer_reach or distance < inner_reach or distance == 0:
        return None

    cos_theta2 = (
        distance * distance - link1_cm * link1_cm - link2_cm * link2_cm
    ) / (2.0 * link1_cm * link2_cm)
    cos_theta2 = max(-1.0, min(1.0, cos_theta2))
    sin_theta2 = math.sqrt(max(0.0, 1.0 - cos_theta2 * cos_theta2))
    theta2 = math.atan2(sin_theta2, cos_theta2)
    theta1 = math.atan2(z_cm, radial) - math.atan2(
        link2_cm * sin_theta2,
        link1_cm + link2_cm * cos_theta2,
    )
    base = base_yaw_offset_deg + math.degrees(math.atan2(y_cm, x_cm))
    return JointAngles(base, math.degrees(theta1), math.degrees(theta2))
