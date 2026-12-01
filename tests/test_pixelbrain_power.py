"""Tests for PixelBrain32 fuse and brightness planning estimates."""

import unittest

from tools.pixelbrain_power import calculate


class CalculateTests(unittest.TestCase):
    """Cover fuse selection, brightness caps and invalid inputs."""

    def test_single_feed_matches_30_led_starting_point(self) -> None:
        """Match the documented 30-LED single-feed fuse example."""
        result = calculate(30, "single")

        self.assertEqual(result.brightness_percent, 100)
        self.assertEqual(result.f1_a, 4)
        self.assertEqual(result.f3_a, 3)
        self.assertIsNone(result.f4_a)

    def test_single_feed_caps_brightness_to_f3_planning_limit(self) -> None:
        """Reduce brightness when the single-feed fuse limits the load."""
        result = calculate(60, "single")

        self.assertEqual(result.brightness_percent, 80)
        self.assertEqual(result.f3_a, 4)
        self.assertLessEqual(result.led_current_a, 4 * 0.75)

    def test_dual_feed_caps_brightness_to_f1_planning_limit(self) -> None:
        """Respect the input fuse limit when both LED feeds are used."""
        result = calculate(90, "dual")

        self.assertEqual(result.brightness_percent, 90)
        self.assertEqual(result.f1_a, 7.5)
        self.assertEqual(result.f3_a, 4)
        self.assertEqual(result.f4_a, 4)
        self.assertLessEqual(result.led_current_a + 0.5, 7.5 * 0.75)

    def test_lower_requested_brightness_is_preserved(self) -> None:
        """Keep a requested brightness below the calculated ceiling."""
        result = calculate(60, "single", 50)

        self.assertEqual(result.brightness_ceiling_percent, 80)
        self.assertEqual(result.brightness_percent, 50)

    def test_rejects_invalid_inputs(self) -> None:
        """Reject invalid inputs and loads beyond the planning range."""
        with self.assertRaises(ValueError):
            calculate(0, "single")
        with self.assertRaises(ValueError):
            calculate(10_000, "single")
        with self.assertRaises(ValueError):
            calculate(10, "unknown")
        with self.assertRaises(ValueError):
            calculate(10, "single", 101)


if __name__ == "__main__":
    unittest.main()
