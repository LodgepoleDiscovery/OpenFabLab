#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "build123d"]
# ///
"""Parametric blue-light transilluminator for the egel-cassette, plus a blackout hood with an amber camera window.

Light box (laser-cut black acrylic, glued tab-and-slot; the top is screwed on with M3 screws into captive nuts so it
comes off for service):
  - light chamber : blue LED strip rows on the base, a frosted diffuser sheet taped under a clear acrylic top, and
                    a black mask on top with the lit stage window (the cassette sits in it)
  - electronics bay: the dimmer's 16 mm potentiometer in the front wall (knob outside) by the divider, its small
                    PCB (on flying leads) screwed flat to the base just behind it; the slim 12 V driver brick
                    lengthwise beside them along the outer wall
                    (held down by two 3D-printed straps), with straight room at both ends for its stiff cords; the
                    dimmer knob's click-off is the power switch; a notch in the back wall's top edge in
                    line with the driver for its mains cord (zip-tied to the base inside); vents in the side wall
                    and mask
Blackout hood (black acrylic, glued): an open-bottom box over the stage with notches for the cassette leads. Its top
has one round window, the smallest circle that clears the iPhone 17 Pro's main camera and LiDAR sensor keep-out cones
(from Apple's dimensional drawing), covered by an amber acrylic disc glued underneath, and two stop strips that put
the main camera over the stage centre.

Usage:
  uv run cad/lightbox.py                                   # cut SVGs + printed straps + 3D assembly
  uv run cad/lightbox.py --black-t 2.9 --clear-t 2.95 --amber-t 2.8 --kerf 0.18     # after measuring
  uv run cad/lightbox.py --pcb 47.5 21.4 --pcb-hole 15.3 10 --strip-w 9.5 --cord-d 6   # measured parts
  uv run cad/lightbox.py --hood-h 160 --case-back 1.5      # lower hood; phone in a case

Outputs (paths relative to the project folder):
  svg/<name>-box-base.svg   black: base, front and back walls                (red = cut, blue = engrave)
  svg/<name>-box-mask.svg   black: mask, side walls, divider
  svg/<name>-hood.svg       black: hood walls, hood top, phone stop
  svg/<name>-clear.svg      clear: top plate (the diffuser sheet is taped under it; cut that with scissors)
  svg/<name>-amber.svg      amber: camera window patch
  stl/<name>-driver-strap.stl   printed, qty 2
  cad/<name>.step, stl/<name>-assembly.stl, images/<name>.glb   3D assembly
"""
import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
PROJECT = HERE.parent.parent
sys.path.insert(0, str(HERE.parents[3] / "lib"))

import shapely  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from lasercut import Shape2D, length, model_paths, write_model, write_svg  # noqa: E402

# iPhone 17 Pro rear features, from Apple's "iPhone 17 Pro Dimensional Drawings" (2025-09-09), detail D / sheet 3.
# Back view, mm from the phone's top edge and the side edge nearest the cameras. depth = distance from the surface
# the phone rests on (lens rings, 13.77 mm from the front glass) down to the base of the keep-out cone.
# name: (from side, from top, cone base dia, cone angle deg, depth)
IPHONE = {
    "ultra wide (cam 1)": (14.37, 14.37, 5.0, 125, 13.77 - 10.21),
    "main (cam 2)": (14.37, 33.61, 5.0, 90, 13.77 - 8.86),
    "telephoto (cam 3)": (32.36, 23.99, 5.0, 34, 13.77 - 8.02),
    "LiDAR (rear sensor)": (58.03, 34.16, 5.0, 84, 13.77 - 11.30),
}
PHONE_W, PHONE_L = 71.9, 150.0
FLASH = (58.03, 13.82, 6.8)  # inside the round window: turn the flash off
WINDOW_FOR = {"main": "main (cam 2)", "ultra-wide": "ultra wide (cam 1)", "tele": "telephoto (cam 3)",
              "lidar": "LiDAR (rear sensor)"}


