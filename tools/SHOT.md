# shot.js の使い方（1枚だけ撮る）

画面を直した時の確かめ用。アプリのフォルダ（`tools/` の1つ上）を 127.0.0.1 で配り、音を消した headless の Chrome で1枚撮る。
コンソールのエラー（とくに `THREE.WebGLProgram`）とページの例外、撮った時の様子（立体か・闇か・描く回数）を標準出力に出す。

```bash
cd <mahjong のフォルダ>
export NODE_PATH="$HOME/.cache/sui-shots/node_modules"   # puppeteer-core の場所（tools/README.md）
mkdir -p ~/.cache/sui-shots/out
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --out ~/.cache/sui-shots/out/late_phone.png
```

## 引数

| 引数 | 既定 | 中身 |
|---|---|---|
| `--out` | （必須） | 保存先の PNG。Dropbox の外（例：`~/.cache/sui-shots/out/`）に置く。リポジトリの中には置かない |
| `--q` | なし | URL の問い合わせ。`shot=<場面>`（`title` `home` `table` `result` `story` `still` `records` `wait` `rank` `dojo`。index.html の `shotScene`）・`demo=1`（見栄えのする記録を書く）・`t3=1`／`t3=0`（立体／平面。自動操作のブラウザは `navigator.webdriver` で平面になるので、立体は必ず `t3=1`） |
| `--size` | `932x430` | 画面の大きさ（pt）。iPhone 横 `667x375`・`932x430`、iPad 横 `1180x820`、iPad 縦 `820x1180` |
| `--scale` | `2` | 画素の倍率 |
| `--wait` | `3000` | 開いてから、下の準備を始めるまでの待ち（ms）。`shot=` の場面は 400ms 後に作られる。立体の卓は読み込みに 3〜4.5秒、`result` は演出が終わるまで 7.5秒 |
| `--prep unlock` | なし | 物語を最後まで開け、主人公を作り、最初の数回だけ出る案内と「実績解除」の札を出さない。タイトルの画面も外す。`shot=` を使わずに場面を作る時に付ける |
| `--autovn` | なし | 会話（`#vn`）を 120ms ごとに送り、選択肢は最初の物を押す（戦の前の会話を飛ばして卓まで行く） |
| `--js` | なし | ページで動かす式（場面づくり）。`--js @ファイル.js` でファイルから読む |
| `--after` | `2500` | `--js` のあとの待ち（ms） |
| `--until` | なし | 真になるまで 300ms ごとに見る式。`--until-ms`（既定 20000）で打ち切って、そのまま撮る |
| `--state` | なし | 様子の行（`state`）に足して記録したい式（`extra` に入る） |
| `--gl` | `metal` | `metal`（GPU）か `swiftshader`（soak.js・lessons.js と同じソフトウェア描画）。見た目は同じ。画像生成で GPU が混む時は `swiftshader` |
| `--full` | なし | ページ全体を撮る（紹介ページ用） |
| `--page` | `index.html` | 開くページ（`about/index.html`・`support.html`） |

終了コード：0＝撮れた・エラーなし／1＝撮れなかった／3＝撮れたが、シェーダーの失敗（`WebGLProgram`・`WebGLShader`・つながらないプログラム）かページの例外があった。
`[描画の注意]` は不合格の印ではない（`THREE.*` のほかの警告。合格条件で見るのは `描画のエラー` の件数）。

出力の `state` の読み方：`t3`＝立体の卓で出ているか、`render.calls`・`render.tri`＝描く回数と三角形の数、`badPrograms`＝LINK_STATUS が通らないプログラム（空なら良い）、`dark`＝闇の対局、`tutorial`＝稽古中、`vn`＝会話が出ている、`overlay`＝結果などの紙が出ている（`flex`）。

撮ったら必ず目で見る：

```bash
sips -Z 1000 -s format jpeg ~/.cache/sui-shots/out/late_phone.png --out ~/.cache/sui-shots/out/late_phone.jpg
```

## 場面の作り方の例

関数名は index.html の今の名前。名前が変わったら、ここも直す。ファイル名の頭（`X_`・`PA_` など）は見分けるための印で、何でもよい。

