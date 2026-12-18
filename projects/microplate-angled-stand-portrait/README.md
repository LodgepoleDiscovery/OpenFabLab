# Microplate Angled Stand, Portrait (20°)

A bench stand that holds a **flat-bottom 96-well plate at 20°, in portrait**: the plate's long side runs up the
slope, so each row (A1-A12) runs up it and column 1 or 12 is at the bottom. Seen from the side it is a triangle: a wedge whose sloped top is a flat, raised deck,
with a lip all the way round that captures the plate's skirt. The downhill lip, along one of the plate's short sides,
takes its weight.

This is the [landscape stand](../microplate-angled-stand/) with the plate turned 90°; `cad/stand.py` is that
generator with the pocket's two sides swapped. A change to the shared design belongs in both.

**Status:** designed and sliced (2026-11-10), **not yet printed**. The plate fit has not been checked.

![two 3/4 views and the side profile](images/microplate-angled-stand-portrait.png)

*Regenerate the STL and the picture with `uv run cad/stand.py`; `--angle 30` (or any other tilt) rebuilds the same
stand at that angle.*

## Geometry

| | Value | Notes |
|---|---|---|
| Plate | 127.76 x 85.48 mm | ANSI/SLAS footprint, long side up the slope |
| Pocket | 86.48 x 128.76 mm | 0.5 mm clearance a side (`CLEARANCE`) |
| Deck angle | 20° | `--angle` |
| Deck | 4 mm thick; surface 10 mm off the bench at the front edge, 56.1 mm at the back | `DECK_T`, `FRONT_ELEV` |
| Lip | 3 mm thick, 6 mm above the deck all round | `LIP_T`, `LIP_H` |
| Finger notches | 24 mm wide in each side lip, down to 1.5 mm | `NOTCH_W`, `NOTCH_FLOOR`; for lifting the plate out |
| Window | triangular, 60° sides, through the wedge, 5 mm frame | `WINDOW`, `FRAME`; saves material |
| Overall | 92.5 W x 130.1 D x 61.7 H mm | |

## Printing
Base down, no supports. The lips lean 20° from vertical and the window's sides are 60° from horizontal, so nothing
needs support. Sliced for the P2S in Generic PLA, 0.20 mm Standard, 3 walls, 15% gyroid on the textured PEI plate:
**3h57m, 120.25 g** (`gcode/microplate-angled-stand-portrait.3mf`).

## Things to check on the first print
- **Plate fit.** 0.5 mm a side assumes an accurate printer. If the plate is tight, raise `CLEARANCE` to 0.6-0.8.
- **Lids.** Some lids hang down nearly to the plate's flange; a 6 mm lip should clear them, but check, or lower
  `LIP_H`.

## Files
- `cad/stand.py` – generator (manifold3d); writes the STL and the picture
- `stl/microplate-angled-stand-portrait.stl` – print orientation, base on the bed
- `gcode/` – unsliced `.3mf` for Bambu Studio (`*.slice.json` records the exact settings)
- `images/microplate-angled-stand-portrait.png` – rendered from the STL by `cad/stand.py`

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
