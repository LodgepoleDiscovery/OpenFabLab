"""Shared generator for 3D-printed conical-tube blocks (conical-block-* projects).

One solid printed block per grid. Each cell is a straight bore that holds the tube body, ending in a cone seat with
the same angle as the tube's conical bottom: the tube rests on its cone (tip just clear of the floor), centred and
upright, with nothing to rattle. A small hole through the floor under each tip lets you push a stuck tube up and
lets spills drain. Thick walls between cells, rounded corners and a chamfered lead-in on every bore make it stiff
and easy to load; printed with 4 walls it is effectively solid.

A grid is RxC (rows x cols), optionally with a target footprint, RxC:LxW (mm): the outer walls then grow so the
block is at least L x W, e.g. to match a block for a different tube size.

Outputs (relative to the project folder), per grid RxC:
  stl/<name>-RxC.stl      print-ready (prints as modelled, bottom down, no supports)
  cad/<name>-RxC.step
"""
import argparse
import math
from pathlib import Path


def grid(s):
    g, _, size = s.lower().partition(":")
    r, c = g.split("x")
    L, W = (float(v) for v in size.split("x")) if size else (0.0, 0.0)
    return int(r), int(c), L, W


def params(doc, defaults):
    p = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--grid", type=grid, nargs="+", help="rows x cols, optionally :LxW footprint (mm), e.g. 2x3 3x4:117x79")
    a("--tube-d", type=float, help="tube body OD where the cone starts (mm)")
    a("--taper", type=float, default=0.0, help="body OD growth per mm of height above the cone (draft), e.g. 0.017")
    a("--tube-l", type=float, help="tube length with cap (mm); the block is at most half this")
    a("--cone-h", type=float, help="height of the tube's conical bottom (mm)")
    a("--tip-d", type=float, help="diameter where the cone meets the rounded tip (mm); sets the angle")
    a("--tip-sphere", type=float, default=0.0,
      help="diameter of the tube's spherical tip (mm): the seat then follows the tube exactly, a cone tangent to the "
           "tip sphere, with the tip resting on the floor (replaces --tip-d / --tip-gap); 0 = straight cone")
    a("--tip-gap", type=float, default=1.0, help="tip clearance above the floor, so the cone carries the tube (mm)")
    a("--clear", type=float, default=1.0, help="bore diametral clearance (mm), 0.5 per side; the cone seat is exact")
    a("--pitch", type=float, help="centre spacing (mm); must clear the caps")
    a("--margin", type=float, default=6.0, help="minimum solid wall outside the outer bores (mm)")
    a("--sidewall", type=float, default=20.0, help="straight bore above the cone seat that holds the tube upright (mm)")
    a("--height", type=float, default=0.0, help="block height (mm); 0 = floor + tip gap + cone + sidewall")
    a("--floor", type=float, default=3.0, help="solid floor under the cone (mm)")
    a("--drain", type=float, default=4.0, help="hole through the floor under each tip (mm), 0 for none")
    a("--name")
    p.set_defaults(**dict(defaults, grid=[grid(g) for g in defaults["grid"]]))
    return p.parse_args()


def cone_top(a):
    """Height of the top of the tube's cone (where it meets the body) above the bottom of the part."""
    if a.tip_sphere:
        a.tip_gap = 0.0                                              # the tip sits in a matching spherical seat
    return a.floor + a.tip_gap + a.cone_h


def bores(a, H):
    """Bore diameter at the cone top and at the top of a part H mm tall."""
    bore = a.tube_d + a.clear
    return bore, bore + a.taper * (H - cone_top(a))                  # follows the tube's draft


