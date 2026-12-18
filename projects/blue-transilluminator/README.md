# Blue-light Transilluminator + Blackout Hood

A blue-light box for running and imaging the [egel-cassette](../egel-cassette), plus a blackout hood with an amber
window for photographing the gel with an iPhone 17 Pro.

![assembly](images/assembly.png)
![cut layout](images/cut-layout.png)

## Light box (299 x 223 x 48 mm)
- **Light chamber (210 x 210 x 40 mm):** 8 rows of blue LED strip, 25 mm apart, each 200 mm long (4 of the strip's
  50 mm cut segments), 1.6 m in all; engraved guides show where to stick them. The rows run 25 mm past the stage
  window at each end so the edges stay as bright as the middle. A frosted diffuser sheet is taped under the clear top
  40 mm above the LEDs (the 2.5 mm strip barely changes that). On top, a black mask frames the 150 x 150 mm stage
  window. The cassette sits in the window, recessed 3 mm, which locates it.
- **Electronics bay (73 mm wide):**
  - The dimmer comes out of its mostly empty box. Its 16 mm potentiometer mounts in the front wall by the divider
    with its own nut (7.2 mm hole for the M7 bushing), and the knob goes back on outside, above the engraved "DIM".
  - The small dimmer PCB (21.4 mm wide) is on flying leads to the pot, so it lies flat on the base just behind it:
    pot leads toward the front, green terminal block toward the back. One M3 x 12 screw goes up through the base and the
    board's hole (the hole sits 10 mm from one long edge: put that edge toward the divider, as engraved), with two M3 nuts stacked under the board as a spacer to clear the solder joints.
  - The slim 12 V driver (160 x 30 x 20 mm with its end tabs) lies lengthwise beside the pot and PCB along the outer
    wall,
    under two 3D-printed straps (`stl/...-driver-strap.stl`, M3 into the base). Its cords are stiff, so 15 mm is
    left clear in front of it (12 V out, turning toward the dimmer) and 25 mm behind it (mains).
  - Wiring: driver 12 V out -> dimmer IN; dimmer OUT -> through the notch at the back of the divider to the strip
    rows. The dimmer knob clicks off, so it is the power switch (the driver stays live while plugged in, drawing
    almost nothing). `--switch 19.2 12.9` adds a rocker cutout in the back wall if you ever want one.
  - **Mains cord:** the driver's moulded plug won't pass through a cable gland. Instead, the cord runs straight back
    from the driver and drops into a notch in the back wall's top edge, and the top plate closes over it. A zip tie
    through the two slots in the base anchors it inside so it can't be pulled. Nothing is wired at mains voltage: the
    driver is a sealed IP67 brick with its own cord.
  - Vents run through the bay's outer wall and the mask above it.
- **Build:** walls, divider and base are glued tab-and-slot. The clear top and mask come off for service: six M3
  screws go into captive nuts in T-slots in the front and back walls.
- **Light:** the base is black, so line it under the strips with white paper or aluminium tape to throw more light
  up.

## Printed light box (alternative to the laser-cut one)
`cad/lightbox_print.py` makes the same light box as printed parts for the Bambu Lab P2S's 256 mm bed. Same
chamber, strip layout, dimmer and driver; the laser-cut blackout hood sits on its mask the same way.

![printed light box](images/printed-assembly.png)

| Part | File | Colour | Time / PLA |
|------|------|--------|-------------|
| Chamber tray, 216 x 216 x 46 mm | `stl/...-printed-chamber.stl` | black (white would be brighter; see below) | 5 h 40 min, 243 g |
| Bay tray + bay lid, 82 x 216 mm | `stl/...-printed-bay.stl`, `-bay-lid.stl` | any | 4 h 30 min, 166 g |
| Mask, 216 x 216 x 2.4 mm | `stl/...-printed-mask.stl` | **black** (inside the hood) | 1 h 30 min, 54 g |

All sliced with `0.20mm Standard @BBL P2S`, Generic PLA, 3 walls, textured PEI plate (about 11 h 40 min and 465 g
in all); everything prints as
modelled with no supports (the plate ledge is a 45 degree lip). **To print:** open the matching `.3mf` in `gcode/` in
Bambu Studio (it carries the model and settings), slice, and send it to the P2S.

- **Chamber tray:** strip guide channels (0.4 mm deep) in the floor for 8 rows of 200 mm. The clear plate rests on
  the lip with the diffuser taped under it; the mask clamps it with four M3 x 10 screws into triangular corner
  bosses. The plate is a 209.4 mm square with 16.8 mm corner chamfers to clear the bosses
  (`svg/blue-transilluminator-printed-clear.svg`; laser it, or score and snap it by hand).
- **Bay tray:** pot through the front wall; PCB on a printed post (one M3 x 6 screw threads into it, no nut
  spacer needed); the driver sits between two rails, held by two zip ties through floor slots; mains cord in a
  notch in the back wall's top edge, anchored with a zip tie; vents in the outer wall and lid; lid on four M3 x 8
  screws.
