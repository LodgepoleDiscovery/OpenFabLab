#!/usr/bin/env python3
"""Add a height range modifier to a Bambu Studio / OrcaSlicer project .3mf, e.g. denser infill in one band of heights.

The orcaslicer MCP slices whole objects only; Bambu Studio's "height range modifier" is stored per object in
Metadata/layer_config_ranges.xml, which both slicers read back. Heights are in the object's own coordinates, as it
sits on the plate (0 = the bed), so for a part printed upside down measure from the print's bottom.

Usage:
  scripts/height-range-3mf.py <file.3mf> --z 69.3 104 --set sparse_infill_density=60% [--object 1] [-o out.3mf]

Several --z/--set groups can be given; each --set applies to the --z before it. Replaces any ranges already in
the file. Then re-slice the .3mf (orcaslicer MCP, export_3mf) to check the result and get the estimates, and run
scripts/unslice-3mf.py on it.
"""
import argparse
import shutil
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

RANGES = "Metadata/layer_config_ranges.xml"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", type=Path)
    p.add_argument("--object", default="1", help="object number on the plate, from 1 (default 1)")
    p.add_argument("--layer-height", default="0.2", help="layer height inside the ranges (default 0.2)")
    p.add_argument("--z", nargs=2, type=float, action="append", required=True, metavar=("MIN", "MAX"))
    p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                   help="setting for the preceding --z range, e.g. sparse_infill_density=60%%")
    p.add_argument("-o", "--output", type=Path, help="write here instead of replacing the file")
    a = p.parse_args()

    # pair each --set with the --z given before it (argparse keeps them in separate lists, so re-read argv order)
    import sys
    groups, cur = [], None
    it = iter(sys.argv[1:])
    for tok in it:
        if tok == "--z":
            cur = ([float(next(it)), float(next(it))], [])
            groups.append(cur)
        elif tok == "--set":
            kv = next(it)
            if cur is None:
                p.error("--set must follow a --z")
            k, _, v = kv.partition("=")
            cur[1].append((k, v))
    for (lo, hi), opts in groups:
        if not opts:
            p.error(f"range {lo:g}-{hi:g} has no --set")
        if lo >= hi:
            p.error(f"range {lo:g}-{hi:g} is empty")

    xml = ['<?xml version="1.0" encoding="utf-8"?>', "<objects>", f' <object id="{escape(a.object)}">']
    for (lo, hi), opts in groups:
        xml.append(f'  <range min_z="{lo:g}" max_z="{hi:g}">')
        xml.append('   <option opt_key="extruder">0</option>')
        xml.append(f'   <option opt_key="layer_height">{escape(a.layer_height)}</option>')
        xml += [f'   <option opt_key="{escape(k)}">{escape(v)}</option>' for k, v in opts]
        xml.append("  </range>")
    xml += [" </object>", "</objects>", ""]

    out = a.output or a.file
    with tempfile.NamedTemporaryFile(dir=out.parent, suffix=".3mf", delete=False) as tmp:
        with zipfile.ZipFile(a.file) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for i in zi.infolist():
                if i.filename != RANGES:
                    zo.writestr(i, zi.read(i.filename))
            zo.writestr(RANGES, "\n".join(xml))
    shutil.move(tmp.name, out)
    for (lo, hi), opts in groups:
        print(f"{out}: object {a.object}, z {lo:g}-{hi:g}: " + ", ".join(f"{k}={v}" for k, v in opts))


if __name__ == "__main__":
    main()
