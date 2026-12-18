#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "build123d"]
# ///
"""Slim blue-light transilluminator: a ~24 mm tall laser-cut black acrylic box with a square LED field under a
7.5 x 7.5 in blue acrylic diffuser set flush into the lid, plus a blackout hood that stands on the diffuser.

Why it can be thin: LED-to-diffuser distance has to be about the LED spacing for the light cones to overlap
evenly. The original box (cad/lightbox.py) had 25 mm strip rows and a 40 mm chamber. Here the rows are 16.7 mm apart,
the same as the LEDs along the strip (3 per 50 mm), so the LEDs make a square grid and ~16 mm is enough. 12 rows of
200 mm make a 200 x 200 mm square field. The driver brick (20 mm thick) stays outside as an inline brick; only its
12 V lead comes in.

Light box (black acrylic, glued tab-and-slot; the lid screws off for service):
  - light chamber : square LED field; each row's clip-on connector at its left end, with room for the leads to a bus
  - dimmer bay    : narrow bay left of the chamber, behind a divider; 16 mm pot through the front wall (knob outside),
                    its PCB flat on the base behind it; the 12 V lead comes through the back wall, zip-tied to the base
  - lid           : rounded-square hole for the diffuser, which drops in flush and rests on a ledge frame (4 pieces)
                    glued under the lid; the ledge pieces also fit between the walls and locate the lid. Four M3 screws
                    into captive nuts in the front and back walls
  - diffuser      : cut from the 8 x 8 in blue acrylic: 7.5 x 7.5 in with rounded corners
Blackout hood: the same design as cad/lightbox.py's (round amber camera window for the iPhone 17 Pro), but with the
window centred in the hood top, and no phone outline or stops (place the phone by eye); it stands on the diffuser, centred over the LED field.

Usage:
  uv run cad/lightbox_slim.py                           # cut SVGs + 3D assembly
  uv run cad/lightbox_slim.py --no-model                # SVGs only
  uv run cad/lightbox_slim.py --blue-t 2.8 --lip 2.5    # measured pane; narrower ledge, bigger lit area
  uv run cad/lightbox_slim.py --help

Outputs (paths relative to the project folder); black sheets each fit a 16 x 12 in sheet:
  svg/<name>-sheet-1.svg   black: base, front + back walls, divider, left + right ledges
  svg/<name>-sheet-2.svg   black: lid, left + right walls, front ledge; hood top nested in the lid's hole
  svg/<name>-sheet-3.svg   black: hood front + back walls, back ledge
  svg/<name>-sheet-4.svg   black: hood left + right walls
  svg/<name>-blue.svg      blue:  diffuser
  svg/<name>-amber.svg     amber: camera window disc
  cad/<name>.step, stl/<name>-assembly.stl, images/<name>.glb   3D assembly
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
PROJECT = HERE.parent.parent
sys.path.insert(0, str(HERE.parents[3] / "lib"))
sys.path.insert(0, str(HERE.parent))

from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from lasercut import Shape2D, length, model_paths, part_size, write_model, write_svg  # noqa: E402
from lightbox import WINDOW_FOR, hood, slot, tslot  # noqa: E402

SHEET = (403.0, 302.0)   # lab acrylic: 16 x 12 in, can be ~3 mm short


def params():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--black-t", type=length, default=2.72, help="black acrylic thickness (mm); 2.72 nominal (2026-11 sheets; was 2.56)")
    a("--slot-t", type=length, default=None, help="tab thickness the slots are sized for (mm); default = --black-t. For replacement parts: keep --black-t at what the other parts were cut with (layout) and set this to the real sheet")
    a("--blue-t", type=length, default=2.78, help="blue diffuser thickness (mm); 2.78 nominal")
    a("--amber-t", type=length, default=2.8, help="amber acrylic thickness (mm); measured 2.8")
    a("--kerf", type=length, default=0.2, help="laser kerf (mm); 0.20 measured on the lab laser, 3 mm acrylic")
    a("--fit", type=length, default=0.15, help="extra slot clearance (mm); glued joints. 0.15 allows for kerf varying across the bed")
    a("--pane", type=length, default=190.5, help="diffuser size, square (mm); 7.5 in, cut from the 8 x 8 in sheet")
    a("--pane-r", type=length, default=10.0, help="diffuser corner radius (mm)")
    a("--pane-clear", type=length, default=0.25, help="clearance around the diffuser in the lid's hole (mm)")
    a("--lip", type=length, default=3.0, help="how far the ledge reaches under the diffuser's edge (mm); the lit "
                                              "window is the diffuser minus this all round")
    a("--height", type=length, default=18.5, help="base top to the diffuser's underside (mm). LED tops to diffuser "
                                                  "= this minus the strip height; keep it about the row pitch")
    a("--edge", type=length, default=4.0, help="base and lid overhang beyond the walls (mm)")
    a("--tab-w", type=length, default=15.0, help="tab width (mm)")
    a("--strip-w", type=length, default=10.0, help="LED strip width (mm); measured 10")
    a("--strip-h", type=length, default=2.0, help="LED strip height (mm); measured 2")
    a("--strip-pitch", type=length, default=50 / 3, help="row spacing (mm); default = the LED spacing along the "
                                                        "strip (3 per 50 mm), a square grid")
    a("--strip-cut", type=length, default=50.0, help="strip cut interval (mm)")
    a("--row-segs", type=int, default=4, help="cut segments per row; the row count is chosen to make the field "
                                              "square (4 -> 12 rows of 200 mm)")
    a("--conn", type=length, nargs=3, default=[11.56, 11.5, 6.6], help="clip-on strip connector L W H (mm); "
                                                                      "measured. The strip goes in only half way")
    a("--wire-room", type=length, default=10.0, help="room past each connector for its red/black 22 AWG leads to "
                                                     "bend into the bus (mm)")
    a("--pcb", type=length, nargs=2, default=[47.5, 21.4], help="dimmer PCB length x width (mm); measured")
    a("--pcb-hole", type=length, nargs=2, default=[15.3, 10.0], help="PCB screw hole from the pot-lead edge and "
                                                                   "from its nearer long edge (mm); measured")
    a("--pot-depth", type=length, default=20.0, help="room behind the front wall for the pot body and lugs (mm)")
    a("--pot-hole", type=length, default=7.2, help="pot bushing hole (mm); M7 bushing measured 6.74")
    a("--pot-can", type=length, default=15.2, help="pot can diameter (mm); must fit under the lid")
    a("--lead-d", type=length, default=5.0, help="driver 12 V output lead diameter (mm), for its hole in the back "
                                                 "wall; measure it")
    a("--hood-stage", type=length, default=150.0, help="hood inside = this + 6 (mm), square; the hood stands on the "
                                                       "diffuser around the gel")
    a("--hood-h", type=length, default=5.5 * 25.4 - 2.72, help="hood wall height (mm); overall = this + the top "
                                                              "(5.5 in overall; was 200). Camera-to-stage ~ this + top")
    a("--plug-u", type=length, nargs="*", default=[-57.0], help="plug cut-outs in the hood front and back walls: "
      "centre positions along the wall from its centre (mm). The egel-tray electrode plugs stand out of the tray's ends "
      "~57 mm to one side of centre; turn the hood to match. Empty = the old centre notches in the side walls")
    a("--plug-notch", type=length, nargs=2, default=[22.0, 30.0], help="plug cut-out width and height (mm), open at "
      "the bottom: plug axis ~19 mm above the diffuser, plug ~13 mm across")
    a("--case-back", type=length, default=0.0, help="phone case back thickness (mm), lifts the lenses")
    a("--case-side", type=length, default=0.0, help="phone case side wall thickness (mm), moves the stop")
    a("--window-for", nargs="+", choices=list(WINDOW_FOR), default=["main", "lidar"],
      help="features the round camera window must clear (see cad/lightbox.py)")
    a("--gap", type=length, default=3.0, help="spacing between parts on the sheet (mm)")
    a("--name", default="blue-transilluminator-slim", help="base name for output files")
    a("--model", action=argparse.BooleanOptionalAction, default=True, help="also export the 3D assembly")
    return p.parse_args()


def rounded_square(cx, cy, size, r):
    h = size / 2 - r
    return box(cx - h, cy - h, cx + h, cy + h).buffer(r, quad_segs=16)


def design(a):
    t, f, e, tw = a.black_t, a.fit, a.edge, a.tab_w
    ts = a.slot_t or t                                    # slot width across the sheet thickness
    conn_l, conn_w, conn_h = a.conn
    pcb_l, pcb_w = a.pcb
    pitch = a.strip_pitch
    row_l = a.strip_cut * a.row_segs
    n_rows = max(1, round(row_l / pitch))                 # square field: n_rows x pitch = row length
    col_w = max(pcb_w, a.pot_can + 2)
    bay = col_w + 4                                       # dimmer bay inside width
    lead_in = a.wire_room + conn_l / 2                    # divider to the rows' start
    ix = lead_in + row_l + 2                              # light chamber inside
    iy = n_rows * pitch + 5

    xl = e                                                # left wall (-x face)
    xd = xl + t + bay                                     # divider
    xc0 = xd + t                                          # chamber inside, x
    xr = xc0 + ix                                         # right wall
    X = xr + t + e
    yf, ya = e, e + t                                     # front wall; chamber/bay inside from ya
    yb = ya + iy                                          # back wall
    Y = yb + t + e
    z0 = t                                                # base top
    z1 = z0 + a.height                                    # wall tops = lid underside = diffuser underside
    hw = z1 - z0
    parts, place = [], {}

    rs, re = xc0 + lead_in, xc0 + lead_in + row_l         # rows
    fcx, fcy = (rs + re) / 2, (ya + yb) / 2               # LED field centre = diffuser centre
    rows_y = [fcy + (i - (n_rows - 1) / 2) * pitch for i in range(n_rows)]
    hole = rounded_square(fcx, fcy, a.pane + 2 * a.pane_clear, a.pane_r + a.pane_clear)
    vis = a.pane - 2 * a.lip                              # lit window, inside the ledge
    window = rounded_square(fcx, fcy, vis, max(a.pane_r - a.lip, 1))

    # ---- walls --------------------------------------------------------------------------------------------------
    side_v = (z0 + z1) / 2
    side_tw = min(tw, hw - 8)
    xs_wall = [(xl, "left wall"), (xd, "divider"), (xr, "right wall")]
    px = xl + t + bay / 2                                 # pot, PCB, lead hole: bay centre line
    bottom_x = [px, xc0 + ix / 4, xc0 + 3 * ix / 4]
    bottom_y = [ya + iy / 4, ya + 3 * iy / 4]
    screws_x = [xc0 + ix * 0.25, xc0 + ix * 0.75]
    screws = [(x, y + t / 2) for x in screws_x for y in (yf, yb)]
    pot_z = (z0 + z1) / 2
    lead = (px, z0 + 2 + a.lead_d / 2)

    def fb_wall(name, rear):
        body = box(0, z0, X, z1)
        tabs = [box(u - tw / 2, 0, u + tw / 2, z0) for u in bottom_x]
        cuts = [slot(x + t / 2, side_v, ts, side_tw, f) for x, _ in xs_wall]
        cuts += [tslot(x, z1, f) for x in screws_x]
        if rear:
            circles, labels = [(*lead, a.lead_d + 0.5)], []
        else:
            circles, labels = [(px, pot_z, a.pot_hole)], []
        return Shape2D(name, unary_union([body, *tabs]), cutouts=cuts, circles=circles, labels=labels)

    parts += [fb_wall("front wall", False), fb_wall("back wall", True)]
    place["front wall"] = ("xz", 0, yf + t, 0)
    place["back wall"] = ("xz", 0, yb + t, 0)
    for x, nm in xs_wall:
        body = box(ya, z0, yb, z1)
        if nm == "divider":   # wire pass from the dimmer to the strip bus, at the back, on the base
            body = body.difference(box(yb - 30, z0 - 1, yb - 12, z0 + 8))
        tabs = [box(yf, side_v - side_tw / 2, ya, side_v + side_tw / 2),
                box(yb, side_v - side_tw / 2, yb + t, side_v + side_tw / 2)] + \
               [box(u - tw / 2, 0, u + tw / 2, z0) for u in bottom_y]
        parts.append(Shape2D(nm, unary_union([body, *tabs])))
        place[nm] = ("yz", x, 0, 0)

    # ---- base ---------------------------------------------------------------------------------------------------
    base_cuts = [slot(u, y + t / 2, tw, ts, f) for u in bottom_x for y in (yf, yb)] + \
                [slot(x + t / 2, u, ts, tw, f) for x, _ in xs_wall for u in bottom_y]
    strips = [box(rs, y - a.strip_w / 2, re, y + a.strip_w / 2) for y in rows_y]
    conns = [box(rs - conn_l / 2, y - conn_w / 2, rs + conn_l / 2, y + conn_w / 2) for y in rows_y]
    py0 = ya + a.pot_depth
    pcb_fp = box(px - pcb_w / 2, py0, px + pcb_w / 2, py0 + pcb_l)
    pcb_hole = (px - pcb_w / 2 + a.pcb_hole[1], py0 + a.pcb_hole[0], 3.4)
    tie = [box(px + s - 1.5, yb - 14, px + s + 1.5, yb - 10) for s in (-6, 6)]   # zip tie: 12 V lead anchor
    parts.append(Shape2D("base", box(0, 0, X, Y), cutouts=base_cuts + tie, circles=[pcb_hole],
                         etches=strips + conns + [pcb_fp]))
    place["base"] = ("xy", 0, 0, 0)

    # ---- lid, ledge, diffuser -----------------------------------------------------------------------------------
    parts.append(Shape2D("lid", box(0, 0, X, Y).difference(hole), circles=[(x, y, 3.4) for x, y in screws],
                         labels=[(px, yf + 12, "DIM", 4)]))
    place["lid"] = ("xy", 0, 0, z1)
    s = 0.2                                               # ledge clearance to the walls
    ring = box(xc0 + s, ya + s, xr - s, yb - s).difference(window)
    rc = max(a.pane_r - a.lip, 1)
    yl0, yl1 = fcy - vis / 2 + rc, fcy + vis / 2 - rc     # front/back pieces take the rounded corners
    ledges = {"front ledge": ring.intersection(box(xc0, ya, xr, yl0)),
              "back ledge": ring.intersection(box(xc0, yl1, xr, yb)),
              "left ledge": ring.intersection(box(xc0, yl0, fcx, yl1)),
              "right ledge": ring.intersection(box(fcx, yl0, xr, yl1))}
    for nm, g in ledges.items():
        parts.append(Shape2D(nm, g))
        place[nm] = ("xy", 0, 0, z1 - t)
    parts.append(Shape2D("diffuser", rounded_square(fcx, fcy, a.pane, a.pane_r), thickness=a.blue_t))
    place["diffuser"] = ("xy", 0, 0, z1)

    # ---- hood: stands on the diffuser ---------------------------------------------------------------------------
    hz0 = z1 + a.blue_t
    h_parts, h_place, h_info, hood_outline = hood(a, a.hood_stage, a.hood_stage, fcx, fcy, hz0,
                                                 centre_window=True, phone_etch=False)
    h_parts = [p for p in h_parts if not p.name.startswith("phone stop")]   # place the phone by eye
    parts += h_parts
    place.update({p.name: h_place[p.name] for p in h_parts})

    lb = [g.bounds for g in ledges.values()]
    checks = {
        "pot can fits under the lid": a.pot_can <= hw - 1,
        "connectors fit under the ledge": conn_h <= hw - t - 1,
        "connectors clear each other": conn_w < pitch,
        "PCB fits in the bay": pcb_w <= bay - 2,
        "diffuser hole inside the chamber": hole.within(box(xc0, ya, xr, yb)),
        "ledge pieces are single parts": all(g.geom_type == "Polygon" for g in ledges.values()),
        "ledge wide enough to glue": min(min(b[2] - b[0], b[3] - b[1]) for b in lb) >= a.lip + 4,
        "hood stands on the lit window": window.buffer(-1).contains(hood_outline),
        "screw holes clear the diffuser": all(hole.distance(box(x, y, x, y)) > 3 for x, y in screws),
        "lid fits a sheet": X <= SHEET[0] - 4 and Y <= SHEET[1] - 4,
    }
    info = dict(X=X, Y=Y, Z=z1 + a.blue_t, bay=bay, rows=n_rows, row_l=row_l, field=n_rows * pitch,
                strip_m=n_rows * row_l / 1000, led_gap=a.height - a.strip_h, vis=vis, checks=checks, **h_info)
    return parts, place, info


def stack(parts_by, cols, kerf, gap, x0=0.0):
    """Column layout like write_svg's, returned as an explicit layout so more parts can be added."""
    pos, x = {}, x0
    for col in cols:
        y, w = 0.0, 0.0
        for n in col:
            pw, ph = part_size(parts_by[n], kerf)
            pos[n] = (x, y, False)
            y += ph + gap
            w = max(w, pw)
        x += w + gap
    return pos


