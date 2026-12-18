#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "matplotlib"]
# ///
"""Open-top agarose gel tray: cast flat, run flat, foil-tape electrodes. Replaces the upright egel-cassette, whose
front plate had to seal around the wells (laser-cut walls are tapered, so it never did).

The gel is poured from the top onto the back plate, between two side walls, and the wells are formed from above by a
comb that hangs off the walls. While it sets, two removable end plates dam the ends of the gel. Once it has set,
they come out, and the space left at each end (between the gel and the end of the window) is the buffer
reservoir. An electrode plate stands in each reservoir: foil tape runs along the bottom of its gel-facing side,
wraps round a 45 degree notch at one bottom corner (a 45 degree fold turns the tape 90 degrees), and runs up the back
and out of the top. The lead is behind the plate, so only the strip facing the gel carries current into it.

Layout (top view, the run goes from the well end to the far end):

    spacer frame(s) on the back plate, window = gel width + 2 side walls
    |  buffer  | end plate | gel ............................ | end plate | buffer  |
                              side walls along both long edges, standing on the back plate,
                              their ends held in 3 mm notches at the window corners

End plates, electrode plates and combs all straddle both side walls: a bar across the top rests on the wall tops,
and an ear outside each wall keeps it square. So they slide to any position along the walls. The comb's teeth stop
--floor (1 mm) above the back plate.

Parts (main sheet, --thickness; combs on their own --comb-t sheet, svg/<name>-combs.svg):
  back plate                1   floor of the gel; alignment-pin holes in two corners
  spacer frame              --spacers (2)  window + 4 corner notches; the stack's height is the reservoir/gel depth limit
  side wall                 2   --wall-h tall (14 mm), stand in the window along its long edges
  end plate                 2   dam the gel ends while casting, then removed
  electrode plate           2   foil tape (--tape-w, 6 mm) on the gel side, round the 45 degree notch, up the back
  comb                      --comb-copies (2) per --wells count (8 and 4 wells, + a ladder well each side)

Kerf: every part is drawn at its true size and the cut file applies --kerf (outlines grow, holes shrink by kerf/2).
No engraving: the fill height is found by trial.

Usage:
  python cad/tray.py                                  # 2.63 mm clear cast, kerf 0.23 (measured 2026-11-18)
  python cad/tray.py --spacers 3                      # deeper reservoirs
  python cad/tray.py --gel-len 60 --buffer 15 --wells 8 6 4

Outputs: svg/<name>.svg (red = cut only), images/<name>.png (top and end views), and a parts summary.
"""
import argparse
import sys
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "lib"))
from lasercut import Shape2D, length, write_svg  # noqa: E402


