#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "build123d"]
# ///
"""Parametric laser-cut acrylic holder for one large box of Kimwipes, after the Poltex LGLAB-M
(5.58 W x 4.12 D x 13.89 H in, inside 5.00 x 3.75 x 13.6 in, open top, U-shaped slot in the front).
Magnets on the back panel hold it to a steel wall; keyhole slots let it hang on two screws instead.

The box drops in from the open top, standing on end with its dispensing slit facing the front. Wipes are pulled
out through the front slot, which runs from the top down to just above the floor so it works until the box is
empty.

Parts, flush tab-and-slot (the tabs locate the parts; glue the joints with acrylic solvent cement):
  - back panel  : against the wall; engraved circles mark the magnet spots, plus optional keyholes
  - front panel : U-shaped slot open at the top
  - 2 sides     : set in a few mm from the front/back panels' edges, tabbed through them
  - bottom      : raised a few mm, tabbed into all four walls

Usage:
  uv run cad/holder.py                                # cut SVG + 3D assembly (STEP/STL/GLB)
  uv run cad/holder.py --no-model                     # cut SVG only
  uv run cad/holder.py --thickness 2.9 --kerf 0.18    # after measuring (mm, or inches like 1/4in)
  uv run cad/holder.py --box-w 120 --box-d 92         # measure your box and add a few mm
  uv run cad/holder.py --magnet-d 1.5in --keyholes 0

Outputs (paths relative to the project folder):
  svg/<name>.svg             laser cut file; red #FF0000 = cut, blue #0000FF = engrave
  cad/<name>.step            assembled 3D model, one solid per part
  stl/<name>-assembly.stl    assembled mesh (GitHub shows it in a 3D viewer)
  images/<name>.glb          assembled mesh with part colours (web viewers)
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
PROJECT = HERE.parent.parent
sys.path.insert(0, str(HERE.parents[3] / "lib"))

from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from lasercut import PMMA_DENSITY, Shape2D, length, model_paths, write_model, write_svg  # noqa: E402

LB = 453.6  # g per lb


def params():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--box-w", type=length, default=127.0, help="inside width, side to side (mm); reference 5.00 in")
    a("--box-d", type=length, default=95.25, help="inside depth, front to back (mm); reference 3.75 in")
    a("--height", type=length, default=352.8, help="overall height (mm); reference 13.89 in")
    a("--thickness", type=length, default=3.0, help="measured sheet thickness (mm, or inches like 1/4in)")
    a("--kerf", type=length, default=0.15, help="laser kerf (mm); outlines grow and holes shrink by kerf/2")
    a("--fit", type=length, default=0.1, help="extra slot clearance (mm); glued joints want a slip fit")
    a("--edge", type=length, default=4.0, help="material outside the slots: front/back overhang the sides, "
                                               "and the bottom sits this far up (mm)")
    a("--tab-w", type=length, default=20.0, help="tab width (mm)")
    a("--side-tabs", type=int, default=3, help="tabs along each vertical joint")
    a("--slot-margin", type=length, default=31.75, help="front panel material beside the slot (mm); reference 1.25 in")
    a("--slot-sill", type=length, default=25.4, help="slot bottom above the floor (mm); reference 1.00 in")
    a("--slot-r", type=length, default=12.0, help="corner radius at the bottom of the front slot (mm)")
    a("--magnets", type=int, default=2, help="magnet spots on the back panel")
    a("--magnet-d", type=length, default=25.4, help="magnet diameter (mm); K&J DX02-N52 is 1 in")
    a("--magnet-hole", type=length, default=0.0, help="cut a centre hole this size for a magnet's stud/screw (mm)")
    a("--magnet-pull", type=float, default=15.6, help="listed pull per magnet (lb), for the hold estimate")
    a("--keyholes", type=int, default=2, choices=(0, 1, 2), help="keyhole slots in the back panel (#8 screws)")
    a("--box-g", type=float, default=400.0, help="mass of a full box of wipes (g), for the hold estimate")
    a("--gap", type=length, default=5.0, help="spacing between parts on the sheet (mm)")
    a("--name", default="kimwipe-holder", help="base name for output files")
    a("--model", action=argparse.BooleanOptionalAction, default=True,
      help="also export the 3D assembly (needs build123d; `uv run` installs it)")
    return p.parse_args()


def keyhole(x, v):
    """Keyhole for a #8 pan-head screw: 10 mm head hole at (x, v), 4.5 mm slot running 12 mm up from it."""
    return unary_union([Point(x, v).buffer(5), box(x - 2.25, v, x + 2.25, v + 12), Point(x, v + 12).buffer(2.25)])


