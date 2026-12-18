"""Shared helpers for parametric laser-cut designs: flat parts, kerf-compensated SVG cut files, 3D assembly export.

Parts are shapely polygons in local y-up mm coordinates at nominal size; kerf is applied only when writing the SVG.
Used by tube_rack.py and project generators such as projects/<slug>/cad/rack.py.
"""
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

CUT, ENGRAVE, RASTER = "#FF0000", "#0000FF", "#000000"
PMMA_DENSITY = 1.19e-3  # g/mm3, acrylic


def length(s):
    """Parse a length in mm: '3', '5.8mm', or inches '1/4in', '0.236in', '1/4"'."""
    s = s.strip().lower().replace(" ", "")
    for unit in ("in", '"'):
        if s.endswith(unit):
            return round(float(Fraction(s[:-len(unit)])) * 25.4, 3)
    return float(s.removesuffix("mm"))


@dataclass
class Shape2D:
    """One flat part in local y-up mm coordinates, nominal size (no kerf)."""
    name: str
    outline: Polygon
    circles: list = field(default_factory=list)   # (x, y, d) round holes
    cutouts: list = field(default_factory=list)   # Polygons: slots, latch reliefs
    labels: list = field(default_factory=list)    # (x, y, text, size) engraved text
    marks: list = field(default_factory=list)     # (x, y, d) engraved circle outlines, e.g. glue positions
    thickness: float | None = None                # sheet thickness if not the default one, e.g. thin combs
    etches: list = field(default_factory=list)    # Polygons: engraved outlines (vector score), e.g. placement guides
    rasters: list = field(default_factory=list)   # Polygons: filled raster-engrave areas, e.g. shallow recesses

    def area(self):
        """Material area (mm2) after holes and cutouts."""
        a = self.outline.area - sum(c.area for c in self.cutouts)
        return a - sum(3.14159 * d * d / 4 for _, _, d in self.circles)


def path_d(poly, xy):
    rings = [poly.exterior, *poly.interiors]
    return " ".join("M" + " L".join(f"{X:.3f},{Y:.3f}" for X, Y in (xy(*p) for p in r.coords[:-1])) + " Z"
                    for r in rings)


def part_size(p, kerf, rot=False):
    """(width, height) of a part's kerf-grown bounding box on the sheet; rot = turned 90 degrees."""
    b = p.outline.bounds
    w, h = b[2] - b[0] + kerf, b[3] - b[1] + kerf
    return (h, w) if rot else (w, h)


def nest(parts, kerf, gap, area):
    """Find a layout that fits all parts inside `area` (width, height), turning parts 90 degrees where that helps.

    Tries every order and every combination of turns with bottom-left placement (fine for the handful of parts in
    a rack; parts are compared by bounding box only). Of the layouts that fit, keeps the one that leaves the most
    room on its tighter side. Returns {name: (x, y, rot)} (bounding-box corner on the sheet, y-up) for write_svg,
    or None if nothing fits.
    """
    import itertools

    W, H = area[0] + gap, area[1] + gap  # every part is padded by `gap` on its high sides
    best, best_spare = None, -1.0
    seen = set()
    for order in itertools.permutations(range(len(parts))):
        key = tuple(part_size(parts[i], kerf) for i in order)
        if key in seen:  # identical parts in a different order
            continue
        seen.add(key)
        for turns in itertools.product((False, True), repeat=len(parts)):
            placed = []  # (x, y, w, h) padded
            for i, rot in zip(order, turns):
                w, h = part_size(parts[i], kerf, rot)
                w, h = w + gap, h + gap
                # candidate corners: right of / above each placed part, at the height / offset of any other edge
                xs = {0.0} | {px + pw for px, py, pw, ph in placed}
                ys = {0.0} | {py + ph for px, py, pw, ph in placed}
                pts = [(x, y) for x in xs for y in ys]
                spot = next(((x, y) for x, y in sorted(pts, key=lambda q: (q[1], q[0]))
                             if x + w <= W + 1e-9 and y + h <= H + 1e-9
                             and all(x >= px + pw - 1e-9 or px >= x + w - 1e-9 or y >= py + ph - 1e-9
                                     or py >= y + h - 1e-9 for px, py, pw, ph in placed)), None)
                if spot is None:
                    break
                placed.append((*spot, w, h))
            else:
                spare = min(W - max(x + w for x, y, w, h in placed), H - max(y + h for x, y, w, h in placed))
                if spare > best_spare + 1e-6:
                    best_spare = spare
                    best = {parts[i].name: (x, y, rot) for i, rot, (x, y, w, h) in zip(order, turns, placed)}
    return best


