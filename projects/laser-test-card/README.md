# Laser Test Card (power / speed / kerf)

A 130 x 100 mm card with twelve 20 mm circles. Cut each circle with different settings to find out which ones
cut cleanly through a sheet, and measure the hole and its disc to get the **kerf** for those settings. Every
laser-cut generator in this repo takes `--kerf` (and usually `--thickness`), so one measured card recalibrates all
of them.

![test card](images/laser-test-card.png)

## Layers
Each test circle has its own colour, so the laser software puts it on its own layer (LightBurn) or step
(Glowforge and others), and you can give each circle its own speed, power and passes.

| Colour | What | Setting |
|--------|------|---------|
| Blue `#0000FF` | Engraved numbers, on each disc and beside each hole | Light engrave or score |
| 12 colours (`cad/card.py` prints them) | Test circles 1-12 | **The settings under test** |
| Red `#FF0000` | Card outline | A setting you know cuts through. Cut it **last** |

Order: engrave first, then circles, then the outline. If the outline cuts first, the card can shift and the
circles come out off-round.

### RetinaEngrave3D (Full Spectrum lasers)
RetinaEngrave3D has only seven fixed vector layers (Black, Red, Green, Blue, Magenta, Cyan, Yellow), so the
12-colour card above won't map onto it. Use `svg/laser-test-card-retina.svg` instead (`python3 cad/card.py --target
retina`): a 160 x 40 mm card with five circles.

| Colour | What | RetinaEngrave setting |
|--------|------|-----------------------|
| Black fill | Engraved numbers | Raster pass (Raster Power / Speed) |
| Green, Yellow, Cyan, Magenta, Blue | Test circles 1-5 | One vector layer each: **the settings under test** |
| Red | Card outline | A setting that cuts through, **in a separate second pass** (see below) |

- Run it in **Raster then Vector** mode so the numbers engrave before anything is cut.
- Lines are 0.0254 mm (0.001 in) hairlines, which RetinaEngrave cuts as vector. Filled shapes are engraved as raster.
- For more than five settings, cut it in rounds: `--start 6` numbers the next card 6-10, `--start 11` gives 11-15.
- **Don't rely on the Order column.** On the lab's RetinaEngrave3D 4.430 it doesn't reliably set the cut
  sequence: one run cut the outline first, another cut it second to last. So cut the card in two passes:
  1. Set Red power to 0 and run everything else.
  2. Set every layer except Red to power 0 and run again to cut the card free.
- Check that each circle lands on its own row in the Vector Layers table after import before cutting.

## Calibrating in rounds
Kerf depends on the cut settings. A slow cut (long dwell) melts more edge and widens the kerf, so settle the
cut first and measure the kerf for that setting only. Do it once for each material thickness.
1. **Bracket:** spread power and speed widely across the 12 circles. Find which ones cut through cleanly.
2. **Narrow:** repeat with finer steps around the best ones. Vary one thing at a time where you can, and note
   the edge quality (clear or frosted, melt bead, flare on the exit side).
3. **Pick** the cut setting for that thickness.
4. **Kerf:** cut all 12 circles at that one setting. Average the 12 kerf values and check the spread. Only
   then do the designs get regenerated with `--kerf` (and the measured `--thickness`).

Record each round in the cut log below: date, material, thickness and the settings grid.

## Suggested test plan
Speeds and powers depend on the laser and material. Start from the maker's suggested setting for 3 mm cast
acrylic, then bracket it:
- Columns (circles 1-4, 5-8, 9-12): four speeds, from slower to faster than the suggestion.
- Rows: three powers (e.g. 80%, 90%, 100%).

Leave the film on, as you would for a real cut.

## Measuring
1. **Thickness:** measure the card with calipers in a few places. Note the average.
2. For each circle that **cut through cleanly** (the disc fell out or pushed out with a finger):
   - **Hole Ø**: inside jaws. Measure across and at 90° (X and Y), because many lasers cut slightly oval.
     The cut tapers (wider where the beam goes in), so measure from both faces and record the **smaller**
     reading: that's the tightest point, which is what a tab has to pass.
   - **Disc Ø**: outside jaws, same two directions. The jaws naturally stop at the disc's **widest** point,
     which is the one that matters for fit.
3. Then **kerf = (hole Ø − disc Ø) / 2**, using the X/Y averages. That is the full width of the cut. Each edge
   ends up half of it (kerf/2) away from the drawn line: the hole grows by kerf/2 per side and the disc
   shrinks by kerf/2 per side. The generators take the full kerf and apply kerf/2 to each edge (outlines grow,
   holes shrink). The average of the hole and the disc should come out at 20.00 mm; if it doesn't, the file
   wasn't imported at 100% scale.
4. Optional: the hole's larger reading minus its smaller one shows how much the cut tapers.

The SVGs from the generators are already kerf-compensated, so leave any kerf offset setting in the laser
software at 0 for them, or the kerf gets taken off twice.

The card itself is a check too: its outside size should be 130 + kerf by 100 + kerf (with the outline's setting).

## Results
Fill this in (or just send the numbers) and the generators get re-run with the measured `--kerf` and
`--thickness`.

Material: ______  Thickness (measured): ______ mm  Laser: ______

| # | Speed | Power | Passes | Cut through? | Hole Ø X / Y | Disc Ø X / Y | Kerf | Edge / notes |
|---|-------|-------|--------|--------------|--------------|--------------|------|--------------|
| 1 | | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
| 5 | | | | | | | | |
| 6 | | | | | | | | |
| 7 | | | | | | | | |
| 8 | | | | | | | | |
| 9 | | | | | | | | |
| 10 | | | | | | | | |
| 11 | | | | | | | | |
| 12 | | | | | | | | |

### RetinaEngrave round 1 (2026-11-12)
Material: 3 mm cast acrylic  Laser: Full Spectrum Hobby 20x12 (RetinaEngrave3D 4.430). All circles at 75% power
and 1 pass; speed is RetinaEngrave's speed %. Single caliper readings.

| # | Layer | Speed | Power | Cut through? | Hole Ø | Disc Ø | Kerf |
|---|-------|-------|-------|--------------|--------|--------|------|
| 1 | Green | 20% | 75% | Yes | 20.18 | 19.72 | 0.23 |
| 2 | Yellow | 25% | 75% | Yes | 20.14 | 19.69 | 0.225 |
| 3 | Cyan | 30% | 75% | Yes | 20.12 | 19.72 ±0.1 (a bit oval) | **0.20** |
| 4 | Magenta | 35% | 75% | Yes | 20.14 | 19.80 ±0.1 (a bit oval) | 0.17 |
| 5 | Blue | 40% | 75% | **No** | | | |

**Chosen cut setting: 30% speed, 75% power, 1 pass: kerf 0.20 mm.** 35% also cuts through, but it's only
one step from failing (40%), so 30% leaves margin. The ovality on #3 and #4 is most likely the bed's ridges
(high and low spots) and the calipers slightly squeezing the edge, not the motion system. The hole and disc
average about 19.93 mm instead of 20.00, so the import scale may be very slightly under 100%. Recheck it
with a larger part.

## Regenerating
```bash
python3 cad/card.py                     # 3 x 4 = 12 circles of 20 mm (no dependencies)
python3 cad/card.py --rows 2 --cols 3   # fewer tests
python3 cad/card.py --d 25.4            # 1 in circles
python3 cad/card.py --target retina     # RetinaEngrave3D: 5 circles, 7-layer palette
python3 cad/card.py --target retina --start 6   # RetinaEngrave round 2, numbered 6-10
```
The SVG is **not** kerf-compensated on purpose: each circle is exactly 20 mm along the centre of the cut line.

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
| 2026-11-12 | Retina card, circles 1-5 | 20-40% speed @ 75% power; outline 25% / 80% | 1-4 cut through, 5 didn't. Kerf 0.20 mm at 30/75. First attempt jogged mid-cut (loose carriage wheels, air hose snag), fixed and recut |