def params():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--black-t", type=length, default=2.56, help="black acrylic thickness (mm): box, hood; measured 2.56")
    a("--clear-t", type=length, default=3.0, help="clear acrylic top plate thickness (mm)")
    a("--amber-t", type=length, default=2.8, help="amber acrylic thickness (mm); measured 2.8")
    a("--kerf", type=length, default=0.15, help="laser kerf (mm)")
    a("--fit", type=length, default=0.1, help="extra slot clearance (mm)")
    a("--window", type=length, nargs=2, default=[150.0, 150.0], help="lit stage window, x y (mm)")
    a("--margin", type=length, default=30.0, help="light chamber beyond the window, each side (mm); more = evener "
                                                  "light at the window edges. Grown automatically if the driver and "
                                                  "its cords need a deeper box")
    a("--height", type=length, default=40.0, help="inside height, base to the clear top (mm); LEDs to diffuser "
                                                  "~1-1.5x the row pitch for even light")
    a("--bay", type=length, default=0.0, help="electronics bay inside width (mm); 0 = just enough for the dimmer "
                                             "PCB and the driver side by side")
    a("--edge", type=length, default=4.0, help="plate overhang beyond the walls / outside the tab slots (mm)")
    a("--tab-w", type=length, default=15.0, help="tab width (mm)")
    a("--strip-w", type=length, default=9.5, help="LED strip width (mm), for the engraved placement guides; measured")
    a("--strip-pitch", type=length, default=25.0, help="LED strip row spacing (mm)")
    a("--strip-cut", type=length, default=50.0, help="LED strip cut interval (mm): rows are a whole number of these")
    a("--driver", type=length, nargs=3, default=[160.0, 30.0, 20.0], help="driver brick L W H (mm), L including its "
                                                                       "end tabs (measured ~155 body + tabs x 30 x 20)")
    a("--cord-room", type=length, nargs=2, default=[15.0, 25.0], help="straight run left free for the driver's stiff "
                                                                    "cords at its front (12 V out) and back (mains) "
                                                                    "ends (mm)")
    a("--pcb", type=length, nargs=2, default=[47.5, 21.4], help="dimmer PCB footprint lying flat, length (incl. the "
                                                             "green terminal block) x width (mm); measured")
    a("--pcb-hole", type=length, nargs=2, default=[15.3, 10.0], help="PCB screw hole centre from the board's "
                                                                   "pot-lead edge (opposite the green block) and "
                                                                   "from its nearer long edge (mm); measured")
    a("--pot-depth", type=length, default=20.0, help="room behind the front wall for the pot body and lugs (mm); "
                                                    "the pot is a 16 mm can (measured 15.2)")
    a("--pot-hole", type=length, default=7.2, help="potentiometer bushing hole (mm); bushing measured 6.74 (M7)")
    a("--switch", type=length, nargs=2, default=[0.0, 0.0], help="extra rocker switch cutout W H (mm) in the back "
                                                                "wall; 0 0 = none (the dimmer knob clicks off). "
                                                                "19.2 12.9 fits KCD1 rockers")
    a("--cord-d", type=length, default=6.0, help="mains cord diameter (mm; measured 5.9-6): it drops into a notch in the back "
                                                "wall's top edge (the moulded plug won't pass a gland)")
    a("--hood-h", type=length, default=200.0, help="hood height (mm); camera-to-stage distance ~ this + top")
    a("--case-back", type=length, default=0.0, help="phone case back thickness (mm), lifts the lenses")
    a("--window-for", nargs="+", choices=list(WINDOW_FOR), default=["main", "lidar"],
      help="features the round camera window must clear (each with its keep-out cone); the window is the smallest "
           "circle around them. Adding ultra-wide pushes it past the phone's edge")
    a("--case-side", type=length, default=0.0, help="phone case side wall thickness (mm), moves the stop")
    a("--gap", type=length, default=5.0, help="spacing between parts on the sheet (mm)")
    a("--name", default="blue-transilluminator", help="base name for output files")
    a("--model", action=argparse.BooleanOptionalAction, default=True, help="also export the 3D assembly + straps")
    return p.parse_args()


