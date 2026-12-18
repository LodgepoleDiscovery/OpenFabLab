#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "build123d"]
# ///
"""50 ml conical tube rack: 2 x 5, double stack (base + middle + top plates).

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
        tube="50ml", name="conical-rack-50ml",
        rows=2, cols=5, tube_d=29.5, pitch=40.0,  # 50 ml caps are ~34-35 mm wide
        base_hole=12.0, middle=True, mid_z=40.0, top_z=78.0,
        doc=__doc__ + "\n" + tube_rack.__doc__,
    )
