#!/usr/bin/env bash
# ue.sh py <script> | meshes [dir] [dst] | game <args...>
ROOT=$(cd "$(dirname "$0")/.." && pwd); UE=${UE_ROOT:-$HOME/UnrealEngine}/Engine/Binaries/Linux; P=$ROOT/Unreal/Titanic.uproject; c=$1; shift
F='Error:|error:|Warning: .*(Material|material|Titanic)|IMPORTED|DONE|TITANIC|Fatal|Assertion|Traceback|Ensure'
case $c in
 py) "$UE/UnrealEditor-Cmd" "$P" -notracethreading -notraceserver -run=pythonscript -script="$(realpath "$1")" -unattended -nopause -nosplash -stdout -FullStdOutLogOutput -AllowCommandletRendering -RenderOffscreen 2>&1 | grep -E "$F" | sed -E 's:^\[[^]]*\]\[ *[0-9]+\]::; s:LogInit\: Display\: ::' | cut -c1-240 | sort | uniq -c | sort -rn | head -${N:-40};;
 meshes) "$UE/UnrealEditor-Cmd" "$P" -notracethreading -notraceserver -run=TitanicEditor.ImportMeshes -src="$(realpath "${1:-$ROOT/build/mesh}")" -dst="${2:-/Game/Gen}" -unattended -nopause -nosplash -stdout -FullStdOutLogOutput -AllowCommandletRendering -RenderOffscreen 2>&1 | grep -E "$F" | sed -E 's:^\[[^]]*\]\[ *[0-9]+\]::; s:LogInit\: Display\: ::' | cut -c1-240 | sort | uniq -c | sort -rn | head -${N:-40};;
 game) "$UE/UnrealEditor" "$P" -notracethreading -notraceserver -game -unattended -nosplash "$@";;
esac