def main():
    a = params()
    parts, place, info = design(a)
    by = {p.name: p for p in parts}
    k = a.kerf

    sheet2 = stack(by, [["lid", "left wall", "right wall", "front ledge"]], k, a.gap)
    lid_b, ht_b = by["lid"].outline.bounds, by["hood top"].outline.bounds
    lx, ly, _ = sheet2["lid"]
    # hood top nested in the lid's diffuser hole: its centre on the hole's centre
    hcx, hcy = by["diffuser"].outline.centroid.coords[0]
    sheet2["hood top"] = (lx + (hcx - lid_b[0]) + ht_b[0], ly + (hcy - lid_b[1]) + ht_b[1], False)
    sheets = {"-sheet-1": (a.black_t, stack(by, [["base", "front wall", "back wall", "divider"],
                                                 ["left ledge"], ["right ledge"]],
                                            k, a.gap)),
              "-sheet-2": (a.black_t, sheet2),
              "-sheet-3": (a.black_t, stack(by, [["hood front", "back ledge"], ["hood back"]], k, a.gap)),
              "-sheet-4": (a.black_t, stack(by, [["hood left"], ["hood right"]], k, a.gap)),
              "-hood-walls": (a.black_t, stack(by, [["hood front", "hood back"], ["hood left", "hood right"]], k, a.gap)),
              "-blue": (a.blue_t, stack(by, [["diffuser"]], k, a.gap)),
              "-amber": (a.amber_t, stack(by, [["amber window"]], k, a.gap))}
    for sfx, (th, layout) in sheets.items():
        svg = PROJECT / "svg" / f"{a.name}{sfx}.svg"
        sw, sh = write_svg([by[n] for n in layout], svg, f"Slim blue transilluminator{sfx}, {th} mm", k, a.gap,
                           layout=layout)
        fits = sw <= SHEET[0] and sh <= SHEET[1]
        print(f"wrote {svg.relative_to(PROJECT)}  (sheet {sw:.0f} x {sh:.0f} mm, {th} mm)"
              + ("" if fits else f"  ** bigger than {SHEET[0]:.0f} x {SHEET[1]:.0f} **"))
    i = info
    print(f"light box {i['X']:.1f} x {i['Y']:.1f} x {i['Z']:.1f} mm (plus feet), dimmer bay {i['bay']:.1f} mm wide")
    print(f"diffuser {a.pane:g} mm square (r {a.pane_r:g}), flush in the lid; lit window {i['vis']:g} mm square")
    print(f"LED field {i['row_l']:g} x {i['field']:.0f} mm: {i['rows']} rows of {i['row_l']:g} mm at {a.strip_pitch:.2f} "
          f"mm, {i['strip_m']:.2f} m, {round(i['strip_m'] * 60)} LEDs; LED tops to diffuser {i['led_gap']:.1f} mm "
          f"({i['led_gap'] / a.strip_pitch:.2f}x the row pitch)")
    print(f"hood {i['hood'][0]:.0f} x {i['hood'][1]:.0f} x {i['hood'][2]:.1f} mm on the diffuser; main camera "
          f"~{i['cam_h'] + 4:.0f} mm above the stage; plug cut-outs {a.plug_notch[0]:g} x {a.plug_notch[1]:g} mm at "
          f"{', '.join(f'{u:g}' for u in a.plug_u) or 'none'} in the front and back walls")
    print(f"camera window {i['win_d']:.2f} mm, amber disc {i['amber_d']:.2f} mm x {a.amber_t:g} mm")
    bad = [c for c, ok in i["checks"].items() if not ok]
    for c in bad:
        print(f"** check failed: {c} **")
    if a.model:
        try:
            colours = {**{p.name: (0.12, 0.12, 0.14) for p in parts}, "diffuser": (0.2, 0.45, 1.0),
                       "amber window": (1.0, 0.55, 0.0)}
            out = write_model(parts, place, a.black_t, a.name, model_paths(PROJECT, a.name), colours=colours)
        except ImportError:
            print("skipped 3D model: build123d not installed (run with `uv run cad/lightbox_slim.py`)")
        else:
            for p in out.values():
                print(f"wrote {p.relative_to(PROJECT)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
