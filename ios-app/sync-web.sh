#!/bin/bash
# 親フォルダのWebアプリ本体を www/ にコピーする（ネイティブアプリに同梱するため）
set -e
cd "$(dirname "$0")"
SRC=".."
DEST="www"
rm -rf "$DEST"
mkdir -p "$DEST"
# 同梱するファイルだけをコピー（docs や tools、ios-app 自身は除外）
# support.html は、アプリの設定の「サポート・プライバシー」（index.html の href="support.html"）で開く。読む物は icon-192.png・favicon-32.png（どちらも上で写す）
for f in index.html manifest.json sw.js icon-192.png icon-512.png icon-512-maskable.png apple-touch-icon.png favicon-32.png support.html; do
  if [ -f "$SRC/$f" ]; then cp "$SRC/$f" "$DEST/"; fi
done
if [ ! -s "$DEST/support.html" ]; then echo "エラー: ../support.html がありません（アプリの「サポート・プライバシー」で開くページ）" >&2; exit 1; fi
# 立体の卓の部品（three.js r128）。index.html が ./vendor/three.min.js から読む
if [ ! -s "$SRC/vendor/three.min.js" ]; then echo "エラー: ../vendor/three.min.js がありません（立体の卓の部品）" >&2; exit 1; fi
mkdir -p "$DEST/vendor"
cp "$SRC/vendor/three.min.js" "$DEST/vendor/"
# 人物と背景の絵（アニメ調の webp。人物・場所・物語の一枚絵）。index.html が ./art/ から読む。一覧は sw.js の ART_FACES と同じ（tools/art/check.sh で突き合わせる）
if [ ! -s "$SRC/art/master-calm.webp" ]; then echo "エラー: ../art/ に人物と背景の絵がありません" >&2; exit 1; fi
mkdir -p "$DEST/art"
cp "$SRC"/art/*.webp "$DEST/art/"
# 声（まだ無い時は飛ばす）。index.html が ./voice/ から読む
if [ -d "$SRC/voice" ]; then mkdir -p "$DEST/voice"; cp -R "$SRC/voice/." "$DEST/voice/"; fi
echo "Web資産を www/ にコピーしました:"
ls -1 "$DEST" "$DEST/vendor"; echo "絵: $(ls "$DEST/art" | wc -l | tr -d ' ') 枚"
