#!/usr/bin/env bash
# Regenerates all geometry and data and imports what changed. all.sh [mat] also rebuilds materials.
set -eo pipefail; cd "$(dirname "$0")/.."; mkdir -p build/mesh
J=(); for k in gen_mesh people $(python3 Tools/catalog.py); do python3 Tools/$k.py | cut -c1-110 & J+=($!); done; for p in "${J[@]}"; do wait $p; done
python3 Tools/gen_env.py; python3 Tools/gen_level.py; [ "$1" = mat ] && Tools/ue.sh py Tools/ue_materials.py | grep -E "DONE|Traceback|rror" | head; Tools/ue.sh meshes | tail -5