def params(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--thickness", type=length, default=2.63, help="sheet thickness, measured (mm)")
    a("--kerf", type=length, default=0.23, help="laser kerf at the cut setting (mm); 0.23 at 20%% speed / 75%% power")
    a("--spacers", type=int, default=2, help="spacer frames stacked on the back plate")
    a("--gel-len", type=length, default=70.0, help="gel length along the run, end plate to end plate (mm)")
    a("--buffer", type=length, default=15.0, help="buffer reservoir at each end, gel edge to window end (mm)")
    a("--bar", type=length, default=12.0, help="frame border around the window (mm)")
    a("--corner-r", type=length, default=6.0, help="outer corner radius of the back plate and frames (mm)")
    a("--notch", type=length, default=3.0, help="how far the side walls reach into the window-corner notches (mm)")
    a("--wall-h", type=length, default=14.0, help="side wall height above the back plate (mm)")
    a("--wall-fit", type=length, default=0.1, help="clearance for the walls in the window and notches, per side (mm)")
    a("--slide", type=length, default=0.15, help="clearance per side for the straddling parts on the walls (mm)")
    a("--top-bar", type=length, default=8.0, help="height of the bar that rests on the wall tops (mm)")
    a("--ear", type=length, default=4.0, help="width of the ear outside each wall (mm)")
    a("--ear-drop", type=length, default=None, help="how far the ears hang down beside the walls (mm); default 4, or less to clear a deep spacer stack by 1 mm")
    a("--floor", type=length, default=1.0, help="comb tooth clearance above the back plate (mm)")
    a("--tape-w", type=length, default=6.0, help="electrode foil tape width (mm)")
    a("--tape-margin", type=length, default=1.0, help="extra length on the 45 degree notch edge, each side of the tape (mm)")
    a("--lanes", type=int, default=8, help="sample lanes on --pitch")
    a("--wells", type=int, nargs="+", default=[8, 4], help="comb well counts (each divides --lanes)")
    a("--comb-copies", type=int, default=2, help="combs of each well count on the sheet")
    a("--comb-t", type=length, default=1.0, help="comb sheet thickness (mm): the wells' length along the run")
    a("--comb-kerf", type=length, default=0.2, help="kerf on the comb sheet (mm); not yet measured for 1 mm acrylic")
    a("--pitch", type=length, default=9.0, help="lane pitch (mm); 9 = multichannel spacing")
    a("--well-w", type=length, default=6.0, help="well width at --lanes wells (mm); fewer wells are wider, same gap")
    a("--ladder-w", type=length, default=2.8, help="ladder well each side (mm); 0 = none")
    a("--margin", type=length, default=4.0, help="gel beyond the outermost wells, each side (mm)")
    a("--gel-w", type=length, default=None, help="gel width between the side walls (mm); default fits the wells")
    a("--pin-d", type=length, default=3.2, help="alignment pin holes, two corners (mm); 0 = none")
    a("--gap", type=length, default=3.0, help="spacing between parts on the sheet (mm)")
    a("--name", default="egel-tray")
    return p.parse_args(argv)


def rounded(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=8) if r else box(x0, y0, x1, y1)


def design(a):
    t = a.thickness
    # wells across the lanes, about the gel centre line (same rule as egel-cassette)
    gapw = a.pitch - a.well_w
    assert gapw >= 1.5, "wells run into each other; lower --well-w"
    span = (a.lanes - 1) / 2 * a.pitch + a.well_w / 2
    ladder = span + gapw + a.ladder_w / 2 if a.ladder_w else None
    edge = ladder + a.ladder_w / 2 if a.ladder_w else span
    if a.gel_w is None:
        a.gel_w = float(int(2 * (edge + a.margin) + 0.999))
    X = a.gel_w
    assert edge + 2 < X / 2, f"wells don't fit in --gel-w {X}"

    # top view: x across the lanes (0 = centre), y along the run (0 = well-end of the window)
    wf = a.wall_fit
    win_w = X + 2 * (t + wf)                    # window: gel + a wall each side
    win_l = a.gel_len + 2 * a.buffer
    W, L = win_w + 2 * a.bar, win_l + 2 * a.bar
    x0, y0 = -W / 2, -a.bar
    assert a.notch + 2 < a.bar, "--notch must leave frame material behind it"

    pins = []
    if a.pin_d:
        o = a.bar / 2
        pins = [(x0 + o, y0 + o, a.pin_d), (x0 + W - o, y0 + L - o, a.pin_d)]
    outline = rounded(x0, y0, x0 + W, y0 + L, a.corner_r)
    back = Shape2D("back plate", outline, circles=list(pins))

    # window plus a notch at each corner, in line with the walls, that takes the wall ends
    nx = X / 2 - wf                             # inner edge of the notch (wall's gel face, less clearance)
    window = unary_union([box(-win_w / 2, 0, win_w / 2, win_l),
                          box(-win_w / 2, -a.notch - wf, -nx, win_l + a.notch + wf),
                          box(nx, -a.notch - wf, win_w / 2, win_l + a.notch + wf)])
    spacers = [Shape2D(f"spacer {i + 1}", outline, circles=list(pins), cutouts=[window]) for i in range(a.spacers)]
    stack = a.spacers * t
    if a.ear_drop is None:
        a.ear_drop = round(min(4.0, a.wall_h - stack - 1), 2)
    assert a.wall_h - a.ear_drop > stack + 0.5, "ears would hit the spacer stack: lower --ear-drop or --spacers"

    wall_l = win_l + 2 * a.notch
    walls = [Shape2D(f"side wall {i + 1}", box(0, 0, wall_l, a.wall_h)) for i in range(2)]

    # straddling parts, end view: u across the lanes (0 = centre), v up from the back plate
    s, H = a.slide, a.wall_h
    hb = X / 2 - s                              # half-width of the part between the walls
    so = X / 2 + t + s                          # slot's outer face (wall's outer face + clearance)
    eo = so + a.ear                             # ear's outer edge
    bar = box(-eo, H, eo, H + a.top_bar)
    ears = [box(-eo, H - a.ear_drop, -so, H), box(so, H - a.ear_drop, eo, H)]

    def straddle(name, body):
        return Shape2D(name, unary_union([bar, *ears, *body]))

    plate_body = box(-hb, 0, hb, H)
    ends = [straddle(f"end plate {i + 1}", [plate_body]) for i in range(2)]

    # 45 degree notch at one bottom corner: a 6 mm tape crossing a 45 degree edge needs tape_w * sqrt2 of edge
    # (edge = leg * sqrt2, so a leg of tape + margins gives exactly that)
    leg = a.tape_w + 2 * a.tape_margin
    assert leg < H - 1, "tape notch is taller than the plate"
    notch45 = Polygon([(hb - leg - 1, -1), (hb + 1, -1), (hb + 1, leg + 1)])  # 45 deg line through (hb-leg,0), (hb,leg)
    electrodes = [straddle(f"electrode plate {i + 1}", [plate_body.difference(notch45)]) for i in range(2)]

    combs, well_sets = [], {}
    for n in a.wells:
        assert a.lanes % n == 0, f"--wells {n} must divide --lanes {a.lanes}"
        pn = a.pitch * a.lanes / n
        wells = [((i - (n - 1) / 2) * pn, pn - gapw) for i in range(n)]
        if ladder:
            wells += [(-ladder, a.ladder_w), (ladder, a.ladder_w)]
        wells.sort()
        well_sets[n] = wells
        teeth = [box(c - w / 2, a.floor, c + w / 2, H + 0.01) for c, w in wells]
        combs += [straddle(f"comb {n}-well {k + 1}", teeth) for k in range(a.comb_copies)]

    parts = [back, *spacers, *walls, *ends, *electrodes, *combs]
    info = dict(X=X, W=W, L=L, win=(win_w, win_l), stack=stack, wall_l=wall_l, leg=leg, wells=well_sets,
                edge=leg * 2 ** 0.5, eo=eo, so=so, hb=hb, H=H, y_gel=(a.buffer, a.buffer + a.gel_len))
    return parts, info


def layout_columns(parts):
    big = [p.name for p in parts if p.name.startswith(("back", "spacer"))]
    small = [p.name for p in parts if p.name not in big]
    cols, i = [], 0
    while i < len(big):
        cols.append(big[i:i + 2])
        i += 2
    cols.append(small)
    return cols


def preview(parts, info, a, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly

    by = {p.name: p for p in parts}
    from matplotlib.patches import Patch
    fig = plt.figure(figsize=(14, 7))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.2], height_ratios=[1, 1])
    ax1, ax2, ax3 = fig.add_subplot(gs[:, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 1])

    def draw(ax, poly, **kw):
        for g in getattr(poly, "geoms", [poly]):
            ax.add_patch(MPoly(list(g.exterior.coords), closed=True, **kw))
            for r in g.interiors:
                ax.add_patch(MPoly(list(r.coords), closed=True, fc="white", ec=kw.get("ec", "k"), lw=kw.get("lw", 1)))

    C = dict(frame=("#cfe3f5", "#336"), wall=("#557", "#224"), gel=("#f4e7b0", "#a90"), end=("#e88", "#922"),
             elec=("#c96", "#630"), comb=("#9c9", "#363"), tape=("#b87333", "#6b3d12"))
    # top view
    sp = by["spacer 1"]
    draw(ax1, sp.outline.difference(sp.cutouts[0]), fc=C["frame"][0], ec=C["frame"][1])
    X, t = info["X"], a.thickness
    wl = info["wall_l"]
    for sx in (-1, 1):
        x = sx * (X / 2 + t / 2)
        draw(ax1, box(x - t / 2, -a.notch, x + t / 2, wl - a.notch), fc=C["wall"][0], ec=C["wall"][1])
    g0, g1 = info["y_gel"]
    draw(ax1, box(-X / 2, g0, X / 2, g1), fc=C["gel"][0], ec=C["gel"][1], lw=0.8)
    for y in (g0 - t, g1):
        draw(ax1, box(-info["eo"], y, info["eo"], y + t), fc=C["end"][0], ec=C["end"][1])
    for y in (a.buffer / 2 - t / 2, info["win"][1] - a.buffer / 2 - t / 2):
        draw(ax1, box(-info["eo"], y, info["eo"], y + t), fc=C["elec"][0], ec=C["elec"][1])
    yc = g0 + 6
    draw(ax1, box(-info["eo"], yc, info["eo"], yc + t), fc=C["comb"][0], ec=C["comb"][1])
    for c, w in info["wells"][a.wells[0]]:
        draw(ax1, box(c - w / 2, yc, c + w / 2, yc + t), fc=C["comb"][1], ec=C["comb"][1])
    ax1.text(0, (g0 + g1) / 2, f"gel {X:g} x {a.gel_len:g} mm\n(run: top to bottom)", ha="center", va="center")
    ax1.text(0, a.buffer / 2 + 3, f"buffer {a.buffer:g} mm", ha="center", fontsize=8)
    ax1.legend(handles=[Patch(fc=C[k][0], ec=C[k][1], label=l) for k, l in
                        (("frame", "spacer frame"), ("wall", "side walls"), ("end", "end plates (casting only)"),
                         ("elec", "electrode plates (run)"), ("comb", "comb (slides on the walls)"))],
               loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=2, fontsize=8, frameon=False)
    ax1.set_title(f"Top view: frame {info['W']:.1f} x {info['L']:.1f} mm")
    ax1.set_aspect("equal"); ax1.autoscale_view(); ax1.invert_yaxis()

    # end view: comb on the stack
    W, H, stack = info["W"], info["H"], info["stack"]
    draw(ax2, box(-W / 2, -t, W / 2, 0), fc=C["frame"][0], ec=C["frame"][1])
    win_w = info["win"][0]
    for k in range(a.spacers):
        for poly in (box(-W / 2, k * t, -win_w / 2, (k + 1) * t), box(win_w / 2, k * t, W / 2, (k + 1) * t)):
            draw(ax2, poly, fc=C["frame"][0], ec=C["frame"][1])
    for sx in (-1, 1):
        x = sx * (X / 2 + t / 2)
        draw(ax2, box(x - t / 2, 0, x + t / 2, H), fc=C["wall"][0], ec=C["wall"][1])
    draw(ax2, box(-X / 2, 0, X / 2, 5), fc=C["gel"][0], ec=C["gel"][1], lw=0.6)
    draw(ax2, by[f"comb {a.wells[0]}-well 1"].outline, fc=C["comb"][0], ec=C["comb"][1], alpha=0.85)
    ax2.annotate(f"teeth stop {a.floor:g} mm above the back plate", (0, a.floor / 2), (0, -10), ha="center",
                 fontsize=8, arrowprops=dict(arrowstyle="->"))
    ax2.set_title(f"End view: back plate + {a.spacers} spacers ({stack:.2f} mm), walls {H:g} mm, "
                  f"{a.wells[0]}-well comb (gel 5 mm shown)", fontsize=10)
    ax2.set_aspect("equal"); ax2.autoscale_view()

    # electrode plate, seen from the gel side, with the tape path
    ep = by["electrode plate 1"].outline
    draw(ax3, ep, fc=C["elec"][0], ec=C["elec"][1])
    hb, leg = info["hb"], info["leg"]
    m, tw = a.tape_margin, a.tape_w
    # tape band along the bottom, ending on the 45 degree fold line (u = hb - leg + v)
    draw(ax3, Polygon([(-hb + 2, m), (hb - leg + m, m), (hb - leg + m + tw, m + tw), (-hb + 2, m + tw)]),
         fc=C["tape"][0], ec=C["tape"][1], alpha=0.8)
    ax3.plot([hb - leg, hb], [0, leg], color="k", lw=1.5)
    ax3.text(hb - leg / 2 - 3, leg / 2 + 2, "45°\nfold", fontsize=8, ha="right")
    ax3.text(0, m + tw / 2, f"{tw:g} mm foil tape on the gel side", ha="center", va="center", fontsize=8, color="white")
    ax3.annotate("then up the back,\nout of the top", (hb - leg / 2 + 2, H + a.top_bar), (hb - 30, H + a.top_bar + 6),
                 fontsize=8, arrowprops=dict(arrowstyle="->"))
    ax3.set_title(f"Electrode plate from the gel side: 45° notch, {info['edge']:.1f} mm edge for {tw:g} mm tape",
                  fontsize=10)
    ax3.set_aspect("equal"); ax3.autoscale_view(); ax3.set_ylim(-3, H + a.top_bar + 12)
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.14, top=0.95)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)