def slot(cx, cy, w, h, f):
    return box(cx - (w + f) / 2, cy - (h + f) / 2, cx + (w + f) / 2, cy + (h + f) / 2)


def tslot(u, top, f):
    """Captive-nut T-slot cut down from a wall's top edge at u: M3 screw slot + square/hex nut pocket."""
    return unary_union([box(u - 1.7 - f / 2, top - 12, u + 1.7 + f / 2, top + 1),
                        box(u - 2.9 - f / 2, top - 8.6, u + 2.9 + f / 2, top - 6)])


def hood(a, wx, wy, ccx, ccy, hz0, centre_window=False, phone_etch=True):
    """Blackout hood over a wx x wy stage window centred at (ccx, ccy), standing at height hz0.

    centre_window puts the round camera window (and the phone stops with it) on the hood centre instead of the main
    camera; phone_etch=False leaves out the engraved phone outline and labels.

    Returns (parts, place, info, outline): outline is the hood's footprint, engraved on the box top as a guide.
    """
    t, f, e, tw = a.black_t, a.fit, a.edge, a.tab_w
    ts = getattr(a, "slot_t", None) or t              # slot width across the sheet thickness
    parts, place = [], {}
    hi_x, hi_y = wx + 6, wy + 6                          # hood inside
    HX, HY = hi_x + 2 * t + 2 * e, hi_y + 2 * t + 2 * e  # hood top plate
    hood_outline = box(ccx - HX / 2, ccy - hi_y / 2 - t, ccx + HX / 2, ccy + hi_y / 2 + t)
    H = a.hood_h
    h_tabs_v = [H * 0.25, H * 0.75]
    # plug cut-outs: open-bottom notches in the front and back walls, centred plug_u along the wall (x), so the hood
    # drops over leads that stand out of the gel rig's ends (getattr: the original box has no such option)
    plug_u = getattr(a, "plug_u", None) or []
    pw, ph = getattr(a, "plug_notch", (0.0, 0.0))
    plug_cuts = [box(u - pw / 2, -1, u + pw / 2, ph) for u in plug_u]

    h_top_u_x = [-hi_x / 4, hi_x / 4]
    h_top_u_y = [-hi_y / 4, hi_y / 4]
    hs_x = [(-hi_x / 2 - t, "left"), (hi_x / 2, "right")]  # hood side walls (-x faces), relative to centre

    for u in plug_u:
        assert abs(u) + pw / 2 < hi_x / 2 - 2, f"plug cut-out at {u} runs into the hood's corner joint"
        assert ph < h_tabs_v[0] - tw / 2 - 2 or abs(u) + pw / 2 < hi_x / 2 - 2, "plug cut-out reaches a tab slot"
    for nm, yy in (("hood front", -hi_y / 2 - t), ("hood back", hi_y / 2)):
        body = box(-HX / 2, 0, HX / 2, H)
        if plug_cuts:
            body = body.difference(unary_union(plug_cuts))
        tabs = [box(u - tw / 2, H, u + tw / 2, H + t) for u in h_top_u_x]
        cuts = [slot(x + t / 2, v, ts, tw, f) for x, _ in hs_x for v in h_tabs_v]
        w = Shape2D(nm, unary_union([body, *tabs]), cutouts=cuts)
        parts.append(w)
        place[nm] = ("xz", ccx, ccy + yy + t, hz0)
    for x, nm in hs_x:
        body = box(-hi_y / 2, 0, hi_y / 2, H)
        if not plug_cuts:
            body = body.difference(box(-12, -1, 12, 10))   # lead notch at the bottom (no plug cut-outs)
        tabs = [box(-hi_y / 2 - t, v - tw / 2, -hi_y / 2, v + tw / 2) for v in h_tabs_v] + \
               [box(hi_y / 2, v - tw / 2, hi_y / 2 + t, v + tw / 2) for v in h_tabs_v] + \
               [box(u - tw / 2, H, u + tw / 2, H + t) for u in h_top_u_y]
        w = Shape2D(f"hood {nm}", unary_union([body, *tabs]))
        parts.append(w)
        place[w.name] = ("yz", ccx + x, ccy, hz0)

    # hood top: tab slots, round camera window (main camera over the stage centre), phone stop outline
    def down(side, top):        # phone back-view coords -> hood-top coords (phone screen up, cameras mirrored)
        ms, mt = IPHONE["main (cam 2)"][:2]
        return (ms - side, mt - top)            # x: toward the phone's camera side edge is +x; y: toward its top

    rest = t + a.case_back                       # lens glass is this much further from the aperture's far side
    holes, report = [], []
    for nm, (sd, tp, base_d, ang, depth) in IPHONE.items():
        x, y = down(sd, tp)
        r = base_d / 2 + (depth + a.case_back + t) * math.tan(math.radians(ang / 2)) + 1.0
        holes.append(Point(x, y).buffer(r, quad_segs=16))
        report.append((nm, x, y, r))
    # one round window: the smallest circle around the chosen features' keep-out circles
    need = unary_union([h for h, (nm, *_) in zip(holes, report) if nm in {WINDOW_FOR[k] for k in a.window_for}])
    win_r = shapely.minimum_bounding_radius(need)
    win_c = shapely.minimum_bounding_circle(need).centroid
    sx, sy = (-win_c.x, -win_c.y) if centre_window else (0.0, 0.0)   # move the phone so the window is centred
    if centre_window:
        report = [(nm, x + sx, y + sy, r) for nm, x, y, r in report]
        win_c = Point(0, 0)
    aperture = win_c.buffer(win_r, quad_segs=32)
    fx, fy = down(*FLASH[:2])
    fx, fy = fx + sx, fy + sy
    flash_open = aperture.intersects(Point(fx, fy).buffer(FLASH[2] / 2))
    amber_patch = win_c.buffer(win_r + 6, quad_segs=32)      # amber disc glued under the window
    assert amber_patch.bounds[0] > -hi_x / 2 and amber_patch.bounds[2] < hi_x / 2, "amber patch wider than the hood"
    ms, mt = IPHONE["main (cam 2)"][:2]
    edge_x, edge_y = ms + a.case_side + sx, mt + a.case_side + sy   # phone (case) camera-side edge and top edge
    # two stop strips, kept away from the camera corner: the ultra wide's keep-out cone spreads past the phone's own
    # corner, so anything standing up there would show at the edge of 0.5x shots
    stop = unary_union([box(edge_x + 0.3, edge_y - 120, edge_x + 6.3, edge_y - 38),
                        box(edge_x - PHONE_W + 8, edge_y + 0.3, edge_x - 36, edge_y + 6.3)])
    phone = box(edge_x - PHONE_W - 2 * a.case_side, edge_y - PHONE_L - 2 * a.case_side, edge_x, edge_y)
    covered = phone.buffer(-1).contains(aperture)            # the phone hides the whole window (no light leak)
    top_cuts = [slot(u, y + t / 2, tw, ts, f) for u in h_top_u_x for y in (-hi_y / 2 - t, hi_y / 2)] + \
               [slot(x + t / 2, u, ts, tw, f) for x, _ in hs_x for u in h_top_u_y]
    hood_top = Shape2D("hood top", box(-HX / 2, -HY / 2, HX / 2, HY / 2), cutouts=top_cuts + list(getattr(
        aperture, "geoms", [aperture])),
        etches=[*stop.geoms, phone.intersection(box(-HX / 2, -HY / 2, HX / 2, HY / 2))] if phone_etch else [],
        labels=[(edge_x + (HX / 2 - edge_x) / 2 + 3, -30, "iPhone 17 Pro", 4),
                (edge_x + (HX / 2 - edge_x) / 2 + 3, -37, "cameras down", 4)] if phone_etch else [])
    assert not stop.intersects(aperture), "phone stop runs over the window (leave ultra-wide out of --window-for)"
    parts.append(hood_top)
    place["hood top"] = ("xy", ccx, ccy, hz0 + H)
    for k, g in enumerate(stop.geoms):
        sp = Shape2D(f"phone stop {k + 1}", g)
        parts.append(sp)
        place[sp.name] = ("xy", ccx, ccy, hz0 + H + t)
    amber = Shape2D("amber window", amber_patch, thickness=a.amber_t)
    parts.append(amber)
    place["amber window"] = ("xy", ccx, ccy, hz0 + H - a.amber_t)

    info = dict(report=report, win=(win_c.x, win_c.y, win_r), flash_open=flash_open, covered=covered,
                amber_d=2 * (win_r + 6), win_d=2 * win_r,
                amber=amber_patch.bounds, hood=(HX, HY, H + t), cam_h=H + t + a.case_back)
    return parts, place, info, hood_outline


