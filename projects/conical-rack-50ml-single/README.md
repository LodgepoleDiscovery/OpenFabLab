# 50ml Conical Tube Rack (2x5) - Single Plate

> Single-plate version of [`conical-rack-50ml`](../conical-rack-50ml/): one tube plate halfway between that
> design's middle and top plates (59 mm instead of 40 + 78 mm), and shorter end panels. Same generator; this project defaults
> to `--no-middle --top-z 59`.
>
> See also [`conical-rack-15ml`](../conical-rack-15ml/): the same single-plate design for 32 x 15 ml tubes.

Laser-cut acrylic rack for ten 50 ml conical (Falcon-style) tubes, in 2 rows (A-B) x 5 columns (1-5).
It has four tab-and-slot parts. The top and base plates **click in** with spring latches, so it needs no glue or screws.

| Part | Qty | What it does |
|------|-----|--------------|
| Top plate | 1 | 30.5 mm holes at 40 mm pitch, engraved A/B and 1-5 labels |
| Base plate | 1 | 12 mm holes that seat the conical tips |
| End panel | 2 | Slots for the plate tabs, spring latches; also the feet |

Assembled size: 216.5 x 83.5 x 72 mm (latched tab heads stick out 3.5 mm on each end). Plate undersides sit at 6 and 59 mm above the table, so about 57 mm of each tube (plus the cap) sticks up
above the top plate. The tubes are held at two points: the tip seat in the base and the top plate.

![assembly](images/assembly.png)
![cut layout](images/cut-layout.png)

## Viewing the design
| File | Open it with |
|------|--------------|
| `stl/conical-rack-50ml-single-assembly.stl` | GitHub: click the file for an interactive 3D view in the browser |
| `cad/conical-rack-50ml-single.step` | Fusion 360, FreeCAD, Onshape, or drag into https://3dviewer.net (one named solid per part) |
| `images/conical-rack-50ml-single.glb` | Any glTF viewer, e.g. https://gltf-viewer.donmccurdy.com or 3dviewer.net |
| `svg/conical-rack-50ml-single.svg` | Browser, Inkscape, LightBurn (the flat cut layout) |

These are all generated output. If you edit them in Fusion, the changes won't flow back. To change the design, change
the parameters and regenerate.

## Regenerating
`cad/rack.py` only sets this project's defaults; the geometry lives in the shared [`lib/tube_rack.py`](../../lib/tube_rack.py), used by every conical-rack project, so a fix there applies to all of them.
```bash
uv run cad/rack.py                                  # SVG + 3D model (uv installs build123d automatically)
uv run cad/rack.py --no-model                       # SVG only (skips the 3D export)
uv run cad/rack.py --thickness 2.85 --kerf 0.18     # after measuring
uv run cad/rack.py --thickness 1/4in --latch-len 28 # 1/4" sheet (inches accepted; see lib/tube_rack.py)
uv run cad/rack.py --help                           # grid size, tube diameter, pitch, heights, ...
```
Acrylic sold as "3 mm" is often 2.8-3.2 mm thick, so **measure the sheet with calipers** and pass
`--thickness`. Kerf is applied automatically: outlines grow by kerf/2, and holes and slots shrink by kerf/2.

## Cutting
- SVG units are mm. Import at 100% scale and check that the sheet measures 307 x 174 mm.
- Red `#FF0000` is cut and blue `#0000FF` is engrave (labels are SVG text; convert them to paths
  if your laser software complains).
- Cast acrylic engraves frosty white and cuts with polished edges; extruded acrylic is cheaper but engraves poorly.
- Leave the protective film on while cutting to reduce scorching.
- **Do a fit test first.** Before cutting the whole sheet, cut one end panel and the base plate, then push
  a tab into a slot. If it's too tight, raise `--fit` by 0.05; if it's loose, lower `--fit` or raise `--kerf`.
  Acrylic is brittle, so a forced press fit can crack it.

## Snap latches
Each latched tab ends in a chamfered head, with a notch behind it that sits inside the end panel. Beside each
slot, a 24 x 3 mm spring beam cut into the end panel overlaps the slot by 0.8 mm. As the panel is pressed on,
the head pushes the beam aside; once the head is through, the beam springs back into the notch and *clicks*.
The square catch face means it can't pull back out.

Why it's in the panel and not the tab: acrylic cracks at around 2% bending strain. A split, barbed tab only
has ~8 mm of length to flex and would bend ~8%, so it would snap. The 24 mm panel beam bends 0.67% with
~4 N of push. `rack.py` prints the strain for whatever settings you use and warns above 1%.
Tune it with `--latch-len`, `--latch-w`, `--latch-d`, and choose which plates latch with `--latch top,base`
(add `middle`, or `--latch ""` for plain flush tabs).

**Release:** slide a dental pick or thin blade into the small gap past the beam tip, lever the beam tip away
from the tab, and pull that end out.

## Assembly
1. Fit the base and top plates into one end panel, with the top plate's engraved labels facing up.
   Press each latched tab until it clicks; you should see the beam spring back over the notch.
2. Press the second end panel onto the other ends of all the tabs until all four latches click.
3. No glue is needed. If you glue anyway, keep solvent cement away from the spring beams.

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
