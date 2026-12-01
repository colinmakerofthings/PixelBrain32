"""Tests for PixelBrain32 fuse and brightness planning estimates."""

import subprocess
import sys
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
        """Respect the input fuse limit with an explicitly balanced split."""
        result = calculate(90, "dual", f3_share_percent=50)

        self.assertEqual(result.brightness_percent, 90)
        self.assertEqual(result.f1_a, 7.5)
        self.assertEqual(result.f3_a, 4)
        self.assertEqual(result.f4_a, 4)
        self.assertLessEqual(result.led_current_a + 0.5, 7.5 * 0.75)

    def test_unknown_dual_feed_split_uses_whole_load_for_each_feed(self) -> None:
        """Allow either feed to carry the whole load when sharing is unknown."""
        result = calculate(90, "dual")

        self.assertEqual(result.brightness_percent, 55)
        self.assertEqual(result.f3_a, 4)
        self.assertEqual(result.f4_a, 4)
        self.assertLessEqual(result.led_current_a, 4 * 0.75)

    def test_uneven_split_sizes_each_feed_separately(self) -> None:
        """Use the supplied split when calculating brightness and fuses."""
        result = calculate(90, "dual", idle_current_a=0.3, f3_share_percent=70)

        self.assertEqual(result.brightness_percent, 75)
        self.assertAlmostEqual(result.led_current_a, 4.125)
        self.assertEqual(result.f3_a, 4)
        self.assertEqual(result.f4_a, 2)

    def test_extreme_split_obeys_each_feed_limit(self) -> None:
        """Use the carrying feed's limit even if the other feed carries nothing."""
        for share, f3, f4 in ((0, 1, 4), (100, 4, 1)):
            with self.subTest(share=share):
                result = calculate(60, "dual", f3_share_percent=share)
                self.assertEqual(result.brightness_percent, 80)
                self.assertEqual((result.f3_a, result.f4_a), (f3, f4))

    def test_idle_load_is_not_scaled_away(self) -> None:
        """Retain the strip's idle current at reduced brightness."""
        result = calculate(90, "single", idle_current_a=1.0)

        self.assertEqual(result.brightness_percent, 45)
        self.assertAlmostEqual(result.led_current_a, 2.98)
        self.assertEqual(result.f3_a, 4)

    def test_specified_full_white_current(self) -> None:
        """Use specified full-white current per LED or for the whole strip."""
        per_led = calculate(60, "single", per_led_current_ma=80, idle_current_a=0)
        strip = calculate(60, "single", full_current_a=4.8, idle_current_a=0)

        self.assertAlmostEqual(per_led.full_brightness_led_current_a, 4.8)
        self.assertEqual(per_led.brightness_percent, 60)
        self.assertEqual(per_led, strip)

    def test_lower_component_fuse_limit_reduces_brightness(self) -> None:
        """Use the largest available fuse below the component protection limit."""
        result = calculate(60, "single", idle_current_a=0.6, f3_max_fuse_a=3.8)

        self.assertEqual(result.brightness_percent, 55)
        self.assertAlmostEqual(result.led_current_a, 2.25)
        self.assertEqual(result.f3_a, 3)

    def test_input_and_end_feed_component_limits(self) -> None:
        """Apply lower limits independently to the input and end feed."""
        input_limited = calculate(60, "dual", f3_share_percent=50, f1_max_fuse_a=4)
        end_limited = calculate(60, "dual", f3_share_percent=50, f4_max_fuse_a=2)

        self.assertEqual(input_limited.brightness_percent, 65)
        self.assertEqual(input_limited.f1_a, 4)
        self.assertEqual(end_limited.brightness_percent, 80)
        self.assertEqual(end_limited.f4_a, 2)

    def test_full_white_equal_to_idle(self) -> None:
        """Allow constant current when it fits, but reject it when idle exceeds a limit."""
        result = calculate(60, "single", full_current_a=2, idle_current_a=2)
        self.assertEqual(result.brightness_ceiling_percent, 100)
        self.assertEqual(result.led_current_a, 2)
        with self.assertRaises(ValueError):
            calculate(60, "single", full_current_a=3.1, idle_current_a=3.1)

    def test_small_positive_ceiling_is_not_rounded_to_zero(self) -> None:
        """Allow a whole-percent cap below the usual five-percent increment."""
        result = calculate(1001, "single", idle_current_a=0)

        self.assertEqual(result.brightness_percent, 4)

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

    def test_rejects_unusable_current_and_fuse_inputs(self) -> None:
        """Reject impossible, nonfinite and contradictory planning inputs."""
        cases = [
            {"full_current_a": 1.0, "per_led_current_ma": 60},
            {"full_current_a": float("nan")},
            {"idle_current_a": float("inf")},
            {"full_current_a": 1.0, "idle_current_a": 1.1},
            {"full_current_a": 4.0, "idle_current_a": 3.1},
            {"f3_share_percent": 50},
            {"f4_max_fuse_a": 4},
            {"f1_max_fuse_a": 8},
            {"f2_max_fuse_a": 0.5},
            {"f3_max_fuse_a": 0.5},
        ]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                calculate(10, "single", **kwargs)
        with self.assertRaises(ValueError):
            calculate(10, "dual", f3_share_percent=float("nan"))

    def test_cli_reports_unknown_idle_and_conservative_dual_feed(self) -> None:
        """Make unknown idle and dual-feed assumptions visible in CLI output."""
        result = subprocess.run(
            [sys.executable, "-m", "tools.pixelbrain_power", "--leds", "90", "--feed", "dual"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('led_brightness_limit: "55%"', result.stdout)
        self.assertIn("idle current is unknown", result.stdout.lower())
        self.assertIn("each feed", result.stdout.lower())
        self.assertIn("alternative full-load cases", result.stdout)
        self.assertIn("component fuse limits not supplied for F1, F2, F3, F4", result.stdout)

    def test_cli_reports_explicit_current_sharing_and_limits(self) -> None:
        """Show supplied split and warn only about unspecified component limits."""
        result = subprocess.run(
            [
                sys.executable, "-m", "tools.pixelbrain_power", "--leds", "90", "--feed", "dual",
                "--full-current-amps", "5.4", "--idle-current-amps", "0.3",
                "--f3-share-percent", "70", "--f3-max-fuse", "4",
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('led_brightness_limit: "75%"', result.stdout)
        self.assertIn("assumed F3/F4 split: 70% / 30%", result.stdout)
        self.assertIn("component fuse limits not supplied for F1, F2, F4", result.stdout)
        self.assertNotIn("idle current is unknown", result.stdout.lower())

    def test_cli_rejects_nonfinite_feed_share(self) -> None:
        """Report invalid command-line inputs instead of suggesting fuses."""
        result = subprocess.run(
            [
                sys.executable, "-m", "tools.pixelbrain_power", "--leds", "90", "--feed", "dual",
                "--f3-share-percent", "nan",
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("F3 share must be a finite percentage", result.stderr)
        self.assertNotIn("Suggested fuses", result.stdout)


if __name__ == "__main__":
    unittest.main()
