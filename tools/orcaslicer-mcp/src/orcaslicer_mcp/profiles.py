"""Index and flatten OrcaSlicer profiles.

OrcaSlicer ships system profiles under ``resources/profiles/<Vendor>/{machine,process,filament}``.
Each profile may ``inherits`` from a parent; the CLI wants fully resolved settings, so we walk
the chain here. User profiles in the repo's ``profiles/`` dir are layered on top and can inherit
from any system profile by name.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

KINDS = ("machine", "process", "filament")
# Keys that describe a profile rather than configure the slicer.
META_KEYS = {"inherits", "instantiation", "setting_id", "from", "is_custom_defined", "base_id"}


@dataclass
class Profile:
    name: str
    kind: str
    vendor: str  # vendor dir name, or "user"
    path: Path
    _data: dict | None = field(default=None, repr=False)

    @property
    def data(self) -> dict:
        if self._data is None:
            self._data = json.loads(self.path.read_text())
        return self._data

    @property
    def instantiable(self) -> bool:
        return self.vendor == "user" or str(self.data.get("instantiation", "false")).lower() == "true"


class ProfileIndex:
    def __init__(self, system_dir: Path, user_dir: Path | None = None):
        self.system_dir = system_dir
        self.user_dir = user_dir
        # kind -> name -> list[Profile] (names can repeat across vendors, e.g. *_common bases)
        self.by_name: dict[str, dict[str, list[Profile]]] = {k: {} for k in KINDS}
        self._load()

    def _add(self, p: Profile) -> None:
        self.by_name[p.kind].setdefault(p.name, []).append(p)

    def _load(self) -> None:
        for vendor_json in sorted(self.system_dir.glob("*.json")):
            vendor = vendor_json.stem
            try:
                meta = json.loads(vendor_json.read_text())
            except (OSError, json.JSONDecodeError):
                continue
            for kind in KINDS:
                for entry in meta.get(f"{kind}_list", []):
                    path = self.system_dir / vendor / entry["sub_path"]
                    if path.exists():
                        self._add(Profile(entry["name"], kind, vendor, path))
        if self.user_dir and self.user_dir.exists():
            for kind in KINDS:
                for path in sorted((self.user_dir / kind).glob("*.json")):
                    try:
                        name = json.loads(path.read_text()).get("name", path.stem)
                    except json.JSONDecodeError:
                        continue
                    # User profiles shadow system profiles with the same name.
                    self.by_name[kind].setdefault(name, []).insert(0, Profile(name, kind, "user", path))

    def get(self, kind: str, name: str, prefer_vendor: str | None = None) -> Profile:
        candidates = self.by_name[kind].get(name)
        if not candidates:
            raise KeyError(f"No {kind} profile named {name!r}")
        for pref in ("user", prefer_vendor, "OrcaFilamentLibrary"):
            for c in candidates:
                if c.vendor == pref:
                    return c
        return candidates[0]

    def resolve(self, kind: str, name: str, prefer_vendor: str | None = None) -> dict:
        """Return the fully-inherited settings dict for a profile."""
        chain: list[Profile] = []
        prof = self.get(kind, name, prefer_vendor)
        seen = set()
        while True:
            if (prof.vendor, prof.name) in seen:
                raise ValueError(f"Inheritance cycle at {prof.name!r}")
            seen.add((prof.vendor, prof.name))
            chain.append(prof)
            parent = prof.data.get("inherits")
            if not parent:
                break
            vendor = prof.vendor if prof.vendor != "user" else prefer_vendor
            prof = self.get(kind, parent, vendor)
        merged: dict = {}
        for p in reversed(chain):
            merged.update({k: v for k, v in p.data.items() if k not in META_KEYS})
        merged["name"] = name
        merged["type"] = kind
        merged["from"] = "User" if chain[0].vendor == "user" else "system"
        return merged

    def list(self, kind: str, vendor: str | None = None, query: str | None = None,
             compatible_with: str | None = None) -> list[Profile]:
        out = []
        q = query.lower() if query else None
        for name, profs in sorted(self.by_name[kind].items()):
            for p in profs:
                if not p.instantiable:
                    continue
                if vendor and p.vendor.lower() != vendor.lower():
                    continue
                if q and q not in name.lower():
                    continue
                if compatible_with and not self.is_compatible(p, compatible_with):
                    continue
                out.append(p)
                break
        return out

    def is_compatible(self, prof: Profile, machine_name: str) -> bool:
        """Best-effort compatibility check using compatible_printers (conditions are not evaluated)."""
        try:
            data = self.resolve(prof.kind, prof.name, prof.vendor)
            machine_vendor = self.get("machine", machine_name).vendor
        except (KeyError, ValueError):
            return False
        printers = data.get("compatible_printers") or []
        if printers:
            return machine_name in printers
        # No explicit list: accept same-vendor, user, and the generic filament library.
        return prof.vendor in {machine_vendor, "user", "OrcaFilamentLibrary"}

    def vendors(self) -> list[str]:
        return sorted({p.vendor for profs in self.by_name["machine"].values() for p in profs if p.instantiable})
