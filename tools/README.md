# tools/ — 開発用の補助スクリプト

アプリの動作には関係しない。アプリは `index.html` と、そこから読む `vendor/`（立体の卓の部品 three.js r128）・`art/`（人物と背景の絵。アニメ調）で動く。

## 動かす前に（ブラウザを使う道具に共通）

`soak.js`・`lessons.js`・`screenshots.js`・`about_shots.js`・`shot.js`・`sound_render.js` は、手元の Google Chrome を puppeteer-core で動かす（Mac 専用。Node.js 20 以降）。

- puppeteer-core は **Dropbox の外**の `~/.cache/sui-shots` に入れ、その場所を `NODE_PATH` で渡す。スクリプトの中には、手元の決まった場所を書いていない
  ```bash
  # 初回だけ（screenshots.sh は、無ければ自動で入れる）
  mkdir -p ~/.cache/sui-shots && npm i --prefix ~/.cache/sui-shots --no-audit --no-fund puppeteer-core@23
  # 以後、mahjong のフォルダで
  export NODE_PATH="$HOME/.cache/sui-shots/node_modules"
  ```
- Chrome の場所が違う時は `CHROME=<Chrome の実行ファイル>` を付ける
- どれも **音を出さない**（`--mute-audio`）・headless・その実行だけのプロファイルで動く。止める時は、表示される `chrome pid` だけを止める
- どれも `tools/` の1つ上（このリポジトリ）を相手にするので、どこから呼んでもよい。時間がかかる物は `caffeinate -i` を前に付ける（ノート型の Mac は、ふたを閉じると止まる）
- 時間切れや「detached Frame」で落ちた時は、まず `pmset -g log | grep -E "Sleep|Wake" | tail -6` で Mac が眠っていなかったかを見る。眠っていた・ブラウザが落ちただけなら、その項目だけをもう一度流す

## いつも流す確認（ルール・進行・画面に手を入れたら）

```bash
node tools/checksyntax.js            # index.html の script の構文
node tools/scoring_check.js          # 点数計算
node tools/soak.js 3 2               # 平面の卓で 3分・2卓
T3=1 node tools/soak.js 3 2          # 立体の卓で 3分・2卓
```

どれも終了コード 0 で合格。立体の卓は、コンソールに `THREE.WebGLProgram` のエラーが出ていないことも見る（soak.js は出たら失敗にする）。

## checksyntax.js — script の構文

`node tools/checksyntax.js [HTML]`。HTML の中の `<script>`（`src` の無い物）を取り出して、構文が通るかを見る（`node --check` と同じ）。既定は `index.html`。紹介ページは `node tools/checksyntax.js about/index.html`・`support.html`。ブラウザは要らない。

## scoring_check.js — 点数計算の突き合わせ

`index.html` の中の役判定（`evaluate`）と支払い計算（`payments`）を Node で読み込み、既知の手と点数表と比べる。ブラウザは要らない。

```bash
node tools/scoring_check.js
```

- 手の検査：平和・断幺・七対子・役牌・一盃口・三色・一気通貫・対々和・混一色・清一色・国士無双・四暗刻（暗槓入りも）・大三元・字一色・九蓮宝燈・大四喜・小四喜・四槓子・緑一色・天和・地和・喰いタン・役なし など約30手。翻数・符・含まれる役名を見る（役満は他の役が混ざらないことも見る）
- 喰いタンなし（`KUITAN=false`）で鳴いた断幺九が役なしになること
- 責任払い（パオ）の分担 `paoShares`：ツモは全額、他家からのロンは折半、本場の扱い
- 支払いの表：20符2翻〜110符2翻、満貫〜役満まで、子ロン／親ロン／子ツモ／親ツモの4通り（切り上げ満貫なし）
- NG があれば1行ずつ理由を出し、終了コードが 1 になる

役の判定や点数の計算を直したら、必ずこれを流してから push する。新しい手を足すときは `CASES` に1行足す（牌の表記：`123m 45p 6s`、字牌は `E S W N P F C`、赤5は `0m 0p 0s`）。

## soak.js — 連続対局の耐久テスト

`node tools/soak.js [分] [卓の数]`（既定5分・4卓を同時に）。裏の Chrome で、自由対局を自分の席も自動で打って回す（リーチ・カン・ポン・チーを混ぜ、結果画面は自動で送る）。

- 見るもの：例外（`window.onerror`）、局ごとの不変条件（牌の総数136枚、点数の合計＋供託＝100000）、60秒以上進まない停滞
- 終了コード 0 なら問題なし。ルールや進行に手を入れたら、`scoring_check.js` と一緒に流す
- `T3=1` を付けると立体の卓で回す（ソフトウェア描画の WebGL。自動テストのブラウザでは立体の卓は既定で切れているので `?t3=1` で出す）。立体の卓になっていない時と、シェーダーのエラーが出た時は失敗にする。卓の描き方に手を入れたら両方流す
- 2026-09-26 に、これで「立直ボタン → 打牌で例外」（#0024）を見つけた

## lessons.js — 道場と物語の通し確認

