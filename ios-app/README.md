# 雀荘 翠 iOSアプリ（Capacitor）

Webアプリ本体（`../index.html`）をそのまま同梱した iOS アプリのプロジェクトです。

- **ビルド・申請は岩崎さんが実施** → 手順は [`岩崎さんへの引き渡し手順.md`](岩崎さんへの引き渡し手順.md)
- この README は開発側（アプリを作る人）向けのメモ

## 現在の状態（2026-12-24）

| 項目 | 状態 |
|------|------|
| Capacitor プロジェクト | 構築済み（`work.ltv.sui` ／ 表示名「雀荘 翠」／ Capacitor 7） |
| Xcode プロジェクト | 生成済み（`ios/App/App.xcworkspace`） |
| Web アプリの同梱 | `npm run sync` で `../index.html`・`../vendor/three.min.js`（立体の卓）・`../art/`（人物と背景のアニメ調の絵 159枚）・`../support.html`（設定の「サポート・プライバシー」で開くページ）などを `ios/App/App/public/` にコピー。本体の版は 2026.12.24（docs #0071〜#0081）。人物の声（`../voice/`）は、まだ無い。置けば一緒にコピーされる（docs #0075）。`support.html` は 2026-12-22 から入れる（前は入れていなかったので、アプリの中では開けない作りだった。docs #0067） |
| アプリアイコン・スプラッシュ | 生成済み（`assets/icon.png` 1024px 全面、`assets/logo.png` から）。起動画面の画像は 2048×2048（大きすぎると起動のときに真っ黒になる。docs #0055） |
| ネイティブ機能 | 触覚フィードバック（`@capacitor/haptics`。本体の `haptic()` が使う） |
| 画面の向き | 横向きのみ（`Info.plist` の `UISupportedInterfaceOrientations` を Landscape だけに。iPad も同じ＋`UIRequiresFullScreen`） |
| CocoaPods | `pod install` 済み（4 pods）。Xcode のない環境で作ったので、**実機ビルドと動作確認は未実施** |
| スクリーンショット | `screenshots/` に 3 サイズ×5 場面（`tools/screenshots.sh` で再生成）。2026-12-24 の画面（広くした立体の卓・二人の会話の場面）で撮り直した（docs #0081）。撮る場面の主人公の名前は「ソラ」（物語の人物ミナトと重ならないように。docs #0068） |
| ビルド確認 | GitHub Actions（`.github/workflows/ios-build.yml`、Xcode 26）で署名なしのビルドが通ることを、2026-12-22 の版（コミット `6265f08`）まで確認。**2026-12-24 の版は未確認**（push すると自動で流れる）。2026-12-22 から、絵の一覧の突き合わせ（`tools/art/check.sh`）と、アプリの中に `support.html` が入っていることも確かめる |
| 未対応 | アプリの中で、サポートページの「紹介ページ」リンク（`about/`）を押すと、アプリのホームが開く（紹介ページはアプリに入れていない。Capacitor が拡張子の無い道を `index.html` に回すため） |

## 構成

```
ios-app/
├── package.json              npm 設定（Capacitor 本体・iOS・Haptics・App）
├── capacitor.config.json     アプリID・名前・WebView の設定（contentInset: never＝安全域は本体の CSS が処理）
├── sync-web.sh               ../ の Web 資産（index.html・support.html・アイコン・vendor/three.min.js・art/ の絵・あれば voice/ の声 など）を www/ にコピー。support.html や絵が無ければ止まる
├── assets/icon.png, logo.png アイコン元画像（1024px）
├── screenshots/              App Store 用スクリーンショット
├── www/                      同梱する Web 資産（自動生成・git 管理外）
└── ios/                      Xcode プロジェクト（App/App.xcworkspace を開く）
```

## よく使うコマンド

```bash
npm install          # 初回、または node_modules を消したあと
npm run sync         # ../index.html を直したあと：www/ にコピー → iOS プロジェクトへ反映（pod install も走る）
npm run open         # Xcode で開く（Xcode のある Mac だけ）
npm run icons        # assets/icon.png を差し替えたあとアイコン一式を作り直す（最後に起動画面の画像を 2048px に縮める。docs #0055）
bash ../tools/screenshots.sh   # スクリーンショットを撮り直す（Node.js と Google Chrome が必要。約70秒）
```

## 注意

- `node_modules/` は 100MB 近くあり Dropbox の同期を重くする。使い終わったら消してよい（`npm install` で戻る）
- `pod install` は UTF-8 の端末で実行する（`LANG=en_US.UTF-8` を付けると確実）
- 本体を直したら **必ず `npm run sync`**。同梱されるのは `ios/App/App/public/` の中身で、`../index.html` を直しただけでは反映されない
- オンラインの対局（みんなで→オンライン）は通信する。プライバシーの説明は `../support.html#privacy`
