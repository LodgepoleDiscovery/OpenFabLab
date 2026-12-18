# E-Gel-style Agarose Cassette (cast upright)

A laser-cut acrylic agarose gel cassette in the spirit of the Thermo E-Gel. It is a **sealed cassette with no buffer
reservoirs**. The gel is **cast standing upright** and **run lying flat**, staying between a front and a back plate
the whole time. At each end, a strip of foam soaked in TAE sits on a foil-tape electrode and carries the current into
the gel: copper tape is the cathode (`-`, well end) and aluminium tape is the anode (`+`). The tapes leave the
cassette through sealed recesses under the frame and fold over the ends onto contact pads for the clips.

![assembly](images/assembly.png)
![cut layout](images/cut-layout.png)

| Part | Qty | Sheet | What it does |
|------|-----|-------|--------------|
| Back plate | 1 | 3 mm | Engraved outlines show where each tape goes. Raster-engraved recesses (black) let the tape tails pass flat under the frame |
| Spacer frame | 1 | 3 mm | Sets the gel thickness (3 mm). Has a foam pocket inside each end bar, and is open along the top between the pockets for pouring |
| Top cap | 1 | 3 mm | Slides into the pour gap after the gel sets, sealing the top edge |
| Front plate, analytical: 8-well / 4-well | 1 + 1 | 3 mm | One row of comb slots, two P1000 ports, two contact pads, `-`/`+`, dotted fill line |
| Front plate, preparative: 8-well / 4-well, prep 15 / prep 20 | 2 + 2 | 3 mm | Same, plus a second row of elution-well slots 15 or 20 mm downstream |
| Elution comb, E8 / E4 | 1 + 1 | 3 mm | Forms the elution wells; fits both gap sizes |
| Port test strip | 1 | 3 mm | Holes from 1.6 to 4.0 mm in 0.2 mm steps; find the one a P1000 tip seals in |
| Foot | 2 | 3 mm | Hold the cassette upright for casting |
| Comb, 8-well / 4-well | 1 + 1 | 3 mm | Teeth go through the front plate's slots into the gel; tooth length follows the gel thickness |
| Foam strip | 2 per gel | (knife) | 8 x 89 mm, 1-2 mm thicker than the gel, squeezed to fit; green in the model |
| Copper / aluminium tape | 1 + 1 per gel | | Pocket floor (8 x 89 mm) plus a 6 mm tail, about 30 mm long |

## Wells
Both front plates use the same lane span, with a 2.8 mm ladder well on each side (the E-Gel marker well size) and a
3 mm gap between all wells.

| Plate | Sample wells | Pitch | Loading |
|-------|--------------|-------|---------|
| 8-well | 8 x 6 mm | 9 mm | one multichannel tip per well |
| 4-well | 4 x 15 mm | 18 mm | two multichannel tips per well, same span as the 8-well |

All wells, sample and elution, are 3 mm along the run: the comb sheet's thickness (`--comb-t`, default = the main
sheet). In the default 3 mm gel the sample wells are 2 mm deep: 36 uL (6 mm wells) or 90 uL (15 mm wells).

**Preparative plates (Pippin-style elution):** a second row of wells sits in each sample lane, but not in the ladder
lanes, 15 mm (`prep 15`) or 20 mm (`prep 20`) downstream of the sample wells, measured gel edge to gel edge. Elution
wells are the same size as that plate's sample wells, but 0.5 mm deeper (2.5 mm in a 3 mm gel) so the band can't pass
underneath. Fill them with buffer before
the run. Watch the ladder: when the target size reaches the elution row, stop and pipette the well out. Unlike a
Pippin, nothing stops DNA from carrying on out of the far side of the well, so collect promptly or pause the run.
More gaps: `--elution-gaps 10 15 20 25`. The gel is 70 x 89 x 3 mm (18.7 mL), with 62 mm of
run past the wells. The cassette is 110 x 113 x 9 mm. Each saturated foam strip holds about 2 mL of buffer.

## Clamping: binder clips
The default (`--clamp clips`) clamps the stack with binder clips, which press right over the 12 mm frame bars. Two
alignment pins through diagonal corners keep the layers lined up: 3.2 mm holes for M3 nylon screws or 1/8 in
dowels.
- **Use the engraved zones.** Each front plate has a thin engraved box along each edge marking where clips go: one
  on the bottom (between the comb spines and the end), one on each end above the contact pad, and one on top over
  the cap after casting. The feet sit at the very ends so the bottom edge is free.
