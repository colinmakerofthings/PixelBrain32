# ![Pixel brain logo](hardware/pixelbrain32-logo.svg) PixelBrain32

PixelBrain32 controls a single 5 V addressable LED strip using ESPHome and Home Assistant.

- Control on/off, brightness and colour from Home Assistant.
- Set up with the included ESPHome configuration; adjust Wi-Fi, LED count and brightness limit.
- Power the controller and strip from one 5 V supply, with two separately fused strip power feeds.
- Intended for WS2812E strips up to 3 m at 30 LEDs/m; the usable brightness depends on the load, wiring and fuses.

![3D rendering of the bare PixelBrain32 PCB without components, labelled HW 1.0.0](hardware/PixelBrain32-draft-preview.png)

![3D rendering of the populated PixelBrain32 draft PCB](hardware/PixelBrain32-3D-draft.png)

## Getting started

After completing the hardware checks:

1. Physically mount the board **before** plugging in the ESP32; one mounting screw sits beneath it.
   Use nylon screws and standoffs at H3 and H4 near the antenna.
2. In ESPHome 2026.11.0 or later:
   - Copy [pixelbrain32.yaml](pixelbrain32.yaml) into ESPHome and supply the Wi-Fi, fallback access-point and API
     encryption secrets it references. OTA updates use the same API encryption key.
   - Set `num_leds` to the actual count; the example defaults to 60.
   - Set `led_brightness_limit` to the maximum brightness allowed by the firmware; it defaults to `100%`
     (no reduction).
   - Optionally, set `status_led_enabled: "false"` to disable the onboard LED.
3. Flash the ESP32 over USB with the **external supply and all strip connections disconnected**.
   Disconnect USB before connecting the strip and external power.
