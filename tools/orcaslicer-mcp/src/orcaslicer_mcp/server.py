"""MCP server exposing OrcaSlicer's CLI for slicing models into G-code."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from .profiles import KINDS, ProfileIndex

REPO_ROOT = Path(os.environ.get("FABLAB_ROOT", Path(__file__).resolve().parents[4]))
ORCA_DIR = Path(os.environ.get("ORCASLICER_DIR", REPO_ROOT / "tools" / "orcaslicer"))
ORCA_BIN = ORCA_DIR / "orca-slicer"
SYSTEM_PROFILES = ORCA_DIR / "app" / "resources" / "profiles"
USER_PROFILES = REPO_ROOT / "profiles"
PROJECTS_DIR = REPO_ROOT / "projects"
DATADIR = ORCA_DIR / "datadir"
SLICE_TIMEOUT = int(os.environ.get("ORCASLICER_TIMEOUT", "900"))
MODEL_EXTS = {".stl", ".3mf", ".step", ".stp", ".obj", ".amf"}

mcp = MCPServer(
    "orcaslicer",
    instructions=(
        "Slice 3D models with OrcaSlicer. Typical flow: list_printers -> list_processes / "
        "list_filaments for that printer -> slice_model. Profile names must match exactly. "
        "Models inside projects/<name>/ default to writing G-code into projects/<name>/gcode/. "
        "Use save_user_profile to store a customised printer/process/filament in the repo."
    ),
)


@lru_cache(maxsize=1)
def _index_cached(stamp: float) -> ProfileIndex:
    return ProfileIndex(SYSTEM_PROFILES, USER_PROFILES)


def index() -> ProfileIndex:
    # Rebuild when user profiles change.
    stamps = [p.stat().st_mtime for p in USER_PROFILES.rglob("*.json")] if USER_PROFILES.exists() else []
    return _index_cached(max(stamps, default=0.0) + len(stamps))


def _resolve_path(p: str) -> Path:
    path = Path(p).expanduser()
    return path if path.is_absolute() else (REPO_ROOT / path)


def _rel(p: Path) -> str:
    try:
        return str(p.relative_to(REPO_ROOT))
    except ValueError:
        return str(p)


def _run(args: list[str], timeout: int = SLICE_TIMEOUT) -> subprocess.CompletedProcess:
    if not ORCA_BIN.exists():
        raise RuntimeError(f"OrcaSlicer not installed at {ORCA_BIN}. Run tools/orcaslicer/install.sh")
    DATADIR.mkdir(parents=True, exist_ok=True)
    return subprocess.run([str(ORCA_BIN), "--datadir", str(DATADIR), *args],
                          capture_output=True, text=True, timeout=timeout, cwd=DATADIR)


def _coerce(value: Any, existing: Any) -> Any:
    """Orca configs store everything as strings (or lists of strings)."""
    def s(v: Any) -> str:
        if isinstance(v, bool):
            return "1" if v else "0"
        return str(v)
    if isinstance(value, list):
        return [s(v) for v in value]
    if isinstance(existing, list):
        return [s(value)] * max(1, len(existing))
    return s(value)


def _gcode_stats(gcode: Path) -> dict:
    stats: dict[str, str] = {}
    pattern = re.compile(r"^; (estimated printing time.*?|estimated first layer.*?|total filament used \[g\]|"
                         r"filament used \[(?:mm|cm3|g)\]|total filament cost|total layers? count|"
                         r"max_z_height|filament_type|layer_height|nozzle_diameter|printer_model) = (.*)$")
    with gcode.open(errors="replace") as f:
        lines = f.readlines()
    for line in lines[:400] + lines[-1500:]:
        m = pattern.match(line.strip())
        if m and m.group(1) not in stats:
            stats[m.group(1)] = m.group(2)
    return stats


def _default_output_dir(model: Path) -> Path:
    try:
        rel = model.resolve().relative_to(PROJECTS_DIR.resolve())
        return PROJECTS_DIR / rel.parts[0] / "gcode"
    except (ValueError, IndexError):
        return REPO_ROOT / "output"


@mcp.tool()
def list_vendors() -> list[str]:
    """List printer vendors that have bundled OrcaSlicer profiles (plus 'user' for repo profiles)."""
    return index().vendors()


@mcp.tool()
def list_printers(vendor: str | None = None, query: str | None = None) -> list[dict]:
    """List printer (machine) profiles. Filter by vendor (e.g. 'Creality', 'BBL', 'Prusa') and/or a
    case-insensitive substring query (e.g. 'ender-3', '0.4 nozzle')."""
    return [{"name": p.name, "vendor": p.vendor} for p in index().list("machine", vendor, query)]


@mcp.tool()
def list_processes(printer: str, query: str | None = None) -> list[dict]:
    """List process (quality) profiles compatible with the given printer profile name."""
    return [{"name": p.name, "vendor": p.vendor}
            for p in index().list("process", query=query, compatible_with=printer)]


@mcp.tool()
def list_filaments(printer: str, query: str | None = None, limit: int = 60) -> list[dict]:
    """List filament profiles compatible with the given printer. Use query to narrow, e.g. 'PLA', 'PETG',
    'Generic'."""
    profs = index().list("filament", query=query, compatible_with=printer)
    return [{"name": p.name, "vendor": p.vendor} for p in profs[:limit]]


@mcp.tool()
def get_profile(kind: str, name: str, keys: list[str] | None = None) -> dict:
    """Return the fully-resolved settings of a profile. kind is 'machine', 'process' or 'filament'.
    Pass keys to return only those settings (e.g. ['layer_height', 'sparse_infill_density'])."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    data = index().resolve(kind, name)
    if keys:
        return {k: data.get(k) for k in keys}
    return data


