#!/bin/bash
# 場所の絵 s/<id>.png を out/ に webp で書き出す（art/ と同じ名前・同じ大きさ）。title・home は -q 84、物語の場所は -q 78
# 写真の時にあった s-blur（店内をぼかした敷物）と s-table（卓の床）は、アプリが使わなくなったので作らない
cd "$(dirname "$0")"; mkdir -p out tmp
for n in title_l title_p home_l home_p; do cwebp -quiet -q 84 -m 6 s/$n.png -o out/${n/_/-}.webp; done
for n in store storeNight alley tower kurohai hisui hall hospital; do cwebp -quiet -q 78 -m 6 s/$n.png -o out/s-$n.webp; done
du -ch out/title-*.webp out/home-*.webp out/s-*.webp | tail -1
