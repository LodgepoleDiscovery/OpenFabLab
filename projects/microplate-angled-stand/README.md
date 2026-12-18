# Microplate Angled Stand (20°)

A bench stand that holds a **flat-bottom 96-well plate at 20°**. Seen from the side it is a triangle: a wedge whose
sloped top is a flat, raised deck, with a lip all the way round that captures the plate's skirt. The plate sits
landscape, so its short side runs up the slope and the downhill lip takes its weight.

**Status:** designed and sliced (2026-11-10), **not yet printed**. The plate fit has not been checked.

![two 3/4 views and the side profile](images/microplate-angled-stand.png)

*Regenerate the STL and the picture with `uv run cad/stand.py`; `--angle 30` (or any other tilt) rebuilds the same
stand at that angle.*

## Geometry

| | Value | Notes |
|---|---|---|
| Plate | 127.76 x 85.48 mm | ANSI/SLAS footprint, long side across the stand |
| Pocket | 128.76 x 86.48 mm | 0.5 mm clearance a side (`CLEARANCE`) |
| Deck angle | 20° | `--angle` |
| Deck | 4 mm thick; surface 10 mm off the bench at the front edge, 41.6 mm at the back | `DECK_T`, `FRONT_ELEV` |
| Lip | 3 mm thick, 6 mm above the deck all round | `LIP_T`, `LIP_H` |
| Finger notches | 24 mm wide in each side lip, down to 1.5 mm | `NOTCH_W`, `NOTCH_FLOOR`; for lifting the plate out |
| Window | triangular, 60° sides, through the wedge, 5 mm frame | `WINDOW`, `FRAME`; saves material |
| Overall | 134.8 W x 90.3 D x 47.3 H mm | |

## Printing
Base down, no supports. The lips lean 20° from vertical and the window's sides are 60° from horizontal, so nothing
needs support. Sliced for the P2S in Generic PLA, 0.20 mm Standard, 3 walls, 15% gyroid on the textured PEI plate:
**3h23m, 105.81 g** (`gcode/microplate-angled-stand.3mf`).

## Things to check on the first print
- **Plate fit.** 0.5 mm a side assumes an accurate printer. If the plate is tight, raise `CLEARANCE` to 0.6-0.8.
- **Lids.** Some lids hang down nearly to the plate's flange; a 6 mm lip should clear them, but check, or lower
  `LIP_H`.

## Files
- `cad/stand.py` – generator (manifold3d); writes the STL and the picture
- `stl/microplate-angled-stand.stl` – print orientation, base on the bed
- `gcode/` – unsliced `.3mf` for Bambu Studio (`*.slice.json` records the exact settings)
- `images/microplate-angled-stand.png` – rendered from the STL by `cad/stand.py`

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
