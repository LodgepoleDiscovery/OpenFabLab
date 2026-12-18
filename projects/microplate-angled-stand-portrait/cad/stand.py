#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["manifold3d", "numpy", "matplotlib"]
# ///
"""Stand that holds a flat-bottom 96-well plate (ANSI/SLAS footprint) tilted at 20 degrees, in portrait.

Side profile is a triangle: a wedge whose sloped top carries a flat, raised deck with a lip all round that captures
the plate's skirt. The plate sits portrait: its long side runs up the slope and the downhill lip, along a short side,
carries it. The landscape version is projects/microplate-angled-stand; this is that generator with the plate turned.
A triangular window with 60-degree sides runs through the wedge to save material; every surface is a floor, a wall
or no shallower than 60 degrees from horizontal, so it prints base-down with no supports.

Outputs (relative to the project folder):
  stl/microplate-angled-stand-portrait.stl     print orientation: base on the bed
  images/microplate-angled-stand-portrait.png  two 3/4 views and the side profile, rendered from the mesh above

Usage:
  uv run cad/stand.py                 # 20 degrees
  uv run cad/stand.py --angle 30      # any other tilt; the window is dropped if the wedge gets too thin
"""
import argparse
import math
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold

# --- plate (ANSI/SLAS 1-2004 footprint) ---------------------------------------
PLATE_L = 127.76          # long side, runs up the slope
PLATE_W = 85.48           # short side, runs left-right across the stand
CLEARANCE = 0.5           # per side, so the plate drops in without forcing

# --- stand ---------------------------------------------------------------------
ANGLE = 20.0              # deck tilt from horizontal, degrees (--angle)
DECK_T = 4.0              # deck slab thickness
LIP_T = 3.0               # lip wall thickness
LIP_H = 6.0               # lip height above the deck (SBS skirt is ~2.5-6 mm)
FRONT_ELEV = 10.0         # height of the deck surface at its low (front) edge
NOTCH_W = 24.0            # finger notches in the side lips (0 to omit)
NOTCH_FLOOR = 1.5         # lip height left standing in the notch
FRAME = 5.0               # wall left around the side window
WINDOW = True             # lightening window through the triangle

ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
ap.add_argument("--angle", type=float, default=ANGLE, help="deck tilt in degrees (default %(default)s)")
ANGLE = ap.parse_args().angle

a = math.radians(ANGLE)
pocket_u, pocket_v = PLATE_W + 2 * CLEARANCE, PLATE_L + 2 * CLEARANCE
Du, Dv = pocket_u + 2 * LIP_T, pocket_v + 2 * LIP_T


def cutouts():
    """Pocket and finger notches in deck coordinates: u across, v up-slope, w normal (deck top at w=0).

    Each one runs out through an outer face rather than stopping on it, so no boolean has to reconcile two copies of
    one surface computed by different routes -- that is what leaves zero-area slivers in the mesh.
    """
    cut = Manifold.cube([pocket_u, pocket_v, LIP_H + 1]).translate([LIP_T, LIP_T, 0])
    if NOTCH_W:
        notch = Manifold.cube([LIP_T + 2, NOTCH_W, LIP_H])
        for u in (-1, Du - LIP_T - 1):
            cut += notch.translate([u, (Dv - NOTCH_W) / 2, NOTCH_FLOOR])
    return cut


def to_world(v, w):
    """(v, w) in deck coordinates -> (y, z) after tilting, before the final shift."""
    return (v * math.cos(a) - w * math.sin(a), v * math.sin(a) + w * math.cos(a) + FRONT_ELEV)


def profile_hull(points):
    pts = sorted(set(points))
    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out
    lower, upper = half(pts), half(reversed(pts))
    return lower[:-1] + upper[:-1]


