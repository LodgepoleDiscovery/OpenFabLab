#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d", "numpy", "shapely>=2", "matplotlib"]
# ///
"""3D-printed electrode holders for the egel-tray: a platinum wire in the gel face and a 4 mm banana socket.

They replace the laser-cut electrode plates (foil tape and an alligator clip). Each holder straddles the side walls
like the plates: a bar on the wall tops, an ear outside each wall, the body hanging in the buffer reservoir. It sits
at the outer end of its reservoir, back face against the window's end, and lifts straight out.

V2 (2026-11-25, after the first print):
  - The socket runs along the tray (along the run), in a long boss outboard of one side wall, and the plug goes in
    from the tray's end, like a normal gel box. V1 had it across the tray, in a pocket too short for the socket
    with its lug straight, and a teardrop hole that let it sag.
  - Built for the 3-spacer tray by default (that's the one that was cut). V1 was generated for 2 spacers, so its
    boss landed on the stack 2.6 mm early and held the holder up off the floor. The boss now clears the stack by
    --boss-gap.
  - The socket's whole length fits straight in the pocket (--socket-l behind the flange, lug included). Its thread
    passes through a clearance hole in --panel of PETG and the socket's own nut clamps it. The nut drops into a slot
    behind the panel (open at the top, under the cap) whose sides hold its flats, so it can't turn: tighten by
    turning the socket by its lug. The first V2 print had an undersized hole for the thread to cut
    into, and it was too tight.
  - The block round the panel and nut slot hangs outside the tray, down to just above the bench, and its face
    drops over the tray's outer end (the lip), so pushing the plug in can't slide the holder toward the gel;
    pulling it out presses the back face against the window's end. Lifting is free, and the slots over the side
    walls are open end to end (an earlier V2 draft hooked the wall ends and closed them off).

Wire: in a channel recessed into the gel face (--wire-v up), between notches in the body's bottom edge; through the
socket-side notch to the back, up a groove on the back face, along a slot in the top of the bar over the wall, into
the pocket and onto the lug. Seal the groove and slot with epoxy (only the wire in the gel-face channel may touch
buffer); a press-fit cap closes the pocket over the live lug.

Two STLs, mirror images (one for each end), so both sockets are on the same side of the tray. Print each standing on
its top face (bar and boss on the plate), no supports.

  uv run cad/electrode3d.py                   # 3-spacer tray
  uv run cad/electrode3d.py --spacers 2       # takes any tray.py option, so it matches the cut tray
  uv run cad/electrode3d.py --socket-l 26 --hole-d 8.1

Outputs: stl/<name>-electrode-a.stl, -b.stl, -cap.stl, images/<name>-electrode.png
(Uses manifold3d. comb3d.py avoids it because Smart App Control blocks its DLL on the Windows lab PC; run this one
under WSL.)
"""
import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from manifold3d import CrossSection, Manifold  # noqa: E402

import tray  # noqa: E402


