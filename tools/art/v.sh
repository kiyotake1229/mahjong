#!/bin/bash
# 見る用に縮める: v.sh b/try/x_1.png → tmp/x_1.jpg
cd "$(dirname "$0")"; mkdir -p tmp
for f in "$@"; do sips -Z 520 "$f" -s format jpeg --out tmp/$(basename "${f%.*}").jpg >/dev/null; echo tmp/$(basename "${f%.*}").jpg; done
