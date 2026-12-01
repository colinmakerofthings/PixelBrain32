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
F4_MAX_A = 4.0


@dataclass(frozen=True)
class Estimate:
    """Estimated fuse ratings and brightness settings for an installation."""

    leds: int
    feed: str
    requested_brightness_percent: int
    brightness_ceiling_percent: int
    brightness_percent: int
    full_brightness_led_current_a: float
    idle_current_a: float
    led_current_a: float
    f3_current_a: float
    f4_current_a: Optional[float]
    f1_a: float
    f3_a: float
    f4_a: Optional[float]


def _smallest_suitable_fuse(current_a: float, board_max_a: float) -> Optional[float]:
    for rating_a in FUSE_RATINGS_A:
        if rating_a <= board_max_a and current_a <= rating_a * CONTINUOUS_FUSE_UTILIZATION + 1e-9:
            return rating_a
    return None


def _maximum_usable_fuse(name: str, limit_a: Optional[float], board_max_a: float) -> float:
    if limit_a is None:
        return board_max_a
    if not math.isfinite(limit_a) or not 0 < limit_a <= board_max_a:
        raise ValueError(
            f"{name} maximum fuse must be greater than 0 and at most {board_max_a:g} A."
        )
    for rating_a in reversed(FUSE_RATINGS_A):
        if rating_a <= limit_a:
            return rating_a
    raise ValueError(f"No supported {name} fuse is small enough for the specified limit.")


