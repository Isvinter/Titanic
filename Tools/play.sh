#!/usr/bin/env bash
# play.sh [-role=heizer] [-seed=5] [-free] [-t=100 -at=E:scotland_road]: starts the game in a window (-fullscreen for full screen). Without a trace thread: it races with the memory tracker at start (Unreal 5.9 editor build).
ROOT=$(cd "$(dirname "$0")/.." && pwd); exec "${UE_ROOT:-$HOME/UnrealEngine}/Engine/Binaries/Linux/UnrealEditor" "$ROOT/Unreal/Titanic.uproject" -game -notracethreading -notraceserver -windowed -ResX=${RX:-2560} -ResY=${RY:-1440} -nosplash "$@"