4. Follow the [connections](#connections), [fuse guidance](#choosing-fuse-ratings) and
   [initial power checks](#power-and-safety) below before powering the assembled controller.
5. Once the ESP32 is online on Wi-Fi, add it to Home Assistant with the **ESPHome** integration. Control the strip
   using its **LED Strip** light.

> [!NOTE]
> The LED timings in the example are tuned for WS2812E pixels; other pixel types may need different timings or
> colour order.

## Connections

Use the terminal table to identify the supply and strip connections. Each screw is labelled on the board edge where
the wire enters:

| Terminal | Pin | Board label | Connection |
| ---------- | --- | ------------- | ------------ |
| J1, power input | 1 | 5V IN | Regulated 5 V DC positive |
| J1, power input | 2 | GND | Supply ground |
| J2, LED start | 1 | 5V OUT | Strip input end 5 V |
| J2, LED start | 2 | GND | Strip input end ground |
| J2, LED start | 3 | DIN | Strip data in |
| J3, LED end | 1 | 5V OUT | Strip far end 5 V |
| J3, LED end | 2 | GND | Strip far end ground |

### Power injection

For short or low-current strips, connect power and data at J2 only; leave J3 unconnected and F4 empty. For longer or
higher-current strips, J3 can provide an optional second power feed at the far end or partway along the same strip
to help reduce voltage drop. It is not a connection for a second independently controlled strip.

1. Connect J2's 5 V, GND and data to the strip's input, with data connected to **DIN**.
2. Connect J3's 5 V and GND to the matching pads at the chosen injection point. Keep the strip's power rails
   continuous and use the same supply for both feeds.

> [!WARNING]
> Current may not split evenly between J2 and J3. Check each feed against its fuse rating; see
> [fuse guidance](#choosing-fuse-ratings).

### External switch

J4, labelled **EXT SW**, is wired in parallel with SW1 (pin 1 to GPIO33, pin 2 to GND). To move the toggle button
to an enclosure, fit a 2-pin 2.54 mm header and connect a **normally open momentary** panel switch to it with a
2-pin Dupont lead.

### Power and safety

- **Power supply:** regulated 5 V DC, rated for the LEDs' full load plus about 20% headroom. A typical LED strip
  draws up to 0.3 W per LED at full white.
- **Wiring:** size leads and connectors for the fused current.
- **Polarity:** there is **no reverse-polarity protection**. Check J1 polarity before connecting power.
- **USB:** never connect USB and the external 5 V supply at the same time.
- **Servicing:** disconnect power before working on the wiring.

### Choosing fuse ratings

The design does not specify fixed fuse values. Choose standard automotive MINI blade fuses for each installation,
but never above the board maximum for that position:

For an estimate based on LED count, feed arrangement and any known current or component limits, run
[`tools/pixelbrain_power.py`](tools/pixelbrain_power.py), for example:
`python tools/pixelbrain_power.py --leds 60 --feed single --per-led-current-ma 60 --idle-current-amps 0.3`.
Use `--help` for total full-white current, F3 feed share and per-fuse component limits. The default assumes
60 mA per LED at full white and zero idle current when unknown; a zero-idle assumption may underestimate the load.
For unknown dual-feed sharing, the calculator sizes **each** branch for the entire strip load as an alternative
case, while F1 counts the load once. Component limits not supplied remain unverified. Estimates are not electrical
validation; check the actual installation.

> [!TIP]
> The calculator is optional; use the fuse guidance below to estimate manually, or ask GitHub Copilot to use the
> PixelBrain32 installation planner skill.

| Fuse | Protects | Board maximum |
| ------ | ---------- | --------------- |
| F1 | Everything after J1 | 7.5 A |
| F2 | ESP32 and buffer supply | 1 A |
| F3 | Strip start feed (J2) | 4 A |
| F4 | Strip end feed (J3) | 4 A |

These are draft design targets for traces, terminals and the ESP32 supply path, not verified component ratings.

1. **Estimate the strip current.** Prefer the actual strip's specified or measured full-white current, including
   idle current; otherwise, 0.06 A per LED (0.3 W at 5 V) is a rough assumption. The calculator models reduced
   brightness as idle current plus the remaining full-white current scaled by `led_brightness_limit`. Unknown idle
   current is assumed to be zero, potentially underestimating load. The firmware uses ESPHome's `color_correct`
   setting, but a brightness cap is not a measured current limiter. The example defaults to `100%`, which does not
   reduce the load. Verify actual current.
2. **Find the smallest suitable fuse.** A fuse should normally carry no more than about 75% of its rating
   continuously; check the fuse maker's derating for the ambient temperature. Divide the continuous current by 0.75
   and round up to the next standard MINI rating (1, 2, 3, 4, 5 or 7.5 A):
   - **F1:** the strip current plus about 0.5 A for the ESP32 and buffer.
   - **F3, start feed only:** the whole strip current. Leave J3 unconnected; F4 can be left empty.
   - **F3 and F4, both ends fed:** if the split is unknown, consider each feed carrying the full strip current.
     If a split is supplied, it is only an estimate and can change with load; either feed may energise the strip
     if the other fuse opens. Measure both feeds and check the fuse protection for these conditions.
   - **F2:** 1 A.
3. **Check the upper limit.** Each fuse must not exceed its board maximum or the rating of the weakest wire,
   connector or strip copper it protects. If the smallest suitable fuse is above that limit, use heavier wiring,
   fewer LEDs or an enforced brightness cap.
4. **Confirm by measurement.** Measure the current through each fuse at the highest brightness the firmware allows,
   and check that nothing runs hot.

Illustrative starting points at full white with `led_brightness_limit: 100%` (no reduction). This table assumes
60 mA per LED, zero idle current and an **even** dual-feed split; unlike the calculator's unknown-split default,
the dual-feed column does not size each branch for the full strip current:

| LEDs | Strip current | F1 | F3 and F4, both ends fed | F3, start feed only |
| ------ | --------------- | ---- | -------------------------- | --------------------- |
| 30 | 1.8 A | 4 A | 2 A | 3 A |
| 45 | 2.7 A | 5 A | 2 A | 4 A |
| 60 | 3.6 A | 7.5 A | 3 A | Over 4 A: cap brightness at about 80% |
| 85 | 5.1 A | 7.5 A | 4 A | Over 4 A: cap brightness at about 55% |
| 90 | 5.4 A | Over 7.5 A: cap brightness at about 90% | 4 A | Over 4 A: cap brightness at about 55% |

These are estimates, not approved values; the brightness figures also assume zero idle current. A single feed can
cause more voltage drop along a long strip; check the far end before relying on one feed for a long run. Use a
second feed only when the strip length, load and measured voltage drop call for it.

## Hardware files and assembly

The [KiCad 9 project](hardware/PixelBrain32.kicad_pro), [schematic](hardware/PixelBrain32.kicad_sch),
[schematic PDF](hardware/PixelBrain32-schematic.pdf) and [PCB layout](hardware/PixelBrain32.kicad_pcb) are in the
[hardware directory](hardware/).

<!-- markdownlint-disable MD033 -->
<details>
<summary>Parts, checks before fabrication, and ordering files</summary>

### Components

Physical fit and ESP32 pinout have been checked for the selected hardware. Electrical ratings and suitability for
the intended load still need to be verified; recheck fit if you substitute parts.

| Reference | Component | Draft selection |
| ----------- | ----------- | ----------------- |
| J1, J3 | Two-position screw terminals | YIXISI PCB-mount blocks, 5 mm pitch, listing specifies 8 A |
| J2 | Three-position screw terminal | YIXISI PCB-mount block, 5 mm pitch, listing specifies 8 A |
| F1–F4 | Fuse holders and fuses | Keystone 3568 MINI holders; MINI blade fuses chosen per installation, at most 7.5 A, 1 A, 4 A and 4 A respectively |
| U1 | Quad buffer | TI SN74AHCT125N, DIP-14 |
| U2 | Controller | 30-pin ESP32 dev board in two 15-pin sockets; fit and pinout checked for the selected board |
| D1 | Schottky diode | 1N5817, DO-41; cathode toward ESP32 VIN |
| C1 | Polarized capacitor | 1000 uF, 16 V; 10 mm diameter, 5 mm lead spacing |
| C2 | Buffer decoupling capacitor | 100 nF, 5 mm lead spacing |
| C3 | Button debounce capacitor | 100 nF, 5 mm lead spacing |
| R1 | Data series resistor | 330 ohm |
| R2 | GPIO16 pulldown | 10 kohm |
| R3 | Status LED current limit | 1 kohm, 1/4 W axial through-hole, 7.62 mm lead spacing |
| D2 | Status LED | Green, 3 mm through-hole LED |
| SW1 | Normally open momentary switch | 6 mm through-hole tactile switch |
| J4 | Optional external switch header | 1 x 2 male pin header, 2.54 mm pitch; fit only when using a case switch |
| H1–H4 | Mounting holes | Four M3 clearance holes, 3.2 mm; nylon hardware at H3/H4 near the antenna |

### Fabrication files and version label

After the hardware checks, use the [fabrication workflow](.github/workflows/fabrication.yml) to run ERC, DRC and
schematic parity and export Gerber files with separate plated and non-plated drill files. The board version is
filled in automatically:

- Push a hardware tag such as `hw-v1.0.0` to print `HW 1.0.0` and create a GitHub Release with a Gerber ZIP.
- Run manually to print the 7-character commit hash and upload the files as a workflow artifact, without publishing
  a release.

> [!NOTE]
> A manual KiCad export uses the project variable `PB_VERSION`, which defaults to `dev`. Set it to the desired board
> version before exporting a release board.

Firmware uses separate `fw-v*` tags; see [RELEASING.md](RELEASING.md) for both release checklists.
**Local fabrication-file check complete:** the development Gerber ZIP was compared with a fresh export from the
current PCB; all 10 filenames and all non-timestamp content match. The ZIP contains separate PTH and NPTH drill
files; its job file specifies a 95.25 x 39.25 mm, 1.6 mm, two-layer board with leaded HASL. The KiCad top and
bottom renders were inspected. The JLCPCB upload preview has not been checked; verify that preview before ordering.
Select black solder mask and white silkscreen explicitly when ordering; Gerbers do not specify those colours.
Select leaded HASL as the surface finish to match the board file. The renders show gold-coloured pads for
illustration; leaded HASL pads will appear silver.

</details>
<!-- markdownlint-enable MD033 -->

## Troubleshooting

### Wi-Fi recovery

If Wi-Fi fails, the fallback hotspot remains available, but its browser recovery portal is disabled to prevent
unencrypted firmware uploads. To recover over the hotspot, compile the updated configuration, connect the computer
to the hotspot and run `esphome upload pixelbrain32.yaml --device 192.168.4.1` with the existing API key.
Alternatively, reflash by USB.

### Updating an existing device

OTA encryption is required. If the installed firmware does not already support encrypted OTA, follow
[ESPHome's migration steps](https://esphome.io/components/ota/esphome/#enabling-encryption-on-an-existing-device),
keeping the existing API key and OTA password during the intermediate update. That update may be sent in plaintext;
use a trusted network. Alternatively, flash over USB with external power and the strip disconnected.

## Contributing

Changes to `main` require a pull request that is up to date and passes the Markdown and YAML checks. No reviewer
approval is required. Force pushes and branch deletion are disabled; administrators can bypass these protections
when necessary.

Include a GitHub closing reference such as `Fixes #123` in the pull request description to link the issue. GitHub
closes the linked issue when the pull request is merged. A sidebar-only link or plain mention does not satisfy the
linked-issue check.

## License

See [LICENSE](LICENSE) for details.
