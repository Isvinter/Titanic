#!/usr/bin/env bash
# Regenerates all geometry and data and imports what changed. all.sh [mat] also rebuilds materials.
set -eo pipefail; cd "$(dirname "$0")/.."; mkdir -p build/mesh
J=(); for k in gen_mesh people $(python3 Tools/catalog.py); do python3 Tools/$k.py | cut -c1-110 & J+=($!); done; for p in "${J[@]}"; do wait $p; done
python3 Tools/gen_env.py; [ build/mesh/env_stars.tmesh -nt Tools/gen_stars.py ] || python3 Tools/gen_stars.py; python3 Tools/gen_level.py; python3 Tools/gen_folk.py; if [ "$1" = mat ]; then N=400 Tools/ue.sh py Tools/ue_materials.py > build/mat.log || true; grep -E "DONE|Traceback|connect failed|prop failed|TEX MISSING" build/mat.log | cut -c1-240 | head; grep -q "MATERIALS DONE" build/mat.log; fi
N=400 Tools/ue.sh meshes > build/import.log; tail -5 build/import.log
! grep "Failed to compile" build/import.log                             # half-built graphs complain while ue_materials.py runs; what still fails on loading here is broken
