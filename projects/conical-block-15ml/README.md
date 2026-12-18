# 15ml Conical Tube Block (3x4, 3x6, 4x4, printed)

> The 15 ml sibling of [`conical-block-50ml`](../conical-block-50ml/): same footprints, same 39 mm height, same
> generator (`lib/tube_block.py`).

Solid 3D-printed blocks for 15 ml conical (Falcon-style) tubes. Each is the same size as one of the 50 ml blocks:

| Block | Tubes | Size (mm) | Same footprint as | Print (P2S, PLA) |
|---|---|---|---|---|
| 1 x 1 (fit test) | 1 | 29 x 29 x 39 | | 48 min, 16 g |
| 3 x 4 | 12 | 117 x 79 x 39 | 50 ml 2 x 3 | 5 h 30 min, 139 g |
| 3 x 6 | 18 | 155 x 79 x 39 | 50 ml 2 x 4 | 7 h 20 min, 185 g |
| 4 x 4 | 16 | 117 x 117 x 39 | 50 ml 3 x 3 | 7 h 45 min, 197 g |
| all three on one plate | 46 | | | 20 h 10 min, 520 g |

**Tube dimensions** come from Corning's drawing for the Falcon 15 mL PP tube ([LSR00039 rev 9](https://pdf.dutscher.com/doc/352096/352096_FTen.pdf),
cat. 352096/352097), not from a measured tube:

| | |
|---|---|
| Length | 118.8 mm, 120.75 mm with cap |
| O.D. | 17.37 mm at the top, **tapering to 15.75 mm** where the cone starts |
| Cone | 22.48 mm tall, 3.18 mm spherical tip; stated 26.92 degrees, but see below |
| Cap O.D. | 22.98 mm |

The "17 mm" O.D. in catalogues is the top of the tube. Down where the block holds it, the tube is only about 16 mm,
so each bore follows the taper with 0.5 mm clearance per side: 16.75 mm at the cone, 16.95 mm at the top.

**The cone seat matches the tube's whole cone.** The drawing's numbers don't agree with each other. A cone from the
15.75 mm ring, 22.48 mm up, that runs tangent into the 3.18 mm tip sphere is **33.1 degrees** included, not the stated
26.92. The first version used 26.92 degrees, so it was wider than the tube near the bottom. The tube rested only on
the ring at the top of the cone and leaned until its tip touched. The seat now follows the tube's own profile: the
33.1 degree cone, with the tip resting on the floor in a matching round seat. The whole cone carries the tube, so it
stands straight. The seat cone runs straight into the bore wall at one corner, with no ledge (see the section).

The block is 39 mm tall like the 50 ml ones, so the cone takes most of the depth and there is about 12 mm of straight
sidewall above it. The long, narrow 15 ml cone already steadies the tube, and about 86 mm of each tube stands
clear. If tubes still tip, add sidewall: `uv run cad/block.py --height 45`. Caps are 23 mm on a 25 mm pitch.

![blocks](images/conical-block-15ml.png)

![section: block in black, Falcon drawing in red](images/conical-block-15ml-section.png)

**To print:** start with `gcode/conical-block-15ml-1x1.3mf`. It takes under an hour; check that a tube drops in,
stands straight and doesn't wobble. Then print `-3x4`, `-3x6`, `-4x4`, or `-all` for all three on one plate. Open
each in Bambu Studio and check the filament is PLA and the plate is Textured PEI. No supports are needed.

**Other brands** (Greiner, Corning 430790, generic) are also about 17 x 120 mm but may have different cones. If one
fits badly, measure it and pass `--tube-d` (O.D. at the top of the cone), `--cone-h`, `--tip-d`, and `--taper`.

## Files
- `cad/block.py`: this project's settings for the shared generator `lib/tube_block.py`; `cad/*.step` holds the models
- `stl/conical-block-15ml-1x1.stl` (fit test), `-3x4.stl`, `-3x6.stl`, `-4x4.stl`: print-ready meshes
- `gcode/`: a sliced `.3mf` per print for Bambu Studio / Handy (`*.slice.json` records the settings)
- `images/`: preview render and cross-section

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
| 2026-10-22 | 3x4 etc. (26.92 degree seat) | 0.20 Standard, PLA, 4 walls, 20 % gyroid | Tube held only at the top of the cone, leaned onto its tip; ledge between the cone and bore wall. Seat changed to the tube's 33.1 degree cone and tip, and the cone now runs straight into the bore wall |
