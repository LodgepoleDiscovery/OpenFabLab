#!/usr/bin/env bash
# Usage: scripts/new-project.sh <slug> ["Display Name"]
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
slug=${1:?usage: new-project.sh <slug> [\"Display Name\"]}
name=${2:-$slug}
dest="$ROOT/projects/$slug"
[[ -e $dest ]] && { echo "projects/$slug already exists" >&2; exit 1; }
cp -r "$ROOT/projects/_template" "$dest"
sed -i -e "s/^name: .*/name: $name/" -e "s/^slug: [^ ]*/slug: $slug/" -e "s/YYYY-MM-DD/$(date +%F)/" "$dest/project.yaml"
sed -i "1s/.*/# $name/" "$dest/README.md"
echo "Created projects/$slug"
