# GL45 Screw Caps for Tubing (mpfisterer, Printables 1085336 + 1085343)

> **Not our design.** Two screw caps by **mpfisterer**, published on Printables 2024-11-24:
> - "GL45 Screw Cap for 4.6mm Tubing": https://www.printables.com/model/1085336-gl45-screw-cap-for-46mm-tubing
> - "GL45 Screw Cap for 3x 1/16" Tubing": https://www.printables.com/model/1085343-gl45-screw-cap-for-3x-116-tubing
>
> License: **CC BY 4.0** for both. Free to use, change and share (commercial use included) as long as the designer is
> credited.

Screw caps for laboratory glass bottles with a GL45 thread (standard 100 ml to 1 l media bottles). Tubing passes
through a grommet in the cap. The designer uses them to hold the buffer inlet tubing of an FPLC system.

![caps](images/gl45-tubing-caps.png)

| Cap | Tubing | STL (designer's) | Print (P2S, PLA) |
|---|---|---|---|
| 1 hole | 4.6 mm O.D. (also fits 3/16") | `gl45_screw_cap_tubing_holder_46mm.stl` | 1 h 03 min, 24 g |
| 3 holes | 1/16" O.D. | `gl45_screw_cap_tubing_holder_3x1_16.stl` | 1 h 05 min, 24 g |

Both are 58.4 mm across and 30 mm tall.

**To print:** open `gcode/gl45-cap-4.6mm.3mf` or `gcode/gl45-cap-3x1-16in.3mf` in Bambu Studio or Bambu Handy,
slice, and send it.

**Settings:** the designer gives none. These use `0.20mm Standard @BBL P2S`, `Generic PLA @BBL P2S`, 3 walls, and the
textured PEI plate. The caps print **top down**: the closed top is on the bed and the GL45 thread opens upward, so the
internal thread needs no supports. The STLs are modelled lying on their side, so `stl/*-upright.stl` are the same
meshes rotated 90 degrees.
- PLA is fine for aqueous buffers at room temperature or in a cold room. Neither PLA nor PETG survives autoclaving.
  For solvents (e.g. ethanol-rich storage solutions), PETG or PP holds up better than PLA.
- If the thread is tight on your bottles, try a finer layer height (`0.12mm Fine @BBL P2S`) or add a little
  horizontal expansion before slicing.

## Files
- `stl/`: the designer's 2 STLs as downloaded, plus `-upright` print-orientation copies
- `cad/`: the designer's Fusion 360 (`.f3d`) and STEP sources, editable under CC BY
- `docs/printables-*.pdf`: the designer's info sheets
- `gcode/`: unsliced `.3mf` per cap for Bambu Studio / Handy (`*.slice.json` records the settings)
- `images/`: preview render

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
