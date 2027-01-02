#!/usr/bin/env bash
# look.sh <minutes> <room spec> ...: pictures of rooms (see roomshot.py) or of raw camera lines in build/look.add, rendered in J parallel runs -> build/look1.jpg, look2.jpg ...
cd "$(dirname "$0")/.."; T=$1; shift; python3 Tools/roomshot.py $T "$@" > build/look.txt; [ -f build/look.add ] && cat build/look.add >> build/look.txt && rm build/look.add
grep -v '^#' build/look.txt | grep . > build/look.all; N=$(wc -l < build/look.all); J=${J:-4}; [ $N -lt $J ] && J=$N; H=$(( (N+J-1)/J )); rm -f build/look[1-9].txt build/look[1-9].jpg; split -l $H --numeric-suffixes=1 -a 1 --additional-suffix=.txt build/look.all build/look; grep '^#' build/look.txt
for f in build/look[1-9].txt; do i=${f//[^0-9]/}; (LOG=$PWD/build/look$i.log N=40 LIMIT=${LIMIT:-150} RX=${RX:-960} RY=${RY:-600} Tools/shots.sh $f -wait=${WAIT:-60} $EXTRA > build/look$i.out; python3 Tools/sheet.py build/look$i.jpg ${C:-3} $(awk '{print "build/"$1".png"}' $f)) & sleep 1; done; wait
cat build/look[1-9].out | grep "shot " | sed -E 's/.*shot ([^ ]+) .*loose=([0-9]+).*frame=([0-9.]+).*/\1 \2/' | tr '\n' ';'; grep -hE "Fatal|Assertion|Failed to compile" build/look[1-9].out | head -5
