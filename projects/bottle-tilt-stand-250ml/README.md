# Tilted Stand for a 250 ml GL45 Bottle

A bench stand that holds a 250 ml GL45 media bottle **tilted 20°**, so one corner of the bottle's bottom (the heel)
is the lowest point inside. A buffer inlet (tubing or an inlet filter through a GL45 tubing cap such as
[`gl45-tubing-caps`](../gl45-tubing-caps/)) slides down the sloping floor into that corner. The last of the liquid
pools around it there, so the pump can draw the bottle nearly empty without pulling in air.

![stand: two views, and a section with the bottle in blue](images/bottle-tilt-stand-250ml.png)

## Where the geometry comes from

| | Value | Source |
|---|---|---|
| Bottle | **70.27 mm** across, **139 mm** tall (bottom to the top of the neck) | calipers, 2026-11-17 ([photo](images/bottle-250ml.jpg), [diameter](images/bottle-250ml-diameter.jpg), [height](images/bottle-250ml-height.jpg)) |
| Cup | 71.97 mm (1.7 mm clearance: glass bottles vary by about a millimetre), 5 mm wall, 4 mm floor under the heel | |
| Tilt | **20°** from vertical | an inlet filter has to slide down wet glass (needs more than ~17°), and a steeper tilt makes a deeper corner pool |
| Cup height | level top, 64 mm above the bench: the downhill wall stands 60 mm above the heel, the uphill side 35 mm above the bottle's bottom edge | the bottle leans on the tall downhill wall and lifts straight out |
| Window | 16 mm wide in the downhill wall, from just above the base up to ~47 mm, with a pointed top | lets you see the inlet in the corner and the last of the liquid; the point prints without a bridge |
| Side windows | 16 mm wide in each side wall, parallel to the bottle, from 4 mm above its bottom to 6 mm under the rim (~36 mm), pointed top | watch the level and the tube from the side |
| Base | 150 x 120 x 6 mm, centred under the bottle's centre of mass | stability (below) |

## Stability: how hard a pull at the cap tips it

The tubing pulls on the cap at the top of the neck, **147 mm above the bench**. Pulling sideways there, it takes
this much to tip it over (the stand weighs 143 g; an empty 250 ml bottle and cap are about 245 g):

| Bottle | Sideways (worst) | Uphill | Downhill |
|---|---|---|---|
| empty (the end of a run, worst case) | **1.6 N** (~160 g of pull) | 1.8 N | 2.1 N |
| full, 250 ml | 2.6 N | 2.9 N | 3.5 N |

A light pull from the tubing is well under that. On a smooth bench it will slide before it tips, at roughly 1.2 N
for PLA on epoxy. If it creeps, stick 4 rubber bumper feet under the corners. A wider base (`--base 170 150`) or a
ballast pocket would raise these numbers.

## To print

Open `gcode/bottle-tilt-stand-250ml.3mf` in Bambu Studio and check that the filament is **PLA** (PETG works too) and
that the process settings still show **4 walls and 30 % gyroid infill**, then slice and print. It prints **base down,
without supports**.

> **Sliced 2026-11-17: 5 h 13 m and 142.6 g of PLA.**

## Using it

- Put the bottle in with its graduations wherever you like; push it down so it leans on the downhill wall.
- Feed the inlet through the cap until it reaches the corner by the window, plus a little slack so it lies on the
  floor.
- The bottle lifts straight out for refilling; leave the cap on.

## Files
- `cad/stand.py`: the generator (`uv run cad/stand.py --help`). `--tilt`, `--depth`, `--base` and the bottle size
  are options.
- `cad/bottle-tilt-stand-250ml.step`, `stl/bottle-tilt-stand-250ml.stl`: the stand, base down.
- `gcode/`: the unsliced `.3mf` for Bambu Studio / Handy. `*.slice.json` records the settings.
- `images/`: the preview and section, and photos of the bottle with the calipers.

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
| 2026-11-17 | stand, `.3mf` | 4 walls, 30 % gyroid, PLA | sliced: **5 h 17 m, 147.7 g**, no floating regions. Not printed |
| 2026-11-17 | stand, `.3mf` | side windows added | sliced: **5 h 13 m, 142.6 g**, no floating regions. Not printed |
