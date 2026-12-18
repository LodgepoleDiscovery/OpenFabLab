# Blue-light Transilluminator + Blackout Hood

A blue-light box for running and imaging the [egel-cassette](../egel-cassette) and [egel-tray](../egel-tray), plus a
blackout hood with an amber window for photographing the gel with an iPhone 17 Pro.

**Current design: the slim light box (24 mm tall) with hood v2** (5.5 in tall, cut-outs for the egel-tray's banana
plugs, amber filter holder). The original 48 mm box, its printed alternative and the 203 mm hood (v1) are kept further
down for reference.

![slim light box with hood v2](images/slim-assembly.png)
![slim light box](images/slim-box.png)
![slim cut sheets](images/slim-cut-layout.png)

3D model: `cad/blue-transilluminator-slim.step`, `stl/blue-transilluminator-slim-assembly.stl`,
`images/blue-transilluminator-slim.glb` (made by `cad/lightbox_slim.py`; needs build123d).

## Slim light box (259 x 218 x 24 mm), current
`cad/lightbox_slim.py` is a low-profile version, like the miniPCR blueBox: half the height of the original box (v1, below). It has
a square LED field under a square blue acrylic diffuser, set flush into the lid, with the dimmer in a narrow bay to
one side.

- **Why it can be thin:** for the LEDs' light cones to blend evenly, the gap from LEDs to diffuser has to be about
  the LED spacing. The original box (v1, below) has 25 mm rows and a 40 mm chamber. Here the rows are 16.7 mm apart, the same as the
  LEDs along the strip (3 per 50 mm), so the LEDs make a square grid and a 16.5 mm gap is enough.
- **LEDs:** 12 rows of 200 mm (4 segments) make a 200 x 200 mm square field: 2.4 m and 144 LEDs of the 10 x 2 mm
  strip. Each row's clip-on connector (11.56 x 11.5 x 6.6 mm) sits at its left end, in an engraved box that straddles
  the strip's end, since the strip only goes half way in. Its red and black 22 AWG leads come out the other side,
  and 10 mm is left clear there (`--wire-room`) to bend into a bus that wires the rows in parallel. Stick
  aluminium tape on the floor and the inside of the walls to throw more light up.
- **Power:** check the strip's watts per metre. 2.4 m of a 5 W/m strip is 12 W, but a 14.4 W/m (5050) strip is
  35 W at full, over the 30 W driver: keep the dimmer below ~80%, or use a bigger driver.
- **Diffuser:** cut it from the 8 x 8 in blue acrylic (`svg/...-slim-blue.svg`): 190.5 mm (7.5 in) square, 10 mm
  corner radius. It drops into a matching hole in the lid, flush, and rests on a 3 mm lip of the ledge frame glued
  under the lid. That leaves a 184.5 mm square lit window. The ledge frame comes in 4 pieces, which also fit
  between the walls and locate the lid.
- **Driver outside:** the 20 mm thick driver brick would set the height on its own, so it stays outside as an inline
  brick. Only its 12 V lead comes in, through the back wall of the dimmer bay, and is zip-tied to the base.
- **Dimmer:** in a 25 mm bay left of the chamber, behind a divider. The pot goes through the front wall (knob
  outside, "DIM" on the lid) and the PCB lies flat behind it (one M3 screw, as before). The knob clicks off, so it is
  the switch. Wires pass to the strip bus through a notch at the back of the divider.
- **Lid:** four M3 screws into captive nuts in the front and back walls. Leave it unglued, so you can reach the
  strips.
- **Hood (2026-12-02):** 169 x 169 x **139.7 mm (5.5 in) overall**, standing on the diffuser, with **plug cut-outs**
  for the egel-tray's banana plugs and a printed **amber filter holder** on top. See *Slim hood v2* below. (It was the
  same 203 mm hood as v1 (below), with the lead notches at the bottom centre of the side walls.) Its round amber camera
  window is centred in the hood top, so it is centred over the diffuser. There's no engraved phone outline and no
  stop strips: lay the phone over the window by eye, cameras down, with the main camera and LiDAR inside the
  window.
- **Cutting:** four 16 x 12 in black sheets, plus the blue diffuser and the amber disc. Kerf is set to the measured
  0.20 mm.
  - Sheet 1: base, front and back walls, divider, left and right ledges.
  - Sheet 2: lid, left and right walls, front ledge.
  - Sheet 3: hood front and back walls, back ledge.
  - Sheet 4: hood left and right walls.
  - The hood top is nested inside the lid's diffuser hole on sheet 2, so it has to be cut before the hole. Both are
    on the Red layer, and within a layer RetinaEngrave always cuts nested shapes first, so one pass is fine.
