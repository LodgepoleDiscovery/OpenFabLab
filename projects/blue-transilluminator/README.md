# Blue-light Transilluminator + Blackout Hood

A blue-light box for running and imaging the [egel-cassette](../egel-cassette) and [egel-tray](../egel-tray), plus a
blackout hood with an amber window for photographing the gel with an iPhone 17 Pro.

It's a slim light box, 24 mm tall, with hood v2: 5.5 in tall, with cut-outs for the egel-tray's banana plugs and an
amber filter holder.

![slim light box with hood v2](images/slim-assembly.png)
![slim light box](images/slim-box.png)
![slim cut sheets](images/slim-cut-layout.png)

3D model: `cad/blue-transilluminator-slim.step`, `stl/blue-transilluminator-slim-assembly.stl`,
`images/blue-transilluminator-slim.glb` (made by `cad/lightbox_slim.py`; needs build123d).

## Slim light box (259 x 218 x 24 mm)
`cad/lightbox_slim.py` is a low-profile light box, like the miniPCR blueBox. It has
a square LED field under a square blue acrylic diffuser, set flush into the lid, with the dimmer in a narrow bay to
one side.

- **Why it can be thin:** for the LEDs' light cones to blend evenly, the gap from LEDs to diffuser has to be about
  the LED spacing. Here the rows are 16.7 mm apart, the same as the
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
  outside, "DIM" on the lid) and the PCB lies flat behind it (one M3 screw, two nuts as a spacer). The knob clicks off, so it is
  the switch. Wires pass to the strip bus through a notch at the back of the divider.
- **Lid:** four M3 screws into captive nuts in the front and back walls. Leave it unglued, so you can reach the
  strips.
- **Hood (2026-12-02):** 169 x 169 x **139.7 mm (5.5 in) overall**, standing on the diffuser, with **plug cut-outs**
  for the egel-tray's banana plugs and a printed **amber filter holder** on top. See *Slim hood v2* below. Its round amber camera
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
- **Camera window:** one round window, 62.97 mm, the smallest circle that clears both the iPhone 17 Pro's main
  camera and its LiDAR, from Apple's keep-clear cones in the
  [iPhone 17 Pro dimensional drawing](https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-17-pro.pdf).
  1x, 2x and 4x see clear; 0.5x shows the window's edge. The flash sits over the window, so **turn the flash off**.
  A phone case moves the lenses: `--case-back` and `--case-side` allow for it.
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
| Hood | Top (round window, slots), front and back (slots, plug cut-outs), plain sides, amber disc |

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
   - The side walls have end tabs through the front and back walls' slots; put both plug cut-outs on the same side.
     All four walls' top tabs go into the hood top. Glue from the inside.
   - Fit the amber disc in the printed holder or the recessed hood top (see *Slim hood v2*). Keep solvent cement off
     its faces: it fogs acrylic.
   - To use it, stand the hood on the diffuser over the gel. Lay the phone screen-up, cameras over the window, with
     the flash off.

## Notes
- Blue light is hard on the eyes. Look at a running gel through the amber window or amber glasses.

## Print / cut log
| Date | Part | Settings | Result |
|------|------|----------|--------|
| 2026-11-13 | Slim: blue diffuser (`-slim-blue.svg`) | 2.78 mm blue acrylic, Red 30% speed / 75% power, 1 pass, Vector Mode | Cut through cleanly. |
| 2026-11-13 | Slim: black sheet 1 (`-slim-sheet-1.svg`) | 2.56 mm black, Red 30/75; Blue guides 100% speed / 15% power. Accidentally run in Raster + Vector mode, so a 30% raster pass also went over every line | The guide engraving was too strong and punched through in a couple of places. Not recut. **Next time:** Blue guides at about 8% power (speed is already at the 100% maximum), and Vector Mode only. |
| 2026-11-15 | Slim: assembly | Sheets 1-2 cut with `--black-t 2.56` | The 2.72 mm tabs were too wide for the 2.66 mm slots, and the base's tab holes cracked. Design now 2.72 mm with 0.15 fit. Replacements for this build: `--black-t 2.56 --slot-t 2.72` (old layout, wider slots). |
| 2026-12-02 | Hood v2: 4 walls (5.5 in, plug cut-outs) + printed amber holder | `svg/blue-transilluminator-slim-hood-walls.svg`; `stl/blue-transilluminator-amber-holder.stl` | Designed, not cut |
| 2026-12-02 | Hood top (unchanged) + amber ring glued on top (75.37 ID) | 2.72 mm black, 20% / 75% | Cut; not what was wanted: the disc should sit in the top, flush |
| 2026-12-02 | Hood top with a 75.37 mm amber recess + 62.97 mm ledge ring under it | `svg/blue-transilluminator-slim-hood-top.svg`, 2.72 mm black, 20% / 75% | Loaded for cutting |

Other files in this folder (`cad/lightbox.py`, `cad/lightbox_print.py`, and the files without `slim` or `amber-holder`
in their names) are the earlier 48 mm box, its printed version and the 203 mm hood. They are superseded by the
design above.
