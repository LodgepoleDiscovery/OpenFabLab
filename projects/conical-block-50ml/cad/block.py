#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["build123d"]
# ///
"""3D-printed blocks for 50 ml conical (Falcon-style) tubes: 2x3, 2x4 and 3x3, 39 mm tall.

Measured tube (2026-10-21, after the first print): body 28 mm OD, conical bottom ~15 mm tall to a ~7 mm rounded
tip (about 70 degrees included, checked against a photo); 114.5 mm long with cap, cap ~34 mm. The first print
(29.1 mm / 22 mm cone, 0.7 clearance) was loose and the cone too sharp, so tubes leaned.

The generator is shared with the other conical-block-* projects: lib/tube_block.py at the repo root. This file only
sets this project's defaults; any option can be overridden.

Usage:
  uv run cad/block.py                       # the default blocks: 2x3, 2x4 and 3x3
  uv run cad/block.py --grid 1x1            # single-cell fit test
  uv run cad/block.py --grid 4x6 --sidewall 25
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "lib"))
import tube_block  # noqa: E402

if __name__ == "__main__":
    tube_block.main(
        HERE.parent.parent, __doc__ + "\n" + tube_block.__doc__,
        name="conical-block-50ml", grid=["2x3", "2x4", "3x3"],
        tube_d=28.0, tube_l=114.5, cone_h=15.0, tip_d=7.0,
        pitch=38.0,                                   # caps are ~34 mm
    )