- **Measured:** black acrylic 2.72 mm nominal (`--black-t`; the first cut assumed 2.56, and its slots were too tight); diffuser 2.78 mm nominal (`--blue-t`). Measure yours; if it's off by more than ~0.1 mm, regenerate.
  The script checks that the pot, connectors, PCB, diffuser hole, ledge and hood all fit, and says if one doesn't.
- **Heat:** the strip at full brightness puts 12-35 W into a closed box. Run an hour at full and feel the diffuser.
  If it gets more than warm, keep the dimmer lower or add vent slots.

### Slim hood v2: 5.5 in, plug cut-outs, amber holder
- **Height:** 137 mm walls + the 2.72 mm top = **5.5 in**. The main camera ends up ~144 mm above the stage. Check that
  your phone still focuses at that distance (some main cameras need ~15-20 cm and switch to the ultra-wide "macro"
  camera closer than that; the window is sized for the main camera and LiDAR, so a macro switch can vignette).
  `--hood-h` sets it.
- **Plug cut-outs:** the egel-tray's printed electrode holders put their banana plugs out of the tray's two ends, about
  57 mm to one side of centre, with the socket axis ~19 mm above the diffuser and the plugs ~13 mm across. So the
  **front and back walls** each have a **22 x 30 mm cut-out, open at the bottom, centred 57 mm off centre**: the hood
  drops straight over the plugs. The side walls have no notches now. `--plug-u` / `--plug-notch` set them.
  - The front and back walls are otherwise symmetric, so when gluing the hood, **put both cut-outs on the same side**
    (the side your plugs are on). The hood is square: turn it to line the cut-outs up with the plugs.
- **Only the walls change.** The hood top's slots don't depend on the height, so **reuse the existing hood top** and cut
  the four new walls from `svg/blue-transilluminator-slim-hood-walls.svg` (one 16 x 12 in black sheet, 336 x 285 mm).
  Sheets 3 and 4 hold the same new walls if you cut the whole box.
- **Amber holder** (`stl/blue-transilluminator-amber-holder.stl`, `cad/amber-holder.scad`): a black printed ring,
  89.4 x 4.1 mm, ~11 g. The 74.97 x 2.8 mm amber disc drops into a pocket flush with its top, and its opening matches
  the 62.97 mm window. Glue it on **top** of the hood top, lining up the two openings by eye, with epoxy, CA or
  double-sided foam tape (acrylic cement doesn't bond PLA/PETG). The phone then lies flat on the holder and disc.
  Print flat as exported, no supports. A notch in the pocket wall lets you lift the disc out.

- **Or recess the disc in the hood top itself** (2026-12-02, `svg/blue-transilluminator-slim-hood-top.svg`): the
  hood top's window is cut at the amber disc's size, **75.37 mm** (74.97 + 0.4), and a black **ledge ring** (95.37 mm
  OD, **62.97 mm ID** = the camera window) is glued under it, inside the hood, concentric. The 2.8 mm disc drops into the
  top, rests on the ledge, and sits flush with the top (within ~0.1 mm of the 2.72 mm sheet). The camera sees through
  the same 62.97 mm opening as before. Use either this or the printed holder.

![amber holder](images/amber-holder.png)

### Slim box: parts and hardware
| Part | How to recognise it |
|------|---------------------|
| Base | Large plate with engraved strip guides; the dimmer bay is the narrow end with the PCB outline |
| Front wall | Long strip with the **7.2 mm hole** (dimmer pot) near one end, and 2 T-slots in its top edge |
| Back wall | Long strip with the **5.5 mm hole** (12 V lead) near one end, and 2 T-slots |
| Left and right walls | Shorter, plain, with a tab on each end |
| Divider | Like a side wall, with a **notch in one bottom corner** (wire pass) |
| Front and back ledges | About 217 x 17 mm, notched along one edge with rounded ends |
| Left ledge | Strip about 23 x 170 mm (dimmer-bay side) |
| Right ledge | Strip about 9.6 x 170 mm |
| Lid | Plate with the rounded-square diffuser hole and 4 screw holes |
| Diffuser | Blue, 190.5 mm square |
| Hood | Top (round window, slots), front and back (slots), sides (lead notches), amber disc |

Hardware:
- **Lid:** 4 x M3 x 12 mm machine screws, plus 4 M3 hex (or square) nuts.
- **Dimmer PCB:** 1 x M3 x 12 screw and 3 M3 nuts.
- **Also:** 1 zip tie, aluminium tape, 4 rubber feet, acrylic solvent cement (thin, capillary type), a small file.

The T-shaped cutouts in the front and back walls' top edges are captive-nut pockets. A nut slides into the crossbar
(5.8 x 2.6 mm, 6-8.6 mm below the top edge) and the lid screw comes down the 3.4 mm slot into it, so the lid can
come off without threads in the acrylic.

### Slim box: assembly
1. **Dry fit the walls (no glue).**
   - Front and back walls go into the slots along the base's long edges, with the pot hole and lead hole at the
     **dimmer-bay end**. The divider slot near that end means they only fit one way round.
   - The left wall, divider and right wall each have 2 bottom tabs into the base and an end tab through a slot in
     the front and back walls. The divider's **notch goes at the back, at floor level**.
   - If a tab binds, file the slot (about 0.1 mm). Don't force it: tight slots cracked the first base and front wall.
2. **Glue the walls.** With everything seated and square, wick solvent cement into each joint from the inside. Keep
   it off the outside faces and the top edges.
3. **Captive nuts.** Drop an M3 nut into each of the 4 T-slots. You can't reach them once the lid is on.
4. **Ledge frame.**
   - Lay the lid face down. Arrange the ledges around the diffuser hole, each overlapping its edge by about 3 mm:
     front and back ledges at the front and back, the wide strip on the dimmer-bay side, the narrow strip opposite.
   - Lower the upside-down box onto the lid so the walls drop around the ledges and push them into place (they fit
     inside the walls with 0.2 mm to spare). Lift it off without moving them, wick cement under them, and check with
     the box again before it sets.
5. **Dimmer bay.**
   - Take the knob off. Put the pot through the 7.2 mm hole from inside, with its nut outside, and refit the knob.
   - The PCB lies flat on its engraved outline: M3 x 12 screw up through the base, two nuts as a spacer, board, third
     nut.
   - Feed the driver's 12 V lead through the 5.5 mm back-wall hole, zip-tie it through the two base slots, and wire
     it to the dimmer's input. The driver brick stays outside.
6. **LED strips.**
   - Cut 12 strips of 200 mm (4 segments each), only at the marked cut lines.
   - Stick each on its engraved guide, with its divider end pushed half way into a clip connector in its engraved
     box.
   - Wire every connector to a two-wire bus along the divider (**red to +, black to -** on every row). Pass the bus
     through the divider notch to the dimmer's output.
   - Line the inner walls with aluminium tape (and the bare floor between rows, if you want it brighter). Power up
     briefly and check that every row lights.
7. **Close the box.** Drop the diffuser into the lid's hole from the top, set the lid on (the ledges drop between the
   walls), and fit the 4 screws into the captive nuts, snug but not tight. Stick on the rubber feet.
