# tools/art/ — 絵の作り方（人物と背景・アニメ調）

アプリの `art/*.webp`（人物の切り抜き 77枚と、場所の絵 12枚）は、すべて手元の Mac の画像生成で描いた（2026-12-21〜22）。
実在の人・既存の作品・作家・会社の名前は、指示文に1つも入れていない。実在の店や人の写真も使っていない。
アプリの動作には、ここのファイルは要らない。絵を足す・直す時だけ使う。

## 画風 A（変えない決めごと）

絵どうしをそろえるための決まり。画風 A は、3つの画風を描き比べて Claude が勧めて進めた物で、清武さんが選んだ物ではない。清武さんには「画風は変えられる」と伝えてある（2026-12-21）。変える時は、1枚だけでなく全部の絵を同じ画風で描き直す（docs #0068）。

- テレビアニメのセル画調。焦茶寄りの線（アプリの線の色 `#3a2a22` に近い）と、2段のべた塗り（地の色と、境のくっきりした影1段）
- つや・ぼかし・グラデーション・光の粒・ふちの光は入れない。立体の卓（トゥーンの2段塗り）と同じ作りにそろえる
- 年齢と人柄を顔に描く（しわ・まぶたの線・ほうれい線で年齢を出す）。全員を若い美形にしない。人ごとのくせ（無精ひげ・眼鏡・かんざし・爪楊枝など）を1つ決めて、表情違いでも残す
- 表情は抑えた演技（`FK.py` の `U`）。大げさな顔・汗・漫画の記号は描かせない
- 背景は「人が描いた背景美術」。水彩のむら、線は大きな形にだけ、人は入れない。**字は描かせない**（看板の字はアプリの HTML で重ねる）
- 指示文には一般的な言葉だけを使う（cel animation・flat two-tone shading・clean dark brown outlines など）。実在の人・既存の作品・作家・会社の名前は入れない。有名な作品の人物に似たら作り直す

## 使うもの（Dropbox には置かない）

作業場所は `~/.cache/mj-art/`（環境変数 `MJ_ART` で変えられる）。モデルと生成した絵は数GB〜十数GB になるので、Dropbox の中には置かない。

| 物 | 置き場所（`~/.cache/mj-art/` の下） | 役目 | ライセンス |
|---|---|---|---|
| stable-diffusion.cpp（Mac・Metal 用） | `sd/sd-cli` | 生成の本体 | MIT |
| Z-Image-Turbo（Q6） | `models/zimage-q6.gguf`・`zimage-vae.safetensors` | 人物の元の絵・場所の絵（8ステップ） | Apache 2.0 |
| FLUX.2 klein 4B（Q8） | `models/klein-q8.gguf`・`flux2-vae.safetensors` | 同じ人のまま表情だけ変える（4ステップ） | Apache 2.0 |
| Qwen3-4B（Q4_K_M） | `models/qwen3-4b.gguf` | 指示文の読み取り（上の2つで共用） | Apache 2.0 |
| cwebp | Homebrew の `webp` | 書き出し | BSD |
| Pillow | Python | 一覧・場所の小さな直し | HPND |
| Vision（macOS） | `cut3`・`cut4` が使う | 人物の切り抜き | macOS に入っている |

### モデルの入れ方と許可

- **入れる前に、清武さんの許可を取る。** Hugging Face から5つ、合わせて**約12.5GB**のダウンロードになる（2026-12-21 のアニメ調の作業では、清武さんの OK「いいよ 進めて」をもらってから入れた）。空き容量は 20GB 以上あることを `df -h ~` で確かめる
- 入れ方：`bash get.sh`（`~/.cache/mj-art/models/` に入る。途中で切れても、流し直せば続きから）
- stable-diffusion.cpp は、GitHub の leejet/stable-diffusion.cpp のリリースから Mac（Metal）用を取って `~/.cache/mj-art/sd/` に置く（使ったのは commit c48ce01 の版）
- モデルはどれも Apache 2.0（商用で使える）。ほかのモデル（アニメ向けの物など）を足す時は、商用で使えるライセンスかを先に確かめ、清武さんに相談する
- 絵ができたら、モデルは消してよい（`rm -rf ~/.cache/mj-art/models`）

## 手順

元の絵 → 場所 → 表情 → 切り抜き → 書き出し → 組み込み、の順。どの段も「できている物は飛ばす」ので、途中で止まっても同じコマンドで続きから作れる。

