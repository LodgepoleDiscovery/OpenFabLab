"""Parametric laser-cut acrylic tube rack, shared by the conical-rack-* projects.

Each project's cad/rack.py is a thin wrapper that calls main() with its own defaults (tube size, grid, plate
heights, output name); every option below can still be overridden on the command line.

Up to seven parts, tab-and-slot, no hardware or glue:
  - top plate     : tube holes, row/column labels engraved
  - middle plate  : tube holes, keeps tubes vertical (optional, --middle)
  - base plate    : small holes that seat the conical tips
  - 2 end panels  : slots that take the plate tabs; they are also the feet
  - 2 side braces : X-braced long walls (optional, --braces). The plates' long-edge tabs go through them and
                    their end tabs go into the end panels.

Without braces, only the fit of the plate tabs in their slots keeps the end panels upright. That joint acts like
a hinge, so the rack sways (racks) along its length. The braces tie the top and base plates together along both
long edges into a stiff box.

Snap latches (top and base plates by default): each latched tab has a head that passes through the end
panel and a notch that sits inside it. Next to the slot, a long spring beam cut into the end panel is
pushed aside by the chamfered head and clicks into the notch. The beam is long so bending strain stays
well under what acrylic tolerates (it cracks around 2%); the script prints the strain for your settings.

Usage:
  uv run cad/rack.py                                # cut SVG + 3D assembly (STEP/STL/GLB)
  uv run cad/rack.py --no-model                     # cut SVG only (faster, no build123d)
  uv run cad/rack.py --thickness 2.9 --kerf 0.18    # after measuring your sheet / laser
  uv run cad/rack.py --thickness 1/4in              # lengths accept mm (default) or inches: 1/4in, 0.236in
  uv run cad/rack.py --latch top,base,middle        # which plates snap in ("" = plain flush tabs)
  uv run cad/rack.py --rows 3 --cols 6 --name rack-3x6

Outputs (paths relative to the project folder):
  svg/<name>.svg             laser cut file; red #FF0000 = cut, blue #0000FF = engrave
  cad/<name>.step            assembled 3D model, one solid per part (Fusion 360, FreeCAD, ...)
  stl/<name>-assembly.stl    assembled mesh (GitHub shows it in a 3D viewer)
  images/<name>.glb          assembled mesh with part colours (web viewers)
"""
import argparse
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

from lasercut import Shape2D, length, model_paths, write_model, write_svg

PMMA_E = 3000.0  # MPa, Young's modulus of acrylic
LASER_BED = (508.0, 304.8)  # mm, the lab's 20 x 12 in laser cutter bed
COLOURS = {"base plate": (0.55, 0.75, 0.95), "middle plate": (0.55, 0.85, 0.75), "top plate": (0.95, 0.80, 0.50)}


