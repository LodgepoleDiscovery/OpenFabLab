#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["shapely>=2", "build123d"]
# ///
"""Parametric laser-cut acrylic agarose gel cassette in the spirit of the Thermo E-Gel: a sealed cassette with the
gel between a front and a back plate, wells opening through slots in the front plate, and no buffer reservoirs.
At each end a strip of foam saturated with buffer sits on a foil-tape electrode (copper cathode, aluminium anode)
and carries the current into the gel. Each tape runs out between the back plate and the frame, through a shallow
engraved recess that the clamped frame seals, and folds over the end onto a contact pad on the front plate.

Casting (upright, run direction horizontal):
  1. Stick the foil tapes onto the back plate over the engraved outlines: the pocket floor, then the tail along the
     recess and out past the end. Copper at the - (well) end, aluminium at the + end.
  2. Lay the foam strips on the tapes, then fit the frame and front plate on the alignment pins and put binder
     clips on the engraved bottom and end zones (or, with --clamp screws, all but the two top-edge screws).
     Fold each tape tail up over the end onto the front plate's contact pad.
  3. Stand the cassette in the two feet. Saturate the foam with TAE through the P1000 ports, then tape them over.
  4. Push the comb(s) through the front plate and pour agarose into the open top edge, up to the engraved dotted fill
     line. The wet foam strips are the ends of the mould.
  5. When it has set, pull the comb, slide the top cap into the pour gap, and clip (or screw) the top edge.
Run it lying flat, front plate up, with clips on the two contact pads and a P1000 tip seated in each port: gas
bubbles out through the tips, and they hold a little extra buffer.

Wells: --lanes sample lanes on the 9 mm multichannel pitch, plus a narrow ladder well at each side. Each --wells
count makes a front plate + comb; fewer wells means wider wells over the same span (4 wells = 2 tips each).

Parts:
  main sheet (--thickness, e.g. 3 mm):
    - front plates, per --wells count   : analytical (one row of wells) and one preparative plate per
                                          --elution-gaps (a second row of elution wells downstream); P1000 ports,
                                          contact pads, -/+ marks, dotted fill line
    - combs                             : sample + elution comb per --wells count; their sheet (--comb-t, default
                                          the main sheet) sets the wells' length along the run, 3 mm
    - port test strip                   : trial holes for sizing --port-d to your P1000 tips
    - back plate                        : engraved tape outlines + raster-engraved tape recesses under the end bars
    - spacer frame(s)                   : set the gel thickness (--frame-layers stacked, + optional gaskets);
                                          foam pockets at both ends, open along the top between them for pouring
    - top cap(s)                        : same sheet as the frame; close the pour gap after the gel has set
    - 2 feet                            : hold the cassette upright for casting
  silicone sheet (--gasket-t, if set): 2 gaskets, the frame's outline
  not laser-cut: 2 foam strips, --foam-len x gel width, slightly thicker than the gel (cut with a knife);
                 copper and aluminium foil tape, --tape-w wide

Usage:
  uv run cad/cassette.py                                   # cut SVGs + 3D assembly (STEP/STL/GLB)
  uv run cad/cassette.py --thickness 2.9 --kerf 0.18       # after measuring (mm, or inches like 1/8in)
  uv run cad/cassette.py --frame-layers 5 --gasket-t 0.5 --name egel-cassette-16mm   # ~100 mL, deeper wells
  uv run cad/cassette.py --gel-len 60 --foam-len 10 --wells 8 6

Outputs (paths relative to the project folder):
  svg/<name>-body.svg        back plate, frame(s), cap(s), feet, combs, port test (red = cut, blue = vector
                             engrave, black fill = raster); -frames / -combs / -gaskets.svg when on other sheets
  svg/<name>-front-*.svg     one file per front plate
  cad/<name>.step            assembled 3D model (casting position, first prep plate, foam shown), one solid per part
  stl/<name>-assembly.stl    assembled mesh
  images/<name>.glb          assembled mesh with part colours
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
PROJECT = HERE.parent.parent
sys.path.insert(0, str(HERE.parents[3] / "lib"))

from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from lasercut import Shape2D, length, model_paths, write_model, write_svg  # noqa: E402


def params():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a = p.add_argument
    a("--thickness", type=length, default=3.0, help="measured main sheet thickness: plates, frame, cap, feet (mm)")
    a("--gel-t", type=length, default=None, help="spacer frame/cap sheet thickness (default: --thickness)")
    a("--frame-layers", type=int, default=1, help="spacer frames (and caps) stacked for a thicker gel")
    a("--gasket-t", type=length, default=0.0, help="silicone gasket between the frame stack and each plate (mm); "
                                                 "gel thickness = layers x --gel-t + 2 x gasket")
    a("--comb-t", type=length, default=None, help="comb sheet thickness = well length along the run, sample and "
                                                "elution wells alike (default: --thickness)")
    a("--kerf", type=length, default=0.15, help="laser kerf (mm); outlines grow and holes shrink by kerf/2")
    a("--fit", type=length, default=0.1, help="extra clearance in comb slots, foot slots and round the cap (mm)")
    a("--lanes", type=int, default=8, help="sample lanes on --pitch; the widest-spaced wells still span these")
    a("--wells", type=int, nargs="+", default=[8, 4], help="one front plate + comb per well count (divides --lanes)")
    a("--pitch", type=length, default=9.0, help="lane pitch (mm); 9 = multichannel pipette spacing")
    a("--well-w", type=length, default=6.0, help="well width across the lane at --lanes wells (mm); fewer wells are "
                                               "wider, keeping the same gap between wells")
    a("--ladder-w", type=length, default=2.8, help="ladder well width, one each side (mm); E-Gel marker wells are 2.8; "
                                                 "0 = none")
    a("--margin", type=length, default=4.0, help="gel beyond the outermost wells, each side (mm)")
    a("--well-depth", type=length, default=None, help="how far the comb teeth reach into the gel (mm); default leaves "
                                                     "a floor of a quarter of the gel thickness, at least 1 mm")
    a("--well-from", type=length, default=8.0, help="wells' distance from the gel's cathode (-) end (mm)")
    a("--gel-w", type=length, default=None, help="gel width across the lanes (mm); default fits the wells + margin")
    a("--gel-len", type=length, default=70.0, help="gel length along the run, between the foam strips (mm)")
    a("--foam-len", type=length, default=8.0, help="foam pocket length along the run, each end (mm)")
    a("--port-d", type=length, default=2.4, help="P1000 tip port over each foam pocket (mm); pick it with the "
                                               "port test strip")
    a("--port-test", action=argparse.BooleanOptionalAction, default=True, help="cut a strip of trial port holes")
    a("--elution-gaps", type=length, nargs="*", default=[15.0, 20.0],
      help="preparative plates: gel between the sample wells and the elution wells, one plate per gap (mm)")
    a("--elution-depth", type=length, default=None, help="elution well depth (mm); default 0.5 mm deeper than the "
                                                       "sample wells so bands can't pass underneath")
    a("--tape-w", type=length, default=6.0, help="electrode tape tail width (mm)")
    a("--bar", type=length, default=12.0, help="spacer frame bar width = plate margin around the gel (mm)")
    a("--clamp", choices=("clips", "screws"), default="clips",
      help="clips: binder clips on engraved zones + 2 alignment pins; screws: M4 nylon screws all round")
    a("--pin-d", type=length, default=3.2, help="alignment pin holes with --clamp clips (mm); 3.2 = M3 or 1/8 in dowel")
    a("--screw-d", type=length, default=4.3, help="clamp screw hole (mm); 4.3 for M4 nylon screws + wing nuts")
    a("--gap", type=length, default=5.0, help="spacing between parts on the sheet (mm)")
    a("--name", default="egel-cassette", help="base name for output files")
    a("--model", action=argparse.BooleanOptionalAction, default=True,
      help="also export the 3D assembly (needs build123d; `uv run` installs it)")
    a = p.parse_args()
    a.gel_t = a.gel_t or a.thickness
    a.comb_t = a.comb_t or a.thickness
    a.gel_T = a.frame_layers * a.gel_t + 2 * a.gasket_t           # gel thickness, plate to plate
    if a.well_depth is None:
        a.well_depth = round(a.gel_T - max(1.0, a.gel_T / 4), 2)
    if a.elution_depth is None:
        a.elution_depth = round(min(a.well_depth + 0.5, a.gel_T - 0.5), 2)
    return a


def design(a):
    """Return (parts, placements, info). Parts are drawn in the plate plane: u along the run (0 = cathode end of the
    cassette), v across the lanes (0 = bottom edge while casting). World, casting position: x = u, z = v, y through the
    stack from the front plate's outer face (y = 0) to the back plate's (y = 2t + gel_t).
    """
    t, gs, c, f, b = a.thickness, a.gel_t, a.comb_t, a.fit, a.bar
    g, gk, nl = a.gel_T, a.gasket_t, a.frame_layers
    # wells across the lanes, relative to the gel's centre line: same gap between all wells, ladders outside
    gapw = a.pitch - a.well_w
    assert gapw >= 1.5, "wells run into each other; lower --well-w"
    span = (a.lanes - 1) / 2 * a.pitch + a.well_w / 2             # half-span of the sample wells
    ladder = span + gapw + a.ladder_w / 2 if a.ladder_w else None
    edge = ladder + a.ladder_w / 2 if a.ladder_w else span
    if a.gel_w is None:
        a.gel_w = float(int(2 * (edge + a.margin) + 0.999))
    assert edge + 2 < a.gel_w / 2, f"wells don't fit in --gel-w {a.gel_w}"

    L = 2 * (b + a.foam_len) + a.gel_len          # cassette length along the run
    W = 2 * b + a.gel_w                           # cassette width
    g0, g1 = b + a.foam_len, L - b - a.foam_len   # gel along the run (foam pockets outside this)
    v0, v1 = b, W - b                             # gel across the lanes; v1 is the fill line
    uw = g0 + a.well_from                         # wells' cathode-side face
    mid = (v0 + v1) / 2

    h = b / 2
    if a.clamp == "screws":
        # clamp screws through plates and frame: corners, along the bottom bar, up the end bars; the two on the top
        # edge also go through the top cap, so they go in after the gel has set
        screws = [(h, h), (L - h, h), (h, W - h), (L - h, W - h), (L / 2, h), (L / 4 + h, h), (3 * L / 4 - h, h),
                  (h, W / 2), (L - h, W / 2)]
        cap_screws = [(g0 + (g1 - g0) / 3, W - h), (g0 + 2 * (g1 - g0) / 3, W - h)]
        hole_d = a.screw_d
    else:
        # binder clips do the clamping; two diagonal pins just keep the layers lined up
        screws, cap_screws, hole_d = [(h, h), (L - h, W - h)], [], a.pin_d
    holes = [(u, v, hole_d) for u, v in screws + cap_screws]

    parts, place = [], {}
    rounded = box(0, 0, L, W).buffer(-2).buffer(2, quad_segs=6)
    # electrode tapes: outline of the pocket floor + tail on the back plate; the tail runs out between the screws
    # through a shallow raster-engraved recess so the frame clamps flat over it and seals
    vt, tw = (h + W / 2) / 2, a.tape_w
    tapes, recesses = [], []
    for u0, u1, ue0, ue1 in ((b, g0, 0, b), (g1, L - b, L - b, L)):
        tapes.append(unary_union([box(u0, v0, u1, v1), box(ue0, vt - tw / 2, ue1, vt + tw / 2)]))
        # recess only 0.1 mm wider than the tape each side: any wider leaves a channel beside the tape for buffer to leak
        recesses.append(box(ue0 - 1, vt - tw / 2 - 0.1, ue1 + 1, vt + tw / 2 + 0.1).intersection(box(0, 0, L, W)))
    for u, v in screws:
        assert not Point(u, v).buffer(hole_d / 2 + 2).intersects(unary_union(recesses)), "tape tail hits a screw"
    back = Shape2D("back plate", rounded, circles=holes, etches=tapes, rasters=recesses)
    parts.append(back)
    place[back.name] = ("xz", 0, 2 * t + g, 0)

    # frame: bars all round with the foam pockets inside the end bars; the top bar is open over the gel for pouring.
    # Stack --frame-layers of them (and of the cap) for a thicker gel, with optional gaskets against the plates.
    cavity = unary_union([box(b, b, L - b, W - b), box(g0, b, g1, W + 1)])
    frame_outline = rounded.difference(cavity)
    frame_holes = [(u, v, d) for u, v, d in holes if (u, v) in screws]
    for k in range(nl):
        sfx = f" {k + 1}" if nl > 1 else ""
        frame = Shape2D(f"spacer frame{sfx}", frame_outline, circles=frame_holes, thickness=gs)
        # top cap: fills the pour gap once the gel has set, sealing the top edge
        cap = Shape2D(f"top cap{sfx}", box(g0 + f / 2, v1 + f / 2, g1 - f / 2, W - 0.5),
                      circles=[(u, v, a.screw_d) for u, v in cap_screws], thickness=gs)
        parts += [frame, cap]
        place[frame.name] = place[cap.name] = ("xz", 0, t + gk + (k + 1) * gs, 0)
    if gk:
        for k, y in enumerate((t + gk, t + g)):
            gasket = Shape2D(f"gasket {k + 1}", frame_outline, circles=frame_holes, thickness=gk)
            parts.append(gasket)
            place[gasket.name] = ("xz", 0, y, 0)

    combs, well_sets, clip_zones = [], {}, {}
    # P1000 tip ports over the foam pockets: wet the foam before casting (tape over while pouring), then leave a tip
    # seated in each while running so gas can bubble out and the tip holds extra buffer
    ports = [(b + a.foam_len / 2, v1 - 5, a.port_d), (L - b - a.foam_len / 2, v1 - 5, a.port_d)]
    pads = [box(0, vt - tw / 2, b - 1, vt + tw / 2), box(L - b + 1, vt - tw / 2, L, vt + tw / 2)]
    fill = [(u, v1, 1.2) for u in [g0 + 2 + 4 * i for i in range(int((g1 - g0 - 4) / 4) + 1)]]
    assert a.well_depth < g - 0.5, "--well-depth leaves no gel under the wells"
    assert a.elution_depth < g - 0.3, "--elution-depth leaves no gel under the elution wells"

    def comb_shape(name, wells, th, depth, label):
        """Comb in its own plane: u = y (0 = front plate face, teeth toward +y), v = across the lanes."""
        lo, hi = wells[0][0] - wells[0][1] / 2, wells[-1][0] + wells[-1][1] / 2
        teeth = [box(-0.5, vc - w / 2, t + depth, vc + w / 2) for vc, w in wells]
        return Shape2D(name, unary_union([box(-12, lo - 4, 0, hi + 4), *teeth]), thickness=th,
                       labels=[(-6, mid, label, 6)])

    slot = lambda u, th, vc, w: box(u - f / 2, vc - (w + f) / 2, u + th + f / 2, vc + (w + f) / 2)  # noqa: E731
    for n in a.wells:
        assert a.lanes % n == 0, f"--wells {n} must divide --lanes {a.lanes}"
        pn = a.pitch * a.lanes / n                         # this plate's well pitch
        samples = [(mid + (i - (n - 1) / 2) * pn, pn - gapw) for i in range(n)]
        wells = sorted(samples + ([(mid - ladder, a.ladder_w), (mid + ladder, a.ladder_w)] if ladder else []))
        well_sets[n] = wells
        combs.append(comb_shape(f"comb {n}-well", wells, c, a.well_depth, str(n)))

        # analytical plate (one row), then a preparative plate per elution gap: a second row of wells in the sample
        # lanes (not the ladders), --elution-gap downstream of the sample wells, cut by a comb from the main sheet
        for gap in [None, *a.elution_gaps]:
            slots = [slot(uw, c, vc, w) for vc, w in wells]
            title = f"{n}-well"
            if gap is not None:
                ue = uw + c + gap
                assert ue + c < g1 - 5, f"elution gap {gap} runs off the end of the gel"
                slots += [slot(ue, c, vc, w) for vc, w in samples]
                title += f" prep {gap:g}"
            # binder clip zones, engraved along the edges: clear of the feet, the comb spines (bottom), the tape
            # tails, pads and P1000 tips (ends), and the ports (top). Steel clips must never touch tape or pads.
            zones = []
            if a.clamp == "clips":
                last = (ue + c) if gap is not None else (uw + c)
                zb = (last + 3, L - t - 4)
                ze = (vt + tw / 2 + 12, v1 - 12)
                zt = (g0 + 5, g1 - 5)
                clip_zones[title] = dict(bottom=zb[1] - zb[0], ends=ze[1] - ze[0], top=zt[1] - zt[0])
                zones = [box(zb[0], 0, zb[1], 2), box(0, ze[0], 2, ze[1]), box(L - 2, ze[0], L, ze[1]),
                         box(zt[0], W - 2, zt[1], W)]
            front = Shape2D(f"front plate {title}", rounded, circles=holes + ports, cutouts=slots, marks=fill,
                            etches=pads + zones, labels=[(g1 - 20, v1 - 6, title, 4),  # anode side, clear of the comb spines
                                                 (b / 2, vt + tw / 2 + 6, "-", 7), (L - b / 2, vt + tw / 2 + 6, "+", 7)])
            parts.append(front)
            if gap is not None and gap == a.elution_gaps[0] and n == a.wells[0]:
                place[front.name] = ("xz", 0, t, 0)
                place[f"elution comb {n}-well"] = ("yz", ue, 0, 0)
        if a.elution_gaps:
            parts.append(comb_shape(f"elution comb {n}-well", samples, c, a.elution_depth, f"E{n}"))
    if not a.elution_gaps:
        place[f"front plate {a.wells[0]}-well"] = ("xz", 0, t, 0)
    place[f"comb {a.wells[0]}-well"] = ("yz", uw, 0, 0)

    # test strip for the P1000 port: holes in --port-test steps; push a tip in and pick the one that seals
    if a.port_test:
        sizes = [1.6 + 0.2 * i for i in range(13)]
        parts.append(Shape2D("port test", box(0, 0, 8 * len(sizes) + 4, 16),
                             circles=[(6 + 8 * i, 10, d) for i, d in enumerate(sizes)],
                             labels=[(6 + 8 * i, 3.5, f"{d:.1f}".lstrip("0"), 2.6) for i, d in enumerate(sizes)]))

    # feet: the cassette's bottom edge drops into a slot; between the bottom-bar screws, or at the very ends with clips
    stack = 2 * t + g
    feet_u = (L / 4 - h - 3, 3 * L / 4 + h) if a.clamp == "screws" else (0.5, L - t - 0.5)  # clips: out at the ends
    for k, fu in enumerate(feet_u):
        foot = Shape2D(f"foot {k + 1}", box(-30, -12, stack + 30, 8).difference(box(-f / 2, 0, stack + f / 2, 9)))
        parts.append(foot)
        place[foot.name] = ("yz", fu, 0, 0)
    for fr in parts:
        for u, v, d in fr.circles if fr.name.startswith("front") else []:
            assert not any(Point(u, v).buffer(d / 2 + 2).intersects(sl) for sl in fr.cutouts), "hole runs into a comb slot"
    parts += combs

    # foam strips: not cut, only shown in the 3D model
    foam = [Shape2D(f"foam {s}", box(u, v0, u + a.foam_len, v1), thickness=g) for s, u in (("-", b), ("+", g1))]
    for fm in foam:
        place[fm.name] = ("xz", 0, t + g, 0)
    info = dict(L=L, W=W, stack=stack, foam=foam, wells=well_sets, clip_zones=clip_zones, gel_ml=a.gel_w * a.gel_len * g / 1000,
                foam_ml=a.gel_w * a.foam_len * g / 1000, run=a.gel_len - a.well_from)
    return parts, place, info


def main():
    a = params()
    parts, place, info = design(a)
    names = [p.name for p in parts]
    fronts = [n for n in names if n.startswith("front")]
    frames = [n for n in names if n.startswith("spacer frame")]
    caps = [n for n in names if n.startswith("top cap")]
    combs = [n for n in names if n.startswith("comb")]
    ecombs = [n for n in names if n.startswith("elution comb")]
    gaskets = [n for n in names if n.startswith("gasket")]
    small = ["foot 1", "foot 2"] + (["port test"] if a.port_test else [])
    comb_cols = [combs, *[[n] for n in ecombs]]
    if a.gel_t == a.thickness:      # frames and caps share the main sheet
        body = [["back plate", frames[0]], *[frames[i:i + 2] for i in range(1, len(frames), 2)], caps + small]
        sheets = [("-body", body, a.thickness)]
    else:
        sheets = [("-body", [["back plate"], small], a.thickness),
                  ("-frames", [*[frames[i:i + 2] for i in range(0, len(frames), 2)], caps], a.gel_t)]
    if a.comb_t == a.thickness:
        sheets[0][1].extend(comb_cols)
    else:
        sheets.append(("-combs", comb_cols, a.comb_t))
    if gaskets:
        sheets.append(("-gaskets", [gaskets], a.gasket_t))
    sheets += [("-front-" + n.removeprefix("front plate ").replace(" ", "-"), [[n]], a.thickness) for n in fronts]
    for old in (PROJECT / "svg").glob(f"{a.name}-*.svg"):   # drop sheets this configuration no longer makes
        sfx = old.stem.removeprefix(a.name)
        if (sfx in ("-body", "-frames", "-combs", "-gaskets", "-plates") or sfx.startswith("-front-")) and \
                sfx not in {s for s, _, _ in sheets}:
            old.unlink()
    for suffix, cols, th in sheets:
        keep = {n for col in cols for n in col}
        svg = PROJECT / "svg" / f"{a.name}{suffix}.svg"
        title = f"E-Gel-style cassette{suffix}, {th} mm {'silicone' if suffix == '-gaskets' else 'acrylic'}"
        sw, sh = write_svg([p for p in parts if p.name in keep], svg, title, a.kerf, a.gap, cols)
        print(f"wrote {svg.relative_to(PROJECT)}  (sheet {sw:.0f} x {sh:.0f} mm, {th} mm)")
    print(f"cassette {info['L']:.0f} x {info['W']:.0f} x {info['stack']:.1f} mm; gel {a.gel_len:g} x {a.gel_w:g} x "
          f"{a.gel_T:g} mm = {info['gel_ml']:.1f} mL agarose; {info['run']:.0f} mm of run from the wells")
    if a.clamp == "screws":
        print(f"clamp screws: M4 x {5 * round((info['stack'] + 8) / 5 + 0.49):.0f} or longer (stack "
              f"{info['stack']:.1f} mm + wing nut)")
    else:
        z = min(info["clip_zones"].values(), key=lambda d: d["bottom"])
        print(f"binder clips: stack {info['stack']:.1f} mm, so clips rated for >= {info['stack'] + 2:.0f} mm; zones "
              f"bottom {z['bottom']:.0f} mm (narrowest plate), ends {z['ends']:.0f} mm, top {z['top']:.0f} mm long; "
              f"alignment pins {a.pin_d:g} mm x {info['stack'] + 4:.0f} mm")
    for n, ws in info["wells"].items():
        print(f"{n}-well: " + ", ".join(f"{w:g}" for _, w in ws) + f" mm wide wells, {a.comb_t:g} mm along the run, "
              f"{a.well_depth:g} mm deep ({1000 * ws[1][1] * a.comb_t * a.well_depth / 1000:.0f} uL per sample well)"
              + (f"; elution wells the same size, {a.elution_depth:g} mm deep, "
                 f"{', '.join(f'{x:g}' for x in a.elution_gaps)} mm downstream" if a.elution_gaps else ""))
    print(f"foam strips: 2 x {a.foam_len:g} x {a.gel_w:g} mm, ~{a.gel_T + 1:g}-{a.gel_T + 2:g} mm thick before "
          f"squeezing; ~{info['foam_ml']:.1f} mL buffer each when saturated")
    if a.model:
        try:
            out = write_model([p for p in parts + info["foam"] if p.name in place], place, a.thickness, a.name,
                              model_paths(PROJECT, a.name),
                              colours={**{n: (0.3, 0.5, 0.9) for n in place if n.startswith("spacer frame")},
                                       **{n: (0.95, 0.5, 0.2) for n in place if n.startswith("top cap")},
                                       **{n: (0.6, 0.6, 0.6) for n in place if n.startswith("gasket")},
                                       "foam -": (0.2, 0.75, 0.4), "foam +": (0.2, 0.75, 0.4),
                                       f"comb {a.wells[0]}-well": (0.95, 0.85, 0.3),
                                       f"elution comb {a.wells[0]}-well": (0.9, 0.4, 0.6)})
        except ImportError:
            print("skipped 3D model: build123d not installed (run with `uv run cad/cassette.py`)")
        else:
            for f in out.values():
                print(f"wrote {f.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