def own_params(argv):
    p = argparse.ArgumentParser(add_help=False)
    a = p.add_argument
    a("--body-t", type=float, default=5.0, help="holder thickness along the run (mm)")
    a("--lift", type=float, default=0.3, help="body bottom above the back plate; the bar on the walls sets the height (mm)")
    a("--end-gap", type=float, default=0.15, help="back face to the window's end (mm)")
    a("--lip-gap", type=float, default=0.3, help="lip to the tray's outer end face (mm)")
    a("--lip-bot", type=float, default=0.5, help="lip bottom above the back plate's top; the bench is a plate below (mm)")
    a("--wire-v", type=float, default=2.5, help="platinum wire (centre of its channel) above the back plate (mm)")
    a("--channel-w", type=float, default=1.4, help="height of the wire channel in the gel face (mm)")
    a("--channel-d", type=float, default=0.8, help="depth of the wire channel: wire up to ~0.5 mm stays below the face (mm)")
    a("--wire-in", type=float, default=3.0, help="wire notches this far in from the body's ends (mm)")
    a("--wire-slot", type=float, default=1.0, help="width of the wire notches (mm)")
    a("--groove", type=float, default=1.5, help="width and depth of the back groove and top slot (mm)")
    # socket: 4 mm banana panel socket, M8 thread (7.74 mm major dia, measured), 10.5 x 3 mm flange, 6.68 mm sleeve, 4.8 mm lug, 28.3 mm overall
    a("--hole-d", type=float, default=8.4, help="clearance hole for the thread (7.74 mm measured); the nut clamps it (mm)")
    a("--flange-d", type=float, default=10.5, help="socket flange diameter (mm)")
    a("--socket-l", type=float, default=25.3, help="socket length behind the flange, lug straight (28.3 - 3) (mm)")
    a("--panel", type=float, default=4.0, help="PETG between the flange and the nut; thread ~8.5-9 mm, nut 3.04 mm (mm)")
    a("--nut-af", type=float, default=10.03, help="nut across the flats (measured); 11.6 across the corners, 3.04 thick (mm)")
    a("--nut-fit", type=float, default=0.15, help="clearance per side between the nut's flats and its slot; the slot holds it from turning (mm)")
    a("--nut-l", type=float, default=5.0, help="nut slot length along the socket: 3.04 mm nut (measured) + room to start it on the thread (mm)")
    a("--pocket-w", type=float, default=8.0, help="pocket width: 6.68 mm sleeve, 4.8 mm lug (mm)")
    a("--side", type=float, default=2.0, help="boss walls beside the pocket (mm)")
    a("--end-wall", type=float, default=1.5, help="boss wall beyond the lug's end (mm)")
    a("--boss-gap", type=float, default=0.6, help="boss clearance above the spacer stack (mm)")
    a("--floor-t", type=float, default=1.2, help="material under the hole and pocket (mm)")
    # cap
    a("--lid-t", type=float, default=1.6, help="cap thickness; it sits flush in a recess round the pocket (mm)")
    a("--ledge", type=float, default=0.8, help="recess beyond the pocket on each side, the ledge the cap rests on (mm)")
    a("--lid-fit", type=float, default=0.15, help="clearance per side between the cap and its recess (mm)")
    a("--rail-t", type=float, default=1.2, help="thickness of the cap's two press-fit rails (mm)")
    a("--rail-d", type=float, default=2.2, help="how far the rails reach down into the pocket (mm)")
    a("--rail-fit", type=float, default=0.1, help="clearance per side between the rails and the pocket walls (mm)")
    a("--rib", type=float, default=0.25, help="crush ribs on the rails stand this proud: interference = rib - rail-fit (mm)")
    e, rest = p.parse_known_args(argv)
    if not any(r.startswith("--spacers") for r in rest):
        rest += ["--spacers", "3"]                          # the tray that was cut
    return e, rest