def design(a):
    t, tc, f, e, tw = a.black_t, a.clear_t, a.fit, a.edge, a.tab_w
    wx, wy = a.window
    dl, dw, dh = a.driver
    front_room, rear_room = a.cord_room
    pcb_l, pcb_w = a.pcb
    col_w = max(pcb_w, 17.0)                             # pot + PCB column by the divider
    margin = max(a.margin, (front_room + dl + rear_room - wy) / 2)   # the driver runs front to back in the bay
    cx, cy = wx + 2 * margin, wy + 2 * margin           # light chamber inside
    strap_half = dw / 2 + 15.5                           # driver strap half-width across its flanges
    bay = a.bay or 3 + col_w + 2 + dw / 2 + strap_half + 1  # pot + PCB by the divider, driver + straps beside
    hin = a.height
    X = 2 * e + 3 * t + cx + bay                       # left wall | chamber | divider | bay | right wall
    Y = cy + 2 * t + 2 * e                               # front and back walls set in by e from the plates' edges
    xl, xd, xr = e, e + t + cx, X - e - t                # left wall, divider, right wall (their -x faces)
    yf, yb = e, Y - e - t                                # front wall, back wall (their -y faces)
    z0, z1 = t, t + hin                                  # base top, top plate underside
    bx0, bx1 = xd + t, xr                                # bay inside, x
    ccx, ccy = e + t + cx / 2, Y / 2                     # chamber / stage centre
    parts, place = [], {}

    # ---- walls ------------------------------------------------------------------------------------------------
    tabs_v = [z0 + hin * k for k in (0.25, 0.75)]       # side/divider tabs through the front and back walls
    xs_wall = [(xl, "left"), (xd, "divider"), (xr, "right")]
    bottom_u_x = [ccx - cx / 4, ccx + cx / 4, (bx0 + bx1) / 2]   # front/back bottom tabs, x
    bottom_u_y = [yf + t + cy / 4, yf + t + 3 * cy / 4]          # side/divider bottom tabs, y
    screws_x = [ccx - cx / 3, ccx + cx / 3, bx1 - 10]             # top screws into the front and back walls
    dx = bx1 - 1 - strap_half                                    # driver centre line, along the outer wall
    px = bx0 + 3 + col_w / 2                                     # pot (front wall), PCB, switch (back wall)
    cord_x = dx                                                  # mains cord runs straight back to its notch
    screws = [(x, y + t / 2) for x in screws_x for y in (yf, yb)]

    def fb_wall(name, rear):
        body = box(0, z0, X, z1)
        tabs = [box(u - tw / 2, 0, u + tw / 2, z0) for u in bottom_u_x]
        cuts = [slot(x + t / 2, v, t, tw, f) for x, _ in xs_wall for v in tabs_v]
        cuts += [tslot(x, z1, f) for x in screws_x]
        circles = []
        bc = (bx0 + bx1) / 2
        if rear:   # mains cord notch from the top edge, closed by the top plate; zip-tied to the base inside
            cuts.append(unary_union([box(cord_x - a.cord_d / 2, z1 - 14, cord_x + a.cord_d / 2, z1 + 1),
                                     Point(cord_x, z1 - 14).buffer(a.cord_d / 2)]))
            if a.switch[0]:   # behind the PCB, clear of the driver: dimmer out -> switch -> strips (divider notch)
                cuts.append(slot(px, (z0 + z1) / 2, *a.switch, 0))
            labels = [(px, z1 - 5, "PWR", 4)] if a.switch[0] else []
        else:
            circles.append((px, (z0 + z1) / 2, a.pot_hole))
            labels = [(px, z1 - 5, "DIM", 4)]
        return Shape2D(name, unary_union([body, *tabs]), cutouts=cuts, circles=circles, labels=labels)

    parts += [fb_wall("front wall", False), fb_wall("back wall", True)]
    place["front wall"] = ("xz", 0, yf + t, 0)
    place["back wall"] = ("xz", 0, yb + t, 0)

    for x, nm in xs_wall:
        body = box(yf + t, z0, yb, z1)
        tabs = [box(yf, v - tw / 2, yf + t, v + tw / 2) for v in tabs_v] + \
               [box(yb, v - tw / 2, yb + t, v + tw / 2) for v in tabs_v] + \
               [box(u - tw / 2, 0, u + tw / 2, z0) for u in bottom_u_y]
        cuts = []
        if nm == "divider":   # wire pass from the strips into the bay, at the back, on the base
            body = body.difference(box(yb - 30, z0 - 1, yb - 12, z0 + 8))
        if nm == "right":     # bay vents
            cuts += [box(yf + t + 20 + 14 * k, z0 + 8, yf + t + 26 + 14 * k, z1 - 8) for k in range(int((cy - 40) / 14))]
        wall = Shape2D(f"{nm} wall" if nm != "divider" else "divider", unary_union([body, *tabs]), cutouts=cuts)
        parts.append(wall)
        place[wall.name] = ("yz", x, 0, 0)

    # ---- base: slots for every wall's bottom tabs, strip guides, driver outline + strap holes, feet -----------
    base_cuts = [slot(u, yf + t / 2, tw, t, f) for u in bottom_u_x] + \
                [slot(u, yb + t / 2, tw, t, f) for u in bottom_u_x] + \
                [slot(x + t / 2, u, t, tw, f) for x, _ in xs_wall for u in bottom_u_y]
    n_rows = max(1, int(cy / a.strip_pitch))
    rows_y = [ccy + (i - (n_rows - 1) / 2) * a.strip_pitch for i in range(n_rows)]
    row_l = a.strip_cut * int((cx - 10) / a.strip_cut)  # whole cut segments, centred under the window
    strips = [box(ccx - row_l / 2, y - a.strip_w / 2, ccx + row_l / 2, y + a.strip_w / 2) for y in rows_y]
    dy1 = yb - rear_room
    dy0 = dy1 - dl
    driver_fp = box(dx - dw / 2, dy0, dx + dw / 2, dy1)
    strap_off = dw / 2 + 0.25 + 3 + 4                       # strap flange hole from the driver centre line
    py0 = yf + t + a.pot_depth                              # PCB lies flat behind the pot, pot leads forward,
    pcb_zone = py0 + pcb_l                                  # terminal block toward the back
    pcb_fp = box(px - pcb_w / 2, py0, px + pcb_w / 2, pcb_zone)
    pcb_hole = (px - pcb_w / 2 + a.pcb_hole[1], py0 + a.pcb_hole[0], 3.4)   # nearer long edge toward the divider
    strap_y = [max(dy0 + 20, pcb_zone + 9), dy1 - 20]     # on the body, not its end tabs; flanges clear the PCB
    strap_holes = [(dx + s * strap_off, y, 3.4) for y in strap_y for s in (-1, 1)]
    feet = [(x, y, 12) for x in (12, X - 12) for y in (12, Y - 12)]
    tie = [box(cord_x + s - 1.5, yb - 22, cord_x + s + 1.5, yb - 18) for s in (-8, 8)]   # zip-tie slots, cord anchor
    base = Shape2D("base", box(0, 0, X, Y), cutouts=base_cuts + tie, circles=strap_holes + [pcb_hole],
                   etches=strips + [driver_fp, pcb_fp],
                   marks=feet)
    parts.append(base)
    place["base"] = ("xy", 0, 0, 0)
    driver_ok = (dy0 >= yf + t + front_room and dx - strap_half >= bx0 and
                 (dy0 >= pcb_zone or dx - dw / 2 >= bx0 + 3 + col_w + 2) and strap_y[0] < strap_y[1])

    # ---- clear top + black mask -----------------------------------------------------------------------------
    screw_holes = [(x, y, 3.4) for x, y in screws]
    clear = Shape2D("clear top", box(0, 0, X, Y), circles=screw_holes, thickness=tc,
                    etches=[box(e + t + 1, yf + t + 1, xd - 1, yb - 1)])   # diffuser outline (tape it underneath)
    parts.append(clear)
    place["clear top"] = ("xy", 0, 0, z1)
    window = box(ccx - wx / 2, ccy - wy / 2, ccx + wx / 2, ccy + wy / 2)
    vents = [box(bx0 + 8, yf + t + 25 + 10 * k, bx1 - 8, yf + t + 28 + 10 * k) for k in range(int((cy - 50) / 10))]
    vents = [v for v in vents if not any(Point(x, y).buffer(5).intersects(v) for x, y in screws)]

    hz0 = z1 + tc + t                                    # hood sits on the mask
    h_parts, h_place, h_info, hood_outline = hood(a, wx, wy, ccx, ccy, hz0)
    mask = Shape2D("mask", box(0, 0, X, Y).difference(window), circles=screw_holes, cutouts=vents,
                   etches=[hood_outline],
                   labels=[(ccx, yf + t / 2 + 1, "STAGE", 4)])
    parts.append(mask)
    place["mask"] = ("xy", 0, 0, z1 + tc)

    parts += h_parts
    place.update(h_place)

    info = dict(X=X, Y=Y, Z=z1 + tc + t, cx=cx, cy=cy, rows=n_rows, row_l=row_l, strip_m=n_rows * row_l / 1000, bay=bay,
                driver_ok=driver_ok, pcb_zone=pcb_zone, dy0=dy0, stage_z=z1 + tc + t,
                strap=(dw, dh, strap_off, strap_y), **h_info)
    return parts, place, info


