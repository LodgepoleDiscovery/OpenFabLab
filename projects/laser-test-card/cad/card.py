#!/usr/bin/env python3
"""Laser test card: a grid of nominal-size circles for finding cut settings and measuring kerf.

Each test circle is drawn in its own colour, so the laser software puts it on its own layer/step and you can give
every circle a different speed / power / passes. Each disc has its number engraved in the middle (so you can tell
the discs apart once they drop out) and the same number is engraved next to its hole on the card.

Nothing is kerf-compensated: every circle is exactly --d in diameter on the centre of the cut line, and the card is
exactly the size printed. That is the point: after cutting,
    kerf = (hole diameter - disc diameter) / 2
and the average of the two should equal --d (a check that the file was imported at 100% scale).

Layers:
  blue    #0000FF  engrave: the numbers (disc and card)
  1..N    one colour per test circle (LightBurn palette colours 03 onwards)
  red     #FF0000  the card outline; cut it last, with a setting you know goes through

RetinaEngrave3D (Full Spectrum, --target retina) has only seven fixed vector layers (black, red, green, blue,
magenta, cyan, yellow), cuts hairlines as vector and engraves filled shapes as raster. So that variant has:
  black   #000000  filled numbers, engraved by the raster pass (run in "Raster then Vector" mode)
  1..5    green, yellow, cyan, magenta, blue: one vector layer per test circle
  red     #FF0000  the card outline; give it the highest cut order so it goes last
Lines are 0.0254 mm (0.001 in) hairlines. Test more than five settings in rounds: --start 6 numbers the next card 6-10.

Usage:
  python3 cad/card.py                     # 3 x 4 = 12 circles of 20 mm
  python3 cad/card.py --rows 2 --cols 3   # fewer tests
  python3 cad/card.py --d 25.4            # 1 in circles
  python3 cad/card.py --target retina     # RetinaEngrave3D: 1 x 5 circles -> svg/laser-test-card-retina.svg
  python3 cad/card.py --target retina --start 6   # round 2, numbered 6-10
"""
import argparse
from pathlib import Path

ENGRAVE, OUTLINE = "#0000FF", "#FF0000"
# LightBurn's layer palette from layer 03 on (00 black, 01 blue and 02 red are taken by the engrave / outline)
PALETTE = ["#00E000", "#D0D000", "#FF8000", "#00E0E0", "#FF00FF", "#B4B4B4", "#0000A0", "#A00000",
           "#00A000", "#A0A000", "#C08000", "#00A0FF", "#A000A0", "#808080", "#7D87B9", "#BB7784",
           "#4A6FE3", "#D33F6A", "#8CD78C", "#F0B98D", "#F6C4E1", "#FA9ED4", "#500A78", "#B45A00",
           "#004754", "#86FA88", "#FFDB66"]

# RetinaEngrave3D: raster-engraved numbers, five vector test layers, red outline (black is kept for the raster pass)
RETINA = {"engrave": "#000000", "outline": "#FF0000", "stroke": 0.0254,
          "palette": ["#00FF00", "#FFFF00", "#00FFFF", "#FF00FF", "#0000FF"],
          "layers": ["Green", "Yellow", "Cyan", "Magenta", "Blue"]}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--target", choices=["lightburn", "retina"], default="lightburn",
                   help="laser software: lightburn (any number of colour layers) or retina (RetinaEngrave3D, 7 layers)")
    p.add_argument("--rows", type=int, default=None, help="default 3 (retina: 1)")
    p.add_argument("--cols", type=int, default=None, help="default 4 (retina: 5)")
    p.add_argument("--start", type=int, default=1, help="number of the first circle (for later rounds)")
    p.add_argument("--d", type=float, default=20.0, help="circle diameter, centre of the cut line (mm)")
    p.add_argument("--pitch", type=float, default=30.0, help="circle centre spacing (mm)")
    p.add_argument("--edge", type=float, default=10.0, help="hole edge to card edge (mm)")
    p.add_argument("--text", type=float, default=4.0, help="engraved number height (mm)")
    p.add_argument("--name", default=None, help="output name (default laser-test-card, retina: laser-test-card-retina)")
    a = p.parse_args()
    retina = a.target == "retina"
    a.rows = a.rows or (1 if retina else 3)
    a.cols = a.cols or (5 if retina else 4)
    a.name = a.name or ("laser-test-card-retina" if retina else "laser-test-card")
    palette = RETINA["palette"] if retina else PALETTE
    engrave = RETINA["engrave"] if retina else ENGRAVE
    outline = RETINA["outline"] if retina else OUTLINE
    stroke = RETINA["stroke"] if retina else 0.1
    n = a.rows * a.cols
    assert n <= len(palette), f"at most {len(palette)} test circles" + (" (RetinaEngrave3D has 7 layers)" if retina else "")
    assert a.pitch - a.d >= 2 * a.text, "--pitch too small to fit the numbers between the holes"

    w = (a.cols - 1) * a.pitch + a.d + 2 * a.edge
    h = (a.rows - 1) * a.pitch + a.d + 2 * a.edge
    m = 1.0  # sheet margin around the card
    sw, sh = w + 2 * m, h + 2 * m
    out = []
    for i in range(n):
        r, c = divmod(i, a.cols)
        x = m + a.edge + a.d / 2 + c * a.pitch
        y = m + a.edge + a.d / 2 + r * a.pitch  # SVG y-down: circle 1 top left, reading order
        label = str(i + a.start)
        out.append(f'<g id="test-{label}">')
        for tx, ty in ((x, y), (x, y - a.d / 2 - (a.pitch - a.d) / 2 if r else y - a.d / 2 - a.edge / 2)):
            out.append(f'<text fill="{engrave}" stroke="none" x="{tx:.3f}" y="{ty:.3f}" '
                       f'font-family="Arial, Helvetica, sans-serif" font-weight="bold" font-size="{a.text}" '
                       f'text-anchor="middle" dominant-baseline="central">{label}</text>')
        out.append(f'<circle stroke="{palette[i]}" cx="{x:.3f}" cy="{y:.3f}" r="{a.d / 2:.3f}"/>')
        out.append("</g>")
    out.append(f'<rect id="card-outline" stroke="{outline}" x="{m}" y="{m}" width="{w:.3f}" height="{h:.3f}"/>')

    svg = Path(__file__).resolve().parent.parent / "svg" / f"{a.name}.svg"
    svg.write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw:.2f}mm" height="{sh:.2f}mm" viewBox="0 0 {sw:.2f} {sh:.2f}">\n'
        f'<title>Laser test card{" (RetinaEngrave3D)" if retina else ""}: {n} x {a.d:g} mm circles, '
        f'no kerf compensation</title>\n'
        f'<g fill="none" stroke-width="{stroke:g}">\n' + "\n".join(out) + "\n</g>\n</svg>\n")
    print(f"wrote {svg.name}: card {w:g} x {h:g} mm, {n} circles of {a.d:g} mm (no kerf compensation)")
    for i in range(n):
        layer = f"  RetinaEngrave layer {RETINA['layers'][i]}" if retina else ""
        print(f"  circle {i + a.start:2d}: {palette[i]}{layer}")
    if retina:
        print("  numbers: black fill -> raster pass; outline: red, highest cut order; mode: Raster then Vector")


if __name__ == "__main__":
    main()
