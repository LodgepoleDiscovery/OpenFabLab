#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "build123d"]
# ///
"""3D-printed version of the blue-light box (the LED box only; the blackout hood stays laser-cut, cad/lightbox.py).

Sized for a 256 x 256 mm bed (Bambu Lab P2S), so it prints in two trays that bolt together side by side:
  - chamber tray : 8 rows of LED strip in shallow guide channels on the floor; a 45-degree lip near the top carries
                   the clear plate (frosted diffuser sheet taped under it); triangular corner bosses take the four
                   M3 screws that clamp the black mask (stage window) on top. White prints throw more light up;
                   in black, line the floor and walls with aluminium tape or white paper.
  - bay tray     : the dimmer's 16 mm pot through the front wall (knob outside), its PCB on a printed post behind it,
                   the slim 12 V driver between two rails, held by two zip ties through floor slots, room at both
                   ends for its stiff cords, a notch in the back wall's top edge for the mains cord (zip-tied to the
                   floor), vents in the outer wall and lid.
  - bay lid, mask: flat plates, M3 into the corner bosses. Print the mask BLACK (it is inside the hood).
The trays join through their touching walls with three M3 x 16 bolts and nuts; the strip wires pass through a
matching hole in both walls, next to the dimmer's terminal block.

Only flat sheets stay non-printed: the clear plate (svg/<name>-clear.svg; laser it, or score and snap by hand: it
is a square with chamfered corners), the frosted diffuser sheet (scissors), and the hood's amber disc.

Usage:
  uv run cad/lightbox_print.py
  uv run cad/lightbox_print.py --clear-t 2.9 --kerf 0.18

Outputs (relative to the project folder):
  stl/<name>-chamber.stl, -bay.stl, -bay-lid.stl, -mask.stl   print-ready, as modelled (trays open side up)
  svg/<name>-clear.svg                                        clear plate cut file
  cad/<name>.step, stl/<name>-assembly.stl, images/<name>.glb assembly
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
PROJECT = HERE.parent.parent
sys.path.insert(0, str(HERE.parents[3] / "lib"))

from shapely.geometry import Polygon  # noqa: E402

from lasercut import Shape2D, length, model_paths, write_svg  # noqa: E402

BED = 256.0


def params():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--wall", type=length, default=3.0, help="wall thickness (mm)")
    a("--floor", type=length, default=2.4, help="floor thickness (mm)")
    a("--window", type=length, default=150.0, help="square stage window (mm)")
    a("--margin", type=length, default=30.0, help="light chamber beyond the window, each side (mm)")
    a("--height", type=length, default=40.0, help="floor to the underside of the clear plate (mm)")
    a("--clear-t", type=length, default=3.0, help="clear plate thickness (mm) -- MEASURE")
    a("--diffuser-t", type=length, default=1.0, help="diffuser sheet thickness (mm), taped under the clear plate")
    a("--mask-t", type=length, default=2.4, help="printed mask thickness (mm)")
    a("--lip", type=length, default=2.5, help="ledge the clear plate rests on (mm)")
    a("--kerf", type=length, default=0.15, help="laser kerf for the clear plate (mm)")
    a("--strip-w", type=length, default=9.5, help="LED strip width (mm); measured")
    a("--strip-pitch", type=length, default=25.0, help="LED strip row spacing (mm)")
    a("--strip-cut", type=length, default=50.0, help="LED strip cut interval (mm); measured")
    a("--driver", type=length, nargs=3, default=[160.0, 30.0, 20.0], help="driver L W H incl. end tabs (mm)")
    a("--cord-room", type=length, nargs=2, default=[15.0, 25.0], help="straight cord room at the driver's front "
                                                                    "and back ends (mm)")
    a("--cord-d", type=length, default=6.0, help="mains cord diameter (mm); measured")
    a("--pcb", type=length, nargs=2, default=[47.5, 21.4], help="dimmer PCB L (incl. terminal block) x W (mm)")
    a("--pcb-hole", type=length, nargs=2, default=[15.3, 10.0], help="PCB screw hole from the pot-lead edge and "
                                                                   "from the nearer long edge (mm)")
    a("--pot-depth", type=length, default=20.0, help="room behind the front wall for the 16 mm pot (mm)")
    a("--pot-hole", type=length, default=7.2, help="pot bushing hole (mm); M7 bushing")
    a("--pilot", type=length, default=2.6, help="pilot hole for M3 screws threading into the plastic (mm)")
    a("--name", default="blue-transilluminator-printed", help="base name for output files")
    return p.parse_args()


def design(a):
    import build123d as b
    MIN = (b.Align.MIN, b.Align.MIN, b.Align.MIN)
    w, fl = a.wall, a.floor
    dl, dw, dh = a.driver
    front_room, rear_room = a.cord_room
    pcb_l, pcb_w = a.pcb

    cin = max(a.window + 2 * a.margin, front_room + dl + rear_room)      # chamber inside, square
    D = cin + 2 * w                                                      # depth of both trays (y)
    CW = D                                                               # chamber tray width (x)
    lip_top = fl + a.height                                              # clear plate rests here
    pocket = a.clear_t + a.diffuser_t - 0.2                              # plate a hair proud: the mask clamps it
    Z = lip_top + pocket                                                 # tray height
    col_w = max(pcb_w, 17.0)                                             # pot + PCB column, by the shared wall
    rail_half = dw / 2 + 0.3 + 2                                         # driver rails (2 mm) outer half-width
    tie_off = rail_half + 1 + 2.5                                        # zip-tie slot centre from the driver axis
    bin_ = 3 + col_w + 3 + 2 * (tie_off + 2.5) + 2                       # bay inside width
    BW = bin_ + 2 * w
    assert D <= BED - 4 and BW <= BED - 4, f"trays {CW:.0f}/{BW:.0f} x {D:.0f} mm exceed the {BED:g} mm bed"

    def box(x0, y0, z0, x1, y1, z1):
        return b.Pos(x0, y0, z0) * b.Box(x1 - x0, y1 - y0, z1 - z0, align=MIN)

    def zhole(x, y, z0, z1, d):                                          # vertical hole
        return b.Pos(x, y, z0) * b.Cylinder(d / 2, z1 - z0, align=(b.Align.CENTER, b.Align.CENTER, b.Align.MIN))

    def xhole(x0, x1, y, z, d):                                          # hole along x
        return b.Pos(x0, y, z) * b.Rot(0, 90, 0) * b.Cylinder(d / 2, x1 - x0, align=(b.Align.CENTER,
                                                                                      b.Align.CENTER, b.Align.MIN))

    def yhole(x, y0, y1, z, d):                                          # hole along y
        return b.Pos(x, y0, z) * b.Rot(-90, 0, 0) * b.Cylinder(d / 2, y1 - y0, align=(b.Align.CENTER,
                                                                                       b.Align.CENTER, b.Align.MIN))

    # ---- chamber tray -------------------------------------------------------------------------------------------
    x0, y0, x1, y1 = w, w, CW - w, D - w                                 # inside
    ccx, ccy = CW / 2, D / 2
    chamber = box(0, 0, 0, CW, D, Z) - box(x0, y0, fl, x1, y1, lip_top - a.lip)
    lo = b.Plane.XY.offset(lip_top - a.lip)
    lip_cut = b.loft([lo * b.Rectangle(cin, cin), lo.offset(a.lip) * b.Rectangle(cin - 2 * a.lip, cin - 2 * a.lip)])
    chamber -= b.Pos(ccx, ccy) * lip_cut                                 # 45-degree lip: prints without support
    chamber -= box(x0, y0, lip_top, x1, y1, Z + 1)                       # plate pocket
    leg = 16.0                                                           # corner boss: right triangle, legs `leg`
    boss_pts = []
    for sx, sy, cx_, cy_ in ((1, 1, x0, y0), (-1, 1, x1, y0), (1, -1, x0, y1), (-1, -1, x1, y1)):
        tri = b.extrude(b.Polygon((cx_, cy_), (cx_ + sx * leg, cy_), (cx_, cy_ + sy * leg), align=None), Z - fl,
                         dir=(0, 0, 1))   # some corners wind clockwise: force +z
        chamber += b.Pos(0, 0, fl) * tri
        boss_pts.append((cx_ + sx * 5, cy_ + sy * 5))
    for x, y in boss_pts:
        chamber -= zhole(x, y, Z - 12, Z + 1, a.pilot)
    n_rows = max(1, int(cin / a.strip_pitch))
    rows_y = [ccy + (i - (n_rows - 1) / 2) * a.strip_pitch for i in range(n_rows)]
    row_l = a.strip_cut * int((cin - 10) / a.strip_cut)
    for y in rows_y:                                                     # strip guide channels, 0.4 deep
        chamber -= box(ccx - row_l / 2 - 1, y - a.strip_w / 2 - 0.25, fl - 0.4,
                       ccx + row_l / 2 + 1, y + a.strip_w / 2 + 0.25, fl + 0.1)

    # ---- bay tray (x from CW) ---------------------------------------------------------------------------------
    bx0, bx1 = CW + w, CW + BW - w
    px = bx0 + 3 + col_w / 2                                             # pot and PCB column
    py0 = y0 + a.pot_depth                                               # PCB: pot leads forward, block back
    hole = (px - pcb_w / 2 + a.pcb_hole[1], py0 + a.pcb_hole[0])
    dx = bx1 - 2 - tie_off - 2.5                                         # driver axis
    dy1 = y1 - rear_room
    dy0 = dy1 - dl
    assert dx - tie_off - 2.5 > bx0 + 3 + col_w + 1, "driver tie slots run into the dimmer column"
    assert dy0 >= y0 + front_room, "driver + cord room longer than the tray"
    bay = box(CW, 0, 0, CW + BW, D, Z) - box(bx0, y0, fl, bx1, y1, Z + 1)
    bay += box(bx0, y0, fl, bx0 + 8, y0 + 8, Z) + box(bx1 - 8, y0, fl, bx1, y0 + 8, Z) + \
        box(bx0, y1 - 8, fl, bx0 + 8, y1, Z) + box(bx1 - 8, y1 - 8, fl, bx1, y1, Z)          # lid bosses
    lid_pts = [(bx0 + 4, y0 + 4), (bx1 - 4, y0 + 4), (bx0 + 4, y1 - 4), (bx1 - 4, y1 - 4)]
    for x, y in lid_pts:
        bay -= zhole(x, y, Z - 12, Z + 1, a.pilot)
    bay -= yhole(px, -1, w + 1, fl + (Z - fl) / 2, a.pot_hole)          # pot through the front wall
    bay += b.Pos(*hole, fl) * b.Cylinder(3.5, 5, align=(b.Align.CENTER, b.Align.CENTER, b.Align.MIN))   # PCB post
    bay -= zhole(*hole, fl + 0.6, fl + 6, a.pilot)
    for s in (-1, 1):                                                    # driver rails + zip-tie slots
        ri, ro = dx + s * (dw / 2 + 0.3), dx + s * rail_half
        bay += box(min(ri, ro), dy0 + 10, fl, max(ri, ro), dy1 - 10, fl + 6)
        for ty in (dy0 + 30, dy1 - 30):
            bay -= box(dx + s * tie_off - 1.25, ty - 2.5, -1, dx + s * tie_off + 1.25, ty + 2.5, fl + 1)
    cz = Z - 14                                                          # mains cord notch, round bottom
    bay -= box(dx - a.cord_d / 2 - 0.2, y1 - 1, cz, dx + a.cord_d / 2 + 0.2, D + 1, Z + 1)
    bay -= yhole(dx, y1 - 1, D + 1, cz, a.cord_d + 0.4)
    for s in (-1, 1):                                                    # cord anchor tie slots
        bay -= box(dx + s * 8 - 1.25, y1 - 22, -1, dx + s * 8 + 1.25, y1 - 17, fl + 1)
    for k in range(int((D - 60) / 12)):                                  # outer wall vents
        y = 30 + 12 * k
        bay -= box(bx1 - 1, y, fl + 8, CW + BW + 1, y + 4, Z - 8)

    # ---- shared walls: wire pass + join bolts ----------------------------------------------------------------
    wy = py0 + pcb_l + 12                                                # beside the dimmer's terminal block
    wire = box(CW - w - 1, wy - 7, fl, CW + w + 1, wy + 7, fl + 9)
    chamber -= wire
    bay -= wire
    join_y = [D * 0.15, D * 0.5, D * 0.85]
    assert all(abs(y - wy) > 12 for y in join_y), "join bolt hits the wire pass"
    for y in join_y:
        h = xhole(CW - w - 1, CW + w + 1, y, fl + (Z - fl) / 2, 3.4)
        chamber -= h
        bay -= h

    # ---- flat parts ---------------------------------------------------------------------------------------------
    lid = box(CW, 0, 0, CW + BW, D, 2.4)
    for x, y in lid_pts:
        lid -= zhole(x, y, -1, 4, 3.4)
    for k in range(int((D - 60) / 10)):
        y = 30 + 10 * k
        lid -= box(bx0 + 12, y, -1, bx1 - 12, y + 3, 4)
    mask = box(0, 0, 0, CW, D, a.mask_t) - box(ccx - a.window / 2, ccy - a.window / 2, -1,
                                               ccx + a.window / 2, ccy + a.window / 2, a.mask_t + 1)
    for x, y in boss_pts:
        mask -= zhole(x, y, -1, a.mask_t + 1, 3.4)

    pw = cin - 0.6                                                       # clear plate, corners clear the bosses
    c = leg + 0.8
    h = pw / 2
    plate = Polygon([(-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c),
                     (-h, -h + c)])
    info = dict(D=D, CW=CW, BW=BW, Z=Z, cin=cin, rows=n_rows, row_l=row_l, pw=pw, c=c, lip_top=lip_top)
    return dict(chamber=chamber, bay=bay, lid=lid, mask=mask), Shape2D("clear plate", plate), info


def main():
    a = params()
    import build123d as b
    solids, plate, i = design(a)
    stl = PROJECT / "stl"
    stl.mkdir(exist_ok=True)
    flat = {"chamber": solids["chamber"], "bay": b.Pos(-i["CW"], 0, 0) * solids["bay"],
            "bay-lid": b.Pos(-i["CW"], 0, 0) * solids["lid"], "mask": solids["mask"]}
    for k, s in flat.items():
        f = stl / f"{a.name}-{k}.stl"
        b.export_stl(s, str(f), tolerance=0.02, angular_tolerance=0.2)
        bb = s.bounding_box()
        print(f"wrote {f.relative_to(PROJECT)}  ({bb.size.X:.0f} x {bb.size.Y:.0f} x {bb.size.Z:.1f} mm)")
    svg = PROJECT / "svg" / f"{a.name}-clear.svg"
    sw, sh = write_svg([plate], svg, f"{a.name} clear plate, {a.clear_t} mm", a.kerf, 5, [["clear plate"]])
    print(f"wrote {svg.relative_to(PROJECT)}  (plate {i['pw']:.1f} mm square, corners chamfered {i['c']:.1f} mm)")

    colours = {"chamber": (0.95, 0.95, 0.95), "bay": (0.3, 0.3, 0.33), "lid": (0.3, 0.3, 0.33),
               "mask": (0.1, 0.1, 0.12), "clear plate": (0.85, 0.9, 1.0)}
    clear = b.Pos(i["CW"] / 2, i["D"] / 2, i["lip_top"]) * b.extrude(
        b.Polygon(*plate.outline.exterior.coords[:-1], align=None), a.clear_t)
    parts = {"chamber": solids["chamber"], "bay": solids["bay"], "clear plate": clear,
             "lid": b.Pos(0, 0, i["Z"]) * solids["lid"], "mask": b.Pos(0, 0, i["Z"]) * solids["mask"]}
    kids = []
    for k, s in parts.items():
        s.label = k
        s.color = b.Color(*colours[k], 0.9)
        kids.append(s)
    asm = b.Compound(label=a.name, children=kids)
    out = model_paths(PROJECT, a.name)
    b.export_step(asm, out["step"])
    b.export_stl(asm, out["stl"], tolerance=0.02, angular_tolerance=0.2)
    b.export_gltf(asm, str(out["glb"]), binary=True, linear_deflection=0.05, angular_deflection=0.3)
    for f in out.values():
        print(f"wrote {f.relative_to(PROJECT)}")
    print(f"light box {i['CW'] + i['BW']:.0f} x {i['D']:.0f} x {i['Z'] + a.mask_t:.1f} mm (chamber tray "
          f"{i['CW']:.0f} x {i['D']:.0f}, bay tray {i['BW']:.0f} x {i['D']:.0f}, {i['Z']:.1f} tall); chamber "
          f"{i['cin']:g} mm square; {i['rows']} strip rows of {i['row_l']:g} mm")


if __name__ == "__main__":
    main()
