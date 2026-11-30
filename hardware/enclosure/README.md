# PixelBrain32 printable fit-check models

This directory contains bare-board and component fit-check models. The case
design is on hold. These models do not change the KiCad electrical design.

## Bare PCB

- [PixelBrain32-board-only.stl](PixelBrain32-board-only.stl) contains only the PCB,
  with no components, copper or silkscreen.
- Dimensions: **95.2 x 39.2 x 1.6 mm**. Import into your slicer in millimetres
  at 100% scale, and print flat.
- Exported from the current KiCad board, including its four mounting holes and
  component drill holes (including J4). KiCad's 1.51 mm substrate mesh is
  thickened to the nominal 1.6 mm finished-board thickness; XY geometry is unchanged.
- Small drill holes may print undersized or close up, depending on your printer.
  This is a mechanical fit-check aid, not a functional PCB.

## Component fit-check model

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
