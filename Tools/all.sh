#!/usr/bin/env bash
# Regenerates all geometry and data and imports what changed. all.sh [mat] also rebuilds materials.
set -eo pipefail; cd "$(dirname "$0")/.."; mkdir -p build/mesh
python3 Tools/gen_mesh.py | cut -c1-110 & A=$!; python3 Tools/props.py | cut -c1-60 & B=$!; python3 Tools/exterior.py | cut -c1-60 & C=$!; python3 Tools/details.py | cut -c1-60 & E=$!; python3 Tools/details2.py | cut -c1-60 & F=$!; python3 Tools/machines.py | cut -c1-60 & G=$!; python3 Tools/people.py | cut -c1-60 & P=$!; python3 Tools/details3.py | cut -c1-60 & Q=$!; python3 Tools/details4.py | cut -c1-60 & R=$!; python3 Tools/details5.py | cut -c1-60 & T5=$!; python3 Tools/details6.py | cut -c1-60 & T6=$!; wait $A; wait $B; wait $C; wait $E; wait $F; wait $G; wait $P; wait $Q; wait $R; wait $T5; wait $T6
python3 Tools/gen_env.py; python3 Tools/gen_level.py; [ "$1" = mat ] && Tools/ue.sh py Tools/ue_materials.py | grep -E "DONE|Traceback|rror" | head; Tools/ue.sh meshes | tail -5