```bash
# 0. 作業場所を作り、ここのファイルを写す（画像・コンパイル済みの物はリポジトリに入っていない）
mkdir -p ~/.cache/mj-art/anime && cp tools/art/* ~/.cache/mj-art/anime/ && cd ~/.cache/mj-art/anime
cp gen.py ..                                   # gen.py は anime/ の中でも、1つ上でも読める
mkdir -p b/try s/try f/try c out tmp sheets
for s in cut3 cut4 sheetL; do swiftc -O $s.swift -o $s; done

# 1. 人物の元の絵（18人。1枚 3〜6分）。jobs.jsonl を上から1本ずつ。止める時は touch STOP
caffeinate -i python3 run.py &
#    1枚ずつ目で見て、合格を b/<id>.png にコピー。作り直しは python3 add.py <id> <n> <seed> [足す文]

# 2. 場所（12枚。1枚 7〜11分）。sjobs.jsonl を上から。止める時は touch STOP_S
caffeinate -i python3 run_s.py &
#    合格の番号を pick.txt（「id 番号」）に書いて
python3 make_s.py                              # 書き出しの大きさに切る・小さな直し → s/<id>.png
python3 measure.py                             # 看板の枠・カウンターの高さ → measure.json

# 3. 顔の位置を FACE.py に入れて（grid.py の目盛りで読む）、calm（元の絵）を切り抜く
python3 grid.py b/master.png tmp/grid.png
python3 cutall.py                              # → c/<id>-calm.png・out/<id>-calm.webp

# 4. 表情（60本＋作り直し。1枚 1.5〜3分）。止める時は touch STOP_F
python3 FK.py && caffeinate -i python3 frun.py &
#    作り直しは python3 add_f.py <id> <face> <n> <seed> [表情の文] [+足す文]、使う番号は fpick.txt

# 5. 書き出しと一覧
python3 packf.py && ./pack_s.sh                # → out/<id>-<face>.webp・out/title-l.webp ほか
python3 scenes_sheet.py && python3 sheets.py && python3 fsheets.py && python3 compose.py   # sheets/ に一覧となじみの見本

# 6. 組み込み（mahjong のフォルダで）
cp ~/.cache/mj-art/anime/out/*.webp art/
bash tools/art/check.sh                        # art/・sw.js・index.html の一覧が合っているか
```

組み込みで直す所：

- 人物を足す・表情を足す時は、`A.py` → `FACE.py` → `FK.py` → `index.html` の `PT_FACES`（無い表情は `PT_ALT` で近い物に代わる）・`BATTLE_FACE` → `sw.js` の `ART_FACES`（`PT_FACES` と同じ形）の順に直す
- ホームの絵（home-l・home-p）を替えたら、`measure.json` の `counter_from_bottom` を `index.html` の `--home-l-cl`・`--home-p-cl` と、`about/index.html` の `--home-l-cl` に入れる。看板の字の位置（`sign` の `css`）はタイトルとホームの字の置き場所に使う
- `sw.js` の `CACHE` の番号を1つ上げる（上げないと、前に開いた人の端末に古い絵が残る）
- 画面写真を撮り直す（`tools/screenshots.sh`・`tools/about_shots.js`。tools/README.md）

**ノート型の Mac は、ふたを閉じると `caffeinate` を付けていても止まる。** ふたを開け、電源につないで動かす。生成は1度に1本だけ（PID は `gen.pid` に残る）。止める時はまず `STOP`・`STOP_S`・`STOP_F` を置き、止まらない時だけ `gen.pid` の PID を止める。生成中は、アプリの自動テスト（`soak.js`・`lessons.js`）を回さない（1枚が30分以上止まることがある）。

## かかった時間（2026-12-21〜22 の実測）

| 段 | 本数 | 1枚 | 合計 |
|---|---|---|---|
| 人物の元の絵（Z-Image 704x832） | 28本（18＋作り直し10） | 3.1〜6.2分 | 約2.4時間（144分） |
| 場所（Z-Image 1152x720・縦 800x1424） | 17本（12＋作り直し5） | 7〜11分 | 約2.7時間（160分） |
| 表情（klein 608x720） | 78本（60＋作り直し18） | ふだん 1.3〜3分。負荷・スリープをはさむと30〜76分 | 約11時間（681分。うち Mac が眠っていた・ほかの作業と重なって止まっていた分が半分ほど） |
| 切り抜き・書き出し・一覧 | 89枚 | 1〜数秒 | 数分 |
| 目で見る・選ぶ・顔の位置を読む | — | — | 約3時間 |

数字は `times.log`（生成1本ごとの秒数）の合計。モデルのダウンロードは回線しだい（100Mbps で約20分）。止まっていた分を除くと、生成は約10時間、目で見る・直す作業を入れて約13時間。

## うまくいかなかった事と対処