`node tools/lessons.js [1項目あたりの秒数] [stages] [開始位置]`（既定200秒）。マスターの指示（光る牌・ボタン）、会話の送り、選択肢、結果画面を自動で押して、道場の稽古8つ・第0章3節・第一章の各節を最後まで進める。練習の一局など自由に打つ場面は自分の席も自動で打つ。時間内に終わらない項目と例外を報告する。物語の進行不可を機械的に洗い出すためのもの。

- `stages` を付けると第二章〜第十章の30項目（戦は半荘まるごと、場面、教える段、結末まで。見出しはアプリの `STAGE_LABELS` から取る）。第二部だけなら `node tools/lessons.js 360 stages 13`。`LESSONS_N=3` で開始位置から3項目だけ
- `T3=1` を付けると立体の卓（`?t3=1`、ソフトウェア描画）で回す。稽古・物語も立体の卓で動くので、卓の描き方やコーチの吹き出しに手を入れたら両方流す。遅くなるので1項目 360秒が目安（`T3=1 node tools/lessons.js 360`）。各項目の行に、卓が出ていた間「立体」だったか「平面」だったかを添える
- 第一章の終節（一局勝負）と第二章以降の戦は、負けて「もう一度」の画面まで進めば流れの確認としては通過（「負けて…」と表示）。自動で打つので勝ち負けは運
- 各項目の前に途中の対局の保存を消す（「消して新しく始めますか？」の確認で止まらないように）
- 通過した項目にはページの使用メモリ（MB）を添える。項目を重ねるごとに増え続けるならメモリの漏れを疑う
- 手元の Chrome 自体が落ちた時は「再起動」と表示して開き直し、その項目を1回だけやり直す（アプリの例外とは分けて扱う。落ちたことは必ず表示され、最後の行にも回数が出る）
- 開き直しの確認：`LESSONS_CRASH_TEST=17 node tools/lessons.js 200 ch 17` で、17番目の項目の3秒後にわざと Chrome を落とす

## screenshots.sh・screenshots.js — App Store 用の画面写真

`index.html?shot=<場面>&demo=1&t3=1` を撮る。横向き3サイズ（6.7インチ 2796x1290／6.5インチ 2688x1242／5.5インチ 2208x1242）× 5場面（`home` ホーム／`table` 対局／`result` あがり／`story` 物語／`records` 戦績）の PNG を `ios-app/screenshots/` へ（約70秒）。

```bash
bash tools/screenshots.sh                  # ios-app/screenshots/ へ（puppeteer-core が無ければ入れる）
ONLY=table bash tools/screenshots.sh       # 名前に table を含むものだけ撮り直す
bash tools/screenshots.sh ~/.cache/試し    # 出力先を変える
node tools/screenshots.js [出力先]         # NODE_PATH を渡してあれば直接でもよい。GPU が混む時は GL=swiftshader
```

- **立体の卓で撮る。** 立体になっていない時、絵（`art/*.webp`）が1枚でも読めない時、画面の例外・シェーダーのエラーが出た時は、撮らずに止まる
- ページは、撮っている間だけ立てる手元のサーバー（127.0.0.1 の空いている番号）から開く
- `&demo=1` は見本の記録をその端末に書き込む。スクリプトは1枚ごとに空の保存領域で開くので手元の記録は変わらないが、**普段のブラウザで `demo=1` 付きの URL を開かないこと**
- 場面の中身を変えるときは `index.html` の `shotScene`・`shotDemo` を直す
- 人物や背景の絵（`art/`）・画面の作りを変えたら、これと `about_shots.js` の両方で撮り直す

## about_shots.js — 紹介ページの画面写真

`node tools/about_shots.js [出力先]`（既定 `about/img/`）。紹介ページ（`about/index.html`）が読む9枚を撮る（約80秒）：画面写真8枚（1400x646 の JPEG）と、共有用の画像 `og.jpg`（1200x630）。9枚は `sw.js` の `ABOUT_IMG` と同じ（通信なしでも欠けないように控える）。

- 撮る物：`home.jpg`（場面 `home`：ホーム。「画面を見る」の最初の1枚）・`table.jpg`（場面 `wait`：南4局のテンパイ。「特徴」の大きな1枚）・`story.jpg`（第一章の、マスターとハヤトの掛け合い）・`still.jpg`（第四章 最終戦の前の一枚絵）・`dojo.jpg`・`rank.jpg`・`result.jpg`・`records.jpg`。932x430 の3倍で撮って縮める
- `table.jpg` には、ページの書き込みが写真の外から線で指す：上の「オーラスの順位と条件」は右上の帯（写真の幅の80%・上から 11.9% の所で止まる）、下の「待ち・残り枚数・点数の見込み」は左下の待ちの札（左から 14.8%・下から 31.3% の所で止まる）。卓の画面の並びを変えたら、ページの `.memo` と `.taku .shot::before`・`::after` を見直す
- `og.jpg`：左の無地の面（43%）に見出し、右にタイトルの店の表（`index.html?shot=title` を右の面の大きさで撮る。看板の字はアプリが重ねた物、「タップしてはじめる」・版・動く雨は外す）。前の版（写真の時の `tools/screenshots.js` の `ogPrep`）と同じ組み方・同じ字の大きさ。`ONLY=og` で og だけ撮り直せる
- ホームの店主のあいさつは時刻で替わるので、撮る時は夜8時に固定する（「こんばんは。」。screenshots.js も同じ）
- 止まる条件は screenshots.js と同じ。`ONLY=文字`・`GL=swiftshader`・`PORT=番号`（撮る間だけ立てるサーバーの番号）
- 撮り直したら、1枚ずつ目で見て、紹介ページの `alt` の文と中身が合っているかを確かめる。そのあと `sw.js` の `CACHE`（`mahjong-vNN`）を1つ上げる（上げないと、前に開いた人には古い画像が出続ける）
- 紹介ページは、画面写真のほかに絵 `art/title-l.webp`・`title-p.webp`・`home-l.webp`・`home-p.webp` を直接読む。この4枚を描き直したら、品書きの札（`.fudas`）が壁の板・電灯・棚に重ならないかを、390x844・844x390・768x1024・1280x800・1920x1080 で見る

