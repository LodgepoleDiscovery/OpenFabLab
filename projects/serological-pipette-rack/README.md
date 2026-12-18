# Serological Pipette Wall Rack (magnetic)

Laser-cut acrylic shelf rack for serological pipettes, modelled on the
[Heathrow HS20611](https://heathrowscientific.com/acrylic-pipette-rack/): 291 W x 88 D x 401 H mm, open front, four
compartments with shelves sloping 45 degrees down toward the back. Pipettes go in from the front and stick out of it.
Magnets glued to one side panel hold the rack to a steel wall, such as a cabinet's side wall, with the open front
facing you. The parts are tab-and-slot and glued with acrylic cement.

| Part | Qty | What it does |
|------|-----|--------------|
| Side panel | 2 | Everything tabs into them; engraved circles mark the magnet spots (use one side) |
| Back panel | 1 | Closes the back; set 5 mm in from the sides' back edges |
| Shelf | 4 | 45 degree ramps, the floor of each compartment |
| Roof | 1 | Same ramp as a shelf; the top compartment's pipettes catch under it |

![assembly](images/assembly.png)
![cut layout](images/cut-layout.png)

## How pipettes sit
A pipette is much longer than the rack is deep, so most of it sticks out the front. It lies on the ramp, tips
forward over the shelf's front edge, and its back end catches under the shelf above. With 45 degree shelves and
52 mm between them, a 9 mm (10 mL) pipette settles at about 11 degrees up from horizontal. The script prints this
angle. A shallower `--angle` makes pipettes droop, and with flat shelves they would hang about 45 degrees down.
Each compartment is ~285 mm wide, room for about 25-30 pipettes.

## Before buying magnets: check the wall
Biosafety cabinet and fume hood walls are often 304 stainless steel, which is barely magnetic. Hold a fridge magnet
on the exact spot first.

## Magnets
The full rack weighs more than the first design: ~1.2 kg of 3 mm acrylic, plus ~1.2 kg if all four compartments
hold 25 pipettes. On a vertical wall, magnets hold by friction, not their listed pull. That is roughly 15-25% of the
pull, and less on thin cabinet steel. The script prints an estimate (`--magnet-pull`, `--pipettes`, `--pipette-g`).
- Four 1" x 1/8" N52 discs ([K&J DX02-N52](https://www.kjmagnetics.com/products/grade-n52-magnets), ~15.6 lb pull)
  give about 2.3x the full load on thick steel. That isn't enough margin for thin steel.
- Better: **1.5" rubber-coated mounting magnets** (K&J RMB-B-X8). In
  [K&J's vertical tests](https://kjmagnetics.com/blog/hanging-with-rubber-mounting-magnets) one held 12.2 lb on a steel
  door and 5 lb on a fridge, and rubber won't scratch the cabinet. Regenerate with `--magnet-d 1.5in`, and add
  `--magnet-hole 7` if you'd rather bolt them through by their stud than glue them.
- There is one magnet spot per compartment, centred between the shelves, and the script checks that each clears the slots.
- Glue magnets with two-part epoxy (solvent cement doesn't bond to nickel plating), all with the same pole facing out.

## Regenerating
`cad/rack.py` uses the shared helpers in [`lib/lasercut.py`](../../lib/lasercut.py) (cut file + 3D export).
```bash
uv run cad/rack.py                                  # 2 SVG sheets + 3D model
uv run cad/rack.py --one-sheet                      # everything on one SVG
uv run cad/rack.py --thickness 2.85 --kerf 0.18     # after measuring (inches OK: --thickness 1/4in)
uv run cad/rack.py --angle 40 --compartments 5      # prints the new pipette resting angle
uv run cad/rack.py --width 350 --height 450         # other sizes
uv run cad/rack.py --help
```

## Cutting and assembly
- Two sheets: back + sides (479 x 403 mm) and the five shelves (293 x 571 mm). The 401 mm back panel and sides set
  the minimum bed size; if your laser is smaller, the height has to shrink (`--height`).
- SVG units are mm. Import at 100%. Red `#FF0000` is cut and blue `#0000FF` is engrave (magnet circles).
- The slots have 0.1 mm clearance (`--fit`) so glued joints slide together. Measure the sheet thickness first.
1. Dry-fit: put the shelves, roof and back panel into one side panel, then add the other side.
2. Wick solvent cement into the joints from the inside, and hold them square until set.
3. Epoxy the magnets onto the engraved circles of the side panel that goes against the wall.
4. Laser-cut acrylic edges craze with ethanol/IPA, which matters in a biosafety cabinet. Annealing the parts after
   cutting (~80 C for a few hours, slow cool) helps; otherwise wipe it down with something other than alcohol.

The reference uses white shelves for contrast. Cutting the shelf sheet from white acrylic does the same here.

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
