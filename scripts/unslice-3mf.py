#!/usr/bin/env python3
"""Strip the sliced plate out of OrcaSlicer/Bambu .3mf files, leaving a plain project file.

The lab prints on Bambu Lab printers, and Bambu Studio / Bambu Handy re-slice before printing, so the sliced
G-code inside a .3mf (Metadata/plate_N.gcode, ~98% of the file) is dead weight. This keeps the geometry
(3D/...), the printer/process/filament settings (Metadata/project_settings.config) and the plate layout
(Metadata/model_settings.config), and drops:
  Metadata/plate_N.gcode, plate_N.gcode.md5, plate_N.json   sliced plate and its preview metadata
  Metadata/slice_info.config                                slice results (time, weight)
and the references to them, so Bambu Studio opens it as an unsliced project.

Every object's mesh is checked before the file is rewritten: each model part must still be in the archive with
triangles in it, and if the source STL (stl/<name>) is found, the triangle counts must match.

Usage:
  scripts/unslice-3mf.py projects/<slug>/gcode/*.3mf      # rewrites in place; already-unsliced files are skipped
"""
import re
import struct
import sys
import zipfile
from pathlib import Path

SLICED = re.compile(r"^Metadata/(plate_\d+\.gcode(\.md5)?|plate_\d+\.json|slice_info\.config)$")
RELS = "Metadata/_rels/model_settings.config.rels"


def stl_triangles(path):
    data = path.read_bytes()
    if len(data) >= 84 and 84 + 50 * struct.unpack_from("<I", data, 80)[0] == len(data):
        return struct.unpack_from("<I", data, 80)[0]                      # binary STL
    return data.count(b"facet normal")                                    # ASCII STL


def check_geometry(z, path):
    """Return {part file: triangle count}; raise if a referenced mesh is missing, empty, or differs from its STL."""
    names = set(z.namelist())
    root = z.read("3D/3dmodel.model").decode()
    parts = re.findall(r'p:path="/([^"]+)"', root)
    assert parts or "<triangle " in root, f"{path}: no geometry in 3D/3dmodel.model"
    counts = {}
    for part in parts:
        assert part in names, f"{path}: {part} is referenced but missing"
        n = z.read(part).decode().count("<triangle ")
        assert n, f"{path}: {part} has no triangles"
        counts[part] = n
        stem = re.sub(r"_\d+\.model$", "", Path(part).name)               # <name>.stl_1.model -> <name>.stl
        stl = path.parent.parent / "stl" / stem
        if stl.suffix == ".stl" and stl.exists():
            assert stl_triangles(stl) == n, f"{path}: {part} has {n} triangles, {stl} has {stl_triangles(stl)}"
    return counts


def unslice(path):
    with zipfile.ZipFile(path) as z:
        drop = [n for n in z.namelist() if SLICED.match(n)]
        if not drop:
            return None
        counts = check_geometry(z, path)
        items = [(i, z.read(i.filename)) for i in z.infolist() if i.filename not in drop]
    out = []
    for info, data in items:
        if info.filename == "Metadata/model_settings.config":
            data = re.sub(rb'\s*<metadata key="gcode_file" value="[^"]*"/>', b"", data)
        elif info.filename == RELS:
            data = re.sub(rb'\s*<Relationship [^>]*Target="/Metadata/plate_\d+\.gcode"[^>]*/>', b"", data)
        out.append((info, data))
    before = path.stat().st_size
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in out:
            z.writestr(info.filename, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(tmp) as z:                                       # re-check what was written
        assert check_geometry(z, path) == counts, f"{path}: geometry changed while rewriting"
    tmp.replace(path)
    return before, path.stat().st_size, sum(counts.values()), len(counts)


def main(paths):
    for p in map(Path, paths):
        r = unslice(p)
        if r is None:
            print(f"{p}: already unsliced")
        else:
            before, after, tris, parts = r
            print(f"{p}: {before / 1e6:.1f} MB -> {after / 1e6:.2f} MB ({parts} part(s), {tris} triangles kept)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
