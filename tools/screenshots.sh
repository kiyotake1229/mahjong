#!/bin/bash
# App Store 用スクリーンショットと、紹介ページの画像を撮る（手元の Google Chrome を puppeteer-core で動かす。Mac 専用）
#   使い方: bash tools/screenshots.sh [出力先フォルダ]         App Store 用（省略時 ios-app/screenshots）
#           bash tools/screenshots.sh about [出力先フォルダ]   紹介ページ用（省略時 about/img。共有用の og.jpg も作る）
#           ONLY=table bash tools/screenshots.sh               名前に table を含むものだけ撮り直す
#   場面: index.html の ?shot= で用意している撮影用の場面。立体の卓（?t3=1）で撮る
#   サイズ: 6.7インチ 2796x1290 ／ 6.5インチ 2688x1242 ／ 5.5インチ 2208x1242（横向き）。紹介ページ用は 1400x646
#   puppeteer-core は Dropbox の外（~/.cache/sui-shots）に入れる。Node.js と Google Chrome が必要
set -e
cd "$(dirname "$0")/.."
KIND=store; [ "$1" = "about" ] && { KIND=about; shift; }
if [ "$KIND" = "about" ]; then OUT="${1:-about/img}"; else OUT="${1:-ios-app/screenshots}"; fi
CACHE="$HOME/.cache/sui-shots"
[ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] || { echo "Google Chrome が見つかりません"; exit 1; }
if [ ! -d "$CACHE/node_modules/puppeteer-core" ]; then
  echo "puppeteer-core を $CACHE に入れます（初回だけ）"
  mkdir -p "$CACHE" && npm i --prefix "$CACHE" --no-audit --no-fund puppeteer-core@23 >/dev/null
fi
NODE_PATH="$CACHE/node_modules" node tools/screenshots.js "$KIND" "$OUT"
echo "できあがり:"; ls -1 "$OUT"