- **Keep steel clips off the tape and pads.** A clip touching a tape tail or contact pad becomes live at run
  voltage. The end zones stop well clear of the pads and the P1000 tips. Plastic-coated clips, or a wrap of
  electrical tape on the jaws, add margin.
- **Sizes:** zones are 46 mm (bottom), 43 mm (ends) and 60 mm (top), so 32 mm (1-1/4 in) medium clips fit
  everywhere. Their ~13 mm capacity suits the 9 mm stack. The script prints the zones and the capacity needed.
- **Screws instead:** `--clamp screws` brings back the 11 M4 nylon screws.

## Electrodes: how the tape gets out and stays sealed
```
 end view of the - end, cut through the tape tail (running position, front plate up)

        clip ─►┌──────────── contact pad (engraved) on the front plate
     tape fold │ ═══════════════════════════  front plate
       (up the │ ███ end bar ███ │ foam │ gel   spacer frame
     cassette  │▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄       tape: in a ~0.1 mm recess under the end bar, then across the pocket floor
       end)    └═══════════════════════════  back plate
```
- The tape's own adhesive seals its underside to the back plate. The frame's end bar clamps down on its top.
- The leak path is along the tape's edges, where the frame would otherwise bridge a 0.07-0.1 mm step. The recess is
  raster-engraved just 0.2 mm wider than the tape, so the tape sits flush. Tune the engrave power until the recess
  is about as deep as your tape is thick, and cut the tape to the recess width.
- Smear silicone (vacuum) grease over the tail before clamping, so the bar seals onto it. The leak path is then the
  full 12 mm bar width of greased, clamped acrylic.
- The tail then wraps up the cassette's end onto the engraved pad on the front plate. Both clips go on top, as on
  an E-Gel, and a lid or base could later make contact there.

Other options if the recess leaks:
- **Gasket:** a 0.5 mm silicone sheet strip under the end bar (cut by knife), with the tape running under it. It
  seals best, but the gel thickness changes slightly.
- **Through the back plate:** a narrow slot in the back plate under the pocket, with the tape fed through and the
  slot potted with epoxy from outside. That suits a permanent electrode, but not tape you replace every gel.

### Electrode materials
- **Copper cathode:** good. The cathode only produces hydrogen, and the metal is protected while current flows.
- **Aluminium anode:** it will corrode. An aluminium anode doesn't make much oxygen; instead the metal oxidises
  into the gel. Fresh tape every run is fine. The risk is passivation: aluminium can grow an insulating oxide film,
  which is how electrolytic capacitors are made, and borate buffers favour it. If the current drops off steeply
  partway through a run, switch the anode to graphite foil tape or stainless shim. The E-Gel patent uses stainless
  steel rods.
- **Gas and electrolyte: P1000 ports.** Each foam pocket has a hole in the front plate that a P1000 tip seals into.
  Before casting, use it to wet the foam with TAE, then tape it over while you pour. For the run, peel the tape and
  seat a cut-off or empty P1000 tip in each port. Gas bubbles up and out through the tip, and the tip doubles as a
  small extra buffer reservoir you can top up mid-run. The E-Gel patent also has gas spaces with vent holes that are
  opened before running.
- **Port size:** tips taper differently by brand, so the port is a parameter (`--port-d`, default 2.4 mm). Cut the
  port test strip first, from the same sheet. Push your tips into its holes, pick the hole that seals with the tip
  seated firmly and not poking more than ~3 mm through, and regenerate with that `--port-d`.

## Casting
1. Stick the tapes on the back plate over the engraved outlines: copper at the `-` end, aluminium at `+`. Lay the
   tails in the recesses and run them past the end. Grease the tails.
2. Lay a foam strip on each pocket's tape. Fit the frame and front plate on the two alignment pins, then clip the
   bottom and both ends in their engraved zones. Leave the top clip off for now. Fold the tails up over the ends
   onto the contact pads, clear of the clips.
3. Stand the cassette in the two feet. Pipette TAE through the P1000 ports until the foam is saturated but not
   running, then tape over both ports.
4. Push the comb through the front plate slots until its spine sits on the plate. On a prep plate, also push the
   elution comb into the second row.
5. Pour agarose (~60 C) into the open top between the foam strips, up to the dotted fill line, and let it set.
6. Pull the comb(s) straight out. Slide the top cap into the pour gap, trimming it if the meniscus sits high, and
   add the top clip.