def calculate(
    leds: int,
    feed: str,
    brightness_percent: int = 100,
    *,
    full_current_a: Optional[float] = None,
    per_led_current_ma: Optional[float] = None,
    idle_current_a: Optional[float] = None,
    f3_share_percent: Optional[float] = None,
    f1_max_fuse_a: Optional[float] = None,
    f2_max_fuse_a: Optional[float] = None,
    f3_max_fuse_a: Optional[float] = None,
    f4_max_fuse_a: Optional[float] = None,
) -> Estimate:
    """Estimate fuses and cap brightness within the model's planning limits."""
    if leds < 1:
        raise ValueError("LED count must be at least 1.")
    if feed not in ("single", "dual"):
        raise ValueError("Feed must be 'single' or 'dual'.")
    if not 1 <= brightness_percent <= 100:
        raise ValueError("Brightness must be between 1 and 100 percent.")
    if full_current_a is not None and per_led_current_ma is not None:
        raise ValueError("Specify full-white current for the strip or per LED, not both.")
    if per_led_current_ma is not None and (
        not math.isfinite(per_led_current_ma) or per_led_current_ma <= 0
    ):
        raise ValueError("Full-white current per LED must be a positive finite number.")
    if feed == "single" and (f3_share_percent is not None or f4_max_fuse_a is not None):
        raise ValueError("F3 share and F4 fuse limits apply only to dual-feed installations.")
    if f3_share_percent is not None and (
        not math.isfinite(f3_share_percent) or not 0 <= f3_share_percent <= 100
    ):
        raise ValueError("F3 share must be a finite percentage between 0 and 100.")

    f1_max_a = _maximum_usable_fuse("F1", f1_max_fuse_a, F1_MAX_A)
    _maximum_usable_fuse("F2", f2_max_fuse_a, F2_MAX_A)
    f3_max_a = _maximum_usable_fuse("F3", f3_max_fuse_a, F3_MAX_A)
    f4_max_a = _maximum_usable_fuse("F4", f4_max_fuse_a, F4_MAX_A)

    if full_current_a is None:
        current_per_led_a = (
            LED_CURRENT_PER_PIXEL_A if per_led_current_ma is None else per_led_current_ma / 1000
        )
        try:
            full_current_a = leds * current_per_led_a
        except OverflowError as error:
            raise ValueError("Full-white strip current is too large to calculate.") from error
    if not math.isfinite(full_current_a) or full_current_a <= 0:
        raise ValueError("Full-white strip current must be a positive finite number.")
    idle_a = 0.0 if idle_current_a is None else idle_current_a
    if not math.isfinite(idle_a) or idle_a < 0:
        raise ValueError("Idle strip current must be a non-negative finite number.")
    if idle_a > full_current_a:
        raise ValueError("Idle current cannot exceed the full-white strip current.")

    f3_share = 1.0
    f4_share = 0.0
    if feed == "dual":
        if f3_share_percent is None:
            f4_share = 1.0
        else:
            f3_share = f3_share_percent / 100
            f4_share = 1 - f3_share

    current_limits_a = [f1_max_a * CONTINUOUS_FUSE_UTILIZATION - CONTROLLER_ALLOWANCE_A]
    if f3_share > 0:
        current_limits_a.append(f3_max_a * CONTINUOUS_FUSE_UTILIZATION / f3_share)
    if f4_share > 0:
        current_limits_a.append(f4_max_a * CONTINUOUS_FUSE_UTILIZATION / f4_share)
    max_led_current_a = min(current_limits_a)
    if idle_a > max_led_current_a + 1e-9:
        raise ValueError("Idle current exceeds the fuse planning limits even with the lights off.")

    if full_current_a == idle_a:
        brightness_ceiling_percent = 100
    else:
        raw_ceiling = (max_led_current_a - idle_a) / (full_current_a - idle_a) * 100
        if raw_ceiling >= 100:
            brightness_ceiling_percent = 100
        elif raw_ceiling >= 5:
            brightness_ceiling_percent = math.floor(raw_ceiling / 5 + 1e-9) * 5
        else:
            brightness_ceiling_percent = math.floor(raw_ceiling + 1e-9)
    if brightness_ceiling_percent < 1:
        raise ValueError(
            "No positive whole-number brightness setting meets the planning limits; "
            "use fewer LEDs or another controller."
        )
    effective_brightness_percent = min(brightness_percent, brightness_ceiling_percent)
    led_current_a = idle_a + (full_current_a - idle_a) * effective_brightness_percent / 100

    f3_current_a = led_current_a * f3_share
    f4_current_a = None if feed == "single" else led_current_a * f4_share
    f1_a = _smallest_suitable_fuse(led_current_a + CONTROLLER_ALLOWANCE_A, f1_max_a)
    f3_a = _smallest_suitable_fuse(f3_current_a, f3_max_a)
    f4_a = None if f4_current_a is None else _smallest_suitable_fuse(f4_current_a, f4_max_a)
    if f1_a is None or f3_a is None or (feed == "dual" and f4_a is None):
        raise RuntimeError("No board-supported fuse meets the calculated planning limits.")

    return Estimate(
        leds=leds,
        feed=feed,
        requested_brightness_percent=brightness_percent,
        brightness_ceiling_percent=brightness_ceiling_percent,
        brightness_percent=effective_brightness_percent,
        full_brightness_led_current_a=full_current_a,
        idle_current_a=idle_a,
        led_current_a=led_current_a,
        f3_current_a=f3_current_a,
        f4_current_a=f4_current_a,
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
    full_current = parser.add_mutually_exclusive_group()
    full_current.add_argument(
        "--full-current-amps",
        type=float,
        help="full-strip current in amps at 100%% full white, including idle current",
    )
    full_current.add_argument(
        "--per-led-current-ma",
        type=float,
        help="current per LED in milliamps at 100%% full white (default: 60 mA)",
    )
    parser.add_argument(
        "--idle-current-amps",
        type=float,
        help="total strip current in amps with LEDs off; unknown if omitted",
    )
    parser.add_argument(
        "--f3-share-percent",
        type=float,
        help="estimated or measured percentage of strip current through F3 (dual feed only)",
    )
    for fuse in ("f1", "f2", "f3", "f4"):
        parser.add_argument(
            f"--{fuse}-max-fuse",
            type=float,
            help=f"maximum {fuse.upper()} fuse in amps permitted by the protected components",
        )
    args = parser.parse_args()

    try:
        estimate = calculate(
            args.leds,
            args.feed,
            args.brightness,
            full_current_a=args.full_current_amps,
            per_led_current_ma=args.per_led_current_ma,
            idle_current_a=args.idle_current_amps,
            f3_share_percent=args.f3_share_percent,
            f1_max_fuse_a=args.f1_max_fuse,
            f2_max_fuse_a=args.f2_max_fuse,
            f3_max_fuse_a=args.f3_max_fuse,
            f4_max_fuse_a=args.f4_max_fuse,
        )
    except ValueError as error:
        parser.error(str(error))

    print("PixelBrain32 power estimate")
    print(f"LEDs: {estimate.leds}")
    if estimate.feed == "single":
        print("Power feed: J2 only")
    elif args.f3_share_percent is None:
        print("Power feed: J2 and J3; each feed is sized for the full strip current.")
    else:
        print(
            f"Power feed: J2 and J3; assumed F3/F4 split: "
            f"{args.f3_share_percent:g}% / {100 - args.f3_share_percent:g}%."
        )
    if args.full_current_amps is None and args.per_led_current_ma is None:
        print("Full-white current assumed: 60 mA per LED; check the actual strip specification.")
    print(
        "Estimated LED current at 100% full white: "
        f"{_format_amps(estimate.full_brightness_led_current_a)}"
    )
    if args.idle_current_amps is None:
        print("WARNING: idle current is unknown; assuming 0 A may underestimate the load.")
    else:
        print(f"Strip idle current: {_format_amps(estimate.idle_current_a)}")
    print(
        "Brightness ceiling under the planning assumptions "
        "(rounded down to 5% steps, or whole percentages below 5%): "
        f'{estimate.brightness_ceiling_percent}%'
    )
    print(
        f"Use led_brightness_limit: {estimate.brightness_percent}% "
        f"(requested {estimate.requested_brightness_percent}%)."
    )
    print(f"Estimated LED current at that setting: {_format_amps(estimate.led_current_a)}")
    if estimate.f4_current_a is not None:
        cases = "alternative full-load cases" if args.f3_share_percent is None else "assumed split"
        print(
            f"Feed planning currents ({cases}): F3 {_format_amps(estimate.f3_current_a)}; "
            f"F4 {_format_amps(estimate.f4_current_a)}."
        )
    unknown_limits = [
        name
        for name, limit in (
            ("F1", args.f1_max_fuse),
            ("F2", args.f2_max_fuse),
            ("F3", args.f3_max_fuse),
            ("F4", args.f4_max_fuse),
        )
        if limit is None and (name != "F4" or estimate.feed == "dual")
    ]
    if unknown_limits:
        print(
            f"WARNING: component fuse limits not supplied for {', '.join(unknown_limits)}; "
            "board maximums are not verified component protection limits."
        )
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
        "Estimate only: uses a 0.5 A controller allowance, a 75% continuous fuse planning "
        "target, and a linear brightness model above idle. Actual current and feed sharing "
        "can vary, and either feed may energise the strip if the other fuse opens. "
        "A brightness cap is not a current limiter. Board maximums apply unless lower fuse "
        "limits are supplied; verify that fuses protect the actual components, wiring and "
        "strip copper using their ratings and fuse time-current curves. Measure fuse currents, "
        "voltage drop and temperatures at the highest permitted brightness."
    )


if __name__ == "__main__":
    main()
