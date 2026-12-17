#!/usr/bin/env node
/*
 * App Store 用スクリーンショットと、紹介ページ（about/）の画像（tools/screenshots.sh から呼ばれる）
 *   node tools/screenshots.js store [出力先]   横向き3サイズ × 5場面の PNG（既定 ios-app/screenshots）
 *   node tools/screenshots.js about [出力先]   紹介ページの画面写真 7枚（1400×646 の JPEG）と、共有用の画像 og.jpg（既定 about/img）
 *   環境変数 ONLY=文字 を付けると、ファイル名にその文字を含むものだけ撮る（例: ONLY=table）
 *   puppeteer-core で手元の Google Chrome を動かし、index.html?shot=<場面>&demo=1&t3=1 を撮る。
 *   自動操作のブラウザでは立体の卓が既定で切れているので、t3=1 で出す。立体になっていなければ、撮らずに止まる。
 *   ページは、撮っている間だけ立てる手元のサーバー（127.0.0.1 の空いている番号）から開く。
 *   file:// で開くと、立体の卓の床の写真（art/s-table.webp）が出ない（ブラウザが、立体の絵に貼る画像を別の場所の物として断るため）。
 *   写真（art/*.webp）が1枚でも読めていなければ、撮らずに止まる。
 */
const path = require('path'), fs = require('fs'), os = require('os'), http = require('http'), { execFileSync } = require('child_process');
const puppeteer = require('puppeteer-core');
const ROOT = path.resolve(__dirname, '..');
const KIND = process.argv[2] === 'about' ? 'about' : 'store';
const OUT = process.argv[3] || path.join(ROOT, KIND === 'about' ? 'about/img' : 'ios-app/screenshots');
const ONLY = process.env.ONLY || '';
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const WAIT = { title: 2000, home: 2500, table: 4000, result: 7500, story: 3500, records: 2500, wait: 4000, rank: 4500, dojo: 3000 };   // 場面ごとの待ち時間（ms）。result は、カットインと点数の演出が終わるまで
const ON_TABLE = ['table', 'result', 'wait', 'rank'];   // 立体の卓が写る場面

const jobs = [];
if (KIND === 'store') {
  for (const [name, w, h] of [['6.7inch', 932, 430], ['6.5inch', 896, 414], ['5.5inch', 736, 414]])   // pt（倍率3で実機の画素数）
    for (const scene of ['home', 'table', 'result', 'story', 'records']) jobs.push({ file: `${name}_${scene}.png`, scene, w, h });
} else {
  for (const [name, scene] of [['home', 'home'], ['table', 'wait'], ['result', 'result'], ['story', 'story'], ['dojo', 'dojo'], ['rank', 'rank'], ['records', 'records']])
    jobs.push({ file: `${name}.jpg`, scene, w: 932, h: 430, size: [1400, 646] });
  jobs.push({ file: 'og.jpg', scene: 'title', w: 600, h: 315, size: [1200, 630], prep: ogPrep });
}

/* 共有用の画像：右に店の表の写真（タイトルの写真の、看板から足元まで）、左の無地の面に見出し。ページの中で動く */
function ogPrep() {
  const t = document.getElementById('title'), L = 43;   // L：左の面の幅（%）
  t.querySelectorAll('.tap,.ver,.rain').forEach(e => e.remove());
  t.querySelector('.art').style.inset = `0 0 0 ${L}%`;
  t.querySelector('.art img').style.objectPosition = '50% 50%';
  const d = document.createElement('div');
  d.style.cssText = `position:absolute;left:0;top:0;bottom:0;width:${L}%;background:#121a16;display:flex;flex-direction:column;justify-content:center;padding-left:30px;color:#f1e6c9;font-family:var(--f-mincho);font-weight:800;font-size:31px;line-height:1.5;letter-spacing:.03em;white-space:nowrap;text-align:left`;
  d.innerHTML = '<div>物語で覚える、<br>4人打ち麻雀。</div><div style="font:400 11.5px/1.6 var(--f-ui);letter-spacing:.02em;margin-top:12px;color:#c9c7ba">無料。登録なし。ブラウザで打てます。</div>';
  t.appendChild(d);
}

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
let URL = '';

const sleep = ms => new Promise(r => setTimeout(r, ms));
const launch = () => puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--mute-audio', '--no-first-run', '--use-angle=metal'] });   // 立体の卓は GPU（Metal）で描く
async function shoot(browser, j, tmp) {
  const ctx = await browser.createBrowserContext();   // 1枚ごとに空の保存領域（demo=1 の見本データはここにだけ書かれる）
  try {
    const page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    page.on('response', r => { if (r.status() >= 400) errs.push('読めないファイル ' + r.url().replace(/^.*?\/\/[^/]+\//, '')); });
    await page.setViewport({ width: j.w, height: j.h, deviceScaleFactor: 3 });
    await page.goto(`${URL}?shot=${j.scene}&demo=1&t3=1`, { waitUntil: 'load', timeout: 30000 });
    if (j.prep) await page.evaluate(j.prep);
    await sleep(WAIT[j.scene]);
    await page.waitForFunction(() => [...document.images].every(i => i.complete), { timeout: 15000 });   // 写真の読み込みが終わるまで待つ
    const bad = await page.evaluate(() => [...document.images].filter(i => i.getAttribute('src') && !i.naturalWidth).map(i => i.getAttribute('src')));
    if (bad.length) throw new Error('写真が読めていません: ' + bad[0]);
    if (ON_TABLE.includes(j.scene) && !(await page.evaluate('T3D.on'))) throw new Error('立体の卓が出ていません');
    if (errs.length) throw new Error('画面のエラー: ' + errs[0]);
    const out = path.join(OUT, j.file);
    if (!j.size) return await page.screenshot({ path: out });
    const png = path.join(tmp, j.file + '.png');   // 大きく撮ってから縮める
    await page.screenshot({ path: png });
    execFileSync('sips', ['-z', String(j.size[1]), String(j.size[0]), '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', png, '--out', out], { stdio: 'ignore' });
  } finally { await ctx.close().catch(() => {}); }
}
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'sui-shots-'));
  const sv = await serve(); URL = `http://127.0.0.1:${sv.address().port}/index.html`;
  let browser = await launch();
  try {
    for (const j of jobs.filter(j => j.file.includes(ONLY))) {
      try { await shoot(browser, j, tmp); }
      catch (e) {   // ブラウザごと落ちることがあるので、開き直して1回だけやり直す
        console.log(`  ${j.file} をやり直します（${e.message}）`);
        await browser.close().catch(() => {}); browser = await launch(); await shoot(browser, j, tmp);
      }
      console.log('  ' + path.join(OUT, j.file));
    }
  } finally { await browser.close().catch(() => {}); sv.close(); fs.rmSync(tmp, { recursive: true, force: true }); }
})().catch(e => { console.error(e); process.exit(1); });