def strap_stl(a, info, out):
    """Printed hold-down strap for the driver brick: a bridge over it with two M3 flanges."""
    import build123d as b
    dw, dh, off, _ = info["strap"]
    w, th = 15.0, 3.0
    iw, ih = dw + 0.5, dh + 0.3
    with b.BuildPart() as s:
        with b.BuildSketch(b.Plane.XZ):
            outer = b.Rectangle(iw + 2 * th, ih + th, align=(b.Align.CENTER, b.Align.MIN))
            b.Rectangle(iw, ih, align=(b.Align.CENTER, b.Align.MIN), mode=b.Mode.SUBTRACT)
            with b.Locations(*[(sgn * (iw / 2 + th + 6), 0) for sgn in (-1, 1)]):
                b.Rectangle(12.5, th, align=(b.Align.CENTER, b.Align.MIN))
        b.extrude(amount=w / 2, both=True)
        for sgn in (-1, 1):
            with b.Locations((sgn * off, 0, th)):
                b.Hole(1.7, th)
    b.export_stl(s.part, str(out))


def main():
    a = params()
    parts, place, info = design(a)
    sheets = {"-box-base": (a.black_t, [["base", "front wall", "back wall"]]),
              "-box-mask": (a.black_t, [["mask", "left wall", "right wall", "divider"]]),
              "-hood": (a.black_t, [["hood front", "hood back"], ["hood left", "hood right"],
                                    ["hood top", "phone stop 1", "phone stop 2"]]),
              "-clear": (a.clear_t, [["clear top"]]),
              "-amber": (a.amber_t, [["amber window"]])}
    by = {p.name: p for p in parts}
    for sfx, (th, cols) in sheets.items():
        svg = PROJECT / "svg" / f"{a.name}{sfx}.svg"
        sw, sh = write_svg([by[n] for c in cols for n in c], svg, f"Blue transilluminator{sfx}, {th} mm", a.kerf,
                           a.gap, cols)
        print(f"wrote {svg.relative_to(PROJECT)}  (sheet {sw:.0f} x {sh:.0f} mm, {th} mm)")
    i = info
    print(f"light box {i['X']:.0f} x {i['Y']:.0f} x {i['Z']:.0f} mm; stage window {a.window[0]:g} x {a.window[1]:g} mm, "
          f"chamber {i['cx']:g} x {i['cy']:g} x {a.height:g} mm")
    print(f"LED strips: {i['rows']} rows of {i['row_l']:g} mm ({i['row_l'] / a.strip_cut:g} x {a.strip_cut:g} mm "
          f"segments) at {a.strip_pitch:g} mm, {i['strip_m']:.2f} m total; electronics bay {i['bay']:g} mm wide")
    if not i["driver_ok"]:
        print(f"** driver {a.driver} + straps don't fit beside the dimmer column ({a.pcb[1]:g} mm PCB) "
              f"in a {i['bay']:g} mm bay: use --bay 0 (auto) **")
    print(f"hood {i['hood'][0]:.0f} x {i['hood'][1]:.0f} x {i['hood'][2]:.0f} mm; main camera ~{i['cam_h'] + 4:.0f} mm "
          f"above the stage")
    d = i["cam_h"] + 4 - 6                  # to the gel, ~6 mm above the stage in a cassette
    for nm, hf, vf in (("0.5x ultra wide", 106.3, 90.0), ("1x main", 71.6, 57.1), ("2x main crop", 39.6, 30.3)):
        print(f"  {nm:16s} sees ~{2 * d * math.tan(math.radians(hf / 2)):.0f} x "
              f"{2 * d * math.tan(math.radians(vf / 2)):.0f} mm at the gel")
    for nm, x, y, r in i["report"]:
        print(f"  keep-out {nm:20s} at ({x:6.2f}, {y:6.2f}) r {r:.1f} mm from the hood-top centre")
    wx_, wy_, wr = i["win"]
    print(f"round window for {' + '.join(a.window_for)}: \u00d8{2 * wr:.1f} mm at ({wx_:.2f}, {wy_:.2f}); amber disc "
          f"\u00d8{2 * wr + 12:.1f} mm")
    if i["flash_open"]:
        print("  the flash sits over the window: turn it off, or it glares off the amber")
    if not i["covered"]:
        print("** the window reaches past the phone's edge: room light gets in around it **")
    if a.model:
        try:
            out = write_model(parts, place, a.black_t, a.name, model_paths(PROJECT, a.name),
                              colours={**{p.name: (0.12, 0.12, 0.14) for p in parts},
                                       "clear top": (0.85, 0.9, 1.0), "amber window": (1.0, 0.55, 0.0)})
            strap = PROJECT / "stl" / f"{a.name}-driver-strap.stl"
            strap_stl(a, info, strap)
        except ImportError:
            print("skipped 3D model: build123d not installed (run with `uv run cad/lightbox.py`)")
        else:
            for f in [*out.values(), strap]:
                print(f"wrote {f.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
