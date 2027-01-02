#!/usr/bin/env bash
# frametime.sh: milliseconds per frame without a frame cap at ten places, minutes 2 and 40 (RX, RY: resolution, default 2560x1440; ONLY: pattern of the places; further options go to the game, e.g. -nofolk)
cd "$(dirname "$0")/.."; T=$(mktemp Tools/.ft.XXXX.sh); trap 'rm -f "$T"' EXIT
sed 's/-UseFixedTimeStep -FPS=30//; s/ -unattended/ -unattended -ExecCmds="t.MaxFPS 0,r.VSync 0"/' Tools/shots.sh > "$T"; chmod +x "$T"
cat > build/ft.txt <<'P'
bootsdeck_vorn 2 40 10.5 29.9 150 4 80
bootsdeck_mitte 2 -14 9 29.9 20 4 80
gang_E 2 75.75 -3.35 16.42 -172 2 80
speisesaal 2 -14 3 18.2 0 0 80
salon 2 -14 2 26.9 5 -4 80
rauchsalon 2 -50 -4 26.9 230 0 80
treppenhaus 2 33 5 26.9 200 -5 80
maschinenraum 40 -52 0 4 0 2 80
kesselraum 40 30 0 4 180 0 80
speisesaal_40 40 -14 3 18.2 180 0 80
P
[ -n "$ONLY" ] && { grep -E "$ONLY" build/ft.txt > build/ft2.lst; mv build/ft2.lst build/ft.txt; }
RX=${RX:-2560} RY=${RY:-1440} LOG=$PWD/build/ft.log "$T" build/ft.txt "$@" > /dev/null 2>&1; grep "TITANIC shot" build/ft.log | sed 's/.*TITANIC shot //' | awk '{for(i=1;i<=NF;i++) if($i ~ /^frame=/) print $1, substr($i,7), "ms"}'
