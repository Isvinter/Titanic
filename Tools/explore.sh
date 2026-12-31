#!/usr/bin/env bash
# explore.sh [map]: walks the whole ship on foot (collision only) and reports rooms, stairs, ladders and places to fall.
cd "$(dirname "$0")/.."; LOG=$PWD/build/ex.log N=200 LIMIT=100 RX=320 RY=180 Tools/shots.sh build/none.txt -explore=$PWD/build/explore.txt | grep -E "flight|foot|ladder|explore|Fatal|rror" | sed 's/LogTitanic: Display: TITANIC //'; python3 Tools/reach.py build/explore.txt build/reach.png