def params(defaults, argv=None):
    p = argparse.ArgumentParser(description=defaults.pop("doc", __doc__),
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--rows", type=int, default=4)
    a("--cols", type=int, default=8)
    a("--thickness", type=length, default=3.0, help="measured sheet thickness (mm, or inches like 1/4in)")
    a("--kerf", type=length, default=0.15, help="laser kerf (mm); outlines grow and holes shrink by kerf/2")
    a("--fit", type=length, default=0.05, help="extra slot clearance (mm); 0 = press fit, raise if tabs won't go in")
    a("--tube-d", type=length, default=17.0, help="tube outer diameter (mm); 15 ml conicals ~17, 50 ml ~29.5")
    a("--hole-clear", type=length, default=1.0, help="hole diameter minus tube diameter (mm)")
    a("--pitch", type=length, default=25.0, help="hole centre spacing (mm); must clear the caps (15 ml ~22, 50 ml ~35)")
    a("--margin", type=length, default=6.5, help="hole edge to plate edge (mm)")
    a("--base-hole", type=length, default=8.0, help="tip-seat hole in base (mm), 0 for a solid base")
    a("--base-z", type=length, default=6.0, help="base plate underside height above the table (mm)")
    a("--middle", action=argparse.BooleanOptionalAction, default=False, help="include the middle plate")
    a("--mid-z", type=length, default=40.0, help="middle plate underside height (mm)")
    a("--top-z", type=length, default=62.0, help="top plate underside height (mm)")
    a("--panel-above", type=length, default=10.0, help="end panel height above the top plate (mm)")
    a("--tab-w", type=length, default=18.0, help="tab width (mm)")
    a("--braces", action=argparse.BooleanOptionalAction, default=False,
      help="add X-braced side walls along both long edges (stops the rack swaying lengthwise)")
    a("--brace-w", type=length, default=8.0, help="width of the side braces' rails, stiles and diagonals (mm)")
    a("--latch", default="top,base", help="comma list of plates with snap latches: top, middle, base")
    a("--latch-len", type=length, default=24.0, help="spring beam length, root to tip (mm); longer = gentler")
    a("--latch-w", type=length, default=3.0, help="spring beam width (mm); narrower = gentler but weaker")
    a("--latch-d", type=length, default=0.8, help="how far the beam overlaps the tab head (mm) = catch depth")
    a("--labels", action=argparse.BooleanOptionalAction, default=True, help="engrave row letters and column numbers")
    a("--gap", type=length, default=5.0, help="spacing between parts on the sheet (mm)")
    a("--name", default="tube-rack", help="base name for output files")
    a("--model", action=argparse.BooleanOptionalAction, default=True,
      help="also export the 3D assembly (needs build123d; `uv run` installs it)")
    p.set_defaults(**defaults)
    return p.parse_args(argv)


# side brace detail sizes (mm)
BRACE_EDGE = 4.0   # end panel material outboard of the brace slot
BRACE_LIFT = 4.0   # brace bottom edge sits this far below the base plate (clears the table)
BRACE_R = 3.0      # window corner radius

# latch detail sizes (mm)
OUTER_GAP = 1.5    # relief beside the beam, room for it to bend outward
END_GAP = 1.5      # relief past the beam tip; also where a pick goes to release it
INNER_GAP = 1.0    # relief between beam and panel above/below the slot
HEAD = 3.5         # how far a latched tab sticks out past the panel's outer face
NOTCH_SLACK = 0.3  # notch is this much longer than the panel is thick
NOTCH_EXTRA = 0.15  # notch is this much deeper than the catch
CHAMFER_L = 2.0    # lead-in chamfer length on the tab head


def latch_tab(L, c, a, t):
    """Right-end latched tab centred at y=c, latch side at low y: notch inside the panel, chamfered head."""
    lo, hi = c - a.tab_w / 2, c + a.tab_w / 2
    dn = a.latch_d + NOTCH_EXTRA
    tip = L + t + HEAD
    return Polygon([(L, lo + dn), (L + t + NOTCH_SLACK, lo + dn), (L + t + NOTCH_SLACK, lo),
                    (tip - CHAMFER_L, lo), (tip, lo + dn + 0.2), (tip, hi), (L, hi)])


def latch_cutout(slot, a, side, up):
    """Slot plus U-shaped relief that frees a spring beam alongside it.

    slot = (u0, v0, u1, v1) nominal slot; side = -1/+1 puts the beam at the low/high-u end of the slot;
    up = +1/-1 runs the beam from the slot upward/downward to its root.
    """
    u0, v0, u1, v1 = slot
    ue = u0 + a.latch_d                  # beam edge, overlapping the slot by latch_d
    bl = ue - a.latch_w                  # beam's other edge
    root = v0 + a.latch_len
    parts = [
        box(ue, v0, u1, v1),                                     # the slot, narrowed by the beam
        box(bl - OUTER_GAP, v0 - END_GAP, ue + INNER_GAP, v0),   # past the beam tip
        LineString([(bl - OUTER_GAP / 2, v0 - END_GAP / 2), (bl - OUTER_GAP / 2, root)])
        .buffer(OUTER_GAP / 2, quad_segs=8),                     # outer relief, round end at the root
        LineString([(ue + INNER_GAP / 2, v1), (ue + INNER_GAP / 2, root)])
        .buffer(INNER_GAP / 2, quad_segs=8),                     # inner relief, round end at the root
    ]
    # built for side=-1, up=+1; mirror about the slot centre for the other cases
    return affinity.scale(unary_union(parts), xfact=-side, yfact=up, origin=((u0 + u1) / 2, (v0 + v1) / 2))


def design(a):
    """Return (parts, placements, info): each part's 2D shape and where it sits in the assembly."""
    t = a.thickness
    hole = a.tube_d + a.hole_clear
    # plate field between the end panels' inner faces
    L = (a.cols - 1) * a.pitch + hole + 2 * a.margin
    W = (a.rows - 1) * a.pitch + hole + 2 * a.margin
    panel_h = a.top_z + t + a.panel_above
    tab_c = [W / 4, 3 * W / 4] if W >= 2 * a.tab_w + 20 else [W / 2]
    levels = {"base": a.base_z, "middle": a.mid_z, "top": a.top_z}
    if not a.middle:
        del levels["middle"]
    latched = {s.strip() for s in a.latch.split(",") if s.strip()}
    assert latched <= {"top", "middle", "base"}, f"unknown plate in --latch: {latched}"
    latched &= set(levels)

    for z in levels.values():
        assert z >= 4 + END_GAP * ("base" in latched), "keep >= 4 mm of material under the lowest slot"
    zs = sorted(levels.values())
    assert zs[1] - zs[0] > 25 and all(z2 - z1 > 15 for z1, z2 in zip(zs, zs[1:])), "plates too close together"
    if {"base", "top"} <= latched:  # base beams run up, top beams run down; they share a column
        assert a.base_z + a.latch_len + 2 < a.top_z + t - a.latch_len, "base and top latch beams collide"
    assert a.pitch - hole >= 5, "less than 5 mm between holes; increase --pitch"

    x0 = a.margin + hole / 2
    centres = [(r, c, x0 + c * a.pitch, x0 + (a.rows - 1 - r) * a.pitch)
               for r in range(a.rows) for c in range(a.cols)]

    n = max(2, round(L / 70))
    bx = [L * (2 * i + 1) / (2 * n) for i in range(n)]  # plate-local x of the long-edge tabs (braces only)

    parts, place = [], {}
    for name, d in (("base", a.base_hole), ("middle", hole), ("top", hole)):
        if name not in levels:
            continue
        right = []
        for c in tab_c:
            if name in latched:  # latch on the side of the tab nearest the plate's long edge
                tab = latch_tab(L, c, a, t)
                right.append(tab if c <= W / 2 else affinity.scale(tab, yfact=-1, origin=(L, c)))
            else:  # flush through-tab
                right.append(box(L, c - a.tab_w / 2, L + t, c + a.tab_w / 2))
        left = [affinity.scale(r, xfact=-1, origin=(L / 2, 0)) for r in right]
        sides = []
        if a.braces:  # flush tabs on both long edges, through the side braces
            sides = [box(x - a.tab_w / 2, y0, x + a.tab_w / 2, y0 + t) for x in bx for y0 in (-t, W)]
        s = Shape2D(f"{name} plate", unary_union([box(0, 0, L, W), *right, *left, *sides]))
        if d > 0:
            s.circles = [(x, y, d) for _, _, x, y in centres]
        if name == "top" and a.labels:
            size = min(4.5, a.margin * 0.75)
            s.labels = [(x, W - a.margin / 2, str(c + 1), size) for r, c, x, y in centres if r == 0]
            s.labels += [(a.margin / 2, y, chr(ord("A") + r), size) for r, c, x, y in centres if c == 0]
        parts.append(s)
        place[s.name] = ("xy", t, 0, levels[name])  # plate local x/y -> world x/y, lying flat at its height

    slot_w, slot_h = a.tab_w + a.fit, t + a.fit
    cutouts = []
    for name, z in levels.items():
        for c in tab_c:
            slot = (c - slot_w / 2, z - a.fit / 2, c + slot_w / 2, z - a.fit / 2 + slot_h)
            if name in latched:
                # beam on the panel-edge side of the slot; base beams run up, the others run down
                cutouts.append(latch_cutout(slot, a, -1 if c <= W / 2 else 1, 1 if name == "base" else -1))
            else:
                cutouts.append(box(*slot))
    edge = t + BRACE_EDGE if a.braces else 0  # end panels widen to take the side braces
    panel = box(-edge, 0, W + edge, panel_h).buffer(-3).buffer(3, quad_segs=8)  # 3 mm corner radius
    if a.braces:
        # side brace, local u/v = world x/z: body between the end panels' inner faces, end tabs into them
        zb = a.base_z - BRACE_LIFT
        lo, hi = a.base_z + t + a.brace_w, a.top_z - a.brace_w  # window between the rails
        assert zb >= 1, "--base-z too low to fit the side braces under the base plate"
        assert hi - lo > a.tab_w + 10, "plates too close together for side braces"
        zc = (lo + hi) / 2
        ez = (zc - a.tab_w / 2, zc + a.tab_w / 2)  # end tab, half way between the plates
        outline = unary_union([box(t, zb, L + t, panel_h), box(0, ez[0], t, ez[1]), box(L + t, ez[0], L + 2 * t, ez[1])])
        slots = [box(x + t - slot_w / 2, z - a.fit / 2, x + t + slot_w / 2, z - a.fit / 2 + slot_h)
                 for z in levels.values() for x in bx]
        # windows: inside the rails and stiles, minus an X of diagonals (and a rail at the middle plate)
        x0, x1 = t + a.brace_w, L + t - a.brace_w
        struts = LineString([(x0, lo), (x1, hi)]).union(LineString([(x0, hi), (x1, lo)])).buffer(a.brace_w / 2)
        if "middle" in levels:
            m = levels["middle"] + t / 2
            struts = struts.union(box(x0, m - t / 2 - a.brace_w, x1, m + t / 2 + a.brace_w))
        win = box(x0, lo, x1, hi).difference(struts)
        windows = [g.buffer(-BRACE_R).buffer(BRACE_R, quad_segs=8) for g in getattr(win, "geoms", [win])]
        for j, y in enumerate((0, W + t)):  # thickness -y: brace 1 fills y -t..0, brace 2 fills W..W+t
            s = Shape2D(f"side brace {j + 1}", outline, cutouts=slots + [w for w in windows if not w.is_empty])
            parts.append(s)
            place[s.name] = ("xz", 0, y, 0)
        for u in (-t, W):  # matching slots in the end panels
            cutouts.append(box(u - a.fit / 2, ez[0] - a.fit / 2, u + t + a.fit / 2, ez[1] + a.fit / 2))
    for j, x in enumerate((0, L + t)):
        s = Shape2D(f"end panel {j + 1}", panel, cutouts=cutouts)
        parts.append(s)
        place[s.name] = ("yz", x, 0, 0)  # panel local u/v -> world y/z, standing upright at x

    # beam bending as the head pushes past: cantilever, load at mid-slot
    lever = a.latch_len - slot_h / 2
    bend = a.latch_d - a.fit
    strain = 1.5 * a.latch_w * bend / lever ** 2
    force = 3 * PMMA_E * (t * a.latch_w ** 3 / 12) / lever ** 3 * bend
    info = dict(L=L, W=W + 2 * edge, t=t, panel_h=panel_h, hole=hole, latched=latched, strain=strain, force=force)
    return parts, place, info


def main(project, tube="", argv=None, **defaults):
    """Generate the rack into `project` (a projects/<slug> folder). `tube` labels the SVG title ("15ml");
    `defaults` override the option defaults above (keys are option names with _ for -, plus `doc` for --help)."""
    project = Path(project)
    a = params(defaults, argv)
    parts, place, info = design(a)
    svg = project / "svg" / f"{a.name}.svg"
    plates = [p.name for p in parts if "plate" in p.name]
    panels = [p.name for p in parts if "panel" in p.name]
    if a.braces:  # end panels side by side under the braces, so the sheet stays short enough for the bed
        columns = [plates, [tuple(panels), *(p.name for p in parts if "brace" in p.name)]]
    else:
        columns = [plates, panels]
    sw, sh = write_svg(parts, svg, f"{a.rows}x{a.cols} {tube} conical rack, {a.thickness} mm acrylic",
                       a.kerf, a.gap, columns)
    plates = [p.outline.bounds for p in parts if "plate" in p.name]
    length = max(b[2] for b in plates) - min(b[0] for b in plates)
    print(f"wrote {svg.relative_to(project)}  (sheet {sw:.0f} x {sh:.0f} mm)")
    if max(sw, sh) > LASER_BED[0] or min(sw, sh) > LASER_BED[1]:
        print(f"  ** sheet doesn't fit the lab's {LASER_BED[0]:.0f} x {LASER_BED[1]:.0f} mm (20 x 12 in) laser bed **")
    print(f"assembled {length:.1f} x {info['W']:.1f} x {info['panel_h']:.1f} mm, "
          f"hole {info['hole']:.1f} mm @ {a.pitch} pitch")
    if info["latched"]:
        warn = "  ** over 1%: lengthen --latch-len or narrow --latch-w **" if info["strain"] > 0.01 else ""
        print(f"latches on {', '.join(sorted(info['latched']))}: beam strain {info['strain'] * 100:.2f}% "
              f"(acrylic cracks ~2%), click force ~{info['force']:.0f} N{warn}")
    if a.model:
        try:
            out = write_model(parts, place, info["t"], a.name, model_paths(project, a.name), COLOURS)
        except ImportError:
            print("skipped 3D model: build123d not installed (run with `uv run cad/rack.py`)")
        else:
            for f in out.values():
                print(f"wrote {f.relative_to(project)}")