def main(argv=None):
    a = params(argv)
    parts, info = design(a)
    proj = HERE.parent
    combs = [p for p in parts if p.name.startswith("comb")]
    body = [p for p in parts if p not in combs]
    svg = proj / "svg" / f"{a.name}.svg"
    sw, sh = write_svg(body, svg, f"{a.name}: open-top gel tray, {a.thickness:g} mm sheet, kerf {a.kerf:g}",
                       a.kerf, a.gap, columns=layout_columns(body))
    csvg = proj / "svg" / f"{a.name}-combs.svg"
    ck = a.comb_kerf if a.comb_kerf is not None else a.kerf
    cw, ch = write_svg(combs, csvg, f"{a.name}: combs, {a.comb_t:g} mm sheet, kerf {ck:g}", ck, a.gap,
                       columns=[[p.name for p in combs]])
    preview(parts, info, a, proj / "images" / f"{a.name}.png")
    X, t = info["X"], a.thickness
    print(f"wrote {svg.relative_to(proj)}: sheet {sw:.0f} x {sh:.0f} mm, kerf {a.kerf:g}, sheet {t:g} mm")
    print(f"wrote {csvg.relative_to(proj)}: sheet {cw:.0f} x {ch:.0f} mm, kerf {ck:g}, sheet {a.comb_t:g} mm "
          f"({len(combs)} combs; wells {a.comb_t:g} mm along the run)")
    print(f"  frame / back plate {info['W']:.1f} x {info['L']:.1f} mm; window {info['win'][0]:.2f} x {info['win'][1]:.1f}")
    print(f"  gel {X:g} wide (between the walls) x {a.gel_len:g} long; buffer {a.buffer:g} mm each end")
    print(f"  stack {a.spacers} x {t:g} = {info['stack']:.2f} mm deep; walls {info['wall_l']:.1f} x {a.wall_h:g} mm, "
          f"{a.wall_h - info['stack']:.2f} mm above the stack")
    print(f"  straddling parts: {2 * info['hb']:.2f} mm between the walls, slots {t + 2 * a.slide:.2f} mm, "
          f"ears hang {a.ear_drop:g} mm")
    print(f"  electrode notch: 45 deg, legs {info['leg']:.1f} mm, edge {info['edge']:.1f} mm for {a.tape_w:g} mm tape")
    for n, wells in info["wells"].items():
        ws = sorted({round(w, 2) for _, w in wells})
        print(f"  comb {n}-well: {len(wells)} teeth ({', '.join(f'{w:g}' for w in ws)} mm wide), "
              f"{a.wall_h - a.floor:g} mm long, {a.floor:g} mm above the floor")


if __name__ == "__main__":
    main()