## shot.js — 1枚だけ撮る

画面を直した時の確かめ用。`node tools/shot.js --out <保存先.png> [--q "shot=table&demo=1&t3=1"] [--size 932x430] ...`。場面の作り方（物語の戦・闇の対局・レッスンの段・カットイン・紹介ページなど）と引数は [SHOT.md](SHOT.md)。コンソールのエラー（とくに `THREE.WebGLProgram`）と、撮った時の様子（立体か・描く回数など）を出す。保存先は Dropbox の外に置く。

## sound_render.js — 音を鳴らさずに録音して確かめる

`node tools/sound_render.js tools/sound_jobs.json`。`index.html` を裏の Chrome（`--mute-audio`）で開き、録音だけする仕組み（OfflineAudioContext）に音を作らせて、波形を調べる。スピーカーからは鳴らない。

- 出力は `~/.cache/sui-sound/`（Dropbox の外。環境変数 `SOUND_OUT` で変えられる）に `<名前>.wav`・`.json`（最大・平均・帯域ごとの割合・立ち上がりの数・左右差・音割れ・作ったノード数）・`.png`（スペクトログラム）
- `tools/sound_jobs.json` がいつも確かめる 23 本：打牌（自分・右・左、強さ3段、5回続けて、種ちがい）、洗牌、対局の曲 60秒・180秒とリーチ中、翠の曲 60秒、ジングル、役満の帯、音OFF（ノードが 0 個）、音量 0（無音）
- 1つだけ録る：`node tools/sound_render.js --name pon --run "SND.graph();SND.se.call({pos:1,kind:'pon',at:.2})" --dur 1`
- 目安（docs #0053）：打牌は 2kHz 以上が 35% 以上・最大 −14〜−6dB・右の席 +2dB 以上／左 −2dB 以下。曲は 60秒の最大 −3dB 以下・無音 15% 未満。どれも音割れ 0・壊れた値 0
- 音に手を入れたら、これと `soak.js`・`lessons.js` を一緒に流す。最後は必ず人の耳で確かめる（設定 →「音のためし聞き」）

## sound_check.html — 端末の上で、音を鳴らさずに確かめるページ

`https://kiyotake1229.github.io/mahjong/tools/sound_check.html` を、確かめたい端末（iPhone・Android・パソコン）のブラウザで開く。アプリ本体を見えない枠で読み込み、録音だけする仕組みに音を作らせて、10〜30秒で結果の表を出す。音は鳴らない。記録や設定には触らない。

- 見る所：一番上の判定（緑なら問題なし）、「音の品質」（ふつう＝部屋の響きあり）、「重さ」（30% 未満なら余裕）
- `?open=silent` を付けて開くと、音を「なし」にしてからアプリ本体を開く。Claude がシミュレータで画面を確かめる時に使う（シミュレータの音は Mac から出るため）
- シミュレータで使う時は、アプリのプレビュー（ポート 8766）を動かしてから `xcrun simctl openurl <端末> http://localhost:8766/tools/sound_check.html`

## art/ — 人物と背景の絵の作り方

`art/*.webp`（159枚。アニメ調の人物 126枚・場所とタイトルとホーム 20枚・物語の一枚絵 13枚）の作り方・指示文・かかった時間・うまくいかなかった事。くわしくは [art/README.md](art/README.md)。

- 絵を足す・替えたら `bash tools/art/check.sh` で、`art/`・`sw.js`・`index.html` の一覧が合っているかを確かめる（足りない・余る物があると終了コード 1）

## voice/ — 人物の声の作り方

`voice/*.m4a`（75本。マスター・ゲン・トメ。試し）の作り方・道具・人の足し方。耳で確かめていない。くわしくは [voice/README.md](voice/README.md)。

- 声を足す・替えたら `bash tools/voice/check.sh` で、`voice/`・`index.html`・`sw.js` の一覧と台詞の文が合っているか、名前の取り違えや空のファイルが無いかを確かめる（合わないと終了コード 1）
- 声を入れて回す時は `VOICE=1 node tools/soak.js 2 2`（`file://` では声を読めないので、回す間だけ手元のサーバーを立てる）
