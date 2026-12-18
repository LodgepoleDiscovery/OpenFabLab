# Angled Tube Holder for 16mm Culture Tubes (Arcadia, Printables 1388481)

> **Not our design.** "Angled tube holder for 16mm culture tubes" by **Ben Braverman** (Arcadia Science), published on
> Printables 2025-09-03: https://www.printables.com/model/1388481-angled-tube-holder-for-16mm-culture-tubes
> License: **CC BY 4.0**. Free to use, change and share (commercial use included) as long as the designer is credited.
> Background: Arcadia pub *How do we balance throughput and yield in protein expression?*,
> https://doi.org/10.57844/arcadia-ybvc-e6zm

An inexpensive rack that holds 16 mm culture tubes at 40 degrees in a shaking incubator. The tube rack (two rows of
holes) sits in the 40 degree base. Both print without supports.

![parts](images/angled-tube-holder-16mm.png)

| Part | STL (designer's) | Size (mm) |
|---|---|---|
| Tube rack | `tube_rack.stl` | 168 x 51 x 102 |
| 40 degree base | `40_deg_tube_rack_base.stl` | 178 x 93 x 52 |

**To print:** open `gcode/angled-tube-holder-16mm.3mf` in Bambu Studio or Bambu Handy, slice, and send it. Both parts
are on one plate: about 6 h 15 min and 226 g of PLA on the P2S.

**Settings** follow the designer's: PLA, 15 % grid infill (`0.20mm Standard @BBL P2S`, `Generic PLA @BBL P2S`, textured
PEI plate). Orientation follows the designer's screenshot (`docs/designer-print-orientation.png`): the base as supplied,
and the rack **lying on its side** (`stl/tube_rack-on-side.stl`, the same mesh rotated 90 degrees) so the hole plates
print as walls instead of 168 mm bridges.

## Files
- `stl/`: the designer's 2 STLs as downloaded, plus `tube_rack-on-side.stl` (print orientation)
- `docs/printables-1388481.pdf`: the designer's info sheet; `docs/designer-print-orientation.png`: their plate layout
- `gcode/`: unsliced `.3mf` for Bambu Studio / Handy (`*.slice.json` records the settings)
- `images/`: preview render

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
