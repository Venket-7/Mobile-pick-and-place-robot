import math
import unittest

from raspberry_pi.inverse_kinematics import solve_inverse_kinematics


class TestInverseKinematics(unittest.TestCase):
    def test_target_outside_outer_reach_is_rejected(self):
        result = solve_inverse_kinematics(
            x_cm=100.0, y_cm=0.0, z_cm=0.0,
            link1_cm=16.0, link2_cm=15.5,
        )
        self.assertIsNone(result)

    def test_target_inside_workspace_returns_finite_angles(self):
        result = solve_inverse_kinematics(
            x_cm=18.0, y_cm=0.0, z_cm=20.0,
            link1_cm=16.0, link2_cm=15.5,
        )
        self.assertIsNotNone(result)
        self.assertTrue(math.isfinite(result.base_deg))
        self.assertTrue(math.isfinite(result.link1_deg))
        self.assertTrue(math.isfinite(result.link2_deg))

    def test_front_target_uses_configured_base_offset(self):
        result = solve_inverse_kinematics(
            x_cm=10.0, y_cm=0.0, z_cm=10.0,
            link1_cm=16.0, link2_cm=15.5,
            base_yaw_offset_deg=120.0,
        )
        self.assertIsNotNone(result)
        self.assertAlmostEqual(result.base_deg, 120.0)

    def test_invalid_link_length_raises(self):
        with self.assertRaises(ValueError):
            solve_inverse_kinematics(1, 1, 1, 0, 15.5)


if __name__ == "__main__":
    unittest.main()
