#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "build123d"]
# ///
"""Parametric laser-cut acrylic shelf rack for serological pipettes, after the Heathrow HS20611
(291 W x 88 D x 401 H mm, open front, four angled compartments). Magnets on one side panel hold it to a steel wall.

Pipettes go in from the open front and stick out of it. Each shelf slopes down toward the back, so a pipette
lies on the ramp, pivots on the shelf's front edge, and its back end catches under the shelf above. The script
prints the angle the pipettes settle at; steeper shelves (--angle) make them point further up.

Parts, flush tab-and-slot (the tabs locate the parts; glue the joints with acrylic solvent cement):
  - 2 side panels : everything tabs into them; engraved circles mark magnet spots (glue magnets on one side)
  - back panel    : closes the back, set in a few mm from the sides' back edges
  - shelves       : n + 1 identical angled ramps (bottom of each compartment, plus the roof)

Usage:
  uv run cad/rack.py                                # cut SVGs + 3D assembly (STEP/STL/GLB)
  uv run cad/rack.py --no-model                     # cut SVGs only
  uv run cad/rack.py --thickness 2.9 --kerf 0.18    # after measuring (mm, or inches like 1/4in)
  uv run cad/rack.py --angle 40 --compartments 5
  uv run cad/rack.py --magnet-d 1.5in --magnets 4

Outputs (paths relative to the project folder):
  svg/<name>-1.svg, -2.svg   laser cut files (panels, shelves); red #FF0000 = cut, blue #0000FF = engrave
  svg/<name>.svg             all parts on one sheet, with --one-sheet
  cad/<name>.step            assembled 3D model, one solid per part
  stl/<name>-assembly.stl    assembled mesh (GitHub shows it in a 3D viewer)
  images/<name>.glb          assembled mesh with part colours (web viewers)
"""
import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
PROJECT = HERE.parent.parent
sys.path.insert(0, str(HERE.parents[3] / "lib"))

from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from lasercut import PMMA_DENSITY, Shape2D, length, model_paths, write_model, write_svg  # noqa: E402

LB = 453.6  # g per lb


def params():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--width", type=length, default=291.0, help="overall width, side panel outer faces (mm)")
    a("--depth", type=length, default=88.0, help="overall depth (mm)")
    a("--height", type=length, default=401.0, help="overall height (mm)")
    a("--compartments", type=int, default=4)
    a("--angle", type=float, default=45.0, help="shelf slope, down toward the back (degrees)")
    a("--thickness", type=length, default=3.0, help="measured sheet thickness (mm, or inches like 1/4in)")
    a("--kerf", type=length, default=0.15, help="laser kerf (mm); outlines grow and holes shrink by kerf/2")
    a("--fit", type=length, default=0.1, help="extra slot clearance (mm); glued joints want a slip fit")
    a("--back-inset", type=length, default=5.0, help="side panel material behind the back panel (mm)")
    a("--edge", type=length, default=5.0, help="material between the outermost slots and the panel edge (mm)")
    a("--tab-w", type=length, default=20.0, help="tab width (mm)")
    a("--magnets", type=int, default=4, help="magnets on the wall-side panel, one per compartment (<= compartments)")
    a("--magnet-d", type=length, default=25.4, help="magnet diameter (mm); K&J DX02-N52 is 1 in")
    a("--magnet-hole", type=length, default=0.0, help="cut a centre hole this size for a magnet's stud/screw (mm)")
    a("--magnet-pull", type=float, default=15.6, help="listed pull per magnet (lb), for the hold estimate")
    a("--pipette-d", type=length, default=9.0, help="pipette diameter for the resting-angle estimate (10 mL ~9)")
    a("--pipettes", type=int, default=25, help="pipettes per compartment, for the load estimate")
    a("--pipette-g", type=float, default=12.0, help="mass per pipette (g), for the load estimate")
    a("--one-sheet", action="store_true", help="put every part in one SVG instead of two sheets")
    a("--gap", type=length, default=5.0, help="spacing between parts on the sheet (mm)")
    a("--name", default="serological-pipette-rack", help="base name for output files")
    a("--model", action=argparse.BooleanOptionalAction, default=True,
      help="also export the 3D assembly (needs build123d; `uv run` installs it)")
    return p.parse_args()


