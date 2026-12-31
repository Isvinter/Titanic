#!/usr/bin/env bash
# walk.sh: player characters walk every flight door to door in both directions, climb every ladder and push on at the top; every doorway is measured.
cd "$(dirname "$0")/.."; touch build/none.txt; LOG=$PWD/build/walk.log N=120 LIMIT=110 RX=320 RY=180 Tools/shots.sh build/none.txt -walktest | grep -E "blocked|passable|climbed|stuck|way|fell|Fatal|rror" | sed 's/LogTitanic: Display: TITANIC //'
