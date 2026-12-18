# 15ml Conical Tube Rack (4x8)

> The [`conical-rack-50ml-single`](../conical-rack-50ml-single/) design scaled for 15 ml tubes, with a bigger grid.

Laser-cut acrylic rack for thirty-two 15 ml conical (Falcon-style) tubes, in 4 rows x 8 columns.
It has six tab-and-slot parts. Both plates **click in** with spring latches, so it needs no glue or screws.

| Part | Qty | What it does |
|------|-----|--------------|
| Top plate | 1 | 18 mm holes at 25 mm pitch (no engraving; `--labels` adds A-D / 1-8) |
| Base plate | 1 | 8 mm holes that seat the conical tips |
| End panel | 2 | Slots and spring latches for the plate tabs; also the feet |
| Side brace | 2 | X-braced long walls that stop the rack swaying lengthwise (see [Side braces](#side-braces)) |

Assembled size: 219 x 120 x 75 mm. Plate undersides sit at 6 and 62 mm above the table, so tubes (~120 mm)
stick up about 55 mm above the top plate. 25 mm pitch leaves room for the ~21-22 mm caps. If your caps are
wider, raise `--pitch`.

![assembly](images/assembly.png)
![cut layout](images/cut-layout.png)

## Viewing the design
| File | Open it with |
|------|--------------|
| `stl/conical-rack-15ml-assembly.stl` | GitHub: click the file for an interactive 3D view in the browser |
| `cad/conical-rack-15ml.step` | Fusion 360, FreeCAD, Onshape, or drag into https://3dviewer.net (one named solid per part) |
| `images/conical-rack-15ml.glb` | Any glTF viewer, e.g. https://gltf-viewer.donmccurdy.com or 3dviewer.net |
| `svg/conical-rack-15ml.svg` | Browser, Inkscape, LightBurn (the flat cut layout) |

These are all generated output. To change the design, change the parameters and regenerate.

## Regenerating
`cad/rack.py` only sets this project's defaults; the geometry lives in the shared [`lib/tube_rack.py`](../../lib/tube_rack.py), used by every conical-rack project, so a fix there applies to all of them.
```bash
uv run cad/rack.py                                  # SVG + 3D model
uv run cad/rack.py --no-model                       # SVG only (skips the 3D export)
uv run cad/rack.py --thickness 2.85 --kerf 0.18     # after measuring
uv run cad/rack.py --thickness 6 --latch-len 28     # 1/4" / 6 mm sheet (see below)
uv run cad/rack.py --rows 5 --cols 10               # bigger grid (50 tubes; check it fits your laser bed)
uv run cad/rack.py --help                           # tube diameter, pitch, heights, latches, ...
```
Grid size sets the sheet size: each extra column adds 25 mm to the width, and each extra row adds about 50 mm to
the sheet height (25 mm on each plate). The script prints the sheet size.

## Cutting
- SVG units are mm. Import at 100% scale and check that the sheet measures 472 x 234 mm (fits the 20 x 12 in bed).
- Kerf is set to **0.2 mm**, measured on the lab laser in 3 mm acrylic on 2026-11-12. The SVG is already
  compensated, so leave the laser software's kerf offset at 0.
- Everything is red `#FF0000` cut lines; there is no engraving. (With `--labels`, the A-D / 1-8 labels are blue
  `#0000FF` engrave, as SVG text; convert them to paths if needed.)
- Use cast acrylic, and leave the protective film on while cutting.
- **Measure** the sheet thickness and pass `--thickness`, then do a fit test: cut one end panel and the base
  plate first and check that a latched tab clicks in. If it's too tight, raise `--fit` by 0.05.

## Thicker sheet (1/4" / 6 mm)
`--thickness` takes mm or inches (`6`, `5.8mm`, `1/4in`). Sheet sold as 1/4" acrylic is often 5.6-6.0 mm, not
6.35, so measure it. At 6 mm the rack grows to 225 x 106 x 78 mm (sheet 338 x 219 mm) and the 3D check is clean.
Use `--latch-len 28` with it: the default 24 mm beams click in at ~10 N each at 6 mm (vs ~4 N at 3 mm), while
28 mm beams take ~6 N at 0.54% strain. 28 mm is the longest that fits; at 30 the base and top beams collide.
Thick acrylic cuts with a slight taper and wider kerf, so measure kerf on a test cut and do the latch fit test.

## Side braces
The first cut (no braces) was floppy: it swayed along its length. The plates hold the end panels only by 3 mm tabs
in slots, so each joint acts as a hinge, and the end panels can lean over together like a parallelogram.
The two side braces fix this. Three tabs on each long edge of both plates pass through each brace, so the top
plate, base plate and braces make a stiff box. Each brace also has an end tab that locks into each end panel.
The X in each brace keeps the wall stiff while leaving windows to see and reach the tubes.

`--no-braces` gives the old 4-part rack. `--brace-w` sets the width of the rails and diagonals (default 8 mm).
The braces make the rack 14 mm wider: the end panels grow to hold the brace slots.

## Snap latches
Same mechanism as the 50 ml racks: a 24 x 3 mm spring beam cut into the end panel springs into a notch
behind each chamfered tab head. It bends ~0.67% while clicking in (acrylic cracks around 2%) and takes ~4 N.
**Release:** lever the beam tip away from the tab with a pick in the gap past its tip.

## Assembly
1. Lay one side brace flat. Stand the base and top plates on edge in it, with their long-edge tabs in its slots and
   the same face of each plate up.
2. Lay the second side brace on top, onto the plates' other long-edge tabs.
3. Press one end panel onto one end, so that the plate tabs and both brace end tabs go into its slots, until both
   latches click. Repeat with the second end panel. The end panels lock the braces in place.
3. Don't clean with ethanol or IPA: laser-cut acrylic edges craze. Use soap and water.

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
| 2026-11 | Whole rack, no braces | 3 mm acrylic, default kerf/fit | Assembled, but floppy: swayed along its length. Added the side braces. |
