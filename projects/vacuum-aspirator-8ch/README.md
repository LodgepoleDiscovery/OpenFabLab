# 8-Channel Vacuum Aspirator (Marco_3D_models, Printables 100192)

> **Not our design.** "8 channel vacuum aspirator" by **Marco** (Printables user Marco_3D_models), published on
> Printables 2024-05-10: https://www.printables.com/model/100192-8-channel-vacuum-aspirator
> The same design is on the NIH 3D Print Exchange (public domain, designer marcociro1970):
> https://3d.nih.gov/entries/3DPX-003200
>
> **License:** Printables lists it as **CC0 / public domain**. The extra files in the Printables download, however,
> say *"8 Channels vacuum aspirator (thingiverse.com/thing:1486294) by cyrus is licensed under CC BY 3.0"*
> (`docs/thingiverse-1486294-*.txt`). "cyrus" is very likely the same designer (Ciro is the Italian form of Cyrus), but
> to be safe we follow the stricter terms: **credit Marco / cyrus** whenever this is shared. CC BY still allows
> changes and commercial use.

An 8-channel adapter for a vacuum pump that aspirates 8 wells of a 96-well plate at once. Pipette tips push onto the
8 nozzles, and a tip plate holds them on the 9 mm well pitch. It uses no spring, just one screw. The designer says
commercial versions cost about EUR 300, and has used this one for a year.

![parts](images/vacuum-aspirator-8ch.png)

| Part (all in one STL) | Size (mm) | Notes |
|---|---|---|
| Manifold (blue) | 72 x 29 x 23 | 8 nozzles with 2.1 mm bores, 9 mm apart |
| Tip plate (orange) | 72 x 21 x 3 | 8 x 6.4 mm holes; 2.8 mm screw hole in the tab |
| Block (green) | 25 x 12 x 22 | 2.8 mm screw hole in the post |
| Hose connector (red) | 8 x 8 x 32 | 4 mm bore, 8 mm O.D. (for vacuum tubing of about 6-8 mm I.D.) |

**Hardware:** one screw "as indicated", size not given by the designer. Both screw holes are 2.8 mm, which suits an
**M3 screw self-tapping into the plastic**, about **M3 x 12-16 mm** (our estimate from the model).

**To print:** open `gcode/vacuum-aspirator-8ch.3mf` in Bambu Studio or Bambu Handy, slice, and send it. All four
parts print on one plate, upright as modelled, with no supports: about 1 h 05 min and 17 g of PLA.

**Settings** follow the designer's: PLA, 50 % infill (`0.20mm Standard @BBL P2S`, `Generic PLA @BBL P2S`, 3 walls,
textured PEI plate). For an airtight manifold, keep the 3 walls; if it leaks, raise `wall_loops` to 4.

## Files
- `stl/8_channel_vacuum_aspirator.stl`: the designer's STL as downloaded (all 4 parts)
- `docs/printables-100192.pdf`: the designer's info sheet; `docs/thingiverse-1486294-README.txt` / `-LICENSE.txt`:
  the provenance files from the Printables download (two other unrelated text files in that download were left out)
- `gcode/`: unsliced `.3mf` for Bambu Studio / Handy (`*.slice.json` records the settings)
- `images/`: preview render (part colours as in the table)

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
