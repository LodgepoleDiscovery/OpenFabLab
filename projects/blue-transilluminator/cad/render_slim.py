"""Render the slim transilluminator (box + hood v2) and its cut sheets to PNG without build123d.

usage: python cad/render_slim.py   (needs shapely, trimesh, matplotlib; no build123d)
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from shapely.geometry import Point

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "cad"))
sys.path.insert(0, str(PROJECT.parents[1] / "lib"))
import lightbox_slim  # noqa: E402

AXES = {"xy": np.eye(3),
        "yz": np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]]).T,    # columns: local u, v, w -> world
        "xz": np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T}
captured = {}


def fake_write_model(parts, place, t, name, out, colours=None):
    meshes = []
    for p in parts:
        poly = p.outline
        for c in p.cutouts:
            poly = poly.difference(c)
        for x, y, d in p.circles:
            poly = poly.difference(Point(x, y).buffer(d / 2, 48))
        polys = getattr(poly, "geoms", [poly])
        m = trimesh.util.concatenate([trimesh.creation.extrude_polygon(g, p.thickness or t) for g in polys])
        plane, x, y, z, *tilt = place[p.name]
        R = AXES[plane]
        if tilt:
            a = np.radians(tilt[0])
            R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]) @ R
        m.vertices = m.vertices @ R.T + [x, y, z]
        meshes.append((p.name, m, (colours or {}).get(p.name, (0.85, 0.85, 0.88))))
    captured["meshes"] = meshes
    return {}


lightbox_slim.write_model = fake_write_model
sys.argv = ["lightbox_slim.py"]
rc = lightbox_slim.main()
meshes = captured["meshes"]


def draw(ax, items, light=np.array([0.4, -0.6, 0.9])):
    light = light / np.linalg.norm(light)
    for name, m, col in items:
        tri = m.vertices[m.faces]
        shade = 0.55 + 0.45 * np.clip(m.face_normals @ light, 0, 1)
        fc = np.clip(np.array(col)[None, :] * shade[:, None] * (1.6 if max(col) < 0.3 else 1.0), 0, 1)
        alpha = 0.75 if name == "diffuser" else 1.0
        ax.add_collection3d(Poly3DCollection(tri, facecolors=np.c_[fc, np.full(len(fc), alpha)], linewidths=0))
    v = np.vstack([m.vertices for _, m, _ in items])
    lo, hi = v.min(0), v.max(0)
    c, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()


def render(items, path, elev, azim, title):
    fig = plt.figure(figsize=(8, 6.5), dpi=130)
    ax = fig.add_subplot(projection="3d", computed_zorder=False)
    ax.view_init(elev=elev, azim=azim)
    draw(ax, items)
    ax.set_title(title, fontsize=12)
    fig.subplots_adjust(0, 0, 1, 0.95)
    fig.savefig(path, facecolor="white"); plt.close(fig)
    print("wrote", path)


img = PROJECT / "images"
is_hood = lambda n: n.startswith("hood") or n == "amber window"  # noqa: E731
render(meshes, img / "slim-assembly.png", 24, -60, "Slim light box with hood v2 (5.5 in, plug cut-outs)")
render([x for x in meshes if not is_hood(x[0])], img / "slim-box.png", 38, -62,
       "Slim light box (259 x 218 x 24 mm), blue diffuser flush in the lid")
print("parts:", sorted(n for n, _, _ in meshes))

# cut sheets from the SVGs (paths are M/L/Z polygons, plus circles)
sheets = ["slim-sheet-1", "slim-sheet-2", "slim-sheet-3", "slim-sheet-4", "slim-blue", "slim-hood-walls", "slim-hood-top"]
fig, axs = plt.subplots(2, 4, figsize=(16, 8.5), dpi=110)
for ax, s in zip(axs.flat, sheets):
    txt = (PROJECT / "svg" / f"blue-transilluminator-{s}.svg").read_text()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', txt).group(1).split()]
    for stroke, d in re.findall(r'<path stroke="([^"]+)" d="([^"]+)"', txt):
        for sub in re.findall(r"M[^M]*", d):
            pts = np.array([[float(a), float(b)] for a, b in re.findall(r"(-?[\d.]+),(-?[\d.]+)", sub)])
            if len(pts):
                pts = np.vstack([pts, pts[:1]])
                ax.plot(pts[:, 0], pts[:, 1], color=stroke if stroke != "#FF0000" else "#d62728", lw=0.6)
    for cx, cy, r, stroke in re.findall(r'<circle cx="([^"]+)" cy="([^"]+)" r="([^"]+)" stroke="([^"]+)"', txt):
        ax.add_patch(plt.Circle((float(cx), float(cy)), float(r), fill=False, color="#d62728", lw=0.6))
    ax.add_patch(plt.Rectangle((0, 0), 403, 302, fill=False, ls="--", color="0.75", lw=0.6))
    ax.set_xlim(-5, 410); ax.set_ylim(310, -8); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{s}.svg ({vb[2]:.0f} x {vb[3]:.0f} mm)", fontsize=9)
axs.flat[-1].axis("off")
axs.flat[-1].text(0.05, 0.5, "Red: cut  Blue: engrave\nDashed: 16 x 12 in sheet", fontsize=10, transform=axs.flat[-1].transAxes)
fig.suptitle("Slim light box + hood v2: cut sheets", fontsize=13)
fig.tight_layout()
fig.savefig(img / "slim-cut-layout.png", facecolor="white"); plt.close(fig)
print("wrote", img / "slim-cut-layout.png")
sys.exit(rc)