def design(a):
    """Return (parts, placements, info). World: x across the width, y from the back (0, wall side) to the front, z up.

    Back panel at y in [0, t], front at y in [D - t, D]; sides at x in [e, e + t] and [W - e - t, W - e], tabbed
    through the front and back; bottom at z in [e, e + t]. Parts are drawn in world coordinates (u, v) =
    (x, z) for back/front, (y, z) for sides, (x, y) for the bottom.
    """
    t, f, e, tw = a.thickness, a.fit, a.edge, a.tab_w
    W, D, H = a.box_w + 2 * (e + t), a.box_d + 2 * t, a.height
    x0, x1 = e + t, W - e - t                        # inside faces of the sides
    floor = e + t                                    # top of the bottom panel
    slot = lambda cx, cy, w, h: box(cx - (w + f) / 2, cy - (h + f) / 2, cx + (w + f) / 2, cy + (h + f) / 2)  # noqa: E731

    # tab centres up the vertical joints, clear of the bottom's slot
    lo, hi = floor + tw, H - e - tw / 2
    tabs_v = [lo + (hi - lo) * (k + 0.5) / a.side_tabs for k in range(a.side_tabs)]

    # bottom: one tab into each wall
    cx, cy = W / 2, D / 2
    bottom = Shape2D("bottom", unary_union([box(x0, t, x1, D - t),
                                            box(cx - tw / 2, 0, cx + tw / 2, t), box(cx - tw / 2, D - t, cx + tw / 2, D),
                                            box(e, cy - tw / 2, x0, cy + tw / 2), box(x1, cy - tw / 2, W - e, cy + tw / 2)]))

    # front and back share the slots: one per side tab, plus the bottom's tab
    wall_slots = [slot(x + t / 2, v, t, tw) for x in (e, x1) for v in tabs_v] + [slot(cx, e + t / 2, tw, t)]
    rounded = lambda g, r: g.buffer(-r).buffer(r, quad_segs=8)  # noqa: E731  round the convex corners

    sx0, sx1, sz = a.slot_margin, W - a.slot_margin, floor + a.slot_sill
    assert sx0 > x0 + 5 and sx1 - sx0 > 30, "front slot too wide or too narrow; check --slot-margin"
    opening = rounded(box(sx0, sz, sx1, H + 3 * a.slot_r), a.slot_r)
    front = Shape2D("front panel", rounded(box(0, 0, W, H).difference(opening), 3), cutouts=wall_slots)

    marks, circles, holes = [], [], []
    vm = [H - 50, 60] if a.magnets == 2 else [H - 50 - (H - 110) * k / max(a.magnets - 1, 1) for k in range(a.magnets)]
    marks = [(cx, v, a.magnet_d) for v in vm]
    if a.magnet_hole:
        circles = [(cx, v, a.magnet_hole) for v in vm]
    if a.keyholes:
        holes = [keyhole(cx, v) for v in ([H - 95, 100] if a.keyholes == 2 else [H - 95])]
    back = Shape2D("back panel", rounded(box(0, 0, W, H), 3), cutouts=wall_slots + holes, circles=circles, marks=marks)
    for u, v, d in marks:
        assert d / 2 + 2 < min(u - x0, x1 - u), "magnet wider than the gap between the sides"
        assert not Point(u, v).buffer(d / 2 + 1).intersects(unary_union(wall_slots + holes)), "magnet overlaps a slot"

    side = Shape2D("side", unary_union([box(t, 0, D - t, H),
                                        *[box(0, v - tw / 2, t, v + tw / 2) for v in tabs_v],
                                        *[box(D - t, v - tw / 2, D, v + tw / 2) for v in tabs_v]]),
                   cutouts=[slot(cy, e + t / 2, tw, t)])

    parts = [back, front, Shape2D("side 1", side.outline, cutouts=side.cutouts),
             Shape2D("side 2", side.outline, cutouts=side.cutouts), bottom]
    place = {"back panel": ("xz", 0, t, 0), "front panel": ("xz", 0, D, 0),
             "side 1": ("yz", e, 0, 0), "side 2": ("yz", x1, 0, 0), "bottom": ("xy", 0, 0, e)}
    info = dict(t=t, W=W, D=D, H=H, inside=(x1 - x0, D - 2 * t, H - floor),
                mass=sum(p.area() for p in parts) * t * PMMA_DENSITY)
    return parts, place, info


def main():
    a = params()
    parts, place, info = design(a)
    title = f"Large Kimwipe box holder, {a.thickness} mm acrylic"
    svg = PROJECT / "svg" / f"{a.name}.svg"
    sw, sh = write_svg(parts, svg, title, a.kerf, a.gap,
                       [["back panel"], ["front panel"], ["side 1"], ["bottom", "side 2"]])
    print(f"wrote {svg.relative_to(PROJECT)}  (sheet {sw:.0f} x {sh:.0f} mm)")
    iw, id_, ih = info["inside"]
    print(f"assembled {info['W']:.1f} W x {info['D']:.1f} D x {info['H']:.1f} H mm; "
          f"inside {iw:.1f} x {id_:.1f} mm, {ih:.0f} mm from floor to top")
    load = info["mass"] + a.box_g
    hold = a.magnets * a.magnet_pull * LB * 0.2  # on a wall magnets hold by friction, ~15-25% of the listed pull
    print(f"mass: holder {info['mass']:.0f} g + full box {a.box_g:.0f} g = {load:.0f} g; "
          f"{a.magnets} x {a.magnet_pull} lb magnets ~ {hold / 1000:.1f} kg sliding hold on thick steel "
          f"({hold / load:.1f}x){'  ** low: thin cabinet steel holds less; add or upsize magnets **' if hold < 3 * load else ''}")
    if a.model:
        try:
            out = write_model(parts, place, info["t"], a.name, model_paths(PROJECT, a.name))
        except ImportError:
            print("skipped 3D model: build123d not installed (run with `uv run cad/holder.py`)")
        else:
            for f in out.values():
                print(f"wrote {f.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
