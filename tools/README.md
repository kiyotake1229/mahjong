# tools/ — 開発用の補助スクリプト

アプリの動作には関係しない。アプリは `index.html` と、そこから読む `vendor/`（立体の卓の部品）・`art/`（人物と背景の写真）で動く。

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

## screenshots.sh — App Store 用スクリーンショットと、紹介ページの画像

手元の Google Chrome を puppeteer-core で動かし、`index.html?shot=<場面>&demo=1&t3=1` を撮る（`screenshots.js` が本体）。Mac 専用。puppeteer-core は初回に `~/.cache/sui-shots`（Dropbox の外）へ自動で入る。Node.js が必要。

```bash
bash tools/screenshots.sh              # App Store 用。横向き3サイズ（6.7／6.5／5.5インチ）×5場面を ios-app/screenshots/ へ（約70秒）
bash tools/screenshots.sh about        # 紹介ページ用。1400×646 の JPEG 7枚と、共有用の og.jpg を about/img/ へ（約40秒）
ONLY=table bash tools/screenshots.sh   # 名前に table を含むものだけ撮り直す
```

- 出力先を変えるなら、最後にフォルダを付ける（例：`bash tools/screenshots.sh about ~/.cache/sui-about`）
- App Store 用の場面：`home`（ホーム）／`table`（対局）／`result`（あがり）／`story`（物語）／`records`（戦績）
- 紹介ページ用の場面：上の5つのうち `table` の代わりに `wait`（オーラスのテンパイ。待ちと点数の見込み）を使い、`dojo`（道場）・`rank`（順位と条件）を足す。`og.jpg` は、右に `title`（店の表）の写真、左の無地の面に見出しを置いたもの
- **立体の卓で撮る。** 自動操作のブラウザでは立体の卓が既定で切れているので、`&t3=1` で出している。立体になっていない時と、画面のエラーが出た時は、撮らずに止まる
- **ページは、撮っている間だけ立てる手元のサーバー（127.0.0.1 の空いている番号）から開く。** `file://` で開くと、立体の卓の床の写真（`art/s-table.webp`）が出ない。写真（`art/*.webp`）は読み込みが終わるのを待ち、読めていないものがあれば撮らずに止まる
- 人物や背景の写真（`art/`）を差し替えたら、両方のコマンドで撮り直す
- `about/img/` を撮り直したら、`sw.js` の控えの名前（`mahjong-vNN`）を1つ上げる。上げないと、前に開いた人には古い画像が出続ける
- `&demo=1` は見本の記録をその端末に書き込む。スクリプトは1枚ごとに空の保存領域で開くので手元の記録は変わらないが、**普段のブラウザで `demo=1` 付きの URL を開かないこと**
- 場面の中身を変えるときは `index.html` の `shotScene`・`shotDemo` を直す

## soak.js — 連続対局の耐久テスト

`node tools/soak.js [分] [卓の数]`（既定5分・4卓を同時に。puppeteer-core は screenshots.sh と同じ `~/.cache/sui-shots` を使う）。手元の Chrome を裏で動かし、自由対局を自分の席も自動で打って回す（リーチ・カン・ポン・チーを混ぜ、結果画面は自動で送る）。

- 見るもの：例外（`window.onerror`）、局ごとの不変条件（牌の総数136枚、点数の合計＋供託＝100000）、60秒以上進まない停滞
- 終了コード 0 なら問題なし。ルールや進行に手を入れたら、`scoring_check.js` と一緒に流す
- 立体の卓（three.js）で回す時は `T3=1 node tools/soak.js 2 2`。付けなければ平面の卓で回る（自動テストのブラウザでは、立体の卓は既定で切れている）。立体の卓になっていなければ失敗にする。卓の描き方に手を入れたら両方流す
- 2026-09-26 に、これで「立直ボタン → 打牌で例外」（#0024）を見つけた

## lessons.js — 道場と物語（第0章・第一章）の通し確認

