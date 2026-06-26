"""Unit tests for low-level mathematical operations in HandGesture Studio."""

import unittest
from src.utils import calculate_distance, calculate_angle


class TestMathUtilities(unittest.TestCase):
    """Test suite targeting distance and angular math functions."""

    def test_calculate_distance_2d(self) -> None:
        """Verifies correct 2D Euclidean distance results."""
        point_a = (0.0, 0.0, 0.0)
        point_b = (3.0, 4.0, 0.0)
        dist = calculate_distance(point_a, point_b, use_3d=False)
        self.assertAlmostEqual(dist, 5.0)

    def test_calculate_distance_3d(self) -> None:
        """Verifies correct 3D Euclidean distance results."""
        point_a = (0.0, 0.0, 0.0)
        point_b = (1.0, 2.0, 2.0)
        dist = calculate_distance(point_a, point_b, use_3d=True)
        self.assertAlmostEqual(dist, 3.0)

    def test_calculate_angle_orthogonal(self) -> None:
        """Verifies correct calculation of 90-degree orthogonal vector angles."""
        a = (1.0, 0.0, 0.0)
        b = (0.0, 0.0, 0.0)
        c = (0.0, 1.0, 0.0)
        angle = calculate_angle(a, b, c)
        self.assertAlmostEqual(angle, 90.0)

    def test_calculate_angle_straight(self) -> None:
        """Verifies correct calculation of 180-degree straight vector angles."""
        a = (1.0, 0.0, 0.0)
        b = (0.0, 0.0, 0.0)
        c = (-1.0, 0.0, 0.0)
        angle = calculate_angle(a, b, c)
        self.assertAlmostEqual(angle, 180.0)

    def test_calculate_angle_zero_vector(self) -> None:
        """Verifies that vector calculation handles zero magnitude safely."""
        a = (0.0, 0.0, 0.0)
        b = (0.0, 0.0, 0.0)
        c = (1.0, 1.0, 1.0)
        angle = calculate_angle(a, b, c)
        self.assertEqual(angle, 0.0)


if __name__ == "__main__":
    unittest.main()
