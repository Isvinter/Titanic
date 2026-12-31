#!/usr/bin/env bash
# shots.sh <list.txt> [extra args]: renders the listed views offscreen into the list's folder. Line: name minutes x y z yaw pitch [fov]
ROOT=$(cd "$(dirname "$0")/.." && pwd); L=$(realpath "$1"); shift
timeout ${LIMIT:-300} "${UE_ROOT:-$HOME/UnrealEngine}/Engine/Binaries/Linux/UnrealEditor" "$ROOT/Unreal/Titanic.uproject" -game -RenderOffscreen -notracethreading -notraceserver -ResX=${RX:-1600} -ResY=${RY:-900} -ForceRes -unattended -nosplash -nosound -UseFixedTimeStep -FPS=30 -stdout -FullStdOutLogOutput -shots="$L" "$@" 2>&1 | tee "${LOG:-$ROOT/build/shots.log}" | grep -E "TITANIC|Fatal|Assertion|Ensure|Titanic.*rror|LogMaterial: (Err|Warn)|Failed to compile" | sed -E 's:^\[[^]]*\]\[ *[0-9]+\]::' | cut -c1-220 | awk '!s[$0]++' | head -${N:-60}
