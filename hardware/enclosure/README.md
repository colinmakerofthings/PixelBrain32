# PixelBrain32 component fit-check model

This directory retains the standalone **component fit-check model**. The case
design is on hold. The model is separate from the KiCad electrical design and
does not change the PCB.

## Model

- `PixelBrain32-component-fit-check.stl` — PCB outline with simple placeholder
  volumes, in millimetres. Import it into a slicer or 3D viewer for sizing.

- PCB: 95.2 x 39.2 x 1.6 mm.
- The STL uses the KiCad board-only mesh for the board outline and drilled
  holes, then adds simple component-shaped placeholders.
- The fit-check mesh bounds are approximately 97 x 39.2 x 18.6 mm. The ESP32
  placeholder uses its conservative courtyard box, which extends about 1.8 mm
  past the left PCB edge; the module itself sits inside the outline.

The ESP32 module and component heights are provisional. Measure and compare
the actual parts before relying on the model for fit. It is a sizing aid, not
a verified component library model or a complete enclosure design.
