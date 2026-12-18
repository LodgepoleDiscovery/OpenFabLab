# Large Kimwipe Box Holder (magnetic)

Laser-cut acrylic holder for one large box of Kimwipes, modelled on the
[Poltex LGLAB-M](https://poltex.com/products/large-laboratory-wipe-holder) that Fisher sells as
[22-000-281](https://www.fishersci.com/shop/products/large-labwipe-holder-2/22000281). Poltex's drawing gives
5.58 W x 4.12 D x 13.89 H in outside and 5.00 x 3.75 x 13.6 in inside. This version keeps the same inside size and
height: 141 W x 101 D x 353 H mm in 3 mm acrylic. The box drops in from the open top, standing on end with its
dispensing slit facing the front. Wipes are pulled out through the U-shaped front slot, which runs down to 1 in above
the floor so the last wipes are still reachable.

| Part | Qty | What it does |
|------|-----|--------------|
| Back panel | 1 | Against the wall; engraved circles mark 2 magnet spots, plus 2 keyhole slots for #8 screws |
| Front panel | 1 | U slot, 1.25 in of material each side like the reference |
| Side | 2 | Set 4 mm in from the front/back edges; 3 tabs through each |
| Bottom | 1 | Raised 4 mm; one tab into each wall |

![assembly](images/assembly.png)
![cut layout](images/cut-layout.png)

## Fit your box
Large Kimwipes boxes vary by product (34256, 34705, ...). Measure yours and set the inside size to it plus 3-5 mm,
e.g. `--box-w 122 --box-d 92`. The reference's 127 x 95 mm inside is the default.

## Mounting
- **Magnets:** the holder is ~550 g of acrylic plus ~400 g for a full box. On a wall, magnets hold by friction,
  roughly 15-25% of their listed pull. Two 1" N52 discs (~15.6 lb pull each) give only about 3x that on thick steel,
  and less on thin cabinet steel, so the script flags it. Test the wall with a fridge magnet first; biosafety cabinets
  are often barely-magnetic 304 stainless. Use `--magnets 3` or larger magnets (`--magnet-d 1.5in`), and add
  `--magnet-hole 7` to bolt stud-mount magnets through.
- **Screws:** the keyholes take #8 pan-head screws (10 mm head hole, 4.5 mm slot). `--keyholes 0` removes them.
- Glue magnets with two-part epoxy (solvent cement doesn't bond to nickel plating), all with the same pole facing out.

## Regenerating
`cad/holder.py` uses the shared helpers in [`lib/lasercut.py`](../../lib/lasercut.py) (cut file + 3D export).
```bash
uv run cad/holder.py                                  # SVG + 3D model
uv run cad/holder.py --thickness 2.85 --kerf 0.18     # after measuring (inches OK: --thickness 3/16in)
uv run cad/holder.py --box-w 122 --box-d 92           # fit a measured box
uv run cad/holder.py --slot-margin 25 --slot-sill 15  # wider / lower front slot
uv run cad/holder.py --help
```

## Cutting and assembly
- One sheet, 534 x 461 mm. SVG units are mm. Import at 100%. Red `#FF0000` is cut and blue `#0000FF` is engrave
  (magnet circles).
- The slots have 0.1 mm clearance (`--fit`) so glued joints slide together. Measure the sheet thickness first.
1. Dry-fit: bottom into the back panel and both sides, then the front over all the tabs.
2. Wick solvent cement into the joints from the inside, and hold them square until set.
3. Epoxy the magnets onto the engraved circles on the back.
4. Laser-cut acrylic edges craze with ethanol/IPA. Annealing the parts after cutting (~80 C for a few hours,
   slow cool) helps.

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
