# PixelBrain32

> A small brain for addressable LEDs.

PixelBrain32 is an ESP32-based controller for addressable LED strips, designed for use with ESPHome and Home Assistant.

## Hardware status: draft

The [KiCad 9 project](hardware/PixelBrain32.kicad_pro) contains an editable
[schematic](hardware/PixelBrain32.kicad_sch) and [PCB layout](hardware/PixelBrain32.kicad_pcb).
**This is a draft, not a fabrication-ready or safety-certified design. Do not order or energize the board until the
checks below are complete.** Keep the project files, library tables, custom symbol library, footprint folder, and
3D model folder together.

![3D rendering of the populated PixelBrain32 draft PCB](hardware/PixelBrain32-3D-draft.png)

![Bird's-eye view of the populated PixelBrain32 draft PCB](hardware/PixelBrain32-birds-eye.png)

*Illustration only: the ESP32 and fuse models are approximate, not verified for physical fit.*
Open the PCB in KiCad and select **View > 3D Viewer** to explore it. The other components use KiCad's standard 3D library.
[View the bare-board preview](hardware/PixelBrain32-draft-preview.png); components are not shown.

The compact draft is **99 x 45.5 mm**, about **31% less board area** than the previous 100 x 65 mm layout and about
**70% less board area** than the original 152 x 98 mm layout. The ESP32 USB connector faces the fuse column; the
screw terminals face the right edge.
All four fuse holders sit in a single column beside the screw terminals.
The brightness button and its GPIO32 circuit have been removed; only the GPIO33 toggle button remains.
There are three M3 mounting holes and a provisional two-layer copper keepout around and beyond the ESP32 antenna.
The stackup specifies **black solder mask and white silkscreen on both sides**. The bold project URL is exposed
front-layer copper with an ENIG finish for a metallic-gold appearance; its matching solder-mask opening is included.
A white silkscreen version of the supplied logo artwork is placed in the open central area.
Select ENIG and the black/white colors explicitly when ordering; Gerber files alone do not communicate those choices.

The design targets a single 5 V WS2812E strip of up to 3 m at 30 LEDs/m, powered at both ends:

- One 5 V DC input and two separately fused LED power feeds.
- An SN74AHCT125N buffer translates ESP32 GPIO16 data to 5 V, with a 330 ohm series resistor.
- One push button: GPIO33 toggles the lights.
- A 1000 uF bulk capacitor and a separately fused ESP32/buffer supply.

KiCad 9.0.7 DRC and schematic-parity checks for the current PCB reported zero rule violations, zero unconnected items,
and zero parity issues. **Those checks do not establish current capacity, safe wiring, physical fit, or correct
operation.**

### Critical checks before fabrication

1. Measure the actual ESP32 board and confirm every connected pin against its labels/datasheet. The provisional
   footprint assumes 15 pins per row, 2.54 mm pin pitch, and **25.4 mm between row centers**. Verify the USB end,
   VIN, GND, GPIO16, and GPIO33 positions; similar-looking 30-pin boards can differ.
2. Verify the ESP32 antenna clearance, board overhang, USB access, socket height, button access, mounting holes,
   enclosure, and all component footprints against the actual parts.
3. The selected YIXISI terminal-block listing specifies 5 mm pitch and 8 A. The PCB footprint is 5.08 mm pitch,
   with 1.3 mm drill holes; verify that the actual pins fit before soldering. J1 carries the combined load, so its
   listed 8 A rating has limited margin relative to the provisional 7.5 A input fuse. Fuse ratings alone do not
   guarantee a maximum current under all conditions. Verify the block's rating, wire size, temperature rise, and
   fuse time-current behavior under the intended load; use a suitably higher-rated input connector if needed.
4. Have the power routing, fuse selection, connectors, wiring, strip copper and fault paths reviewed for the intended
   installation. The draft uses two layers, with 5 mm input/bus traces and 3 mm LED branch traces; evaluate these
   assuming at least 1 oz (35 um) copper, **including pad necks and through-hole connections**. Trace width and a clean
   DRC are not an ampacity or thermal certification.
4. Verify the ESP32 VIN and 3.3 V rail under Wi-Fi load and at the lowest expected supply voltage. D1 drops voltage
   before VIN; the actual dev board's regulator may need more headroom.

## Connections

The two outputs are for **opposite ends of the same strip**, not two independently controlled strips:

| Terminal | Pin | Connection |
|----------|-----|------------|
| J1, power input | 1 | Regulated 5 V DC positive |
| J1, power input | 2 | Supply ground |
| J2, LED start | 1 / 2 / 3 | Strip input end: 5 V / ground / data in |
| J3, LED end | 1 / 2 | Strip far end: 5 V / ground |

Use the strip's data-direction arrows: J2 data goes to the first LED's **DIN**, not the far-end data output. Both
power feeds must come from this same supply. Check the actual pin numbers and polarity rather than relying on wire
colors.

```text
5 V supply --> J1.1 --> F1 7.5 A --> + --> F3 4 A --> J2.1 --> strip start 5 V
                                     + --> F4 4 A --> J3.1 --> strip end 5 V
                                     + --> F2 1 A --> buffer VCC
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
- The proposed F1 7.5 A, F2 1 A, and F3/F4 4 A MINI blade fuses are **preliminary**, not approved values. Size the
  fuses using the actual load, ambient temperature, fuse time-current curves, and the weakest conductor, connector,
  strip copper and component in each fault path. The current may not split evenly between strip ends.
- F1 cannot protect the supply cable upstream of the PCB. Fit appropriately rated overcurrent protection as close as
  practicable to the supply's output connector, and size the whole cable and connector path for that protection.
  Protection after the supply's molded lead cannot protect that lead; confirm its rating and built-in protection too.
  For planning short copper power leads, 16 AWG is a starting point, not a substitute for checking the installation,
  insulation, temperature, voltage drop, connector ratings and fuse behavior. Verify or upgrade the strip's factory
  leads and connectors; do not assume they can carry the full load.
- Both ends can feed the same strip. If one LED fuse opens, the other end can still energize it; parallel fault paths
  and thin strip traces are not automatically protected by a 4 A fuse. Disconnect power before servicing.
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

## Components

All values and selections are provisional and must be checked against the exact parts:

| Reference | Component | Draft selection |
|-----------|-----------|-----------------|
| J1, J3 | Two-position screw terminals | YIXISI PCB-mount blocks, 5 mm pitch, listing specifies 8 A |
| J2 | Three-position screw terminal | YIXISI PCB-mount block, 5 mm pitch, listing specifies 8 A |
| F1–F4 | Fuse holders and fuses | Keystone 3568 MINI holders; 7.5 A, 1 A, 4 A and 4 A respectively |
| U1 | Quad buffer | TI SN74AHCT125N, DIP-14 |
| U2 | Controller | 30-pin ESP32 dev board in two 15-pin sockets; footprint unverified |
| D1 | Schottky diode | 1N5817, DO-41; cathode toward ESP32 VIN |
| C1 | Polarized capacitor | 1000 uF, at least 10 V; 10 mm diameter, 5 mm lead spacing |
| C2 | Buffer decoupling capacitor | 100 nF, 5 mm lead spacing |
| C3 | Button debounce capacitor | 100 nF, 5 mm lead spacing |
| R1 | Data series resistor | 330 ohm |
| R2 | GPIO16 pulldown | 10 kohm |
| SW1 | Normally open momentary switch | 6 mm through-hole tactile switch |
| H1–H3 | Mounting holes | Three M3 clearance holes, 3.2 mm |

## ESPHome configuration

See [pixelbrain32.yaml](pixelbrain32.yaml). It currently defaults to 60 LEDs. Set `num_leds` to the actual count;
for example, 1.5 m, 2 m and 3 m at 30 LEDs/m correspond to 45, 60 and 90 LEDs. Changing the count does not make
the hardware safe for a higher load.

## Why This Exists

PixelBrain32 exists because I wanted a clean, single-supply, repairable LED controller without a dangling dev board
or breadboard, and I enjoy making things.

## License

See [LICENSE](LICENSE) for details.
