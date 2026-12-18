#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["build123d"]
# ///
"""3D-printed blocks for 15 ml conical (Falcon-style) tubes, the same footprints and height as the 50 ml blocks
(conical-block-50ml): 3x4 (117 x 79), 3x6 (155 x 79) and 4x4 (117 x 117), 39 mm tall.

Tube dimensions from Corning's drawing for the Falcon 15 mL PP tube (LSR00039 rev 9, cat. 352096/352097):
  length 118.8 mm (120.75 with cap); O.D. 17.37 at the top, tapering to 15.75 where the cone starts;
  cone 22.48 mm tall, 26.92 degrees included, to a 3.18 mm spherical tip; cap O.D. 22.98.
The body taper (draft) is (17.37 - 15.75) / (118.8 - 22.48) = 0.0168 mm per mm, so the bore follows it.
The drawing's numbers disagree: a cone from the 15.75 mm ring (22.48 mm up) tangent to the 3.18 mm tip sphere is
33.1 degrees included, not the stated 26.92. The first seat used 26.92, so it was wider than the tube near the bottom:
the tube touched only at the top ring and leaned until the tip hit (user feedback, 2026-10-22). The seat now follows
the tube's own profile (--tip-sphere): the 33.1 degree tangent cone plus a spherical tip seat on the floor, so the
whole cone carries the tube.
Other brands (Greiner, Corning 430790, generic) are 17-17.5 x 118-121 mm but may differ: print the 1x1 fit test.

The generator is shared with the other conical-block-* projects: lib/tube_block.py at the repo root. This file only
sets this project's defaults; any option can be overridden.

Usage:
  uv run cad/block.py                       # the default blocks: 3x4, 3x6 and 4x4
  uv run cad/block.py --grid 1x1            # single-cell fit test
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "lib"))
import tube_block  # noqa: E402

if __name__ == "__main__":
    tube_block.main(
        HERE.parent.parent, __doc__ + "\n" + tube_block.__doc__,
        name="conical-block-15ml", grid=["3x4:117x79", "3x6:155x79", "4x4:117x117"],
        tube_d=15.75, taper=0.0168, tube_l=120.75, cone_h=22.48, tip_d=4.99, tip_sphere=3.18,
        pitch=25.0,                                   # caps are 22.98 mm
        height=39.0, drain=3.0,                       # same height as the 50 ml blocks: 12.5 mm of sidewall
    )