def build():
    # Side profile: the deck slab's cross-section and its shadow on the floor, plus the full lip height over the
    # deck. Built in 2D so every shared corner is the same number; the pocket is cut out of it afterwards.
    slab = [to_world(v, w) for v in (0, Dv) for w in (-DECK_T, 0)]
    wedge_pts = profile_hull(slab + [(y, 0.0) for y, _ in slab])
    lips = [to_world(v, w) for v, w in ((0, -DECK_T), (Dv, -DECK_T), (Dv, LIP_H), (0, LIP_H))]
    profile = CrossSection([wedge_pts]) + CrossSection([lips])
    body = profile.extrude(Du).rotate([90, 0, 90])           # profile (y,z) in YZ, extruded along x
    body -= cutouts().rotate([ANGLE, 0, 0]).translate([0, 0, FRONT_ELEV])

    if WINDOW:
        # Triangle window with 60-degree sides: every edge is a floor, a wall, or
        # steep enough to print without support.
        y_back = max(y for y, _ in wedge_pts)
        y0, z0 = to_world(0, -DECK_T)                        # deck underside line z = c + tan(a) y
        c = z0 - math.tan(a) * y0 - FRAME / math.cos(a)
        yb, zf, k = y_back - FRAME, FRAME, math.tan(math.radians(60))
        ya = (yb - (c - zf) / k) / (1 + math.tan(a) / k)
        za = c + math.tan(a) * ya
        yl = ya - (za - zf) / k
        if yl < FRAME or za - zf < 10:
            raise SystemExit("the wedge is too thin for a window at this angle; set WINDOW = False")
        hole = CrossSection([[(yl, zf), (yb, zf), (ya, za)]]).extrude(Du + 2)
        body -= hole.rotate([90, 0, 90]).translate([-1, 0, 0])

    lo, hi = body.bounding_box()[:3], body.bounding_box()[3:]
    return body.translate([-lo[0], -lo[1], -lo[2]])


def write_stl(m, path):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, tri
    with open(path, "wb") as fh:
        fh.write(b"microplate-angled-stand-portrait".ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes())
        fh.write(rec.tobytes())
    return v, f


def raster(v, f, view, size=700):
    """Tiny z-buffer renderer: orthographic view along `view`, flat shaded."""
    d = np.asarray(view, float); d /= np.linalg.norm(d)
    up = np.array([0, 0, 1.0]) - d[2] * d; up /= np.linalg.norm(up)
    right = np.cross(d, up)
    p = (v - v.mean(axis=0)) @ np.c_[right, up, -d]          # screen x, y, depth (larger = nearer)
    scale = (size - 40) / np.ptp(p[:, :2], axis=0).max()
    xy = (p[:, :2] - p[:, :2].min(axis=0)) * scale + 20
    W, H = (np.ptp(xy, axis=0) + 40).astype(int)
    img = np.ones((H, W, 3)); zbuf = np.full((H, W), -np.inf)
    light = np.array([0.35, -0.55, 0.75]); light /= np.linalg.norm(light)
    for tri in f:
        a, b, c = xy[tri]; za, zb, zc = p[tri, 2]
        n = np.cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]])
        if np.linalg.norm(n) < 1e-12:
            continue                                          # degenerate sliver
        n /= np.linalg.norm(n)
        if n @ -d <= 0:
            continue                                          # back face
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
        img[gy[near], gx[near]] = np.array([0.30, 0.55, 0.85]) * s
    return img


def render(v, f, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    views = [((1.0, 1.4, -0.9), "3/4 view, front"), ((-1.0, -0.8, -0.7), "3/4 view, back"),
             ((-1, 0, 0), "side profile")]
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    for ax, (view, title) in zip(axes, views):
        ax.imshow(raster(v, f, view)); ax.set_title(title); ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)


if __name__ == "__main__":
    project = Path(__file__).resolve().parent.parent
    stand = build()
    assert stand.status().name == "NoError"
    v, f = write_stl(stand, project / "stl" / f"{project.name}.stl")
    render(v, f, project / "images" / f"{project.name}.png")
    bb = stand.bounding_box()
    print(f"size  {bb[3]:.1f} x {bb[4]:.1f} x {bb[5]:.1f} mm (W x D x H)")
    print(f"volume {stand.volume() / 1000:.0f} cm3 solid, genus {stand.genus()}, {len(f)} triangles")
    print(f"pocket {pocket_u:.2f} x {pocket_v:.2f} mm, deck at {ANGLE:.0f} deg")
