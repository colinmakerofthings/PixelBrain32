---
name: pixelbrain-installation-planner
description: Estimate PixelBrain32 fuse sizes and ESPHome LED brightness settings for an installation.
---

# PixelBrain32 installation planner

Use the repository's [power calculator](../../../tools/pixelbrain_power.py) to estimate fuse sizes and a safe
starting brightness setting from the installed LED count and power-feed arrangement.

Ask for the number of LEDs and whether power enters at J2 only or at both J2 and J3. If the user already has a
brightness limit, include it with `--brightness`; otherwise the calculator assumes 100%. Do not assume J3 is
connected. If any required input is missing, ask before recommending values.

Run the calculator from the repository root, for example:

```sh
python tools/pixelbrain_power.py --leds 60 --feed single
python tools/pixelbrain_power.py --leds 90 --feed dual --brightness 80
```

Report the suggested F1–F4 values, the resulting `num_leds` and `led_brightness_limit` values, and the model's
brightness ceiling. Explain when the requested brightness is reduced. Do not silently substitute assumptions or
present estimates as approved fuse values.

The calculator assumes 0.06 A per LED at full white, a 0.5 A controller allowance on F1, a 75% continuous fuse
planning target, an even current split when both feeds are used, and rounds the brightness ceiling down to the
nearest 5%. Compare the estimate with the exact strip
specification and the ratings of the wiring, connectors and strip copper. If the actual load is higher than the
calculator's assumption, do not treat its recommendation as sufficient; explain that further current and fuse
analysis is needed.

Always state that the result is an estimate, not electrical or thermal validation. The board maxima are F1 7.5 A,
F2 1 A, and F3/F4 4 A. Recommend checking fuse time-current curves and measuring actual fuse currents, voltage
drop and temperatures in the finished installation. A brightness cap does not replace correct fusing, wiring or
physical validation.
