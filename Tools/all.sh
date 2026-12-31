#!/usr/bin/env bash
# Regenerates all geometry and data and imports what changed. all.sh [mat] also rebuilds materials.
set -eo pipefail; cd "$(dirname "$0")/.."; mkdir -p build/mesh
python3 Tools/gen_mesh.py | cut -c1-110 & A=$!; python3 Tools/props.py | cut -c1-60 & B=$!; python3 Tools/exterior.py | cut -c1-60 & C=$!; python3 Tools/details.py | cut -c1-60 & E=$!; wait $A; wait $B; wait $C; wait $E
python3 Tools/gen_env.py; python3 Tools/gen_level.py; [ "$1" = mat ] && Tools/ue.sh py Tools/ue_materials.py | grep -E "DONE|Traceback|rror" | head; Tools/ue.sh meshes | tail -5
