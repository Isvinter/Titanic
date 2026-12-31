#!/usr/bin/env bash
# look.sh <minutes> <room spec> ...: pictures of rooms (see roomshot.py) or of raw camera lines in build/look.add, rendered in two parallel runs -> build/look1.jpg, look2.jpg
cd "$(dirname "$0")/.."; T=$1; shift; python3 Tools/roomshot.py $T "$@" > build/look.txt; [ -f build/look.add ] && cat build/look.add >> build/look.txt && rm build/look.add
grep -v '^#' build/look.txt > build/look.all; N=$(wc -l < build/look.all); H=$(( (N+1)/2 )); head -$H build/look.all > build/look1.txt; tail -n +$((H+1)) build/look.all > build/look2.txt; grep '^#' build/look.txt
for i in 1 2; do [ -s build/look$i.txt ] && (LOG=$PWD/build/look$i.log N=40 LIMIT=110 RX=${RX:-960} RY=${RY:-600} Tools/shots.sh build/look$i.txt $EXTRA > build/look$i.out; python3 Tools/sheet.py build/look$i.jpg ${C:-3} $(awk '{print "build/"$1".png"}' build/look$i.txt)) & done; wait
cat build/look1.out build/look2.out | grep "shot " | sed -E 's/.*shot ([^ ]+) .*loose=([0-9]+).*frame=([0-9.]+).*/\1 \2 \3ms/' | tr '\n' ';'
