#!/bin/bash
# 見る用: rv.sh f/try/master-smile_1.png ... → tmp/rv.jpg（人ごとに元の calm の切り抜き1つ＋各表情を cut4 で切り抜いた物、暗い地）
cd "$(dirname "$0")"; L=(); seen=" "
for t in "$@"; do [ -e $t ] || continue; n=$(basename $t .png); i=${n%%-*}; v=$(python3 -c "from FACE import FACE;print(','.join(map(str,FACE['$i'])))")
  ./cut4 tmp/c_$n.png $t b/$i.png vision $v >/dev/null
  case "$seen" in *" $i "*) ;; *) L+=("c/$i-calm.png|$i calm"); seen="$seen$i ";; esac
  L+=("tmp/c_$n.png|$n"); done
./sheetL tmp/rv.jpg ${COLS:-5} 300 350 '#3a3430' "${L[@]}"; echo tmp/rv.jpg