7. Lay it flat, front plate up. Peel the tape off the ports and seat a P1000 tip in each. Fill the elution wells
   with buffer on a prep plate. Load the wells, with ladder in the two narrow side wells, and clip the leads onto
   the pads.

## Ion exchange: what the E-Gel does that this doesn't (yet)
In a normal gel tank, hundreds of mL of buffer absorb what the electrodes produce. Water splitting makes H+ at the
anode and OH- at the cathode. With only ~2 mL in a foam strip, the anode end turns acidic, the cathode end turns
basic, and the Tris and acetate ions that carry the current get used up. Bands smear and the current falls.

The E-Gel's answer is the subject of the original patent ([US 5,582,702](https://patents.google.com/patent/US5582702A/en),
Ethrog Biotechnology, now Life Technologies), and the E-Gel Technical Guide describes the same thing. Two ion
exchange matrices sit between the gel and the electrodes:
- At the anode, a **cation exchanger** (the patent names CM Sephadex C-25) is loaded with Tris+. It takes up the
  H+ the anode makes, and releases Tris+ into the gel in exchange.
- At the cathode, an **anion exchanger** (the patent names a weak-base resin, "WA-30") is loaded with acetate. It
  takes up the OH- and releases acetate.
- The result: pH stays near neutral at both ends, and the gel keeps receiving the Tris+ and acetate it needs to
  carry current. The patent mixes the resin particles into gel at each end. Thermo calls this the "ion generating
  system" and the "pH balancing system".

The foam pockets here could take the same idea later, as an experiment:
- Fill the anode pocket with CM-Sephadex or a weak cation-exchange resin (e.g. Amberlite IRC-50), first
  equilibrated with Tris base until saturated.
- Fill the cathode pocket with DEAE-Sephadex or a weak-base anion resin, equilibrated with acetate.
- Either set the resin in a little 1% agarose made in TAE, or pack it into the foam. That should stretch run time
  and sharpen bands well beyond what plain TAE in foam gives.

### The smell
Neither Thermo's guide nor the patent mentions an odour or a thiol, so I can't confirm a cause. BME isn't part of
any DNA gel chemistry; it's a protein reducing agent. A more likely source is the weak-base anion exchange resin:
amine resins smell, and they're often described as fishy, though some of their amine and sulfur residues come across
as "mercaptan-like". If you want to know, the SDS for your exact E-Gel product lists the hazardous components.

## Gel volume and thicker gels
The gel volume is length x width x thickness of the space between the foam strips: 70 x 89 mm at the default.

| Gel thickness | Frame | Gel volume | Foam per end |
|---------------|-------|------------|--------------|
| 3 mm | 1 x 3 mm (current) | 18.7 mL | ~2 mL |
| 6 mm | 2 x 3 mm | 37 mL | ~4 mL |
| 9 mm | 3 x 3 mm | 56 mL | ~6.5 mL |
| 12 mm | 4 x 3 mm | 75 mL | ~8.5 mL |
| 15 mm | 5 x 3 mm | 93 mL | ~11 mL |
| 16 mm | 5 x 3 mm + two 0.5 mm gaskets | 100 mL | ~11.5 mL |

Build a thick version with `--frame-layers` and `--gasket-t`. The frames and caps are cut N times and stacked.
Gaskets are the frame's outline, laser- or knife-cut from silicone sheet, and go between the frame stack and each
plate. The well depth follows the gel automatically: the comb teeth leave a floor of a quarter of the gel thickness
(at least 1 mm). The script prints the clip capacity (or screw length) needed.
```bash
uv run cad/cassette.py --frame-layers 5 --gasket-t 0.5 --name egel-cassette-16mm   # 16 mm, ~100 mL
```
That gives a 22 mm stack, 12 mm deep sample wells (216 uL at 6 mm, 540 uL at 15 mm), 12.5 mm deep
elution wells, and ~11 mL in each 17-18 mm foam strip. Using `--name` keeps its files separate from the 3 mm set.

At the same V/cm, current and heat rise in proportion to thickness, so a 16 mm gel draws ~5x the current of the
3 mm one inside a sealed acrylic box. The foam's buffer grows in the same proportion, so run time per volt stays
about the same.