```bash
S=~/.cache/sui-shots/out
# 終盤の卓（8巡目・リーチ後にツモ牌を引いた所）。スマホ横・iPad 横・平面
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --out $S/PA_late_phone.png
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --size 1180x820 --out $S/PA_late_ipad.png
node tools/shot.js --q "shot=table&demo=1&t3=0" --wait 3000 --out $S/PA_flat.png

# 1局の結果（あがり）・流局・終局・物語の戦の結果
node tools/shot.js --q "shot=result&demo=1&t3=1" --wait 7500 --out $S/X_result.png
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --js "showDraw([true,false,true,false],null,false,[1500,-1500,1500,-1500])" --after 2200 --out $S/X_draw.png
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --js "G.players.forEach((p,i)=>p.score=[41200,22800,26500,9500][i]);showFinal()" --out $S/X_final.png
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --js "G.stage=0;G.players.forEach((p,i)=>p.score=[41200,22800,26500,9500][i]);showStageResult()" --out $S/X_stageres.png

# 待ちと点数の見込み（南4局）・順位と条件
node tools/shot.js --q "shot=wait&demo=1&t3=1" --wait 4500 --out $S/X_wait.png
node tools/shot.js --q "shot=rank&demo=1&t3=1" --wait 5000 --out $S/X_rank.png

# 物語の戦（第二章 第一戦）。会話を飛ばし、カットインが消えて卓が出るまで待つ
node tools/shot.js --q "t3=1" --wait 1500 --prep unlock --autovn \
  --js "showHome();startStage(STAGE_LABELS.indexOf('第二章 第一戦'))" --after 1000 \
  --until "G&&!G.over&&document.getElementById('vn').hidden&&!document.querySelector('.cutin')&&T3D.on" \
  --out $S/X_stage1.png

# 闇の対局（第五章 第一夜。state の dark が true になる）。最終戦は '第五章 決戦'
node tools/shot.js --q "t3=1" --wait 1500 --prep unlock --autovn \
  --js "showHome();startStage(STAGE_LABELS.indexOf('第五章 第一夜'))" --after 1000 \
  --until "G&&G.dark&&document.getElementById('vn').hidden&&!document.querySelector('.cutin')&&T3D.on" \
  --out $S/PA_dark.png

# 教える段（第七章 一の教え）
node tools/shot.js --q "t3=1" --wait 1500 --prep unlock --autovn \
  --js "showHome();startStage(STAGE_LABELS.indexOf('第七章 一の教え'))" --until "G&&!G.over&&document.getElementById('vn').hidden" --after 1000 \
  --out $S/PB_teach1.png

# レッスンの各段：第0章 第一節・第一章 第一節／第二節・道場（リーチ）・画面の見方
node tools/shot.js --q "t3=1" --wait 1500 --prep unlock --js "showHome();hideHome();zeroStart(0)" --after 4000 --out $S/PB_zero0.png
node tools/shot.js --q "t3=1" --wait 1500 --prep unlock --autovn --js "showHome();hideHome();storyStart(0)" --after 5000 --out $S/PB_ch1_s1.png
node tools/shot.js --q "t3=1" --wait 1500 --prep unlock --autovn --js "showHome();hideHome();storyStart(1)" --after 5000 --out $S/PB_ch1_s2.png
node tools/shot.js --q "t3=1" --wait 1500 --prep unlock --js "showHome();hideHome();LESSONS.find(L=>L.id==='riichi').run()" --after 4000 --out $S/PB_dojo_riichi.png
node tools/shot.js --q "t3=1" --wait 1500 --prep unlock --js "showHome();hideHome();tourFromMenu()" --after 3000 --out $S/PB_tour_1.png
```

レッスンの段を先へ進めたい時は、`--js` の後ろに、コーチの「次へ」を押す式を足す（例：`...;setTimeout(()=>{[...document.querySelectorAll('#coachBtns button')].pop().click()},1500)`、`--after` を延ばす）。
画面の見方の段を進めるのも同じ（`#coachBtns` の最後のボタン）。

