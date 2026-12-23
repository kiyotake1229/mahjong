#!/usr/bin/env node
/*
 * 紹介ページ（about/）の画面写真を撮り直す。1コマンドで about/img/ の8枚と、共有用の画像 og.jpg を作る（あわせて9枚。sw.js の ABOUT_IMG と同じ）
 *   NODE_PATH="$HOME/.cache/sui-shots/node_modules" node tools/about_shots.js [出力先]   （既定 about/img）
 *   環境変数 ONLY=文字  ファイル名にその文字を含むものだけ撮る（例: ONLY=table・ONLY=og）
 *   環境変数 GL=swiftshader  GPU が混んでいる時に、ソフトウェアで描く（遅いが見た目は同じ）
 *   環境変数 PORT=番号  撮る間だけ立てるサーバーの番号（既定は空いている番号）
 *
 * 撮る物（紹介ページが使う物だけ。index.html?shot=<場面>&demo=1&t3=1 を 932x430 の3倍で撮り、1400x646 の JPEG に縮める）
 *   home.jpg（場面 home：ホーム）・table.jpg（場面 wait：南4局のテンパイ。「特徴」の大きな1枚。ページの書き込み
 *   「オーラスの順位と条件」は右上の帯、「待ち・残り枚数・点数の見込み」は左下の札を指す。卓の画面の並びを変えたら about/index.html の .memo も見直す）・
 *   story.jpg（会話）・still.jpg（一枚絵）・dojo.jpg・rank.jpg・result.jpg・records.jpg
 *   og.jpg（1200x630）：左の無地の面（43%）に見出し、右にタイトルの店の表（index.html?shot=title。看板の字もアプリが重ねた物）。
 *   紹介ページの最初の画面と同じ組み方
 * 止まる時：絵（art/*.webp）や画面写真が1枚でも読めない／卓の場面で立体の卓が出ていない／ページの例外・シェーダーのエラー
 * 音は出さない（--mute-audio）。ブラウザは headless・この実行だけのプロファイル。止めるのは自分が起動した Chrome だけ
 * このフォルダ（tools/）の1つ上を配るので、リポジトリの tools/ に写しても同じように動く
 */
const path = require('path'), fs = require('fs'), os = require('os'), http = require('http'), { execFileSync } = require('child_process');
const puppeteer = require('puppeteer-core');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, 'about/img'));
const ONLY = process.env.ONLY || '';
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const GL = process.env.GL === 'swiftshader' ? ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] : ['--use-angle=metal'];
const WAIT = { title: 2500, home: 3000, table: 4500, result: 7500, story: 3500, still: 4500, records: 2500, wait: 4500, rank: 5000, dojo: 3500 };   // 場面ごとの待ち（ms）。result はカットインと点数の演出が終わるまで
const ON_TABLE = ['wait', 'result', 'rank', 'dojo'];   // 立体の卓が写る場面（稽古も立体の卓）
const JOBS = [['home', 'home'], ['table', 'wait'], ['story', 'story'], ['still', 'still'], ['dojo', 'dojo'], ['rank', 'rank'], ['result', 'result'], ['records', 'records']]
  .map(([file, scene]) => ({ file: file + '.jpg', scene }));

/* 共有用の画像（og.jpg）の元。左の無地の面に見出し、右にタイトルの店の表（先に撮った __og_title.png）。
   リポジトリの前の og.jpg（tools/screenshots.js の ogPrep。600x315 の3倍で、左 43% に見出し）と同じ組み方・同じ字の大きさ */
const OG_L = 43;   // 左の面の幅（%）
const OG_TITLE = { width: Math.round(600 * (100 - OG_L) / 100), height: 315 };   // 右の面の大きさ（pt）。この大きさでタイトルを撮る
const OG_HTML = `<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><link rel="icon" href="data:,"><style>
  html,body{margin:0;width:600px;height:315px;overflow:hidden;background:#121a16}
  .l{position:absolute;left:0;top:0;bottom:0;width:${OG_L}%;display:flex;flex-direction:column;justify-content:center;padding-left:30px;box-sizing:border-box;color:#f1e6c9;
    font:800 31px/1.5 "Hiragino Mincho ProN","Yu Mincho",YuMincho,serif;letter-spacing:.03em;white-space:nowrap}
  .l .sm{font:400 11.5px/1.6 "Hiragino Kaku Gothic ProN","Hiragino Sans",sans-serif;letter-spacing:.02em;margin-top:12px;color:#c9c7ba}
  .r{position:absolute;left:${OG_L}%;right:0;top:0;bottom:0;background:#0a0e15 url(/__og_title.png) 50% 50%/cover no-repeat}
</style></head><body><div class="l"><div>物語で覚える、<br>4人打ち麻雀。</div><div class="sm">無料。登録なし。ブラウザで打てます。</div></div><div class="r"></div></body></html>`;
/* タイトルを og の右の面として撮る前に：「タップしてはじめる」・版・動く雨を外す（絵に雨が描いてある）。看板の字（.sign-box）は残す */
function ogTitlePrep() { document.querySelectorAll('#title .tap,#title .ver,#title .rain').forEach(e => e.remove()); }

