#!/usr/bin/env bash
# Regenerate the egel-cassette lineup from measured material values.
#
# Measure first, then either edit the defaults below or pass them in:
#   T3=2.92 T6=5.85 KERF=0.18 PORT=2.6 cad/variants.sh            # all variants
#   T6=5.85 cad/variants.sh 6mm 13mm                               # just these
#   EXTRA=--no-model cad/variants.sh                               # skip the 3D models (faster)
#
#   T3      "3 mm" sheet: plates, combs (= well length), 3 mm frame, feet
#   T6      "1/4 in" sheet: frames + caps of the thick variants (often 5.6-6.0 mm)
#   KERF    laser kerf (mm), from a test cut
#   PORT    P1000 port hole (mm), from the port test strip
#   GASKET  silicone gasket thickness (mm) for the 13 mm variant
#
# Variants (output names; each writes its own svg/ cad/ stl/ images/ files):
#   3mm   egel-cassette        3 mm gel, ~19 mL, analytical + prep 15/20 plates   (32 mm binder clips)
#   6mm   egel-cassette-6mm    6 mm gel, ~37 mL                                   (41 mm binder clips)
#   13mm  egel-cassette-13mm   2 x 6 mm + 2 gaskets, ~81 mL                       (41-51 mm binder clips)
#   18mm  egel-cassette-18mm   3 x 6 mm, ~112 mL                                  (M4 x 30 screws)
set -euo pipefail
cd "$(dirname "$0")/.."

T3=${T3:-3.0}
T6=${T6:-6.0}
KERF=${KERF:-0.15}
PORT=${PORT:-2.4}
GASKET=${GASKET:-0.5}
read -r -a extra <<< "${EXTRA:-}"
common=(--thickness "$T3" --kerf "$KERF" --port-d "$PORT" "${extra[@]}")

build() { echo "== $1"; shift; uv run cad/cassette.py "${common[@]}" "$@"; }

for v in "${@:-3mm 6mm 13mm 18mm}"; do
  for v in $v; do
    case $v in
      3mm)  build 3mm ;;
      6mm)  build 6mm --gel-t "$T6" --name egel-cassette-6mm ;;
      13mm) build 13mm --gel-t "$T6" --frame-layers 2 --gasket-t "$GASKET" --name egel-cassette-13mm ;;
      18mm) build 18mm --gel-t "$T6" --frame-layers 3 --clamp screws --name egel-cassette-18mm ;;
      *) echo "unknown variant: $v (use 3mm 6mm 13mm 18mm)" >&2; exit 1 ;;
    esac
  done
done