8. **Hood.**
   - File the slots in the hood top and the hood front and back walls first.
   - The side walls (with the lead notches) have end tabs through the front and back walls' slots. All four walls'
     top tabs go into the hood top. Glue from the inside.
   - Glue the amber disc centred under the round window, with cement at its outer edge only: solvent fogs acrylic.
   - To use it, stand the hood on the diffuser over the gel. Lay the phone screen-up, cameras over the window, with
     the flash off.

## Original light box (v1, 299 x 223 x 48 mm)
Superseded by the slim box above; kept for reference. `cad/lightbox.py` makes it.

![v1 assembly](images/assembly.png)
![v1 cut layout](images/cut-layout.png)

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

## Printed light box (v1 alternative to the laser-cut one)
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

## Blackout hood v1 (169 x 169 x 203 mm)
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
| 2026-11-13 | Slim: blue diffuser (`-slim-blue.svg`) | 2.78 mm blue acrylic, Red 30% speed / 75% power, 1 pass, Vector Mode | Cut through cleanly. |
| 2026-11-13 | Slim: black sheet 1 (`-slim-sheet-1.svg`) | 2.56 mm black, Red 30/75; Blue guides 100% speed / 15% power. Accidentally run in Raster + Vector mode, so a 30% raster pass also went over every line | The guide engraving was too strong and punched through in a couple of places. Not recut. **Next time:** Blue guides at about 8% power (speed is already at the 100% maximum), and Vector Mode only. |
| 2026-11-15 | Slim: assembly | Sheets 1-2 cut with `--black-t 2.56` | The 2.72 mm tabs were too wide for the 2.66 mm slots, and the base's tab holes cracked. Design now 2.72 mm with 0.15 fit. Replacements for this build: `--black-t 2.56 --slot-t 2.72` (old layout, wider slots). |
| 2026-12-02 | Hood v2: 4 walls (5.5 in, plug cut-outs) + printed amber holder | `svg/blue-transilluminator-slim-hood-walls.svg`; `stl/blue-transilluminator-amber-holder.stl` | Designed, not cut |
| 2026-12-02 | Hood top (unchanged) + amber ring glued on top (75.37 ID) | 2.72 mm black, 20% / 75% | Cut; not what was wanted: the disc should sit in the top, flush |
| 2026-12-02 | Hood top with a 75.37 mm amber recess + 62.97 mm ledge ring under it | `svg/blue-transilluminator-slim-hood-top.svg`, 2.72 mm black, 20% / 75% | Loaded for cutting |
