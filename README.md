# fablab

Database of 3D-print and laser-cut designs. Each project keeps its specs, CAD sources, meshes,
G-code and vector files in one folder, plus tooling to slice prints from the command line or via Claude.

## Layout
```
projects/
  _template/            copy of this is made by scripts/new-project.sh
  <slug>/
    project.yaml        metadata: status, tags, print/laser settings, parts list, BOM
    README.md           notes, assembly, print/cut log
    cad/  stl/  gcode/  svg/  images/  docs/
lib/                    shared generator code: lasercut.py (SVG/3D export), tube_rack.py (conical racks)
profiles/               custom OrcaSlicer profiles (machine/ process/ filament/), inherit from stock ones
tools/
  orcaslicer/           OrcaSlicer 2.4.2 (binaries git-ignored; recreate with install.sh)
  orcaslicer-mcp/       MCP server that drives the OrcaSlicer CLI
scripts/new-project.sh  scaffold a new project
```

## Setup
```bash
tools/orcaslicer/install.sh          # download + extract OrcaSlicer, fetch host libs (no sudo)
(cd tools/orcaslicer-mcp && uv sync) # MCP server deps
```
The `orcaslicer` MCP server is registered in `.mcp.json`; Claude Code picks it up when started in this folder.

## Slicing
Through Claude: "slice projects/foo/stl/bar.stl for my Ender-3 V3 KE in PETG at 0.2mm, 25% infill".

MCP tools: `list_vendors`, `list_printers`, `list_processes`, `list_filaments`, `get_profile`,
`save_user_profile`, `model_info`, `slice_model`, `list_projects`.

Slices of a model in `projects/<slug>/` land in `projects/<slug>/gcode/`, with a `<name>.slice.json`
next to it recording the printer/process/filament/overrides used. The lab prints on Bambu Lab printers, which re-slice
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
