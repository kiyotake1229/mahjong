#!/usr/bin/env node
/*
 * App Store 用の画面写真（tools/screenshots.sh から呼ばれる。直接動かしてもよい）
 *   NODE_PATH="$HOME/.cache/sui-shots/node_modules" node tools/screenshots.js [出力先]   （既定 ios-app/screenshots）
 *   環境変数 ONLY=文字  ファイル名にその文字を含むものだけ撮る（例: ONLY=table）
 *   環境変数 GL=swiftshader  GPU が混んでいる時に、ソフトウェアで描く（遅いが見た目は同じ）
 *
 * 撮る物：横向き3サイズ（6.7インチ 2796x1290／6.5インチ 2688x1242／5.5インチ 2208x1242）× 5場面（home・table・result・story・records）の PNG
 *   index.html?shot=<場面>&demo=1&t3=1 を、pt の大きさ × 3倍で撮る（場面は index.html の shotScene・shotDemo）
 * 紹介ページ（about/img/）の画面写真は tools/about_shots.js で撮る
 *
 * 止まる時：絵（art/*.webp）が1枚でも読めない／卓の場面で立体の卓が出ていない／ページの例外・描画（シェーダー）のエラー
 *   自動操作のブラウザでは立体の卓が既定で切れているので、t3=1 で出す
 *   ページは、撮っている間だけ立てる手元のサーバー（127.0.0.1 の空いている番号）から開く（file:// では立体の卓に貼る絵が読めない）
 * 音は出さない（--mute-audio）。ブラウザは headless・この実行だけのプロファイル。止めるのは自分が起動した Chrome だけ
 * このフォルダ（tools/）の1つ上を配るので、どこに置いても、その1つ上のアプリを撮る
 */
const path = require('path'), fs = require('fs'), os = require('os'), http = require('http');
const puppeteer = require('puppeteer-core');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, 'ios-app/screenshots'));
const ONLY = process.env.ONLY || '';
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const GL = process.env.GL === 'swiftshader' ? ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] : ['--use-angle=metal'];
const WAIT = { home: 2500, table: 4500, result: 7500, story: 3500, records: 2500 };   // 場面ごとの待ち（ms）。result は、カットインと点数の演出が終わるまで
const ON_TABLE = ['table', 'result'];   // 立体の卓が写る場面

const jobs = [];
for (const [name, w, h] of [['6.7inch', 932, 430], ['6.5inch', 896, 414], ['5.5inch', 736, 414]])   // pt（倍率3で実機の画素数）
  for (const scene of ['home', 'table', 'result', 'story', 'records']) jobs.push({ file: `${name}_${scene}.png`, scene, w, h });

/* 撮っている間だけ立てるサーバー。このフォルダの中のファイルだけを返す */
const MIME = { html: 'text/html; charset=utf-8', js: 'text/javascript', json: 'application/json', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', svg: 'image/svg+xml', css: 'text/css' };
function serve() {
  return new Promise(ok => {
    const sv = http.createServer((q, r) => {
      const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
      if (!f.startsWith(ROOT + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'Content-Type': MIME[path.extname(f).slice(1)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      fs.createReadStream(f).pipe(r);
    });
    sv.listen(0, '127.0.0.1', () => ok(sv));
  });
}
let URL = '', PROF = '';

const sleep = ms => new Promise(r => setTimeout(r, ms));
const launch = () => puppeteer.launch({ executablePath: CHROME, headless: true, userDataDir: fs.mkdtempSync(path.join(PROF, 'p-')), args: ['--mute-audio', '--no-first-run', ...GL] });
async function shoot(browser, j) {
  const ctx = await browser.createBrowserContext();   // 1枚ごとに空の保存領域（demo=1 の見本データはここにだけ書かれる）
  try {
    const page = await ctx.newPage(), errs = [];
    await page.evaluateOnNewDocument(() => { Date.prototype.getHours = () => 20; });   // ホームの店主のあいさつは時刻で替わるので、撮る時は夜8時に固定（「こんばんは。」）
    page.on('pageerror', e => errs.push(e.message));
    page.on('console', m => { if (/WebGLProgram|WebGLShader/.test(m.text())) errs.push('描画のエラー ' + m.text().slice(0, 200)); });
    page.on('response', r => { if (r.status() >= 400) errs.push('読めないファイル ' + r.url().replace(/^.*?\/\/[^/]+\//, '')); });
    await page.setViewport({ width: j.w, height: j.h, deviceScaleFactor: 3 });
    await page.goto(`${URL}?shot=${j.scene}&demo=1&t3=1`, { waitUntil: 'load', timeout: 30000 });
    await sleep(WAIT[j.scene]);
    await page.waitForFunction(() => [...document.images].every(i => i.complete), { timeout: 15000 });   // 絵の読み込みが終わるまで待つ
    const bad = await page.evaluate(() => [...document.images].filter(i => i.getAttribute('src') && !i.naturalWidth).map(i => i.getAttribute('src')));
    if (bad.length) throw new Error('絵が読めていません: ' + bad[0]);
    if (ON_TABLE.includes(j.scene) && !(await page.evaluate('T3D.on'))) throw new Error('立体の卓が出ていません');
    if (errs.length) throw new Error('画面のエラー: ' + errs[0]);
    await page.screenshot({ path: path.join(OUT, j.file) });
  } finally { await ctx.close().catch(() => {}); }
}
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  PROF = fs.mkdtempSync(path.join(os.tmpdir(), 'sui-shots-prof-'));
  const sv = await serve(); URL = `http://127.0.0.1:${sv.address().port}/index.html`;
  let browser = await launch();
  console.log('chrome pid', browser.process().pid);
  try {
    for (const j of jobs.filter(j => j.file.includes(ONLY))) {
      try { await shoot(browser, j); }
      catch (e) {   // ブラウザごと落ちることがあるので、開き直して1回だけやり直す
        console.log(`  ${j.file} をやり直します（${e.message}）`);
        await browser.close().catch(() => {}); browser = await launch(); console.log('chrome pid', browser.process().pid);
        await shoot(browser, j);
      }
      console.log('  ' + path.join(OUT, j.file));
    }
  } finally { await browser.close().catch(() => {}); sv.close(); fs.rmSync(PROF, { recursive: true, force: true }); }
})().catch(e => { console.error(e); process.exit(1); });
