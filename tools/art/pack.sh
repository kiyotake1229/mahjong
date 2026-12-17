#!/bin/bash
# b/（元絵）と f/（表情）から、アプリに入れる art/*.webp を作る。使い方: pack.sh 出力先
cd ~/.cache/mj-art; OUT="$1"; mkdir -p "$OUT" c
for p in b/*.png; do n=$(basename $p .png)
  case $n in
    title_l|title_p|home_l|home_p) cwebp -quiet -q 84 -m 6 $p -o "$OUT/${n/_/-}.webp";;
    store|storeNight|alley|tower|kurohai|hisui|hall|hospital) cwebp -quiet -q 72 -m 6 $p -o "$OUT/s-$n.webp";;
    table) cwebp -quiet -q 60 -m 6 $p -o "$OUT/s-table.webp";;
    *) k=calm; case $n in nao|hayato) k=smile;; esac   # 元の絵が笑顔の人
       [ c/$n-$k.png -nt $p ] || ./cut c/$n-$k.png $p 2>/dev/null
       [ -s c/$n-$k.png ] && cwebp -quiet -q 82 -alpha_q 80 -m 6 c/$n-$k.png -o "$OUT/$n-$k.webp";;
  esac
done
for p in f/*.png; do [ -e "$p" ] || continue; n=$(basename $p .png); i=${n%-*}
  [ c/$n.png -nt $p ] || ./cut c/$n.png $p b/$i.png 2>/dev/null
  [ -s c/$n.png ] && cwebp -quiet -q 80 -alpha_q 80 -m 6 c/$n.png -o "$OUT/$n.webp"; done
if [ -e b/store.png ]; then sips -Z 14 b/store.png --out c/blur0.png >/dev/null; sips -Z 160 c/blur0.png --out c/blur.png >/dev/null; cwebp -quiet -q 60 c/blur.png -o "$OUT/s-blur.webp"; fi
du -ch "$OUT"/*.webp | tail -1; ls "$OUT" | wc -l