const MIME = { html: 'text/html; charset=utf-8', js: 'text/javascript', json: 'application/json', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', svg: 'image/svg+xml', css: 'text/css' };
function serve() {
  return new Promise(ok => {
    const sv = http.createServer((q, r) => {
      const u = decodeURIComponent(q.url.split('?')[0]);
      if (u === '/__og.html') { r.writeHead(200, { 'Content-Type': MIME.html, 'Cache-Control': 'no-store' }); return r.end(OG_HTML); }
      if (u === '/__og_title.png') { if (!OG_SRC || !fs.existsSync(OG_SRC)) { r.writeHead(404); return r.end(); }   // いま撮ったタイトル（右の面）
        r.writeHead(200, { 'Content-Type': MIME.png, 'Cache-Control': 'no-store' }); return fs.createReadStream(OG_SRC).pipe(r); }
      const f = path.join(ROOT, u);
      if (!f.startsWith(ROOT + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'Content-Type': MIME[path.extname(f).slice(1)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      fs.createReadStream(f).pipe(r);
    });
    sv.listen(+process.env.PORT || 0, '127.0.0.1', () => ok(sv));   // 番号は空いている物（PORT=番号 で決められる）
  });
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
let BASE = '', PROF = '', OG_SRC = '';
const launch = () => puppeteer.launch({ executablePath: CHROME, headless: true, userDataDir: fs.mkdtempSync(path.join(PROF, 'p-')), args: ['--mute-audio', '--no-first-run', ...GL] });

async function shoot(browser, j, tmp) {
  const ctx = await browser.createBrowserContext();   // 1枚ごとに空の保存領域（demo=1 の見本の記録はここにだけ書かれる）
  try {
    const page = await ctx.newPage(), errs = [];
    await page.evaluateOnNewDocument(() => { Date.prototype.getHours = () => 20; });   // ホームの店主のあいさつは時刻で替わるので、撮る時は夜8時に固定（「こんばんは。」）
    page.on('pageerror', e => errs.push(e.message.split('\n')[0]));
    page.on('console', m => { if (/WebGLProgram|WebGLShader/.test(m.text())) errs.push('描画のエラー ' + m.text().slice(0, 200)); });
    page.on('response', r => { if (r.status() >= 400) errs.push('読めないファイル ' + r.url().replace(/^.*?\/\/[^/]+\//, '')); });
    const og = j.file === 'og.jpg', ogt = j.file === '__og_title.png';
    await page.setViewport(og ? { width: 600, height: 315, deviceScaleFactor: 2 } : ogt ? { ...OG_TITLE, deviceScaleFactor: 4 } : { width: 932, height: 430, deviceScaleFactor: 3 });
    await page.goto(og ? `${BASE}/__og.html` : `${BASE}/index.html?shot=${j.scene}&demo=1&t3=1`, { waitUntil: 'load', timeout: 30000 });
    await sleep(og ? 500 : WAIT[j.scene]);
    if (ogt) { await page.evaluate(ogTitlePrep); await sleep(200); }
    await page.waitForFunction(() => [...document.images].every(i => i.complete), { timeout: 15000 });   // 絵の読み込みが終わるまで
    if (og && !(await page.evaluate(() => new Promise(ok => { const i = new Image(); i.onload = () => ok(i.naturalWidth > 0); i.onerror = () => ok(false); i.src = '/__og_title.png'; }))))
      throw new Error('og.jpg の元のタイトルが撮れていません');
    if (ogt && !(await page.evaluate("!!document.querySelector('#title.on .art img')"))) throw new Error('タイトルの画面が出ていません');
    const bad = await page.evaluate(() => [...document.images].filter(i => i.getAttribute('src') && !i.naturalWidth).map(i => i.getAttribute('src')));
    if (bad.length) throw new Error('絵が読めていません: ' + bad[0]);
    if (ON_TABLE.includes(j.scene) && !(await page.evaluate('typeof T3D!=="undefined"&&T3D.on'))) throw new Error('立体の卓が出ていません');
    if (errs.length) throw new Error('画面のエラー: ' + errs[0]);
    if (ogt) return await page.screenshot({ path: OG_SRC });
    const out = path.join(OUT, j.file);
    if (og) { const png = path.join(tmp, 'og.png'); await page.screenshot({ path: png });   // 2倍で撮って 1200x630 に
      return execFileSync('sips', ['-z', '630', '1200', '-s', 'format', 'jpeg', '-s', 'formatOptions', '84', png, '--out', out], { stdio: 'ignore' }); }
    const png = path.join(tmp, j.file + '.png');   // 大きく撮ってから縮める
    await page.screenshot({ path: png });
    execFileSync('sips', ['-z', '646', '1400', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', png, '--out', out], { stdio: 'ignore' });
  } finally { await ctx.close().catch(() => {}); }
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'sui-about-'));
  PROF = fs.mkdtempSync(path.join(os.tmpdir(), 'sui-about-prof-'));
  const sv = await serve(); BASE = `http://127.0.0.1:${sv.address().port}`;
  let browser = await launch();
  console.log('chrome pid', browser.process().pid);
  OG_SRC = path.join(tmp, '__og_title.png');
  const jobs = JOBS.filter(j => j.file.includes(ONLY));
  if (!ONLY || 'og.jpg'.includes(ONLY)) jobs.push({ file: '__og_title.png', scene: 'title' }, { file: 'og.jpg' });   // og はタイトルを撮ってから組む
  try {
    for (const j of jobs) {
      try { await shoot(browser, j, tmp); }
      catch (e) {   // ブラウザごと落ちる・時間切れになることがあるので、開き直して1回だけやり直す
        console.log(`  ${j.file} をやり直します（${e.message}）`);
        await browser.close().catch(() => {}); browser = await launch(); console.log('chrome pid', browser.process().pid);
        await shoot(browser, j, tmp);
      }
      if (j.file !== '__og_title.png') console.log('  ' + path.join(OUT, j.file));
    }
  } finally { await browser.close().catch(() => {}); sv.close(); fs.rmSync(tmp, { recursive: true, force: true }); fs.rmSync(PROF, { recursive: true, force: true }); }
})().catch(e => { console.error('止まりました:', e.message || e); process.exit(1); });
