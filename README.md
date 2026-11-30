# ![Pixel brain logo](hardware/pixelbrain32-logo.svg) PixelBrain32

PixelBrain32 controls a single 5 V addressable LED strip using ESPHome and Home Assistant.

- Control on/off, brightness and colour from Home Assistant.
- Toggle the lights with the onboard button or an optional case-mounted momentary button.
- An onboard status LED indicates that ESPHome has booted; it can be disabled in the YAML configuration.
- Power the controller and strip from one 5 V supply, with two separately fused strip power feeds.
- Intended for WS2812E strips up to 3 m at 30 LEDs/m; the usable brightness depends on the load, wiring and fuses.

**Hardware status: draft.** This is not a fabrication-ready or safety-certified design. Do not order or energize
the board until the [hardware checks](#hardware-files-and-assembly) are complete.

![3D rendering of the populated PixelBrain32 draft PCB](hardware/PixelBrain32-3D-draft.png)

![Bird's-eye view of the populated PixelBrain32 draft PCB](hardware/PixelBrain32-birds-eye.png)

![3D rendering of the bare PixelBrain32 draft PCB without components](hardware/PixelBrain32-draft-preview.png)

## Getting started

After completing the hardware checks:

1. Mount the board on standoffs **before** plugging in the ESP32; one mounting screw sits beneath it.
   Use nylon screws and standoffs at H3 and H4 near the antenna. See the [fit-check models](hardware/enclosure/README.md)
   and [1:1 paper template](hardware/enclosure/PixelBrain32-1to1-print.pdf) to check placement.
2. Use ESPHome 2026.11.0 or later. Copy [pixelbrain32.yaml](pixelbrain32.yaml) into ESPHome and supply the Wi-Fi,
   fallback access-point and API encryption secrets it references. OTA updates use the same API encryption key.
   Set `num_leds` to the actual count; the example defaults to 60. Set `led_brightness_limit` to the maximum
   brightness allowed by the firmware; it defaults to `100%` (no reduction). Keep GPIO16 for LED data, GPIO33 for
   the button and GPIO32 for the status LED. Set `status_led_enabled: "false"` to disable the onboard LED.
3. Flash the ESP32 over USB with the **external supply and all strip connections disconnected**.
   Disconnect USB before connecting the strip and external power.
4. Follow the [connections](#connections), [fuse guidance](#choosing-fuse-ratings) and
   [initial power checks](#power-and-safety) below before powering the assembled controller.
5. Add the device through Home Assistant's ESPHome integration. Use the **LED Strip** light to control it;
   the physical button toggles it on and off. The lights stay off after a restart until switched on. The status LED
   lights after ESPHome boots; it is not a power-present indicator and remains off while firmware is not running.

The RMT data timings in the example are for WS2812E pixels. Check the exact strip's datasheet and test it, especially
when using a different pixel type.

The fallback hotspot remains available if Wi-Fi fails, but its browser recovery portal is disabled to prevent
unencrypted firmware uploads. To recover over the hotspot, first compile the updated configuration, connect the
computer to the hotspot and run `esphome upload pixelbrain32.yaml --device 192.168.4.1` with the existing API key.
Alternatively, reflash by USB.

**Updating an existing device:** OTA encryption is now required. If the installed firmware does not already offer
encrypted OTA, follow [ESPHome's migration steps](https://esphome.io/components/ota/esphome/#enabling-encryption-on-an-existing-device),
keeping the existing API key and OTA password during the intermediate update. That update may be sent in plaintext;
use a trusted network. Alternatively, flash over USB with external power and the strip disconnected.

## Connections

The usual arrangement powers **both ends of one strip**, not two independently controlled strips. Each screw
is labelled on the board edge where the wire enters:

| Terminal | Pin | Board label | Connection | Typical strip wire |
| ---------- | --- | ------------- | ------------ | -------------------- |
| J1, power input | 1 | 5V IN | Regulated 5 V DC positive | — |
| J1, power input | 2 | GND | Supply ground | — |
| J2, LED start | 1 | 5V OUT | Strip input end 5 V | Red |
| J2, LED start | 2 | GND | Strip input end ground | White or black |
| J2, LED start | 3 | DIN | Strip data in | Green |
| J3, LED end | 1 | 5V OUT | Strip far end 5 V | Red |
| J3, LED end | 2 | GND | Strip far end ground | White or black |

Use the strip's data-direction arrows: J2 data goes to the first LED's **DIN**, not the far-end data output. Both
power feeds must come from this same supply. Wire colors vary between strips; check the labels printed on the
strip's pads rather than relying on wire colors.

J3 does not have to connect to the physical end of the strip. To inject power partway along it, leave J2 at the
strip input and connect J3's 5 V and GND to the corresponding pads at the injection point; leave the strip's
power rails continuous. Keep the data connection at the strip's **DIN** and use the same supply for both feeds.
For a uniformly loaded strip with short, similar-gauge feed wires, placing J3 roughly two-thirds of the way from
J2 is a useful starting point. In that simplified estimate, F4 carries about two-thirds of the strip current.
For 90 LEDs at the estimated 5.4 A full-white load, that is about 3.6 A—below F4's 4 A board maximum, but above
the 3 A continuous planning target for a 4 A fuse. A 90% brightness cap still estimates about 3.2 A through F4;
about 83% would bring that estimate to 3 A. These are rough estimates, not current limits or fuse requirements;
check the fuse maker's time-current curve and derating. Measure the actual current through F3 and F4, because
strip loading, copper and wire resistance can change the split. A midpoint injection would put roughly
three-quarters of the load on F4 in the same estimate, so it is not suitable for 90 LEDs at full estimated load.

J4, labelled **EXT SW**, is wired in parallel with SW1 (pin 1 to GPIO33, pin 2 to GND). To move the toggle button
to an enclosure, fit a 2-pin 2.54 mm header and connect a **normally open momentary** panel switch to it with a
2-pin Dupont lead; polarity does not matter. Do not use a latching switch, which would hold GPIO33 low. SW1 can
stay fitted or be left off, and the existing ESPHome configuration works unchanged. Keep the lead short and away
from the LED power wiring.

### Power and safety

- At the strip's advertised maximum of 0.3 W per LED, 90 LEDs can draw approximately **27 W / 5.4 A**, plus the
  ESP32 and other losses. Actual current and the division between the two feeds vary. The strip manufacturer advises
  against prolonged full-brightness mixed white; follow its thermal and mounting guidance.
- A possible supply is the enclosed [PowerPax SW3100B](https://www.farnell.com/datasheets/3681049.pdf), rated
  5 V / 10 A. It has a **4-pin DIN output**, not a barrel plug: obtain a compatible lead and connector rated for
  the current and verify the manufacturer's pinout and polarity. Its specified overcurrent protection can be as high
  as 180% of its rating; do not rely on it alone to protect downstream wiring.
- Fuse ratings are chosen per installation; see [Choosing fuse ratings](#choosing-fuse-ratings). The current may not
  split evenly between strip ends.
- F1 cannot protect the supply cable upstream of the PCB. Fit appropriately rated overcurrent protection as close as
  practicable to the supply's output connector, and size the whole cable and connector path for that protection.
  Protection after the supply's molded lead cannot protect that lead; confirm its rating and built-in protection too.
  For planning short copper power leads, 16 AWG is a starting point, not a substitute for checking the installation,
  insulation, temperature, voltage drop, connector ratings and fuse behavior. Verify or upgrade the strip's factory
  leads and connectors; do not assume they can carry the full load.
- Both ends can feed the same strip. If one LED fuse opens, the other end can still energize it; parallel fault paths
  and thin strip traces are not automatically protected by the LED feed fuses. Disconnect power before servicing.
- There is **no reverse-polarity protection**. Check J1 polarity and the electrolytic capacitor's polarity before
  connecting power. Do not connect mains voltage to the PCB.
- **Never connect USB and the external 5 V supply at the same time.** For USB programming, disconnect the external
  supply and all strip connections first. D1 reduces backfeeding toward the LED rail; it is not a power-source
  interlock and does not make simultaneous USB/external operation safe. The buffer is unpowered during USB-only use,
  so no strip output is expected; use the specified TI SN74AHCT125N rather than assuming any 125-family substitute
  has the same unpowered-input behavior.

After review, use a current-limited bench supply for initial tests. With the ESP32 and strip disconnected, check for
shorts and verify connector and diode polarity. Then check the ESP32 supply, buffered signal and both fused outputs
before attaching a strip. Validate voltage drop, fuse current sharing and temperatures with the actual installation;
stop if anything overheats or behaves unexpectedly.

### Choosing fuse ratings

The design does not specify fixed fuse values. Choose standard automotive MINI blade fuses for each installation,
but never above the board maximum for that position:

| Fuse | Protects | Board maximum |
| ------ | ---------- | --------------- |
| F1 | Everything after J1 | 7.5 A |
| F2 | ESP32 and buffer supply | 1 A |
| F3 | Strip start feed (J2) | 4 A |
| F4 | Strip end feed (J3) | 4 A |

These maximums are the currents the draft's traces, terminals and ESP32 supply path were laid out around. They are
not a certified rating; do not fit a larger fuse without reviewing the PCB, J1–J3 and the wiring.

1. **Estimate the strip current.** Allow 0.06 A per LED at full white (the strip's advertised 0.3 W per LED at 5 V).
   For a rough estimate, scale that current by `led_brightness_limit` (for example, 80% means about 80% of the
   full-white estimate). This setting uses ESPHome's firmware-side `color_correct` limit, so Home Assistant cannot
   raise the output above it. The example defaults to `100%`, which does not reduce the load. Treat estimates as
   approximate and verify actual current.
2. **Find the smallest suitable fuse.** A fuse should normally carry no more than about 75% of its rating
   continuously; check the fuse maker's derating for the ambient temperature. Divide the continuous current by 0.75
   and round up to the next standard MINI rating (1, 2, 3, 4, 5 or 7.5 A):
   - **F1:** the strip current plus about 0.5 A for the ESP32 and buffer.
   - **F3 and F4, both ends fed:** start from half the strip current each. The split is rarely even, so measure
     each feed at full brightness and move up a rating if either exceeds 75% of its fuse.
   - **F3, start feed only:** the whole strip current. Leave J3 unconnected; F4 can be left empty.
   - **F2:** 1 A.
3. **Check the upper limit.** Each fuse must not exceed its board maximum or the rating of the weakest wire,
   connector or strip copper it protects. If the smallest suitable fuse is above that limit, use heavier wiring,
   fewer LEDs or an enforced brightness cap.
4. **Confirm by measurement.** Measure the current through each fuse at the highest brightness the firmware allows,
   and check that nothing runs hot.

Starting points at full white with `led_brightness_limit: 100%` (no reduction):

| LEDs | Strip current | F1 | F3 and F4, both ends fed | F3, start feed only |
| ------ | --------------- | ---- | -------------------------- | --------------------- |
| 30 | 1.8 A | 4 A | 2 A | 3 A |
| 45 | 2.7 A | 5 A | 2 A | 4 A |
| 60 | 3.6 A | 7.5 A | 3 A | Over 4 A: cap brightness at about 80% |
| 85 | 5.1 A | 7.5 A | 4 A | Over 4 A: cap brightness at about 55% |
| 90 | 5.4 A | Over 7.5 A: cap brightness at about 90% | 4 A | Over 4 A: cap brightness at about 55% |

These are estimates, not approved values. A single feed also has more voltage drop along the strip; check the far
end before relying on one feed for a long run.

## Hardware files and assembly

The [KiCad 9 project](hardware/PixelBrain32.kicad_pro), [schematic](hardware/PixelBrain32.kicad_sch),
[schematic PDF](hardware/PixelBrain32-schematic.pdf) and [PCB layout](hardware/PixelBrain32.kicad_pcb) are in the
[hardware directory](hardware/).

<!-- markdownlint-disable MD033 -->
<details>
<summary>Parts, checks before fabrication, and ordering files</summary>

### Critical checks before fabrication

The ESP32 fit and pinout, mounting/antenna clearances, and physical fit of the selected components have been checked.
Repeat those checks if you change the ESP32 model or substitute components.

1. The selected terminal blocks were checked for physical fit. Their listing specifies 5 mm pitch and 8 A; the PCB
   uses 5.08 mm pitch and 1.3 mm drills. Verify current suitability for the installation. J1's listed 8 A leaves
   little margin above the 7.5 A maximum input fuse; verify temperature rise, wiring and fuse time-current behavior,
   or select a suitable higher-rated connector.
2. **Power-path desk review complete; physical validation remains open.** KiCad ERC, DRC and schematic parity pass.
   The reviewed layout has short 2.8 mm necks at the input and fuse bus, 4 mm input traces, a 5 mm main fuse bus,
   3 mm LED branches, and a back-layer ground pour. These dimensions assume at least 1 oz copper; trace widths and
   passing KiCad checks do not establish ampacity or temperature rise. J1's listed 8 A rating is close to F1's
   7.5 A board maximum. At 90 LEDs, the estimated full-white strip load is 5.4 A, plus about 0.5 A for the
   controller; use an appropriate brightness limit and verify the actual load. The two strip feeds can share
   unevenly, and either feed can keep the strip energized if the other fuse opens. F1 does not protect the supply
   lead before the board. See [Power and safety](#power-and-safety) and [Choosing fuse ratings](#choosing-fuse-ratings).
3. Before treating the power design as validated, measure ESP32 VIN and the 3.3 V rail under Wi-Fi load and at the
   lowest expected supply voltage, and check actual current sharing and temperatures with the intended installation.
   D1's voltage drop reduces regulator headroom.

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

- Push a `v*` tag (for example `v1.0`) to print that version and attach a Gerber zip to the matching GitHub Release.
- Run manually to print the 7-character commit hash and upload the files as a workflow artifact.

A manual KiCad export uses the project variable `PB_VERSION`, which defaults to `dev`.
**Local fabrication-file check complete:** the development Gerber ZIP was compared with a fresh export from the
current PCB; all 10 filenames and all non-timestamp content match. The ZIP contains separate PTH and NPTH drill
files; its job file specifies a 95.25 x 39.25 mm, 1.6 mm, two-layer board with leaded HASL. The KiCad top and
bottom renders were inspected. The JLCPCB upload preview has not been checked; verify that preview before ordering.
Select black solder mask and white silkscreen explicitly when ordering; Gerbers do not specify those colours.
Select leaded HASL as the surface finish to match the board file. The renders show gold-coloured pads for
illustration; leaded HASL pads will appear silver.

</details>
<!-- markdownlint-enable MD033 -->

## License

See [LICENSE](LICENSE) for details.
