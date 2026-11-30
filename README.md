# PixelBrain32

PixelBrain32 is an ESP32-based controller for addressable LED strips, designed for use with ESPHome and Home
Assistant. PixelBrain32 exists because I wanted a clean, safe, single-supply, configurable LED controller without a
dangling dev board.

## Hardware status: draft

The [KiCad 9 project](hardware/PixelBrain32.kicad_pro) contains an editable
[schematic](hardware/PixelBrain32.kicad_sch) and [PCB layout](hardware/PixelBrain32.kicad_pcb).
**This is a draft, not a fabrication-ready or safety-certified design. Do not order or energize the board until the
checks below are complete.** Keep the project files, library tables, custom symbol library, footprint folder, and
3D model folder together.

![3D rendering of the populated PixelBrain32 draft PCB](hardware/PixelBrain32-3D-draft.png)

<!-- markdownlint-disable MD033 -->
<img src="hardware/PixelBrain32-birds-eye.png" width="53.66%" alt="Bird's-eye view of the populated draft PCB">
<img src="hardware/PixelBrain32-draft-preview.png" width="44.34%" alt="Bare draft PCB without components">
<!-- markdownlint-enable MD033 -->

*Illustration only: the ESP32 and fuse models are approximate, not verified for physical fit.*
Open the PCB in KiCad and select **View > 3D Viewer** to explore it. The other components use KiCad's standard 3D library.
The bare-board rendering shows the silkscreen, pads and mounting holes without components.

The brightness button and its GPIO32 circuit have been removed; only the GPIO33 toggle button remains.
There are four M3 mounting holes and a provisional full-height, two-layer copper keepout at the antenna end.
H4 sits under the antenna end of the socket-mounted ESP32: fit the board to its standoffs **before** plugging in the
ESP32, and use nylon screws and standoffs at H3 and H4 near the antenna. A project DRC rule
([PixelBrain32.kicad_dru](hardware/PixelBrain32.kicad_dru)) permits only this H4/ESP32 courtyard overlap.
The back copper layer is a ground pour.
The stackup specifies **black solder mask and white silkscreen on both sides**. The project URL and a
white silkscreen version of the supplied logo artwork are printed on the front; the logo is centred under the
ESP32, beside a small pixel-brain PixelBrain32 mark. Each terminal screw is labelled (5V IN, 5V OUT, GND, DIN) at the
wire-entry edge, and the J1/J2/J3 references are printed under the terminal block bodies. A standard HASL finish is
sufficient. Select the black/white colors explicitly when ordering; Gerber files alone do not communicate those
choices.

The design targets a single 5 V WS2812E strip of up to 3 m at 30 LEDs/m, powered at both ends:

- One 5 V DC input and two separately fused LED power feeds.
- An SN74AHCT125N buffer translates ESP32 GPIO16 data to 5 V, with a 330 ohm series resistor.
- One push button: GPIO33 toggles the lights. An optional 2-pin header (J4) in parallel with it lets a
  case-mounted switch do the same job.
- A 1000 uF bulk capacitor and a separately fused ESP32/buffer supply.

KiCad 9.0.7 DRC and schematic-parity checks for the current PCB reported zero rule violations, zero unconnected items,
and zero parity issues. **Those checks do not establish current capacity, safe wiring, physical fit, or correct
operation.**

### Critical checks before fabrication

1. Measure the actual ESP32 board and confirm every connected pin against its labels/datasheet. The provisional
   footprint assumes 15 pins per row, 2.54 mm pin pitch, and **25.4 mm between row centers**. Verify the USB end,
   VIN, GND, GPIO16, and GPIO33 positions; similar-looking 30-pin boards can differ. The layout assumes a module no
   wider than about 28.5 mm, and that an M3 screw head at H4 clears the header socket (about 0.1 mm margin).
2. Verify the ESP32 antenna clearance, board overhang, USB access, socket height, button access, mounting holes,
   enclosure, and all component footprints against the actual parts.
3. The selected YIXISI terminal-block listing specifies 5 mm pitch and 8 A. The PCB footprint is 5.08 mm pitch,
   with 1.3 mm drill holes; verify that the actual pins fit before soldering. J1 carries the combined load, so its
   listed 8 A rating has limited margin relative to the 7.5 A maximum input fuse. Fuse ratings alone do not
   guarantee a maximum current under all conditions. Verify the block's rating, wire size, temperature rise, and
   fuse time-current behavior under the intended load; use a suitably higher-rated input connector if needed.
4. Have the power routing, fuse selection, connectors, wiring, strip copper and fault paths reviewed for the intended
   installation. The draft uses two layers, with a 4 mm input trace, 5 mm fuse bus, 3 mm LED branch traces and a
   back-layer ground pour plus a 3.5 mm ground bus at the terminals; evaluate these
   assuming at least 1 oz (35 um) copper, **including pad necks and through-hole connections**. Trace width and a clean
   DRC are not an ampacity or thermal certification.
5. Verify the ESP32 VIN and 3.3 V rail under Wi-Fi load and at the lowest expected supply voltage. D1 drops voltage
   before VIN; the actual dev board's regulator may need more headroom.