@mcp.tool()
def save_user_profile(kind: str, name: str, inherits: str, settings: dict[str, Any]) -> str:
    """Save a custom profile into the repo's profiles/<kind>/ directory. It inherits from an existing
    system or user profile and overrides the given settings. It then appears in the list_* tools and can
    be used by slice_model like any other profile."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    parent = index().resolve(kind, inherits)
    data = {"type": kind, "name": name, "inherits": inherits, "from": "User", "instantiation": "true"}
    for k, v in settings.items():
        data[k] = _coerce(v, parent.get(k))
    if kind == "process" and "compatible_printers" not in settings:
        data["compatible_printers"] = parent.get("compatible_printers", [])
    out = USER_PROFILES / kind / f"{re.sub(r'[^A-Za-z0-9 ._@+-]', '_', name)}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2) + "\n")
    return _rel(out)


@mcp.tool()
def model_info(model_path: str) -> str:
    """Report a model's size, triangle count, manifold status, etc. via `orca-slicer --info`."""
    model = _resolve_path(model_path)
    if not model.exists():
        raise FileNotFoundError(model)
    res = _run(["--info", str(model)], timeout=120)
    return (res.stdout + res.stderr).strip()


@mcp.tool()
def slice_model(
    models: list[str],
    printer: str,
    process: str,
    filaments: list[str],
    output_dir: str | None = None,
    output_name: str | None = None,
    overrides: dict[str, Any] | None = None,
    arrange: bool = True,
    orient: bool = False,
    scale: float | None = None,
    rotate_z: float | None = None,
    rotate_x: float | None = None,
    rotate_y: float | None = None,
    copies: int | None = None,
    export_3mf: bool = False,
) -> dict:
    """Slice one or more models (STL/3MF/STEP/OBJ) into G-code.

    models: paths (absolute or repo-relative). printer/process: exact profile names from list_printers /
    list_processes. filaments: one profile name per extruder/filament slot (usually one).
    overrides: setting key -> value applied on top of the profiles, e.g.
      {"layer_height": 0.28, "sparse_infill_density": "25%", "wall_loops": 3, "enable_support": true,
       "support_type": "tree(auto)", "brim_type": "outer_only", "nozzle_temperature": 215}
    Each key goes to whichever of machine/process/filament defines it (process if none).
    output_dir defaults to projects/<project>/gcode for models in a project, else output/.
    Returns the G-code path plus estimated time and filament usage.
    """
    ix = index()
    model_paths = [_resolve_path(m) for m in models]
    for m in model_paths:
        if not m.exists():
            raise FileNotFoundError(m)
        if m.suffix.lower() not in MODEL_EXTS:
            raise ValueError(f"Unsupported model type: {m.name}")
    if not filaments:
        raise ValueError("At least one filament profile is required")

    machine_vendor = ix.get("machine", printer).vendor
    machine = ix.resolve("machine", printer)
    proc = ix.resolve("process", process, machine_vendor)
    fils = [ix.resolve("filament", f, machine_vendor) for f in filaments]
    # We've already chosen the combination; don't let Orca reject it on preset-compat metadata.
    # (An empty list means "compatible with nothing" to the CLI, so pin it to this printer.)
    for cfg in (proc, *fils):
        cfg["compatible_printers"] = [printer]
        cfg["compatible_printers_condition"] = ""
        cfg.pop("compatible_prints", None)
        cfg.pop("compatible_prints_condition", None)

    applied: dict[str, str] = {}
    for key, value in (overrides or {}).items():
        targets = [c for c in (machine, proc, *fils) if key in c] or [proc]
        for c in targets:
            c[key] = _coerce(value, c.get(key))
        applied[key] = "machine" if targets[0] is machine else "process" if targets[0] is proc else "filament"

    out_dir = _resolve_path(output_dir) if output_dir else _default_output_dir(model_paths[0])
    out_dir.mkdir(parents=True, exist_ok=True)
    base = output_name or (model_paths[0].stem if len(model_paths) == 1 else "plate")
    base = re.sub(r"\.gcode$", "", base)

    with tempfile.TemporaryDirectory(prefix="orca-") as tmp:
        tmpd = Path(tmp)
        (tmpd / "machine.json").write_text(json.dumps(machine))
        (tmpd / "process.json").write_text(json.dumps(proc))
        fil_files = []
        for i, f in enumerate(fils):
            fp = tmpd / f"filament_{i}.json"
            fp.write_text(json.dumps(f))
            fil_files.append(str(fp))
        work = tmpd / "out"
        work.mkdir()
        args = ["--slice", "0",
                "--load-settings", f"{tmpd / 'machine.json'};{tmpd / 'process.json'}",
                "--load-filaments", ";".join(fil_files),
                "--arrange", "1" if arrange else "0",
                "--orient", "1" if orient else "0",
                "--outputdir", str(work)]
        if scale is not None:
            args += ["--scale", str(scale)]
        if rotate_z is not None:
            args += ["--rotate", str(rotate_z)]
        if rotate_x is not None:
            args += ["--rotate-x", str(rotate_x)]
        if rotate_y is not None:
            args += ["--rotate-y", str(rotate_y)]
        if copies and copies > 1:
            # --repetitions is rejected by the 2.4 CLI; clone each loaded object instead.
            args += ["--clone-objects", ",".join([str(copies)] * len(model_paths))]
        if export_3mf:
            args += ["--export-3mf", f"{base}.3mf"]
        args += [str(m) for m in model_paths]

        res = _run(args)
        result = {}
        if (work / "result.json").exists():
            result = json.loads((work / "result.json").read_text())
        gcodes = sorted(work.glob("*.gcode"))
        if res.returncode != 0 or not gcodes:
            return {
                "ok": False,
                "error": result.get("error_string") or "Slicing failed",
                "return_code": result.get("return_code", res.returncode),
                "log_tail": (res.stdout + res.stderr)[-3000:],
            }

        outputs = []
        for g in gcodes:
            suffix = "" if len(gcodes) == 1 else f"_{g.stem}"
            dest = out_dir / f"{base}{suffix}.gcode"
            shutil.move(str(g), dest)
            outputs.append({"gcode": _rel(dest), "stats": _gcode_stats(dest)})
        for f in work.glob("*.3mf"):
            dest = out_dir / f.name
            shutil.move(str(f), dest)
            outputs.append({"3mf": _rel(dest)})
        # Record exactly what was used so the slice is reproducible.
        settings_record = {
            "models": [_rel(m) for m in model_paths], "printer": printer, "process": process,
            "filaments": filaments, "overrides": overrides or {}, "arrange": arrange, "orient": orient,
            "scale": scale, "rotate": [rotate_x, rotate_y, rotate_z], "copies": copies,
        }
        (out_dir / f"{base}.slice.json").write_text(json.dumps(settings_record, indent=2) + "\n")

    warnings = [p.get("warning_message") for p in result.get("sliced_plates", []) if p.get("warning_message")]
    return {"ok": True, "outputs": outputs, "overrides_applied_to": applied, "warnings": warnings,
            "slice_record": _rel(out_dir / f"{base}.slice.json")}


@mcp.tool()
def list_projects() -> list[dict]:
    """List projects in the repo's projects/ directory with their model and G-code files."""
    out = []
    for d in sorted(p for p in PROJECTS_DIR.iterdir() if p.is_dir() and not p.name.startswith("_")):
        files = [f for f in d.rglob("*") if f.is_file()]
        out.append({
            "project": d.name,
            "models": [_rel(f) for f in files if f.suffix.lower() in MODEL_EXTS],
            "gcode": [_rel(f) for f in files if f.suffix.lower() == ".gcode"],
        })
    return out


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