def write_svg(parts, path, title, kerf, gap, columns=None, layout=None):
    """Lay parts out on the sheet and write the cut file with kerf applied.

    Either `columns`: lists of part names, stacked bottom-up, side by side. A column entry can also be a tuple of
    names: those parts sit side by side in one row of the column. Or `layout`: {name: (x, y, rot)} from nest(),
    where rot turns the part 90 degrees.

    Outlines grow and cutouts/holes shrink by kerf/2. Red = cut, blue = vector engrave, black fill = raster engrave.
    Returns sheet (width, height).
    """
    k = kerf / 2
    by_name = {p.name: p for p in parts}
    size = lambda p: part_size(p, kerf, pos[p.name][2])  # noqa: E731

    if layout is not None:
        pos = dict(layout)
    else:
        pos, x = {}, 0.0  # sheet origin of each part's bounding box, y-up, and whether it is turned
        for col in columns:
            y, col_w = 0.0, 0.0
            for n in col:  # a tuple of names is a row: those parts sit side by side
                rx = x
                for r in ([n] if isinstance(n, str) else n):
                    pos[r] = (rx, y, False)
                    rx += part_size(by_name[r], kerf)[0] + gap
                col_w = max(col_w, rx - gap - x)
                y += max(part_size(by_name[r], kerf)[1] for r in ([n] if isinstance(n, str) else n)) + gap
            x += col_w + gap
    sw = max(pos[p.name][0] + size(p)[0] for p in parts) + 2
    sh = max(pos[p.name][1] + size(p)[1] for p in parts) + 2

    out = []
    for p in parts:
        px, py, rot = pos[p.name]
        b = p.outline.bounds
        if rot:  # turned 90 degrees counterclockwise: local (x, y) -> (-y, x)
            ox, oy = 1 + px + k + b[3], 1 + py + k - b[0]
            xy = lambda x, y, ox=ox, oy=oy: (ox - y, sh - (oy + x))  # noqa: E731
        else:
            ox, oy = 1 + px + k - b[0], 1 + py + k - b[1]
            xy = lambda x, y, ox=ox, oy=oy: (ox + x, sh - (oy + y))  # noqa: E731  local y-up -> sheet y-down
        out.append(f'<g id="{p.name.replace(" ", "-")}">')
        out.append(f'<path stroke="{CUT}" d="{path_d(p.outline.buffer(k, join_style="mitre"), xy)}"/>')
        for c in p.cutouts:  # holes shrink by kerf/2
            out.append(f'<path stroke="{CUT}" d="{path_d(c.buffer(-k, join_style="mitre"), xy)}"/>')
        for x, y, d in p.circles:
            X, Y = xy(x, y)
            out.append(f'<circle stroke="{CUT}" cx="{X:.3f}" cy="{Y:.3f}" r="{d / 2 - k:.3f}"/>')
        for x, y, s, fs in p.labels:
            X, Y = xy(x, y)
            turn = f' transform="rotate(-90 {X:.3f} {Y:.3f})"' if rot else ""
            out.append(f'<text fill="{ENGRAVE}" stroke="none" x="{X:.3f}" y="{Y:.3f}"{turn} '
                       f'font-family="Arial, Helvetica, sans-serif" font-weight="bold" font-size="{fs}" '
                       f'text-anchor="middle" dominant-baseline="central">{s}</text>')
        for x, y, d in p.marks:
            X, Y = xy(x, y)
            out.append(f'<circle stroke="{ENGRAVE}" cx="{X:.3f}" cy="{Y:.3f}" r="{d / 2:.3f}"/>')
        for e in p.etches:
            out.append(f'<path stroke="{ENGRAVE}" d="{path_d(e, xy)}"/>')
        for r in p.rasters:
            out.append(f'<path fill="{RASTER}" stroke="none" d="{path_d(r, xy)}"/>')
        out.append("</g>")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw:.2f}mm" height="{sh:.2f}mm" '
        f'viewBox="0 0 {sw:.2f} {sh:.2f}">\n<title>{title}</title>\n'
        f'<g fill="none" stroke-width="0.1">\n' + "\n".join(out) + "\n</g>\n</svg>\n"
    )
    return sw, sh


def model_paths(project, name):
    """Standard 3D output locations inside a project folder."""
    project = Path(project)
    return {"step": project / "cad" / f"{name}.step",
            "stl": project / "stl" / f"{name}-assembly.stl",
            "glb": project / "images" / f"{name}.glb"}


def write_model(parts, place, t, name, out, colours=None):
    """Extrude each part to sheet thickness t (or its own .thickness), place it in the assembly and export STEP/STL/GLB to `out` paths.

    place[part name] = (plane, x, y, z): "xy" lies flat (local x/y -> world x/y, thickness up);
    "yz" stands upright facing x (local u/v -> world y/z, thickness +x);
    "xz" stands upright facing y (local u/v -> world x/z, thickness -y).
    An optional 5th value tilts the part about the world x axis by that many degrees (local +y rises), before the move.
    """
    import build123d as b

    def face(poly):
        poly = orient(poly)  # CCW, so faces point +z and extrude the right way
        f = b.Face(b.Wire.make_polygon([b.Vector(x, y) for x, y in poly.exterior.coords[:-1]], close=True))
        for ring in poly.interiors:
            f -= b.Face(b.Wire.make_polygon([b.Vector(x, y) for x, y in ring.coords[:-1]], close=True))
        return f

    planes = {"yz": b.Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)),
              "xz": b.Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))}
    colours = colours or {}
    solids = []
    for p in parts:
        f = face(p.outline)
        for c in p.cutouts:
            f -= face(c)
        for x, y, d in p.circles:
            f -= b.Pos(x, y) * b.Circle(d / 2)
        solid = b.extrude(f, p.thickness or t)
        if p.labels:  # shallow engraving on the top face
            text = b.Compound([b.Pos(x, y) * b.Text(s, fs, font="Arial", font_style=b.FontStyle.BOLD)
                               for x, y, s, fs in p.labels])
            solid -= b.extrude(b.Pos(0, 0, p.thickness or t) * text, -0.3)

        plane, x, y, z, *tilt = place[p.name]
        if plane != "xy":
            solid = planes[plane].location * solid
        if tilt:
            solid = b.Rot(tilt[0], 0, 0) * solid
        solid = b.Pos(x, y, z) * solid
        solid.label = p.name
        solid.color = b.Color(*colours.get(p.name, (0.85, 0.85, 0.88)), 0.9)
        solids.append(solid)

    asm = b.Compound(label=name, children=solids)
    for f in out.values():
        f.parent.mkdir(parents=True, exist_ok=True)
    b.export_step(asm, out["step"])
    b.export_stl(asm, out["stl"], tolerance=0.02, angular_tolerance=0.2)
    b.export_gltf(asm, str(out["glb"]), binary=True, linear_deflection=0.05, angular_deflection=0.3)
    return out
