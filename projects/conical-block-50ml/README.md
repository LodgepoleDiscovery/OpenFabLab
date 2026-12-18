# 50ml Conical Tube Block (2x3, 2x4, 3x3, printed)

Solid 3D-printed blocks for 50 ml conical (Falcon-style) tubes: 6 (2 x 3), 8 (2 x 4) or 9 (3 x 3).
The block is 39 mm tall, so about 80 mm of each 114.5 mm tube stands clear to grab. The tube is held by 20 mm of
straight bore (`--sidewall`) plus the cone seat below it.

The bores are 29 mm across: 0.5 mm of clearance per side on the measured 28 mm tube. At the bottom of each bore
is a cone seat with the tube's own cone (15 mm tall, down to a ~7 mm tip, 70 degrees included). The tube rests on
its cone with the tip 1 mm off the floor, so the cone centres it and holds it upright. The seat cone runs straight
into the bore wall at one corner, with no ledge where the cone meets the wall. A Ø4 hole under each tip lets
spills drain and lets you push a stuck tube up. The 38 mm pitch clears the ~34 mm caps and leaves 9 mm of wall
between bores. With 4 walls and 20 % gyroid infill, the block is heavy and stiff and doesn't tip over.

![blocks](images/conical-block-50ml.png)

![section: block in black, tube outline in red](images/conical-block-50ml-section.png)

| Block | Size (mm) | Print (P2S, PLA) |
|---|---|---|
| 1 x 1 (fit test) | 41 x 41 x 39 | 1 h 05 min, 27 g |
| 2 x 3 | 117 x 79 x 39 | 4 h 30 min, 126 g |
| 2 x 4 | 155 x 79 x 39 | 5 h 55 min, 166 g |
| 3 x 3 | 117 x 117 x 39 | 6 h 30 min, 180 g |

**To print:** open `gcode/conical-block-50ml-2x3.3mf` (or `-2x4`, `-3x3`) in Bambu Studio, check that the filament slot
is PLA and the plate is Textured PEI, then slice and print. It prints as modelled, bottom down, with no supports.

**All three at once:** `gcode/conical-block-50ml-all.3mf` has the 2x3, 2x4 and 3x3 on one plate (about 16 h 30 min
and 472 g of PLA, about half a 1 kg spool). Print the 1 x 1 fit test first.

**Other sizes:** run `uv run cad/block.py --grid 2x3 2x4 3x3`, or any grid such as `--grid 4x6`. If your tubes
differ, measure them and pass `--tube-d` / `--cone-h` / `--tip-d`. Use `--clear` to make the fit looser or tighter.

## Files
- `cad/block.py`: this project's settings for the shared generator `lib/tube_block.py` (also used by
  [`conical-block-15ml`](../conical-block-15ml/)); `cad/*.step` holds the models
- `stl/conical-block-50ml-1x1.stl` (fit test), `-2x3.stl`, `-2x4.stl`, `-3x3.stl`: print-ready meshes
- `gcode/`: a sliced `.3mf` per print for Bambu Studio / Handy (`*.slice.json` records the settings)
- `images/`: preview render and cross-section (tube outline in red)

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
| 2026-10-20 | 2x3, 2x4, 3x3 (45 mm, 29.1 mm tube / 22 mm cone, 0.7 clearance) | 0.20 Standard, PLA, 4 walls, 20 % gyroid | Loose and cone too sharp: tubes leaned. Re-measured: 28 mm OD, 15 mm cone. Redesigned (39 mm, 1.0 clearance, matched cone) |
