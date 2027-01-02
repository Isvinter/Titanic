#!/usr/bin/env bash
# setup.sh: from a fresh clone to a playable state. Needs Unreal 5.9 (UE_ROOT, default ~/UnrealEngine), g++, python3 with numpy, scipy, Pillow; Blender for the people.
set -eo pipefail; cd "$(dirname "$0")/.."; mkdir -p build/mesh Assets
python3 -c "import numpy, scipy, PIL" || { echo "fehlt: python3 mit numpy, scipy, Pillow"; exit 1; }
[ -x "${UE_ROOT:-$HOME/UnrealEngine}/Engine/Binaries/Linux/UnrealEditor" ] || { echo "Unreal 5.9 nicht gefunden, UE_ROOT setzen"; exit 1; }
echo "[1/5] Texturen laden, Klänge erzeugen"; python3 Tools/fetch_assets.py & A=$!; python3 Tools/gen_snd.py & B=$!; wait $A; wait $B; python3 Tools/gen_tex.py; python3 Tools/gen_sea.py; python3 Tools/gen_glass.py; python3 Tools/gen_planks.py; python3 Tools/gen_pat.py; python3 Tools/gen_prints.py; python3 Tools/gen_labels.py; python3 Tools/gen_papers.py; python3 Tools/gen_globe.py; python3 Tools/gen_folk_tex.py; python3 Tools/gen_music.py
echo "[2/5] Raumplan"; python3 Tools/gen_rooms.py > build/rooms.log
echo "      Menschen ankleiden (einmalig, rund 10 min)"; Tools/folk.sh > build/folk.log; tail -1 build/folk.log
echo "[3/5] C++ bauen"; Tools/ue_build.sh | grep -E "error|Result"
echo "[4/5] Geometrie, Materialien, Import"; Tools/all.sh mat
echo "[5/5] Klänge importieren"; Tools/ue.sh py Tools/ue_sounds.py | grep -E "DONE|rror"
echo "fertig: Tools/play.sh"
