#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "build123d"]
# ///
"""15 ml conical tube rack: 4 x 8, single tube plate (base + top).

The generator is shared by all conical-rack-* projects: lib/tube_rack.py at the repo root. This file only sets
this project's defaults; any option can still be overridden, e.g. `uv run cad/rack.py --thickness 1/4in`.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "lib"))
import tube_rack  # noqa: E402

if __name__ == "__main__":
    tube_rack.main(
        HERE.parent.parent,
        tube="15ml", name="conical-rack-15ml",
        rows=4, cols=8, tube_d=17.0, pitch=25.0,  # 15 ml caps are ~21-22 mm wide
        base_hole=8.0, middle=False, top_z=62.0,  # top plate about half way up the 120 mm tube
        braces=True,  # X-braced side walls: without them the rack sways lengthwise
        labels=False,  # no engraved A-D / 1-8 labels
        kerf=0.2,  # measured 2026-11-12 on the lab laser, 3 mm acrylic
        doc=__doc__ + "\n" + tube_rack.__doc__,
    )