`node tools/lessons.js [1項目あたりの秒数] [stages] [開始位置]`（既定200秒。`stages` を付けると第二章〜第十章の30項目（戦は半荘まるごと、場面、教える段、結末まで。見出しはアプリの `STAGE_LABELS` から取る）。開始位置で途中の項目から。第二部だけなら `node tools/lessons.js 360 stages 13`）。コーチの指示（光る牌・ボタン）、会話の送り、選択肢、結果画面を自動で押して、道場8レッスン・第0章3節・第一章の各節を最後まで進める。練習の一局など自由に打つ場面は自分の席も自動で打つ。時間内に終わらない項目と例外を報告する。物語の進行不可を機械的に洗い出すためのもの。

- 第一章の終節（一局勝負）と第二章以降の戦は、負けて「もう一度」の画面まで進めば流れの確認としては通過（「負けて…」と表示）。自動で打つので勝ち負けは運
- 各項目の前に途中の対局の保存を消す（「消して新しく始めますか？」の確認で止まらないように）
- 通過した項目にはページの使用メモリ（MB）を添える。項目を重ねるごとに増え続けるならメモリの漏れを疑う
- 手元の Chrome 自体が落ちた時は「再起動」と表示して開き直し、その項目を1回だけやり直す（アプリの例外とは分けて扱う。落ちたことは必ず表示され、最後の行にも回数が出る）
- 開き直しの確認：`LESSONS_CRASH_TEST=17 node tools/lessons.js 200 ch 17` で、17番目の項目の3秒後にわざと Chrome を落とす

## sound_render.js — 音を鳴らさずに録音して確かめる

`NODE_PATH="$HOME/.cache/sui-shots/node_modules" node tools/sound_render.js tools/sound_jobs.json`（puppeteer-core は screenshots.sh と同じ `~/.cache/sui-shots` を使う）。`index.html` を裏の Chrome（`--mute-audio`）で開き、録音だけする仕組み（OfflineAudioContext）に音を作らせて、波形を調べる。スピーカーからは鳴らない。

- 出力は `~/.cache/sui-sound/`（Dropbox の外）に `<名前>.wav`・`.json`（最大・平均・帯域ごとの割合・立ち上がりの数・左右差・音割れ・作ったノード数）・`.png`（スペクトログラム）
- `tools/sound_jobs.json` がいつも確かめる 23 本：打牌（自分・右・左、強さ3段、5回続けて、種ちがい）、洗牌、対局の曲 60秒・180秒とリーチ中、翠の曲 60秒、ジングル、役満の帯、音OFF（ノードが 0 個）、音量 0（無音）
- 1つだけ録る：`node tools/sound_render.js --name pon --run "SND.graph();SND.se.call({pos:1,kind:'pon',at:.2})" --dur 1`
- 目安（docs #0053）：打牌は 2kHz 以上が 35% 以上・最大 −14〜−6dB・右の席 +2dB 以上／左 −2dB 以下。曲は 60秒の最大 −3dB 以下・無音 15% 未満。どれも音割れ 0・壊れた値 0
- 音に手を入れたら、これと `soak.js`・`lessons.js` を一緒に流す。最後は必ず人の耳で確かめる（設定 →「音のためし聞き」）

## sound_check.html — 端末の上で、音を鳴らさずに確かめるページ

`https://kiyotake1229.github.io/mahjong/tools/sound_check.html` を、確かめたい端末（iPhone・Android・パソコン）のブラウザで開く。アプリ本体を見えない枠で読み込み、録音だけする仕組みに音を作らせて、10〜30秒で結果の表を出す。音は鳴らない。記録や設定には触らない。

- 見る所：一番上の判定（緑なら問題なし）、「音の品質」（ふつう＝部屋の響きあり）、「重さ」（30% 未満なら余裕）
- `?open=silent` を付けて開くと、音を「なし」にしてからアプリ本体を開く。Claude がシミュレータで画面を確かめる時に使う（シミュレータの音は Mac から出るため）
- シミュレータで使う時は、アプリのプレビュー（ポート 8766）を動かしてから `xcrun simctl openurl <端末> http://localhost:8766/tools/sound_check.html`

## art/ — 人物と背景の写真

`art/*.webp` の作り方と指示文。`tools/art/check.sh` で、写真の一覧が `sw.js`・`index.html` と合っているかを確かめる。くわしくは [art/README.md](art/README.md)。
