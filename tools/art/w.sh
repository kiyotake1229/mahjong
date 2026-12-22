#!/bin/bash
# w.sh <file> : できるまで待って、縮めた jpg を tmp/ に作る
cd "$(dirname "$0")"; for i in $(seq 1 57); do [ -e "$1" ] && break; sleep 10; done; sleep 3
[ -e "$1" ] || { echo notyet; exit; }; tail -1 times.log; n=$(basename "${1%.*}"); sips -Z 1000 "$1" -s format jpeg --out tmp/$n.jpg >/dev/null; echo tmp/$n.jpg