def ccw(pts):
    """CrossSection keeps only positively wound polygons: make sure this one is counter-clockwise."""
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def build(a, e, info):
    """Holder A in tray coordinates: x across the lanes (0 = centre, socket on +x), y along the run (0 = the
    window's end at the well end, gel toward +y), z up from the back plate."""
    H, hb, so, eo, stack = info["H"], info["hb"], info["so"], info["eo"], info["stack"]
    top = H + a.top_bar
    y0 = e.end_gap                                        # back face
    y1 = y0 + e.body_t                                    # gel face
    ye = -a.bar                                           # tray's outer end face (frame and back plate)
    yl1 = ye - e.lip_gap                                  # the outside block's face, over the tray's end
    r = e.hole_d / 2
    boss_bot = stack + e.boss_gap
    assert H - a.ear_drop > boss_bot, "ears reach the boss's floor level"
    assert boss_bot < H - 1, "spacer stack too deep for the walls"

    # straddle: body between the walls, bar over them, ears outside; the slots for the walls are open end to end
    body = box(-hb, hb, y0, y1, e.lift, H)
    bar = box(-eo, eo, y0, y1, H, top)
    ears = box(-eo, -so, y0, y1, H - a.ear_drop, H) + box(so, eo, y0, y1, H - a.ear_drop, H)

    # socket along -y (flange out past the tray's end), axis in the middle of the pocket
    pw, sd = e.pocket_w, e.side
    xc = so + sd + pw / 2
    zc = boss_bot + e.floor_t + 4.0                       # thread radius, so the axis doesn't move with --hole-d
    py1 = y1 - e.end_wall                                 # pocket's inner end, beyond the lug
    Yf = py1 - (e.socket_l + 1.0)                         # flange face (1 mm spare for the lug)
    yn0, yn1 = Yf + e.panel, Yf + e.panel + e.nut_l      # nut slot
    py0 = yn1                                             # pocket for the sleeve and lug
    nw = e.nut_af + 2 * e.nut_fit                        # slot width: flats against its sides, so the nut can't turn
    nut_c = e.nut_af / math.cos(math.radians(30))         # across the corners (corners up and down in the slot)
    assert nw < nut_c - 0.6, "--nut-fit too loose: the nut could turn in its slot"
    bx1 = xc + pw / 2 + sd
    boss = box(so, bx1, Yf, y1, boss_bot, top)
    # outside the tray: a wider block round the panel and the nut slot, down to just above the bench; its face
    # over the tray's end is the lip
    assert yn1 < yl1 - 1.0, "nut slot reaches the tray's end: shorten --nut-l or lengthen --socket-l"
    hx0, hx1 = xc - nw / 2 - sd, xc + nw / 2 + sd
    head = box(min(so, hx0), max(bx1, hx1), Yf, yl1, e.lip_bot, top)
    nut_bot = zc - nut_c / 2 - 0.1                       # the nut stands on a corner, on the axis; the thread centres it
    assert nut_bot > e.lip_bot + 1.0, "nut slot runs out of the bottom of the outside block"
    solid = body + bar + ears + boss + head
    assert zc + r + 1.0 <= top - e.lid_t, "no material over the socket hole"

    # hole along y: truncated teardrop, flat at -r (it prints as a short bridge when printed upside down); round
    # elsewhere, so the thread bears on a true circle
    k = r * math.sqrt(2)
    pts = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(-math.pi / 4, 5 * math.pi / 4, 64)]
    pts += [(-(k - r), -r), (k - r, -r)]                  # (x, z) relative to the axis: the clipped tip
    # CrossSection (a, b) extruded along z by h, then rotate([-90, 0, 0]): (a, b, h) -> (x = a, y = h, z = -b)
    hole = (CrossSection([ccw([(x, -z) for x, z in pts])]).extrude(e.panel + 2)
            .rotate([-90, 0, 0]).translate([xc, Yf - 1, zc]))
    # pocket floor 0.3 above the hole's flat (not coplanar with it); the 6.68 mm sleeve still clears it
    pocket = box(xc - pw / 2, xc + pw / 2, py0 - 0.5, py1, zc - r + 0.3, top + 1)
    nut = box(xc - nw / 2, xc + nw / 2, yn0, yn1, nut_bot, top + 1)

    # wire: notches at the bottom edge, recessed channel on the gel face, groove up the back, slot over the wall
    g, ws, cw, cd = e.groove, e.wire_slot, e.channel_w, e.channel_d
    uw = hb - e.wire_in
    zt, zb = e.wire_v + cw / 2, e.wire_v - cw / 2
    assert zb > e.lift + 0.8, "wire channel runs off the body's bottom edge"
    notches = (box(uw - ws / 2, uw + ws / 2, y0 - 1, y1 + 1, e.lift - 1, zt + 0.2)
               + box(-uw - ws / 2, -uw + ws / 2, y0 - 1, y1 + 1, e.lift - 1, zt + 0.2))
    cb = min(cd - 0.1, cw - 0.4)                          # chamfer stops 0.1 short of the face (no sliver)
    prof = [(y1 + 1, zt), (y1 - cd, zt), (y1 - cd, zb + cb), (y1 - cd + cb, zb), (y1 + 1, zb)]   # (y, z)
    chan = (CrossSection([ccw([(-z, y) for y, z in prof])]).extrude(2 * uw)
            .rotate([0, 90, 0]).translate([-uw, 0, 0]))
    lt = e.lid_t
    groove = box(uw - g / 2, uw + g / 2, y0 - 1, y0 + g, e.lift - 1, top + 1)
    slot = box(uw - g / 2, xc - pw / 2 + 0.5, y0, y0 + g, top - lt - g, top + 1)

    # cap recess round the pocket, fingernail notch at the flange end
    L = e.ledge
    assert L < sd - 0.8, "--ledge leaves the boss walls too thin"
    recess = (box(xc - pw / 2 - L, xc + pw / 2 + L, py0 - 1, py1 + L, top - lt, top + 1)
              + box(xc - nw / 2 - L, xc + nw / 2 + L, yn0 - L, yn1 + L, top - lt, top + 1))
    nail = box(xc - 2.5, xc + 2.5, yn0 - L - 1.2, yn0 - L + 0.1, top - lt, top + 1)
    holder = solid - hole - nut - pocket - notches - chan - groove - slot - recess - nail

    # press-fit cap: lid in the recess, two rails along the pocket's long walls with crush ribs; the rails stay
    # above the socket (thread r 4, sleeve r 3.34)
    f, rt, rd, rf = e.lid_fit, e.rail_t, e.rail_d, e.rail_fit
    lid = (box(xc - pw / 2 - L + f, xc + pw / 2 + L - f, py0, py1 + L - f, top - lt, top)
           + box(xc - nw / 2 - L + f, xc + nw / 2 + L - f, yn0 - L + f, yn1 + L - f, top - lt, top))
    zr0 = top - lt - rd
    assert zr0 > zc + 4.0 + 0.2, f"cap rails ({zr0:.1f}) would touch the socket thread ({zc + 4:.1f}): lower --rail-d"
    ry0, ry1 = py0 + 0.5, py1 - 0.5
    cap = lid
    for sgn in (-1, 1):
        xo = xc + sgn * (pw / 2 - rf)                      # rail's outer face
        cap += box(min(xo, xo - sgn * rt), max(xo, xo - sgn * rt), ry0, ry1, zr0, top - lt + 0.01)
        for j in range(4):
            yc = ry0 + (j + 0.5) * (ry1 - ry0) / 4
            cap += box(min(xo, xo + sgn * e.rib), max(xo, xo + sgn * e.rib), yc - 0.4, yc + 0.4, zr0, top - lt + 0.01)

    geo = dict(xc=xc, zc=zc, Yf=Yf, py=(py0, py1), yn=(yn0, yn1), bx1=max(bx1, hx1), boss_bot=boss_bot, top=top,
               uw=uw, y=(y0, y1), lip=yl1, cap=cap, wire_len=2 * uw + e.body_t + (top - e.wire_v) + (xc - uw) + py1 - y0)
    return holder, geo


