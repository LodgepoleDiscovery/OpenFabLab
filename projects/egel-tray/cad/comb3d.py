#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "trimesh", "numpy"]
# ///
"""3D-printed combs for the egel-tray, in place of the laser-cut ones.

Same outline as tray.py's combs (the bar that rests on both side walls, an ear outside each wall, teeth stopping
--floor above the back plate), but in two thicknesses:
  - teeth: --comb-t (default 1.0 mm), the wells' length along the run;
  - the bar and ears, from the bottom of the ears up: --head-t (default 5 mm), centred on the teeth. Resting on the
    wall tops and hugging the wall sides over that length keeps the comb square to the gel, where a thin comb
    would tip forward or back.

Print standing on the bar's top face, teeth up: the face is flat, 5 mm x ~103 mm, nothing overhangs, and each
tooth's thickness is printed in XY (accurate) rather than in whole layers. PETG.

Pass the same tray options as the build (wall height, gel width, wells...):
  python cad/comb3d.py                      # 14 mm walls, 8- and 4-well combs, 1.0 mm teeth, 5 mm head
  python cad/comb3d.py --comb-t 1.5 --head-t 6

Outputs: stl/<name>-comb-<n>-well.stl (one comb each; print --comb-copies of each)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402

import tray  # noqa: E402


def grid_mesh(layers):
    """Watertight mesh of a union of rectilinear slabs. layers = [(shapely polygon in (u, v), thickness)], each
    centred on y = 0. Every outline here is a union of axis-aligned boxes, so the solid is exactly a set of cells on
    the grid of all its edge coordinates: keep the occupied cells and emit each face between an occupied and an
    empty cell. (Avoids a CSG library: manifold3d's DLL is blocked by Smart App Control on the lab PC.)"""
    us, vs, ys = set(), set(), set()
    for poly, t in layers:
        for g in getattr(poly, "geoms", [poly]):
            for x, y in g.exterior.coords:
                us.add(round(x, 6)); vs.add(round(y, 6))
        ys.update((round(-t / 2, 6), round(t / 2, 6)))
    U, V, Y = sorted(us), sorted(vs), sorted(ys)
    nu, nv, ny = len(U) - 1, len(V) - 1, len(Y) - 1
    occ = np.zeros((nu + 2, nv + 2, ny + 2), bool)   # padded with empty cells
    for i in range(nu):
        for j in range(nv):
            c = Point((U[i] + U[i + 1]) / 2, (V[j] + V[j + 1]) / 2)
            for k in range(ny):
                yc = (Y[k] + Y[k + 1]) / 2
                occ[i + 1, j + 1, k + 1] = any(abs(yc) < t / 2 and poly.contains(c) for poly, t in layers)
    P = lambda i, j, k: (U[i], Y[k], V[j])  # noqa: E731  grid node -> world (x = u, y, z = v)
    tris = []
    for i in range(nu):
        for j in range(nv):
            for k in range(ny):
                if not occ[i + 1, j + 1, k + 1]:
                    continue
                for ax, d in ((0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1)):
                    nb = [i + 1, j + 1, k + 1]; nb[ax] += d
                    if occ[tuple(nb)]:
                        continue
                    lo = [i, j, k]
                    f = lo[ax] + (1 if d > 0 else 0)
                    a1, a2 = [x for x in (0, 1, 2) if x != ax]
                    q = []
                    for da, db in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        n = lo[:]; n[ax] = f; n[a1] += da; n[a2] += db
                        q.append(P(*n))
                    tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    verts = np.array([p for t in tris for p in t], float)
    tm = trimesh.Trimesh(vertices=verts, faces=np.arange(len(verts)).reshape(-1, 3), process=True)
    tm.merge_vertices()
    trimesh.repair.fix_normals(tm)
    return tm


def main():
    argv = sys.argv[1:]
    head_t = 5.0
    if "--head-t" in argv:
        i = argv.index("--head-t")
        head_t = float(argv[i + 1])
        del argv[i:i + 2]
    a = tray.params(argv)
    parts, info = tray.design(a)
    assert head_t >= a.comb_t, "--head-t must be at least the tooth thickness"
    H, eo = info["H"], info["eo"]
    head_v0 = H - a.ear_drop                     # bottom of the ears: everything above this is the thick head

    out_dir = HERE.parent / "stl"
    out_dir.mkdir(exist_ok=True)
    for n in a.wells:
        comb = next(p for p in parts if p.name == f"comb {n}-well 1")
        shape = comb.outline
        head = shape.intersection(box(-eo - 1, head_v0, eo + 1, H + a.top_bar + 1))
        teeth = shape.intersection(box(-eo - 1, a.floor - 1, eo + 1, H + 0.5))   # overlaps the head by 0.5
        tm = grid_mesh([(head, head_t), (teeth, a.comb_t)])
        # print orientation: stand on the bar's top face, teeth up (flip about x, bar top to z = 0)
        tm.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        tm.apply_translation(-tm.bounds[0])
        assert tm.is_watertight, f"comb {n}-well mesh is not watertight"
        path = out_dir / f"{a.name}-comb-{n}-well.stl"
        tm.export(path)
        ex = tm.extents
        print(f"wrote {path.relative_to(HERE.parent)}: {ex[0]:.1f} x {ex[1]:.1f} x {ex[2]:.1f} mm, "
              f"{tm.volume / 1000:.2f} cm3; teeth {a.comb_t:g} mm, head {head_t:g} mm "
              f"(bar + ears, {H + a.top_bar - head_v0:g} mm tall); print x{a.comb_copies}")


if __name__ == "__main__":
    main()
