# tools/art/ — 人物と背景の写真の作り方

アプリの `art/*.webp`（人物の切り抜きと、場所の写真）は、すべて手元の Mac の画像生成で作った。実在の人物・店の写真は使っていない。
アプリの動作には、ここのファイルは要らない。絵を足す・直す時だけ使う。

## 使うもの（Dropbox には置かない）

作業場所は `~/.cache/mj-art/`。モデルは合わせて約12.5GB あり、絵ができたら消してよい。

| 物 | 置き場所 | 役目 | ライセンス |
|---|---|---|---|
| stable-diffusion.cpp（Mac 用） | `sd/sd-cli` | 生成の本体 | MIT |
| Z-Image-Turbo（Q6） | `models/zimage-q6.gguf`・`zimage-vae.safetensors` | 元の絵（8ステップ） | Apache 2.0 |
| FLUX.2 klein 4B（Q8） | `models/klein-q8.gguf`・`flux2-vae.safetensors` | 同じ人のまま表情だけ変える・いらない物を消す（4ステップ） | Apache 2.0 |
| Qwen3-4B | `models/qwen3-4b.gguf` | 指示文の読み取り（上の2つで共用） | Apache 2.0 |
| cwebp | Homebrew の `webp` | 書き出し | BSD |

モデルの入手先は `get.sh` に書いてある（Hugging Face から5つ、合わせて約12.5GB。`mkdir -p ~/.cache/mj-art/models` のあと `bash get.sh`）。stable-diffusion.cpp は、GitHub の leejet/stable-diffusion.cpp のリリースから Mac（Metal）用を取って `sd/` に置く（使ったのは commit c48ce01 の版）。

## 手順

```bash
mkdir -p ~/.cache/mj-art && cp tools/art/* ~/.cache/mj-art/ && cd ~/.cache/mj-art
swiftc -O cut.swift -o cut            # 人物の切り抜き（macOS の Vision を使う）
caffeinate -i python3 base.py         # 元の絵 → b/（ある物は飛ばす。作り直す時はそのファイルを消す）。1枚に3〜10分
caffeinate -i python3 faces.py gen    # 表情 → f/（名前を並べる）。1枚に2〜3分
./pack.sh <mahjong のフォルダ>/art    # 切り抜き・明るさ合わせ・webp 化
```

**ノート型の Mac は、ふたを閉じると `caffeinate` を付けていても止まる。** ふたを開け、電源につないで動かす。全部で6時間ほどかかる。

終わったら、リポジトリで `tools/art/check.sh` を流す（`art/`・`sw.js`・`index.html` の一覧が合っているか）。

| ファイル | 中身 |
|---|---|
| `cast.py` | 人物の指示文。光・画角は `LOOK` で全員同じにしてある |
| `scenes.py` | 場所の指示文と大きさ |
| `faces.py` | 表情の指示文。人ごとの書き分けは `X` |
| `cut.swift` | 顔の大きさ・目の高さ・明るさを全員でそろえて、600x700 の透明な画像に切り抜く。表情違いは、元の絵に色を合わせ直す |
| `sheet.swift` | 何枚かを1枚に並べて見比べる（`./sheet out.jpg 列数 幅 高さ dark 画像…`） |
| `shear.swift` | 傾いた横線（カウンター）を水平にする。縦のホームの写真で使った（`./shear out.png in.png 46`） |
| `pack.sh` | `b/` と `f/` から `art/*.webp` を作る |
| `check.sh` | 一覧の突き合わせ |

## 決めごと

- 1枚ずつ目で見て、手・目・文字が崩れている物は使わない。実在の人に似せる指示は書かない
- 表情は、抑えた演技で指示する。「目を見開く」「歯をむく」のような強い言い方は、大げさな顔になって写真らしさが壊れる
- 表情を変えると消えやすい特徴（無精ひげなど）は、`faces.py` の `D` に書いて残す。どうしても別人に見える表情は、元の絵をそのまま使う（`SAME`）
- 頼んでいない人や物が写り込んだ時は、FLUX.2 klein に元の絵を渡して「消す」と指示する（`gen.py` の `k()`）。看板の字が崩れた時は、良かった絵を下敷きにして作り直す（`z()` の `init`）
- 画面の隅に、文字のような汚れが出ることがある。隅を確かめて、あれば切り落とす
- 表情は、出番の多い6人（マスター・ハヤト・シズカ・ゲン・ナオ・レン）が6種。ほかの人は2〜4種で、無い表情はアプリが近い物で代える（`index.html` の `portraitFaces`）
- 人物を足す時は、`cast.py` → `faces.py` → `index.html` の `PORTRAITS`・`portraitFaces` → `sw.js` の `ART_FACES` の順に直す