```bash
# 会話（物語の立ち絵）・タイトル・ホーム・戦績
node tools/shot.js --q "shot=story&demo=1" --wait 3500 --out $S/X_talk.png
node tools/shot.js --q "shot=title&demo=1" --wait 2000 --out $S/X_title.png
node tools/shot.js --q "shot=home&demo=1" --wait 2500 --out $S/X_home.png
node tools/shot.js --q "shot=records&demo=1" --wait 2500 --out $S/X_records.png

# ホームから開く画面（設定・道場・翠ノート・着せ替え・自由対局の準備・みんなで・一時停止）
node tools/shot.js --q "shot=home&demo=1" --wait 2500 --js "showSettings(()=>{})" --out $S/X_settings.png
node tools/shot.js --q "shot=home&demo=1" --wait 2500 --js "hideHome();showDojo()" --out $S/X_dojo.png
node tools/shot.js --q "shot=home&demo=1" --wait 2500 --js "hideHome();showStory()" --out $S/X_storymenu.png
node tools/shot.js --q "shot=home&demo=1" --wait 2500 --js "hideHome();showNotes()" --out $S/X_notes.png
node tools/shot.js --q "shot=home&demo=1" --wait 2500 --js "showSkins(()=>{})" --out $S/X_skins.png
node tools/shot.js --q "shot=home&demo=1" --wait 2500 --js "showFreeSetup()" --out $S/X_freesetup.png
node tools/shot.js --q "shot=home&demo=1" --wait 2500 --js "showVersus()" --out $S/X_versus.png
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --js "showPause()" --out $S/X_pause.png

# カットイン（出ている時間が短いので --after を短く）
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --js "stageCut(storyPath()[0],0)" --after 450 --out $S/X_stagecut.png   # 物語の戦の始まり（帯の形のカットイン）
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --js "cutIn(3,'リーチ','riichi')" --after 350 --out $S/X_ricut.png
node tools/shot.js --q "shot=table&demo=1&t3=1" --wait 4500 --js "cutIn(0,'ツモ','big','跳満')" --after 700 --out $S/X_bigcut.png

# 着せ替え（卓の色）を替えて撮る：applySkin の前に設定を書く。色の名前は showSkins の一覧で確かめる
# 紹介ページ・サポートページ（紹介ページの画面写真9枚そのものは tools/about_shots.js で撮る。tools/README.md）
node tools/shot.js --page about/index.html --size 667x375 --scale 1 --wait 1500 --out $S/PE_about.png
node tools/shot.js --page about/index.html --size 1280x800 --scale 1 --wait 1500 --full --out $S/PE_about_full.png
node tools/shot.js --page support.html --size 667x375 --scale 1 --wait 1500 --full --out $S/PE_support.png
# 紹介ページの店の表・店の中の絵（art/title-*・home-*）と、品書きの札・雨の重なりを見る大きさ
for z in 390x844 844x390 768x1024 1280x800 1920x1080; do node tools/shot.js --page about/index.html --size $z --scale 1 --wait 1500 --full --out $S/PE_about_$z.png; done
```

紹介ページ（`about/index.html`）が読む画面写真は `about/img/` の9枚（`home` `table` `story` `still` `dojo` `rank` `result` `records` の jpg と `og.jpg`）。`sw.js` の `ABOUT_IMG` と同じ。`--full` で撮る時、画面写真は `loading="lazy"` なので、画面の外の物は写らないことがある（中身は `about/img/` を直接見る）。

## 注意

- 1回の実行で Chrome を1つ立て、撮り終わったら閉じる（`chrome pid` の行がその PID）。止まったままなら、その PID だけを止める
- プロファイルは一時フォルダの `sui-shot-prof-*`（実行ごとに作って消す）。記録は毎回まっさら。`--prep unlock` か `demo=1` で作る
- 画像生成と重なると遅い。時間切れや「detached Frame」で落ちたら、その1枚だけやり直す
- 自動テスト（`soak.js`・`lessons.js`）は file:// で開く。立体の卓の床・布はページの中で描くので file:// でも出る。人物と背景の絵（`art/*.webp`）を立体の卓に貼る作りにした時は、file:// では読めないので 127.0.0.1 から開く shot.js で確かめる