def polys(g):
    """Polygon or MultiPolygon -> list of Polygons."""
    return list(getattr(g, "geoms", [g]))


def design(a):
    """Return (parts, placements, info). World: x across the width, y from the back (0) to the open front, z up.

    Side panels at x in [0, t] and [W - t, W]; back panel at y in [inset, inset + t]; shelves span between the sides.
    A shelf is a flat strip, local s along the slope (0 = back edge) and n through the thickness; tilted by `angle`.
    """
    t, f = a.thickness, a.fit
    W, D, H, n = a.width, a.depth, a.height, a.compartments
    ang = math.radians(a.angle)
    ca, sa = math.cos(ang), math.sin(ang)
    Lin = W - 2 * t                                  # shelf length between the side panels
    yb = a.back_inset + t + t * sa + 0.3             # shelf back-bottom edge; its back-top edge just clears the back
    Ls = (D - yb) / ca                               # shelf width along the slope
    rise = Ls * sa + t * ca                          # back-bottom edge to front-top edge
    zb0 = a.edge + f                                 # lowest shelf's back-bottom edge
    ztop = H - a.edge - f                            # roof's front-top edge
    P = (ztop - rise - zb0) / n                      # compartment pitch (vertical)
    gap = P * ca - t                                 # clear height between neighbouring shelves, square to the slope
    assert gap > a.pipette_d + 10, "compartments too tight; lower --angle or --compartments, or raise --height"
    tw = min(a.tab_w, Ls - 10)
    sc = Ls / 2

    def to_side(s, nn, zb):                          # shelf (s, n) -> side panel (u = y, v = z)
        return (yb + s * ca - nn * sa, zb + s * sa + nn * ca)

    shelves_z = [zb0 + k * P for k in range(n + 1)]  # back-bottom edge height of each shelf
    side_cut = []
    for zb in shelves_z:
        s0, s1, n0, n1 = sc - (tw + f) / 2, sc + (tw + f) / 2, -f / 2, t + f / 2
        side_cut.append(Polygon([to_side(s, nn, zb) for s, nn in ((s0, n0), (s1, n0), (s1, n1), (s0, n1))]))

    parts, place = [], {}
    shelf = Shape2D("shelf", unary_union([box(0, 0, Lin, Ls),
                                          box(-t, sc - tw / 2, 0, sc + tw / 2), box(Lin, sc - tw / 2, Lin + t, sc + tw / 2)]))
    for k, zb in enumerate(shelves_z):
        name = "roof" if k == n else f"shelf {k + 1}"
        parts.append(Shape2D(name, shelf.outline))
        place[name] = ("xy", t, yb, zb, a.angle)

    # back panel: tabs into vertical slots in the sides, one per compartment, between the shelves' back edges
    back_v = [zb + P / 2 + rise / 2 for zb in shelves_z[:-1]]
    back_v = [v for v in back_v if v + a.tab_w / 2 < H - a.edge]
    back_h = H
    back = Shape2D("back panel", unary_union([box(0, 0, Lin, back_h),
                                              *[box(-t, v - a.tab_w / 2, 0, v + a.tab_w / 2) for v in back_v],
                                              *[box(Lin, v - a.tab_w / 2, Lin + t, v + a.tab_w / 2) for v in back_v]]))
    parts.insert(0, back)
    place[back.name] = ("xz", t, a.back_inset + t, 0)
    side_cut += [box(a.back_inset - f / 2, v - (a.tab_w + f) / 2, a.back_inset + t + f / 2, v + (a.tab_w + f) / 2)
                 for v in back_v]
    cut = unary_union(side_cut)
    assert len(polys(cut)) == len(side_cut), "slots run into each other; check --tab-w / --angle"
    assert cut.bounds[1] >= a.edge - 0.01 and cut.bounds[3] <= H - a.edge + 0.01, "slot too close to panel edge"

    # magnets: centred in a compartment, half way between the shelves, at mid depth
    um = (yb + D) / 2
    idx = [round(i * (n - 1) / (a.magnets - 1)) for i in range(a.magnets)] if a.magnets > 1 else [n // 2]
    assert a.magnets <= n and len(set(idx)) == len(idx), "--magnets must be <= --compartments"
    marks = []
    for k in idx:
        # shelf k's top surface and shelf k+1's underside at depth um, averaged
        s = (um - yb + t * sa) / ca
        v_lo = shelves_z[k] + s * sa + t * ca
        v_hi = shelves_z[k + 1] + ((um - yb) / ca) * sa
        marks.append((um, (v_lo + v_hi) / 2, a.magnet_d))
    for u, v, d in marks:
        assert not Point(u, v).buffer(d / 2 + 1).intersects(cut), "magnet overlaps a slot; use a smaller --magnet-d"
        assert d / 2 + 2 < min(u, D - u), "magnet wider than the side panel"
    side_outline = box(0, 0, D, H).buffer(-3).buffer(3, quad_segs=8)
    for j, x in enumerate((0, W - t)):
        sp = Shape2D(f"side panel {j + 1}", side_outline, cutouts=polys(cut), marks=marks)
        if a.magnet_hole:
            sp.circles = [(u, v, a.magnet_hole) for u, v, _ in marks]
        parts.append(sp)
        place[sp.name] = ("yz", x, 0, 0)

    # where a pipette settles: resting on shelf k's front edge, back end touching shelf k+1's underside, as far in as
    # the back panel allows. Solve l*sin(angle - phi) = gap - d for phi, with l*cos(phi) = depth behind the edge.
    reach = D - (a.back_inset + t) - a.pipette_d / 2
    lo, hi = -89.0, a.angle
    for _ in range(60):
        phi = (lo + hi) / 2
        r = math.radians(phi)
        clear = reach / math.cos(r) * math.sin(ang - r)
        lo, hi = (phi, hi) if clear > gap - a.pipette_d else (lo, phi)
    info = dict(t=t, W=W, D=D, H=H, P=P, gap=gap, rest=phi, n=n,
                mass=sum(p.area() for p in parts) * t * PMMA_DENSITY)
    return parts, place, info


def main():
    a = params()
    parts, place, info = design(a)
    title = f"Serological pipette rack, {info['n']} compartments, {a.thickness} mm acrylic"
    shelves = [p.name for p in parts if p.name.startswith(("shelf", "roof"))]
    sheets = ({"": [["back panel"], ["side panel 1"], ["side panel 2"], shelves]} if a.one_sheet else
              {"-1": [["back panel"], ["side panel 1"], ["side panel 2"]], "-2": [shelves]})
    for suffix, columns in sheets.items():
        names = {n for col in columns for n in col}
        svg = PROJECT / "svg" / f"{a.name}{suffix}.svg"
        sw, sh = write_svg([p for p in parts if p.name in names], svg, title, a.kerf, a.gap, columns)
        print(f"wrote {svg.relative_to(PROJECT)}  (sheet {sw:.0f} x {sh:.0f} mm)")
    print(f"assembled {info['W']:.0f} W x {info['D']:.0f} D x {info['H']:.0f} H mm; {info['n']} compartments at "
          f"{info['P']:.0f} mm pitch, shelves {a.angle:.0f} deg, {info['gap']:.0f} mm clear between shelves")
    print(f"a {a.pipette_d:g} mm pipette sticking out the front settles at ~{info['rest']:.0f} deg "
          f"({'up' if info['rest'] >= 0 else 'DOWN'} from horizontal)")
    load = info["mass"] + info["n"] * a.pipettes * a.pipette_g
    hold = a.magnets * a.magnet_pull * LB * 0.2  # on a wall magnets hold by friction, ~15-25% of the listed pull
    print(f"mass: rack {info['mass']:.0f} g + {info['n']} x {a.pipettes} pipettes = {load / 1000:.1f} kg; "
          f"{a.magnets} x {a.magnet_pull} lb magnets ~ {hold / 1000:.1f} kg sliding hold on thick steel "
          f"({hold / load:.1f}x){'  ** low: thin cabinet steel holds less; add or upsize magnets **' if hold < 3 * load else ''}")
    if a.model:
        try:
            out = write_model(parts, place, info["t"], a.name, model_paths(PROJECT, a.name))
        except ImportError:
            print("skipped 3D model: build123d not installed (run with `uv run cad/rack.py`)")
        else:
            for f in out.values():
                print(f"wrote {f.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
