# OpenFabLab

Open 3D-print and laser-cut designs for the wet lab, from [Lodgepole Discovery](https://github.com/LodgepoleDiscovery).
Each project keeps its specs, CAD sources, meshes, slicer projects and laser-cut files in one folder, plus tooling to
slice prints from the command line or through Claude Code.

## Projects
| Project | What it is | Made by |
|---|---|---|
| [blue-transilluminator](projects/blue-transilluminator) | Blue-light transilluminator and blackout hood for imaging gels with a phone | laser-cut, 3D print |
| [egel-tray](projects/egel-tray) | Open-top agarose gel tray, cast flat, printed platinum electrodes and combs | laser-cut, 3D print |
| [egel-cassette](projects/egel-cassette) | E-Gel-style agarose cassette, cast upright | laser-cut |
| [conical-rack-15ml](projects/conical-rack-15ml) | 15 mL conical tube rack (4 x 8) | laser-cut |
| [conical-rack-50ml](projects/conical-rack-50ml) | 50 mL conical tube rack (2 x 5) | laser-cut |
| [conical-rack-50ml-single](projects/conical-rack-50ml-single) | 50 mL conical tube rack (2 x 5), single plate | laser-cut |
| [conical-block-15ml](projects/conical-block-15ml) | 15 mL conical tube blocks (3 x 4, 3 x 6, 4 x 4) | 3D print |
| [conical-block-50ml](projects/conical-block-50ml) | 50 mL conical tube blocks (2 x 3, 2 x 4, 3 x 3) | 3D print |
| [bottle-tilt-stand-250ml](projects/bottle-tilt-stand-250ml) | Tilted stand for a 250 mL GL45 bottle | 3D print |
| [microplate-angled-stand](projects/microplate-angled-stand) | Microplate stand at 20 degrees | 3D print |
| [microplate-angled-stand-portrait](projects/microplate-angled-stand-portrait) | Microplate stand at 20 degrees, portrait | 3D print |
| [kimwipe-holder](projects/kimwipe-holder) | Magnetic holder for a large Kimwipe box | laser-cut |
| [serological-pipette-rack](projects/serological-pipette-rack) | Magnetic wall rack for serological pipettes | laser-cut |
| [laser-test-card](projects/laser-test-card) | Laser test card for power, speed and kerf | laser-cut |
| [calibration-cube](projects/calibration-cube) | 20 mm printer calibration cube | 3D print |
| [angled-tube-holder-16mm](projects/angled-tube-holder-16mm) | Angled holder for 16 mm culture tubes (third-party) | 3D print |
| [gl45-tubing-caps](projects/gl45-tubing-caps) | GL45 screw caps for tubing (third-party) | 3D print |
| [vacuum-aspirator-8ch](projects/vacuum-aspirator-8ch) | 8-channel vacuum aspirator (third-party) | 3D print |

Third-party projects keep their authors' licenses and credits: see [THIRD_PARTY.md](THIRD_PARTY.md).

## Layout
```
projects/
  _template/            copied by scripts/new-project.sh
  <slug>/
    project.yaml        metadata: status, tags, print/laser settings, parts list, BOM
    README.md           notes, assembly, print/cut log
    cad/  stl/  gcode/  svg/  images/  docs/
lib/                    shared generator code: lasercut.py (SVG/3D export), tube_rack.py (laser-cut racks),
                        tube_block.py (printed blocks)
profiles/               custom OrcaSlicer profiles (machine/ process/ filament/), inherit from stock ones
tools/
  orcaslicer/           OrcaSlicer 2.4.2 (binaries git-ignored; recreate with install.sh)
  orcaslicer-mcp/       MCP server that drives the OrcaSlicer CLI
scripts/
  new-project.sh        scaffold a new project
  unslice-3mf.py        strip the sliced plate from a .3mf, keeping geometry and settings
  height-range-3mf.py   add per-height settings (e.g. denser infill near the bottom) to a .3mf
.mcp.json               registers the orcaslicer MCP server for Claude Code
```

## Setup
```bash
tools/orcaslicer/install.sh          # download + extract OrcaSlicer, fetch host libs (no sudo)
(cd tools/orcaslicer-mcp && uv sync) # MCP server deps
```
The `orcaslicer` MCP server is registered in `.mcp.json`; Claude Code picks it up when started in this folder.

The CAD generators in `projects/*/cad/` are Python scripts (shapely for the 2D parts; build123d for STEP/STL/GLB
models). Most run with `uv run cad/<script>.py`, which installs what they need; `--help` lists each one's options.

## Slicing
Through Claude: "slice projects/foo/stl/bar.stl for the Bambu Lab P2S in PETG at 0.2mm, 25% infill".

MCP tools: `list_vendors`, `list_printers`, `list_processes`, `list_filaments`, `get_profile`,
`save_user_profile`, `model_info`, `slice_model`, `list_projects`.

Slices of a model in `projects/<slug>/` land in `projects/<slug>/gcode/`, with a `<name>.slice.json`
next to it recording the printer/process/filament/overrides used. We print on Bambu Lab printers, which re-slice
every job, so only an unsliced project `.3mf` is kept (geometry + settings; open in Bambu Studio or Bambu Handy):
the plain `.gcode` is deleted and git-ignored, and `scripts/unslice-3mf.py` strips the sliced plate from the `.3mf`.

Directly:
```bash
tools/orcaslicer/orca-slicer --help    # CLI
tools/orcaslicer/orca-slicer           # GUI (needs WSLg / an X server)
```

## New project
```bash
scripts/new-project.sh desk-organizer "Desk Organizer"
```

## Contributors
- [mikewise](https://github.com/mikewise): design and development of the Lodgepole Discovery projects

## License and attribution
Designs, documentation and code by Lodgepole Discovery are licensed under CC BY 4.0 (see `LICENSE`).
When you use or adapt one, credit it, for example: "Based on <project> by Lodgepole Discovery,
https://github.com/LodgepoleDiscovery/OpenFabLab, CC BY 4.0", and say what you changed.
Projects by other authors keep their own licenses and credits: see `THIRD_PARTY.md`.

Provided as is, with no warranty. These are bench accessories, not validated or safety-tested products; check fit and
fitness for your own equipment and use before relying on one.
