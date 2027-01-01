#!/usr/bin/env bash
# The people: dresses the figures of folk_cast.py in Blender, several at a time -> build/mesh/folk_*.tmesh, build/folk. folk.sh [name ...]; cloth already draped is kept in build/folk/*.npz. All of them from scratch: about 10 min on 16 cores.
set -eo pipefail; cd "$(dirname "$0")/.."; mkdir -p build/mesh build/folk
command -v blender > /dev/null || { echo "Blender (ab 4.2) fehlt: das Schiff bleibt ohne Menschen"; exit 0; }
[ $# -gt 0 ] || set -- $(python3 -c "import sys; sys.path.insert(0, 'Tools'); import folk_cast; print(*folk_cast.CAST)")
printf '%s\n' "$@" | xargs -P $(( ($(nproc)+1)/2 > 14 ? 14 : ($(nproc)+1)/2 )) -I{} sh -c 'OMP_NUM_THREADS=2 blender -t 2 -b --factory-startup -P Tools/folk_wear.py -- {} 2>&1 | grep -i "error\|^FOLK"'