def mesh_arrays(m):
    mesh = m.to_mesh()
    return np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts)


def write_stl(m, path, label):
    v, f = mesh_arrays(m)
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, tri
    with open(path, "wb") as fh:
        fh.write(label.encode()[:80].ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes())
        fh.write(rec.tobytes())


def raster(v, f, view, size=700, color=(0.30, 0.55, 0.85)):
    """Tiny z-buffer renderer: orthographic view along `view`, flat shaded (from microplate-angled-stand)."""
    d = np.asarray(view, float); d /= np.linalg.norm(d)
    up = np.array([0, 0, 1.0]) - d[2] * d
    up = up / np.linalg.norm(up) if np.linalg.norm(up) > 1e-9 else np.array([0, 1.0, 0])
    right = np.cross(d, up)
    p = (v - v.mean(axis=0)) @ np.c_[right, up, -d]
    scale = (size - 40) / np.ptp(p[:, :2], axis=0).max()
    xy = (p[:, :2] - p[:, :2].min(axis=0)) * scale + 20
    W, H = (np.ptp(xy, axis=0) + 40).astype(int)
    img = np.ones((H, W, 3)); zbuf = np.full((H, W), -np.inf)
    light = np.array([0.35, -0.55, 0.75]); light /= np.linalg.norm(light)
    for tri in f:
        a, b, c = xy[tri]; za, zb, zc = p[tri, 2]
        n = np.cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]])
        if np.linalg.norm(n) < 1e-12:
            continue
        n /= np.linalg.norm(n)
        if n @ -d <= 0:
            continue
        s = 0.35 + 0.65 * max(n @ light, 0)
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-9:
            continue
        l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / den
        l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / den
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        z = l1 * za + l2 * zb + l3 * zc
        ys, xs = np.nonzero(inside)
        gy, gx = H - 1 - (ys + y0), xs + x0
        ok = (gy >= 0) & (gy < H) & (gx >= 0) & (gx < W)
        gy, gx, z = gy[ok], gx[ok], z[ys[ok], xs[ok]]
        near = z > zbuf[gy, gx]
        zbuf[gy[near], gx[near]] = z[near]
        img[gy[near], gx[near]] = np.array(color) * s
    return img