Clamping a 22 mm stack needs clips rated for about 24 mm, which means 2 in (51 mm) clips. Only the top zone (60 mm)
is long enough for those. For the thick build, use `--clamp screws` (M4 x 30), or lengthen the cassette
(`--gel-len`) to open up the end and bottom zones.

## Running: voltage and safety
- Start at about 5-8 V/cm (roughly 50-80 V across the ~9 cm between the tapes) and watch the current. Keep runs
  short, as with an E-Gel: minutes, not an hour.
- **The tapes and pads carry lethal voltage.** Use a lab electrophoresis power supply with a current limit, and
  switch it off before touching anything. A lid that covers the pads and carries the leads would be a good next part.
- **Imaging:** standard acrylic blocks UV, so image with a blue-light dye (SYBR Safe, GelGreen) on a blue
  transilluminator, through the front plate. For UV, open the cassette and image the bare gel.

## Regenerating after measuring
Once the sheets, kerf and P1000 port are measured, `cad/variants.sh` rebuilds the whole lineup in one go:
```bash
T3=2.92 T6=5.85 KERF=0.18 PORT=2.6 cad/variants.sh      # all four variants
T6=5.85 cad/variants.sh 6mm 13mm                        # only some
```
| Variant | Output name | Gel | Volume | Clamp |
|---------|-------------|-----|--------|-------|
| `3mm` | `egel-cassette` | 1 x 3 mm frame | ~19 mL | 32 mm binder clips |
| `6mm` | `egel-cassette-6mm` | 1 x 1/4 in frame | ~37 mL | 41 mm binder clips |
| `13mm` | `egel-cassette-13mm` | 2 x 1/4 in + 2 x 0.5 mm gaskets | ~81 mL | 41-51 mm binder clips |
| `18mm` | `egel-cassette-18mm` | 3 x 1/4 in | ~112 mL | M4 x 30-35 nylon screws |

Variables: `T3` = measured "3 mm" sheet (plates, combs = well length), `T6` = measured "1/4 in" sheet (thick frames
and caps), `KERF`, `PORT` = the port test strip hole that seals, `GASKET` = gasket thickness. `EXTRA=--no-model`
skips the 3D models.

## Regenerating
`cad/cassette.py` uses the shared helpers in [`lib/lasercut.py`](../../lib/lasercut.py) (cut file + 3D export).
```bash
uv run cad/cassette.py                                  # all SVGs + 3D model
uv run cad/cassette.py --thickness 2.85 --kerf 0.18     # after measuring the sheet (inches OK)
uv run cad/cassette.py --wells 8 4 2 --ladder-w 3       # add a 2-well plate; wider ladder wells
uv run cad/cassette.py --elution-gaps 10 15 20 25        # more prep plates (no gaps = analytical only)
uv run cad/cassette.py --port-d 2.8                      # after the port test strip
uv run cad/cassette.py --well-w 4.6                     # E-Gel-sized sample wells (gap between wells grows)
uv run cad/cassette.py --tape-w 10 --foam-len 12        # wider tape tails, more foam
uv run cad/cassette.py --comb-t 1.5                     # 1.5 mm wells (combs then go on their own sheet)
uv run cad/cassette.py --well-depth 8                   # set well depth instead of following the gel
uv run cad/cassette.py --help
```

## Cutting notes
- Files: `svg/egel-cassette-body.svg` (back plate, frame, cap, feet, all combs, port test; 3 mm) and one
  `svg/egel-cassette-front-<plate>.svg` per front plate, so you only cut the plates you need. A thick build adds
  `-gaskets.svg`, and `-frames.svg` / `-combs.svg` if those use a different sheet.
- Three operations: red = cut; blue = vector engrave (outlines, pads, labels, fill line); black fill = raster
  engrave. Raster only the back plate's tape recesses, as shallow as the tape is thick (~0.07-0.1 mm). Engrave
  the back plate face-up as it comes off the SVG: that face is the inside.
- The comb slots get 0.1 mm clearance (`--fit`). Check that the comb slides in snugly without rattling. If it's
  loose, regenerate with `--fit 0` or a measured `--kerf`.
- The top cap is cut from the frame's sheet, so it fills the gap exactly. Test that it slides in.
- Cut the foam with a knife. Don't laser-cut it: polyurethane foam gives off toxic fumes.
- Laser-cut acrylic crazes with ethanol, and hot agarose stresses cut edges. Annealing (~80 C for a few hours, slow
  cool) helps.

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