def cell(a, H, lead=None):
    """One cell's cavity in a part H mm tall: lead-in chamfer, straight bore, cone seat down to the tip, drain hole.
    Returns (solid centred on the Z axis, seat cone included angle in degrees)."""
    import build123d as b
    top = cone_top(a)
    bore, bore_top = bores(a, H)
    if lead is None:
        lead = 2.0 if bore > 22 else 1.2
    if a.tip_sphere:                                                 # the tube's own profile: sphere, then tangent cone
        R, r = a.tube_d / 2, a.tip_sphere / 2
        d = math.hypot(R, a.cone_h - r)
        half = math.atan(R / (a.cone_h - r)) - math.asin(r / d)      # cone half-angle, tangent to the tip sphere
        # from the sphere's centre to where the cone touches it; the sphere itself is added below (a revolved arc
        # that ends on the axis meshes badly at the pole)
        prof = [(0, a.floor + r), (r * math.cos(half), a.floor + r - r * math.sin(half))]
    else:
        slope = (a.tube_d - a.tip_d) / 2 / a.cone_h                  # radius change per mm of height
        half = math.atan(slope)
        r_floor = a.tip_d / 2 - slope * a.tip_gap                    # the tube's cone, carried down to the floor
        assert r_floor > a.drain / 2, "drain hole is wider than the cone at the floor"
        prof = [(0, a.floor), (r_floor, a.floor)]
    # the seat cone carries on at the tube's angle past the tube's cone top until it meets the bore wall: one corner,
    # no ledge (the tube's body has the bore clearance; its cone sits on the seat)
    z_wall = top + (bore - a.tube_d) / 2 / math.tan(half)
    assert H - lead - z_wall >= 10, "less than 10 mm of straight bore above the cone; raise --height"
    prof += [(bore / 2, z_wall), (bore_top / 2, H - lead), (bore_top / 2 + lead, H + 0.01), (0, H + 0.01)]
    c = b.revolve(b.Plane.XZ * b.Polygon(*prof, align=None), b.Axis.Z)
    if a.tip_sphere:
        # poles on its side, inside the cone, so the bottom of the seat is a plain patch of sphere
        c += b.Pos(0, 0, a.floor + a.tip_sphere / 2) * b.Rot(90, 0, 0) * b.Sphere(a.tip_sphere / 2)
    if a.drain:
        c += b.Pos(0, 0, -0.5) * b.Cylinder(a.drain / 2, a.floor + 1,
                                            align=(b.Align.CENTER, b.Align.CENTER, b.Align.MIN))
    return c, 2 * math.degrees(half)


def block(a, rows, cols, L_min=0.0, W_min=0.0):
    import build123d as b
    H = a.height or cone_top(a) + a.sidewall
    assert H <= a.tube_l / 2, f"block {H} mm is more than half the tube ({a.tube_l / 2:g} mm)"
    bore, bore_top = bores(a, H)
    assert a.pitch - bore_top >= 5, "less than 5 mm wall between bores; increase --pitch"
    L = max((cols - 1) * a.pitch + bore_top + 2 * a.margin, L_min)
    W = max((rows - 1) * a.pitch + bore_top + 2 * a.margin, W_min)

    body = b.Box(L, W, H, align=(b.Align.CENTER, b.Align.CENTER, b.Align.MIN))
    body = b.fillet(body.edges().filter_by(b.Axis.Z), radius=8)
    body = b.chamfer(body.edges().group_by(b.Axis.Z)[-1], length=1.5)  # top edge
    body = b.chamfer(body.edges().group_by(b.Axis.Z)[0], length=0.6)   # bottom: no elephant's foot

    one, cone = cell(a, H)
    x0, y0 = -(cols - 1) * a.pitch / 2, -(rows - 1) * a.pitch / 2
    cells = [b.Pos(x0 + c * a.pitch, y0 + r * a.pitch, 0) * one for r in range(rows) for c in range(cols)]
    part = body - cells
    return part, dict(L=L, W=W, H=H, cone=cone)


def main(project, doc, **defaults):
    a = params(doc, defaults)
    import build123d as b
    project = Path(project)
    for rows, cols, L_min, W_min in a.grid:
        part, i = block(a, rows, cols, L_min, W_min)
        tag = f"{a.name}-{rows}x{cols}"
        for f in (project / "stl" / f"{tag}.stl", project / "cad" / f"{tag}.step"):
            f.parent.mkdir(exist_ok=True)
            (b.export_stl(part, str(f), tolerance=0.02, angular_tolerance=0.2) if f.suffix == ".stl"
             else b.export_step(part, str(f)))
            print(f"wrote {f.relative_to(project)}")
        above = a.tube_l - (i["H"] - a.floor - a.tip_gap)
        print(f"{rows}x{cols}: {i['L']:.1f} x {i['W']:.1f} x {i['H']:.0f} mm, {part.volume / 1000:.0f} cm3; "
              f"tube stands {above:.0f} mm above the block; seat cone {i['cone']:.1f} deg included")