def render(holder, a, e, info, geo, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    v, f = mesh_arrays(holder + geo["cap"].translate([0, 0, 12]))      # cap shown lifted off its recess
    fig = plt.figure(figsize=(16, 11))
    views = [((-0.7, 1.5, -0.9), "3/4 from the gel side (wire channel)"),
             ((0.9, -1.2, -0.9), "3/4 from the tray end (socket end, lip)"),
             ((0.35, -0.3, -1.0), "from above (pocket, slot, cap lifted)")]
    for k, (view, title) in enumerate(views):
        ax = fig.add_subplot(2, 3, k + 1)
        ax.imshow(raster(v, f, view, size=650)); ax.set_title(title, fontsize=10); ax.axis("off")

    t, H, X, W, so = a.thickness, info["H"], info["X"], info["W"], info["so"]
    stack, top, xc, zc, Yf = info["stack"], geo["top"], geo["xc"], geo["zc"], geo["Yf"]
    y0, y1 = geo["y"]
    sl, fl = e.socket_l, e.flange_d / 2

    # plan view of the well-end corner: frame, window, wall, holder footprint, socket
    ax = fig.add_subplot(2, 2, 3)
    ax.add_patch(Rectangle((-W / 2, -a.bar), W, a.bar + 40, fc="#eee", ec="#999"))           # frame (part)
    win_w = info["win"][0]
    ax.add_patch(Rectangle((-win_w / 2, 0), win_w, 40, fc="#cfe8ff", ec="#999"))             # window / reservoir
    for sgn in (-1, 1):
        x0 = X / 2 if sgn > 0 else -X / 2 - t
        ax.add_patch(Rectangle((x0, -a.notch), t, 40 + a.notch, fc="#bcd", ec="#678"))    # side walls
    for poly in holder.project().to_polygons():
        pp = np.asarray(poly)
        ax.fill(pp[:, 0], pp[:, 1], fc="#c96", ec="#630", alpha=0.85, lw=0.8)
    ax.add_patch(Rectangle((xc - fl, Yf - 3), 2 * fl, 3, fc="#d33", ec="#700"))              # flange
    ax.add_patch(Rectangle((xc - 4, Yf), 8, 9, fc="#bbb", ec="#555", alpha=0.8))             # thread
    ax.add_patch(Rectangle((xc - e.nut_af / 2, Yf + e.panel), e.nut_af, 3.04, fc="#888", ec="#333", alpha=0.9))  # nut, flats against the slot sides
    ax.add_patch(Rectangle((xc - 3.34, Yf + 9), 6.68, 5, fc="#d33", ec="#700", alpha=0.8))   # sleeve
    ax.add_patch(Rectangle((xc - 2.4, Yf + 14), 4.8, sl - 14, fc="#ccc", ec="#555", alpha=0.8))  # stub + lug
    ax.annotate("plug goes in here, toward the gel;\nthe lip over the tray's end takes the push",
                (xc, Yf - 3), (xc - 75, Yf - 14), arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.annotate("gel this way", (0, 38), (-10, 30), arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.annotate("window end", (-20, 0), (-30, -8), arrowprops=dict(arrowstyle="->"), fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-W / 2 - 3, W / 2 + 6); ax.set_ylim(Yf - 18, 40)
    ax.set_title("Top view, well-end corner (holder A); B is its mirror image at the far end", fontsize=10)

    # section along the socket axis
    ax = fig.add_subplot(2, 2, 4)
    ax.add_patch(Rectangle((-a.bar, -t), a.bar + 40, t, fc="#ddd", ec="#888"))              # back plate
    ax.add_patch(Rectangle((-a.bar, 0), a.bar + 40, stack, fc="#ddd", ec="#888"))           # spacer frames (side border)
    sec = holder.rotate([0, 90, 0]).slice(-xc)                                               # plane x = xc
    for poly in sec.to_polygons():
        pp = np.asarray(poly)
        ax.fill(pp[:, 1], pp[:, 0], fc="#c96", ec="#630", lw=1, zorder=3)
    csec = geo["cap"].rotate([0, 90, 0]).slice(-(xc + e.pocket_w / 2 - e.rail_fit - e.rail_t / 2))
    for poly in csec.to_polygons():
        pp = np.asarray(poly)
        ax.fill(pp[:, 1], pp[:, 0], fc="#7a7", ec="#353", lw=1, zorder=4)
    ax.add_patch(Rectangle((Yf - 3, zc - fl), 3, 2 * fl, fc="#d33", ec="#700", zorder=5))
    ax.add_patch(Rectangle((Yf, zc - 4), 9, 8, fc="#bbb", ec="#555", zorder=2))
    ax.add_patch(Rectangle((Yf + e.panel, zc - 5.8), 3.04, 11.6, fc="#888", ec="#333", zorder=2))   # nut
    ax.add_patch(Rectangle((Yf + 9, zc - 3.34), 5, 6.68, fc="#d33", ec="#700", zorder=2))
    ax.add_patch(Rectangle((Yf + 14, zc - 0.3), sl - 14, 0.6, fc="#777", ec="#555", zorder=2))
    ax.annotate("tray end", (-a.bar, stack), (-a.bar - 4, stack + 16), arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.annotate("nut", (Yf + e.panel + 1, zc - 5.8), (Yf - 6, zc - 14),
                arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.annotate("cap (green)", (geo["py"][0] + 8, top - 0.8), (geo["py"][0] + 12, top + 6),
                arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.annotate(f"boss clears the stack by {e.boss_gap:g} mm", (Yf + 20, geo["boss_bot"]), (Yf + 5, -9),
                arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.set_aspect("equal"); ax.set_xlim(Yf - 8, y1 + 12); ax.set_ylim(-12, top + 10)
    ax.set_title("Section along the socket axis (gel to the right)", fontsize=10)
    fig.subplots_adjust(left=0.04, right=0.98, top=0.96, bottom=0.04, wspace=0.12, hspace=0.12)
    fig.savefig(path, dpi=90)


def main(argv=None):
    e, rest = own_params(sys.argv[1:] if argv is None else argv)
    a = tray.params(rest)
    parts, info = tray.design(a)
    holder, geo = build(a, e, info)
    assert holder.status().name == "NoError"

    project = HERE.parent
    (project / "stl").mkdir(exist_ok=True); (project / "images").mkdir(exist_ok=True)
    top = geo["top"]
    # print orientation: top face (bar + boss) down on the plate. Rotate 180 about x: z -> -z, y -> -y.
    pa = holder.rotate([180, 0, 0])
    pb = holder.mirror([0, 1, 0]).rotate([180, 0, 0])
    cap = geo["cap"].rotate([180, 0, 0])                  # lid down, rails up
    for tag, m in (("a", pa), ("b", pb), ("cap", cap)):
        bb = m.bounding_box()
        m = m.translate([-bb[0], -bb[1], -bb[2]])
        path = project / "stl" / f"{a.name}-electrode-{tag}.stl"
        write_stl(m, path, f"{a.name} electrode {tag}")
        bb = m.bounding_box()
        print(f"wrote {path.relative_to(project)}: {bb[3]:.1f} x {bb[4]:.1f} x {bb[5]:.1f} mm, {m.volume() / 1000:.2f} cm3")
    img = project / "images" / f"{a.name}-electrode.png"
    render(holder, a, e, info, geo, img)
    print(f"wrote {img.relative_to(project)}")
    py0, py1 = geo["py"]
    nw = e.nut_af + 2 * e.nut_fit
    print(f"  {a.spacers} spacers: stack {info['stack']:.2f} mm, boss floor {geo['boss_bot']:.2f}, socket axis "
          f"{geo['zc']:.2f}, top {top:.2f} mm above the back plate")
    print(f"  socket along the run, flange face {-a.bar - geo['Yf']:.1f} mm past the tray's end; pocket "
          f"{py1 - py0:.1f} x {e.pocket_w:g} mm; nut slot {e.nut_l:g} x {nw:.2f} mm; boss {geo['bx1'] - info['W'] / 2:+.1f} mm past the frame's side")
    print(f"  holder back face {geo['y'][0]:g} mm from the window end; lip {e.lip_gap:g} mm off the tray's end")
    print(f"  wire {e.wire_v:g} mm up, {2 * geo['uw']:.1f} mm on the gel face; about {geo['wire_len']:.0f} mm per holder")


if __name__ == "__main__":
    main()