### Fabrication files and version label

The front silkscreen has a version label, left of the project URL, that is filled in automatically when the
fabrication files are generated. It uses the KiCad project variable `PB_VERSION`, which defaults to `dev`.

The [Fabrication workflow](.github/workflows/fabrication.yml) runs ERC, DRC and schematic parity, then exports
the Gerber and drill files with the label set from git:

- **Pushing a `v*` tag** (for example `v1.0`) prints that tag on the board and attaches a Gerber zip to the
  matching GitHub Release.
- **Running the workflow manually** prints the 7-character commit hash and uploads the Gerbers as a workflow
  artifact.

Order boards from these generated files rather than from a manual KiCad export, which prints `dev`.

## Connections

The two outputs are for **opposite ends of the same strip**, not two independently controlled strips. Each screw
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
the 3 A continuous planning target for a 4 A fuse. Reduce the load or enforce a brightness limit, then measure
the actual current through F3 and F4; strip loading, copper and wire resistance can change the split. A midpoint
injection would put roughly three-quarters of the load on F4 in the same estimate, so it is not suitable for
90 LEDs at full estimated load.

J4, labelled **EXT SW**, is wired in parallel with SW1 (pin 1 to GPIO33, pin 2 to GND). To move the toggle button
to an enclosure, fit a 2-pin 2.54 mm header and connect a **normally open momentary** panel switch to it with a
2-pin Dupont lead; polarity does not matter. Do not use a latching switch, which would hold GPIO33 low. SW1 can
stay fitted or be left off, and the existing ESPHome configuration works unchanged. Keep the lead short and away
from the LED power wiring.

```text
5 V supply --> J1.1 --> F1 --> + --> F3 --> J2.1 --> strip start 5 V
                               + --> F4 --> J3.1 --> strip end 5 V
                               + --> F2 --> buffer VCC
                                          + --> D1 --> ESP32 VIN
Supply ground --> J1.2 --> J2.2, J3.2, buffer ground and ESP32 ground
ESP32 GPIO16 --> SN74AHCT125N --> R1 330 ohm --> J2.3 --> strip DIN
```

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
   Only count on a lower brightness if it is enforced in the ESPHome configuration.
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

Starting points at full white with no brightness cap:

| LEDs | Strip current | F1 | F3 and F4, both ends fed | F3, start feed only |
| ------ | --------------- | ---- | -------------------------- | --------------------- |
| 30 | 1.8 A | 4 A | 2 A | 3 A |
| 45 | 2.7 A | 5 A | 2 A | 4 A |
| 60 | 3.6 A | 7.5 A | 3 A | Over 4 A: cap brightness at about 80% |
| 85 | 5.1 A | 7.5 A | 4 A | Over 4 A: cap brightness at about 55% |
| 90 | 5.4 A | Over 7.5 A: cap brightness at about 90% | 4 A | Over 4 A: cap brightness at about 55% |

These are estimates, not approved values. A single feed also has more voltage drop along the strip; check the far
end before relying on one feed for a long run.

## Components

All values and selections are provisional and must be checked against the exact parts:

| Reference | Component | Draft selection |
| ----------- | ----------- | ----------------- |
| J1, J3 | Two-position screw terminals | YIXISI PCB-mount blocks, 5 mm pitch, listing specifies 8 A |
| J2 | Three-position screw terminal | YIXISI PCB-mount block, 5 mm pitch, listing specifies 8 A |
| F1–F4 | Fuse holders and fuses | Keystone 3568 MINI holders; MINI blade fuses chosen per installation, at most 7.5 A, 1 A, 4 A and 4 A respectively |
| U1 | Quad buffer | TI SN74AHCT125N, DIP-14 |
| U2 | Controller | 30-pin ESP32 dev board in two 15-pin sockets; footprint unverified |
| D1 | Schottky diode | 1N5817, DO-41; cathode toward ESP32 VIN |
| C1 | Polarized capacitor | 1000 uF, 16 V; 10 mm diameter, 5 mm lead spacing—verify the exact 16 V part fits |
| C2 | Buffer decoupling capacitor | 100 nF, 5 mm lead spacing |
| C3 | Button debounce capacitor | 100 nF, 5 mm lead spacing |
| R1 | Data series resistor | 330 ohm |
| R2 | GPIO16 pulldown | 10 kohm |
| SW1 | Normally open momentary switch | 6 mm through-hole tactile switch |
| J4 | Optional external switch header | 1 x 2 male pin header, 2.54 mm pitch; fit only when using a case switch |
| H1–H4 | Mounting holes | Four M3 clearance holes, 3.2 mm; nylon hardware at H3/H4 near the antenna |

## ESPHome configuration

See [pixelbrain32.yaml](pixelbrain32.yaml). It currently defaults to 60 LEDs. Set `num_leds` to the actual count;
for example, 1.5 m, 2 m and 3 m at 30 LEDs/m correspond to 45, 60 and 90 LEDs. Changing the count does not make
the hardware safe for a higher load.

## License

See [LICENSE](LICENSE) for details.
