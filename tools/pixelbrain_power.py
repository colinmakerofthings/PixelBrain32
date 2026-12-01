#!/usr/bin/env python3
"""Estimate PixelBrain32 fuse sizes and an LED brightness ceiling."""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from typing import Optional

LED_CURRENT_PER_PIXEL_A = 0.06
CONTINUOUS_FUSE_UTILIZATION = 0.75
CONTROLLER_ALLOWANCE_A = 0.5
FUSE_RATINGS_A = (1.0, 2.0, 3.0, 4.0, 5.0, 7.5)
F1_MAX_A = 7.5
F2_MAX_A = 1.0
F3_MAX_A = 4.0


@dataclass(frozen=True)
class Estimate:
    """Estimated fuse ratings and brightness settings for an installation."""

    leds: int
    feed: str
    requested_brightness_percent: int
    brightness_ceiling_percent: int
    brightness_percent: int
    full_brightness_led_current_a: float
    led_current_a: float
    f1_a: float
    f3_a: float
    f4_a: Optional[float]


def _smallest_suitable_fuse(current_a: float, board_max_a: float) -> Optional[float]:
    for rating_a in FUSE_RATINGS_A:
        if rating_a <= board_max_a and current_a <= rating_a * CONTINUOUS_FUSE_UTILIZATION + 1e-9:
            return rating_a
    return None


def calculate(leds: int, feed: str, brightness_percent: int = 100) -> Estimate:
    """Estimate fuses and cap brightness within the model's planning limits."""
    if leds < 1:
        raise ValueError("LED count must be at least 1.")
    if feed not in ("single", "dual"):
        raise ValueError("Feed must be 'single' or 'dual'.")
    if not 1 <= brightness_percent <= 100:
        raise ValueError("Brightness must be between 1 and 100 percent.")

    full_brightness_current_a = leds * LED_CURRENT_PER_PIXEL_A
    f1_led_current_limit_a = F1_MAX_A * CONTINUOUS_FUSE_UTILIZATION - CONTROLLER_ALLOWANCE_A
    feed_current_limit_a = F3_MAX_A * CONTINUOUS_FUSE_UTILIZATION
    if feed == "dual":
        feed_current_limit_a *= 2
    max_led_current_a = min(f1_led_current_limit_a, feed_current_limit_a)
    raw_brightness_ceiling_percent = max_led_current_a / full_brightness_current_a * 100
    brightness_ceiling_percent = min(
        100,
        math.floor(raw_brightness_ceiling_percent / 5 + 1e-9) * 5,
    )
    if brightness_ceiling_percent < 1:
        raise ValueError(
            "No positive whole-number brightness setting meets the planning limits; "
            "use fewer LEDs or another controller."
        )
    effective_brightness_percent = min(brightness_percent, brightness_ceiling_percent)
    led_current_a = full_brightness_current_a * effective_brightness_percent / 100

    f1_a = _smallest_suitable_fuse(led_current_a + CONTROLLER_ALLOWANCE_A, F1_MAX_A)
    feed_current_a = led_current_a if feed == "single" else led_current_a / 2
    f3_a = _smallest_suitable_fuse(feed_current_a, F3_MAX_A)
    f4_a = None if feed == "single" else f3_a
    if f1_a is None or f3_a is None:
        raise RuntimeError("No board-supported fuse meets the calculated planning limits.")

    return Estimate(
        leds=leds,
        feed=feed,
        requested_brightness_percent=brightness_percent,
        brightness_ceiling_percent=brightness_ceiling_percent,
        brightness_percent=effective_brightness_percent,
        full_brightness_led_current_a=full_brightness_current_a,
        led_current_a=led_current_a,
        f1_a=f1_a,
        f3_a=f3_a,
        f4_a=f4_a,
    )


def _format_amps(value: float) -> str:
    return f"{value:g} A"


def _format_fuse(value: Optional[float]) -> str:
    return "not used" if value is None else _format_amps(value)


def main() -> None:
    """Parse installation details and print fuse and brightness estimates."""
    parser = argparse.ArgumentParser(
        description="Estimate PixelBrain32 fuses and an ESPHome brightness ceiling."
    )
    parser.add_argument("--leds", type=int, required=True, help="number of LEDs in the strip")
    parser.add_argument(
        "--feed",
        choices=("single", "dual"),
        required=True,
        help="single = J2 only; dual = J2 and J3 power feeds",
    )
    parser.add_argument(
        "--brightness",
        type=int,
        default=100,
        help="requested led_brightness_limit percentage (default: 100)",
    )
    args = parser.parse_args()

    try:
        estimate = calculate(args.leds, args.feed, args.brightness)
    except ValueError as error:
        parser.error(str(error))

    feed_description = (
        "J2 only" if estimate.feed == "single" else "J2 and J3 (balanced split assumed)"
    )
    print("PixelBrain32 power estimate")
    print(f"LEDs: {estimate.leds}")
    print(f"Power feed: {feed_description}")
    print(
        "Estimated LED current at 100% full white: "
        f"{_format_amps(estimate.full_brightness_led_current_a)}"
    )
    print(
        "Brightness ceiling under the planning assumptions (rounded down to 5% steps): "
        f'{estimate.brightness_ceiling_percent}%'
    )
    print(
        f"Use led_brightness_limit: {estimate.brightness_percent}% "
        f"(requested {estimate.requested_brightness_percent}%)."
    )
    print(f"Estimated LED current at that setting: {_format_amps(estimate.led_current_a)}")
    print("Suggested fuses:")
    print(
        f"  F1: {_format_amps(estimate.f1_a)}; F2: {_format_amps(F2_MAX_A)}; "
        f"F3: {_format_amps(estimate.f3_a)}; "
        f"F4: {_format_fuse(estimate.f4_a)}"
    )
    print("ESPHome values:")
    print(f"  num_leds: {estimate.leds}")
    print(f'  led_brightness_limit: "{estimate.brightness_percent}%"')
    print(
        "Estimate only: assumes 0.06 A per LED at full white, a 0.5 A controller allowance, "
        "and fuses carrying at most 75% of rating continuously. Dual-feed current is assumed "
        "to split evenly. Check the strip, wires, connectors and fuse time-current curves; "
        "measure actual fuse currents, voltage drop and temperatures. Do not exceed board "
        "maximums (F1 7.5 A, F2 1 A, F3/F4 4 A)."
    )


if __name__ == "__main__":
    main()
