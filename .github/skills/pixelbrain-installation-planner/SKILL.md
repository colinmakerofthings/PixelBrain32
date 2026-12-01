---
name: pixelbrain-installation-planner
description: Estimate PixelBrain32 fuse sizes and ESPHome LED brightness settings for an installation.
---

# PixelBrain32 installation planner

Use the repository's [power calculator](../../../tools/pixelbrain_power.py) to estimate fuse sizes and an ESPHome
brightness ceiling from the installed LED count, power-feed arrangement and available current information.

Ask for the number of LEDs and whether power enters at J2 only or at both J2 and J3. If the user already has a
brightness limit, include it with `--brightness`; otherwise the calculator assumes 100%. Do not assume J3 is
connected. If any required input is missing, ask before recommending values.

Ask for the strip's specified or measured full-white current, including idle, as total amps
(`--full-current-amps`) or milliamps per LED (`--per-led-current-ma`). Ask for the total strip current with LEDs
off (`--idle-current-amps`), and the maximum fuse rating each protected path can tolerate
(`--f1-max-fuse`, `--f2-max-fuse`, `--f3-max-fuse`, `--f4-max-fuse`), if known. For dual feeds, ask whether the
F3 share is known (`--f3-share-percent`); the remainder is attributed to F4. Omit unknown optional inputs and
disclose the assumptions and unverified component limits; never invent measurements.

Run the calculator from the repository root, for example:

```sh
python tools/pixelbrain_power.py --leds 60 --feed single
python tools/pixelbrain_power.py --leds 90 --feed dual --full-current-amps 5.4 \
  --idle-current-amps 0.3 --f3-share-percent 70 --f3-max-fuse 4
```

Report the suggested F1–F4 values, the resulting `num_leds` and `led_brightness_limit` values, and the model's
brightness ceiling. Explain when the requested brightness is reduced. Do not silently substitute assumptions or
present estimates as approved fuse values.

When full-white current is unknown, the calculator assumes 0.06 A per LED. When idle current is unknown, it
assumes zero and warns that the load may be underestimated. It models strip current as idle plus a linearly
brightness-scaled remainder, adds a 0.5 A controller allowance on F1, and uses a 75% continuous fuse planning
target. The ceiling rounds down to 5% steps, or whole percentages when below 5%.

With an unknown dual-feed split, each feed is sized for the entire strip current as an alternative case; F1
counts the strip load once. A supplied split is an assumption, not a guarantee: sharing can change with load,
and either feed may energise the strip if the other fuse opens. Compare fuse choices with the ratings of all
protected components, wiring, connectors and strip copper; board maxima alone are not verified component limits.

Always state that the result is an estimate, not electrical or thermal validation. The board maxima are F1 7.5 A,
F2 1 A, and F3/F4 4 A. Recommend checking fuse time-current curves and measuring actual fuse currents, voltage
drop and temperatures in the finished installation. An ESPHome brightness cap is not a measured current limiter
and does not replace correct fusing, wiring or physical validation.