| 起きた事 | 対処 |
|---|---|
| 年配の灰色の髪が薄紫に寄る | 灰色の髪の人に `GRAY`（中立の灰・紫や青にしない）を足した（`A.py`） |
| 「光は左上から」と書くと、後ろの壁に人物の影や家具が出る | 画風の文から光の向きを外し、`FRAME` に「無地の背景・影を落とさない・床や家具なし」を書いた |
| 顔が大きすぎて、切り抜くと肩が画像の端で縦に切れる | 「少し引いた画角」の文で作り直す。`cut3` は人物が端に触れている側へはみ出さないようにした |
| 表情を替えると頭が動き、切り抜くと顔の位置が跳ぶ | `FK.py` の `K` に「頭の位置・大きさ・向きを元の絵と同じに」を入れた。それでも動いた物は種を変えて作り直す |
| 笑い顔で片目をつぶる（ウインク） | 「両目を同じに細める・ウインクなし」と書いて作り直した |
| klein に通すと、しわが消えて若く見える・目の色が変わる | calm は元の絵（Z-Image）をそのまま使う。目の色・くせは `D` に書いて残す。変わった物は作り直す |
| 表情の絵の色を元に合わせると、線が薄い灰茶になる | `cut4` で、両方の絵の**人物の内側の画素だけ**で色を合わせる（背景の灰色を入れない） |
| アニメの顔は Vision の目鼻が取れないことがある | 18人とも顔の位置（x・顔の幅・目の高さ）を手で読んで `FACE.py` に入れた。表情違いは元と同じ画角なので同じ値 |
| 看板・貼り紙に字のような線、水たまりに人の映り込み、頼んでいない丸椅子 | 指示文に「字なし・人なし」を足して作り直すか、`make_s.py` の `FIX`（行ごとに左右の色でつなぐ・無地に塗る・上下を返して写す）で小さく直す |
| 1枚につき4回作り直してもだめな表情 | 近い表情で代える（`fpick.txt` に `alt:<face>`。いまはシノの smile → calm） |
| 夜中に Mac が眠り、生成が何時間も止まる | ふたを開け、電源につないで動かす。朝に `tail times.log` で進みを見る |

## 1枚ずつ目で見ること

線と2段のべた塗りになっているか／写真っぽさ・つや・光るふちが無いか／年齢と人柄が出ているか／全員同じ画風で見分けが付くか／手・指・目・耳・字の崩れが無いか／頼んでいない人や物が無いか。暗い地の上でも線が薄くなっていないか（`sheets/faces_<id>.jpg`）。

## ファイル

| ファイル | 中身 |
|---|---|
| `gen.py` | 生成の呼び出し。`z()`（Z-Image）と `k()`（klein、元の絵を参照に渡す） |
| `get.sh` | モデル5つのダウンロード（約12.5GB。許可を取ってから） |
| `A.py` | 人物18人の指示文。`LOOK`（画風）＋ `C[id]`（人物）＋ `FRAME`（無地の背景・胸から上・頭の大きさ）。`GRAY`・`NAME`・`ORDER` |
| `run.py`・`add.py`・`jobs.jsonl` | 人物の元の絵の生成。`jobs.jsonl` は実際に流した仕事（指示文と種）の記録 → `b/try/<id>_<n>.png` |
| `S.py` | 場所12枚の指示文（`BG`＋場所の文＋`TAIL`）と書き出しの大きさ `OUTSIZE` |
| `run_s.py`・`add_s.py`・`sjobs.jsonl` | 場所の生成 → `s/try/<id>_<n>.png` |
| `pick.txt`・`make_s.py`・`fix_homep.py` | 使った場所の絵の番号と、書き出しの大きさへの切り出し・小さな直し → `s/<id>.png` |
| `measure.py`・`edge.py`・`grid.py` | 看板の枠・カウンターの高さを測る（`measure.json`）。`edge.py` はカウンターの縁を探す、`grid.py` は目盛りを描く |
| `FACE.py` | 18人の顔の位置（元の絵 704x832 の画素：x・y・顔の幅・目の高さ） |
| `FK.py` | 表情の指示文。`G`（表情）・`X`（人ごとの書き分け）・`D`（消えやすい特徴）・`K`（同じ人物・同じ画風・頭を動かさない）・`U`（抑えた演技） |
| `frun.py`・`add_f.py`・`fjobs.jsonl` | 表情の生成 → `f/try/<id>-<face>_<n>.png` |
| `fpick.txt` | 使った表情の番号（0＝元の絵、`alt:<face>`＝その表情で代える） |
| `cut3.swift` | 元の絵の切り抜き（Vision の前景）。顔の幅を枠の 37%・目の高さを 40% にそろえて 600x700 |
| `cut4.swift` | 表情の切り抜き。cut3 と同じ枠で、元の絵に色を合わせ直す（人物の内側だけ） |
| `cutall.py`・`packf.py`・`pack_s.sh` | calm の切り抜き／表情の切り抜きと書き出し（`cwebp -q 86 -alpha_q 100 -m 6`）／場所の書き出し（title・home `-q 84`、物語の場所 `-q 78`） |
| `sheetL.swift`・`sheets.py`・`fsheets.py`・`scenes_sheet.py` | 一覧（人物・表情・名札の大きさ・場所） |
| `compose.py` | アプリの置き方をまねた見本（ホームの店主と看板の字・タイトル・会話） |
| `rv.sh`・`v.sh`・`w.sh` | 目で見る用（切り抜いて並べる・縮める・できるまで待つ） |
| `check.sh` | `art/`・`sw.js`・`index.html` の一覧の突き合わせ（リポジトリの中で流す） |

写真の時の作り方（`base.py`・`cast.py`・`faces.py`・`scenes.py`・`cut.swift`・`shear.swift`・`sheet.swift`・`pack.sh`）は、アニメ調に作り直した時に消した（git の履歴に残っている。docs #0059）。