- **Joining:** three M3 x 16 bolts and nuts through the touching walls. The strip wires pass through a matching
  14 x 9 mm hole in both walls, beside the dimmer's terminal block.
- **Black chamber:** black plastic soaks up light, so line the floor (under the strips) and the inside walls with
  aluminium tape or white paper. That gets most of a white print's brightness back. If you later get white
  filament, reprint just the chamber tray.
- **PLA vs PETG:** PLA is fine here: the driver wastes only 2-3 W in a vented bay. If the driver is too hot to hold
  after an hour at full brightness, reprint the bay tray in PETG (needs `curr_bed_type: Textured PEI Plate`).
- M3 screws thread straight into 2.6 mm pilot holes; for repeated opening, use M3 heat-set inserts
  (`--pilot 4.0` for typical 4 mm inserts).
- Measure the clear plate and pass `--clear-t`, so the mask clamps it without rattling.

## Blackout hood (169 x 169 x 203 mm)
An open-bottom black box that sits on the mask around the stage, over the running gel. Notches in the side walls'
bottom edges let the cassette's leads out.

**Camera window.** The hood top has one round window, Ø62.7 mm: the smallest circle that clears both the main
camera and the LiDAR sensor beside the flash. Each one's clearance follows Apple's keep-clear cone (main 90 deg,
LiDAR 84 deg) from
[Apple's iPhone 17 Pro dimensional drawing](https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-17-pro.pdf),
measured from where the lens rings rest down through the 3 mm top, plus 1 mm. The telephoto falls inside the circle
too, so 1x, 2x and 4x all see clear. The ultra wide is only partly inside, so 0.5x shots show the window's edge. The
circle stays inside the phone's outline, so the phone covers it completely. An amber acrylic disc, 6 mm larger all
round, is glued under the window, so the camera, and your eye, sees the gel through amber.

The flash sits over the window, so **turn the flash off**, or it glares off the amber. `--window-for` picks which
features the circle must clear (main, lidar, tele, ultra-wide). Adding ultra-wide makes the circle run past the
phone's edge, which lets room light in, and the script refuses it because it hits the phone stops.

**Placing the phone:** lay it screen up, cameras down, pushed against the two stop strips. That puts the **main
(1x) camera exactly over the stage centre**. The phone hangs off the front of the hood a little, but its centre of
gravity stays over the hood.

**Framing** at the default 200 mm hood (the script prints this for any `--hood-h`):

| Lens | Sees at the gel |
|------|-----------------|
| 0.5x ultra wide | ~536 x 402 mm |
| 1x main | ~290 x 219 mm |
| 2x (main crop) | ~145 x 109 mm: the 110 x 113 mm cassette nearly fills the frame |

The hood is tall so the main camera can focus. iPhones switch to the ultra wide for close-ups, and Apple doesn't
publish the main camera's minimum focus distance, so check yours. If the main camera focuses closer, a shorter hood
(`--hood-h 150`) gives a tighter 1x shot. A phone case moves the lenses: use `--case-back` and `--case-side`.

## Measurements
Still to measure before cutting:

| What | Option | Placeholder |
|------|--------|-------------|
| Clear sheet thickness; laser kerf | `--clear-t`, `--kerf` | 3 mm; 0.15 mm |
| Phone case, if any | `--case-back`, `--case-side` | none |

Measured (now the defaults): black acrylic 2.56 mm, amber 2.8 mm; LED strip 9.5 mm wide, 2.5 mm thick, cut every
50 mm; driver 160 x 30 x 20 mm; dimmer PCB 47.5 x 21.4 mm with its screw hole 15.3 mm from the edge opposite the
green terminal block and 10 mm from one long edge; pot can 15.2 mm (16 mm pot), bushing 6.74 mm (M7, 7.2 mm hole);
mains cord 6 mm. The diffuser is about 1 mm and sits loose under the clear top, so its thickness doesn't matter.

```bash
uv run cad/lightbox.py --clear-t 2.9 --kerf 0.18          # once measured
uv run cad/lightbox.py --help
```
The bay width follows the PCB and driver sizes automatically, and the box grows if the driver plus its cord room
(`--cord-room 15 25`) needs more depth.

## Notes
- Cut the diffuser with scissors. The listing doesn't say what plastic it is, and some diffuser plastics, such as
  polycarbonate, char and give off nasty fumes under a laser.
- Blue light is hard on the eyes. Look at a running gel through the amber window or amber glasses.

## Printing
Driver straps (laser-cut box): 2 copies on a Bambu Lab P2S (0.4 nozzle), `0.20mm Standard @BBL P2S`, Generic PLA, 3 walls,
textured PEI plate; printed as modelled (arch up, flanges on the bed). About 37 min and 9 g for the pair
(`gcode/blue-transilluminator-driver-strap.3mf`).

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
