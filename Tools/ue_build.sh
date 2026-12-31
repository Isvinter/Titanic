#!/usr/bin/env bash
# Builds the editor modules (or: ue_build.sh Titanic Development). UBA is off: its process detour breaks on Ubuntu's Rust coreutils.
set -o pipefail; UE=${UE_ROOT:-$HOME/UnrealEngine}; P=$(cd "$(dirname "$0")/.." && pwd)/Unreal/Titanic.uproject
"$UE/Engine/Build/BatchFiles/Linux/Build.sh" "${1:-TitanicEditor}" Linux "${2:-Development}" -Project="$P" -WaitMutex -NoUBA 2>&1 | grep -E "error|warning: |Error|^Result|Total time|\.(cpp|h):[0-9]+" | head -${LINES_MAX:-50}
exit ${PIPESTATUS[0]}
