#!/usr/bin/env bash
# Builds the core and runs all independent test cases in parallel. Exit code 1 if any fails.
set -euo pipefail; cd "$(dirname "$0")/.."; mkdir -p build
g++ -std=c++17 -O3 -march=native -Wall -Wno-misleading-indentation -ISimCore/include SimCore/src/TitanicSim.cpp SimCore/src/IcebergCollision.cpp SimCore/src/RoomFlow.cpp SimCore/tests/test_core.cpp -o build/test_core
rc=0; python3 Tools/gen_rooms.py > build/rooms.log || rc=1; echo "[deck plan]"; cat build/rooms.log; pids=(); cases=(intact sinkage heel orifice communicate pressurised balance sinking plunge iceberg breakup roomflow roomship)
for c in "${cases[@]}"; do build/test_core Data "$c" > "build/$c.log" 2>&1 & pids+=($!); done
for i in "${!pids[@]}"; do wait "${pids[$i]}" || rc=1; cat "build/${cases[$i]}.log"; done
exit $rc
