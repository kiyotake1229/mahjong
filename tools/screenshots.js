#!/usr/bin/env node
/*
 * App Store 用スクリーンショットと、紹介ページ（about/）の画像（tools/screenshots.sh から呼ばれる）
 *   node tools/screenshots.js store [出力先]   横向き3サイズ × 5場面の PNG（既定 ios-app/screenshots）
 *   node tools/screenshots.js about [出力先]   紹介ページの画面写真 7枚（1400×646 の JPEG）と、共有用の画像 og.jpg（既定 about/img）
 *   環境変数 ONLY=文字 を付けると、ファイル名にその文字を含むものだけ撮る（例: ONLY=table）
 *   puppeteer-core で手元の Google Chrome を動かし、index.html?shot=<場面>&demo=1&t3=1 を撮る。
 *   自動操作のブラウザでは立体の卓が既定で切れているので、t3=1 で出す。立体になっていなければ、撮らずに止まる。
 */
const path = require('path'), fs = require('fs'), os = require('os'), { execFileSync } = require('child_process');
const puppeteer = require('puppeteer-core');
const ROOT = path.resolve(__dirname, '..');
const KIND = process.argv[2] === 'about' ? 'about' : 'store';
const OUT = process.argv[3] || path.join(ROOT, KIND === 'about' ? 'about/img' : 'ios-app/screenshots');
const ONLY = process.env.ONLY || '';
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const URL = 'file://' + path.join(ROOT, 'index.html');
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

/* 共有用の画像：タイトルの絵（雨の夜の店の表）を右に寄せ、左に見出しを置く。ページの中で動く */
function ogPrep() {
  const svg = document.querySelector('#title .art svg'), h = 442, w = h * innerWidth / innerHeight;
  svg.setAttribute('viewBox', [400 - w * .745, 44, w, h].join(' '));
  document.querySelectorAll('#title .tap,#title .ver').forEach(e => e.remove());
  const d = document.createElement('div');
  d.style.cssText = 'position:absolute;left:36px;top:50%;transform:translateY(-50%);z-index:5;color:#f1e6c9;font-family:var(--f-mincho);font-weight:800;font-size:36px;line-height:1.5;letter-spacing:.03em;white-space:nowrap;text-align:left';
  d.innerHTML = '物語で覚える、<br>4人打ち麻雀。<div style="font:400 14px/1.6 var(--f-ui);letter-spacing:.02em;margin-top:12px;color:#c9c7ba">無料。登録なし。ブラウザで打てます。</div>';
  document.getElementById('title').appendChild(d);
  const t = d.getBoundingClientRect();   // 文字のうしろに来る窓の灯りは消す（字が読みにくくなるため）
  svg.querySelectorAll('rect').forEach(e => { const r = e.getBoundingClientRect(); if (r.width < 30 && r.height < 30 && r.left < t.right && r.right > t.left && r.top < t.bottom && r.bottom > t.top) e.remove(); });
}

const sleep = ms => new Promise(r => setTimeout(r, ms));
const launch = () => puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--mute-audio', '--no-first-run', '--use-angle=metal'] });   // 立体の卓は GPU（Metal）で描く
async function shoot(browser, j, tmp) {
  const ctx = await browser.createBrowserContext();   // 1枚ごとに空の保存領域（demo=1 の見本データはここにだけ書かれる）
  try {
    const page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    await page.setViewport({ width: j.w, height: j.h, deviceScaleFactor: 3 });
    await page.goto(`${URL}?shot=${j.scene}&demo=1&t3=1`, { waitUntil: 'load', timeout: 30000 });
    if (j.prep) await page.evaluate(j.prep);
    await sleep(WAIT[j.scene]);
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
  } finally { await browser.close().catch(() => {}); fs.rmSync(tmp, { recursive: true, force: true }); }
})().catch(e => { console.error(e); process.exit(1); });
