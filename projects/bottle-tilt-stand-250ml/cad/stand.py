#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["build123d"]
# ///
"""Bench stand that holds a 250 ml GL45 lab bottle tilted, so one corner of its bottom (the heel) is the lowest
point inside. A buffer inlet (tube or inlet filter through a GL45 tubing cap, see gl45-tubing-caps) slides down the
sloping floor into that corner and can draw the bottle empty without sucking air.

What we know (calipers, 2026-11-17): the bottle is 70.27 mm across and 139 mm tall (bottom to the top of the neck);
a standard 250 ml GL45 media bottle (Duran-type: 70 mm x 143 mm with the pouring ring).

Design:
  - A cup tilted at --tilt (20 degrees: the inlet filter has to slide down wet glass, which needs more than ~17
    degrees, and the deeper the corner pool the later it starts pulling air). The bottle leans into the cup's
    downhill wall, which is --depth (60 mm) tall; the uphill side is ~35 mm, so the bottle lifts straight out.
  - The cup's top is cut level, so it is tallest where the bottle leans on it.
  - A window in the downhill wall, over the heel, so you can see the inlet in the corner and the last of the liquid.
    Its top is a 45 degree point rather than a flat bridge.
  - A window in each side wall, running up the bottle from just above its bottom, so you can watch the level and the
    tube from the side; also pointed on top.
  - A wide base plate under it all: the tubing pulls on the cap ~150 mm above the bench, so the footprint runs well
    past the bottle on every side. The script prints how hard a sideways pull at the cap it takes to tip it.

Prints base down without supports: the cup's walls lean at most --tilt from vertical, and the pocket floor faces up.

Outputs (relative to the project folder):
  stl/bottle-tilt-stand-250ml.stl     print orientation: base on the bed
  cad/bottle-tilt-stand-250ml.step

Usage:
  uv run cad/stand.py                  # defaults
  uv run cad/stand.py --tilt 15        # any other tilt
"""
import argparse
import math
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
NAME = "bottle-tilt-stand-250ml"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--bottle-d", type=float, default=70.27, help="bottle diameter (mm), measured")
    a("--bottle-h", type=float, default=139.0, help="bottle height, bottom to the top of the neck (mm), measured")
    a("--clear", type=float, default=1.7, help="diametral clearance of the cup (mm); glass bottles vary by ~1 mm")
    a("--tilt", type=float, default=20.0, help="bottle tilt from vertical (degrees)")
    a("--depth", type=float, default=60.0, help="height of the cup's downhill wall above the heel (mm)")
    a("--floor", type=float, default=4.0, help="floor under the heel, the lowest point of the cup (mm)")
    a("--wall", type=float, default=5.0, help="cup wall (mm)")
    a("--base", type=float, nargs=2, default=(150.0, 120.0), metavar=("L", "W"),
      help="base plate, along the tilt and across it (mm)")
    a("--base-t", type=float, default=6.0, help="base plate thickness (mm)")
    a("--window", type=float, nargs=2, default=(16.0, 32.0), metavar=("W", "H"),
      help="window in the downhill wall over the heel, width and height of its straight sides (mm), from just above "
           "the base plate; 0 0 for none")
    a("--side-window", type=float, default=16.0, metavar="W",
      help="width of the window in each side wall (mm); it runs up the bottle to 6 mm under the rim; 0 for none")
    args = p.parse_args()

    import build123d as b
    th = math.radians(args.tilt)
    s, c = math.sin(th), math.cos(th)
    rp = (args.bottle_d + args.clear) / 2                            # cup radius
    ro = rp + args.wall
    # x runs along the tilt, +x downhill; the heel (lowest point of the cup) is at x = 0, z = floor
    cb = (-rp * c, 0.0, args.floor + rp * s)                         # centre of the cup's floor
    frame = b.Pos(*cb) * b.Rot(0, args.tilt, 0)                      # bottle frame: z up the bottle's axis
    z_top = args.floor + args.depth                                  # level top of the cup

    sleeve = frame * b.Cylinder(ro, 400, align=(b.Align.CENTER, b.Align.CENTER, b.Align.CENTER))
    sleeve &= b.Box(400, 400, z_top, align=(b.Align.CENTER, b.Align.CENTER, b.Align.MIN))
    pocket = frame * b.Cylinder(rp, 300, align=(b.Align.CENTER, b.Align.CENTER, b.Align.MIN))

    # base plate, placed so the bottle's centre of mass (half way up its axis) sits over the plate's centre
    L, W = args.base
    x_mid = cb[0] + args.bottle_h / 2 * s
    plate = b.extrude(b.fillet(b.Rectangle(L, W).vertices(), radius=12), amount=args.base_t)
    plate = b.chamfer(plate.edges().group_by(b.Axis.Z)[-1], length=2.0)
    plate = b.chamfer(plate.edges().group_by(b.Axis.Z)[0], length=0.6)    # no elephant's foot
    plate = b.Pos(x_mid, 0, 0) * plate

    part = sleeve + plate - pocket
    ww, wh = args.window
    if ww and wh:                     # level, through the downhill wall only: from the heel outwards, above the plate
        z0 = args.base_t + 1
        prof = b.Polygon((-ww / 2, z0), (ww / 2, z0), (ww / 2, z0 + wh), (0, z0 + wh + ww / 2), (-ww / 2, z0 + wh),
                         align=None)
        part -= b.extrude(b.Plane.YZ * prof, amount=80)              # x = 0 (the heel) to +80
    sw = args.side_window / 2
    if sw:                            # parallel to the bottle's axis, through both side walls, with a 45 degree gable
        t0 = 4.0                                                     # along the axis, from the bottle's bottom
        t1 = (z_top - 6 - cb[2]) / c - sw                            # so the gable's apex is 6 mm under the rim
        at = lambda t, w: (cb[0] + t * s + w * c, cb[2] + t * c - w * s)   # w: across the axis, + downhill
        (ax, az), (bx, bz) = at(t1, sw), at(t1, -sw)
        d = ((ax - bx) + (az - bz)) / 2                              # B -> apex rises at 45 degrees, apex -> A falls
        prof = b.Polygon(at(t0, -sw), at(t0, sw), (ax, az), (bx + d, bz + d), (bx, bz), align=None)
        side = b.extrude(b.Plane.XZ * prof, amount=args.wall + 4)  # Plane.XZ extrudes towards -y
        part -= [b.Pos(0, ro + 1, 0) * side, b.Pos(0, -(rp - 3), 0) * side]
    # lead-in round the top of the cup
    top = part.edges().filter_by_position(b.Axis.Z, z_top - 0.01, z_top + 0.01)
    part = b.chamfer(top, length=1.5)

    for f in (PROJECT / "stl" / f"{NAME}.stl", PROJECT / "cad" / f"{NAME}.step"):
        f.parent.mkdir(exist_ok=True)
        (b.export_stl(part, str(f), tolerance=0.02, angular_tolerance=0.2) if f.suffix == ".stl"
         else b.export_step(part, str(f)))
        print(f"wrote {f.relative_to(PROJECT)}")

    bb = part.bounding_box()
    lip = (cb[0] + args.bottle_h * s, cb[2] + args.bottle_h * c)     # top of the neck, on the axis
    heel_up = args.floor + 2 * rp * s                                # uphill side of the bottle's bottom
    print(f"{bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {part.volume / 1000:.0f} cm3 solid; cup "
          f"{2 * rp:.2f} mm, tilted {args.tilt:g} deg; downhill wall {z_top - args.floor:.0f} mm, uphill "
          f"{z_top - heel_up:.0f} mm above the bottle's bottom edge")
    print(f"  bottle neck {lip[1]:.0f} mm above the bench, {lip[0] - x_mid:+.0f} mm along the tilt from the plate's "
          f"centre; plate x {x_mid - L / 2:.0f} .. {x_mid + L / 2:.0f}")


if __name__ == "__main__":
    main()
