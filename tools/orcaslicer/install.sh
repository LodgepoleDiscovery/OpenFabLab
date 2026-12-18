#!/usr/bin/env bash
# Downloads OrcaSlicer (Linux AppImage), extracts it, and pulls the host libraries it needs
# (WebKitGTK etc.) into hostlibs/ via `apt-get download`, so no root access is required.
# Usage: tools/orcaslicer/install.sh [version]   e.g. v2.4.2 (default)
set -euo pipefail
VERSION=${1:-v2.4.2}
HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE"
VNUM=${VERSION#v}
APPIMAGE="OrcaSlicer_V${VNUM}.AppImage"
if [[ ! -f $APPIMAGE ]]; then
  curl -fL -o "$APPIMAGE" \
    "https://github.com/OrcaSlicer/OrcaSlicer/releases/download/${VERSION}/OrcaSlicer_Linux_AppImage_Ubuntu2404_V${VNUM}.AppImage"
fi
chmod +x "$APPIMAGE"
rm -rf app squashfs-root
"./$APPIMAGE" --appimage-extract >/dev/null
mv squashfs-root app

# Host libs not present on a stock Ubuntu 24.04 / WSL install.
PKGS="libglu1-mesa libsoup-3.0-0 libwebkit2gtk-4.1-0 libjavascriptcoregtk-4.1-0 libsecret-1-0
      libenchant-2-2 libgstreamer-gl1.0-0 libharfbuzz-icu0 libhyphen0 libmanette-0.2-0 libevdev2 libgudev-1.0-0"
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
(cd "$work" && for p in $PKGS; do apt-get download "$p" >/dev/null; done)
mkdir -p hostlibs
for d in "$work"/*.deb; do dpkg-deb -x "$d" "$work/x"; done
cp -a "$work"/x/usr/lib/x86_64-linux-gnu/* hostlibs/

missing=$(LD_LIBRARY_PATH="app/lib/orca-runtime:app/bin:hostlibs" ldd app/bin/orca-slicer | grep "not found" || true)
[[ -n $missing ]] && { echo "Still missing libraries:"; echo "$missing"; exit 1; }
./orca-slicer --help | head -1
echo "OrcaSlicer installed. Launcher: tools/orcaslicer/orca-slicer"
