#!/usr/bin/env node
/*
 * 1枚だけ撮る小道具（画面の直しの確かめ用。使い方は tools/SHOT.md。puppeteer-core は NODE_PATH で渡す）
 *   node tools/shot.js --out <保存先.png> [--q "shot=table&demo=1&t3=1"] [--size 932x430] [--scale 2]
 *        [--wait 4000] [--prep unlock] [--autovn] [--js "<ページで動かす式>" | --js @場面.js] [--after 2500]
 *        [--until "<真になるまで待つ式>"] [--state "<記録したい式>"] [--gl metal|swiftshader] [--full] [--page index.html]
 *   - tools/ の1つ上（アプリのフォルダ）を 127.0.0.1 の空いている番号で配る（file:// だと立体の卓に貼る画像が断られるため。screenshots.js と同じ）
 *   - 音を消した headless の Chrome。プロファイルはこの実行だけの物（終わったら消す）。止めるのは自分が起動した Chrome だけ
 *   - コンソールのエラー・警告（とくに THREE.WebGLProgram）とページの例外を標準出力に出す。立体の卓なら、シェーダーのつながり（LINK_STATUS）も見る
 *   - 終了コード 0=撮れた・エラーなし / 1=撮れなかった / 3=撮れたが、描画のエラー（WebGL）かページの例外があった
 */
const path = require('path'), fs = require('fs'), os = require('os'), http = require('http');
const puppeteer = require('puppeteer-core');
const ROOT = path.resolve(__dirname, '..');
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const MIME = { html: 'text/html; charset=utf-8', js: 'text/javascript', json: 'application/json', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', svg: 'image/svg+xml', css: 'text/css', mp3: 'audio/mpeg', m4a: 'audio/mp4', woff2: 'font/woff2' };
const sleep = ms => new Promise(r => setTimeout(r, ms));

// 引数
const A = { q: '', size: '932x430', scale: '2', wait: '3000', after: '2500', gl: 'metal', page: 'index.html', untilMs: '20000' };
const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i++) {
  const k = argv[i];
  if (!k.startsWith('--')) { console.error('引数が読めない:', k); process.exit(1); }
  const name = k.slice(2).replace(/-(\w)/g, (_, c) => c.toUpperCase());
  if (['autovn', 'full', 'help'].includes(name)) A[name] = true; else A[name] = argv[++i];
}
if (A.help || !A.out) { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 12).join('\n')); process.exit(A.help ? 0 : 1); }
const readCode = v => v == null ? '' : (v.startsWith('@') ? fs.readFileSync(path.resolve(v.slice(1)), 'utf8') : v);
const [W, H] = A.size.split('x').map(Number);
const OUT = path.resolve(A.out);

/* --prep unlock：物語を最後まで開け、最初の数回だけ出る案内と実績の札を出さない（どの場面からでも始められるように）。タイトルの画面も外す */
const PREP = {
  unlock: `document.getElementById('title').classList.remove('on');lsSet('mjHelpSeen','1');lsSet('mjTour','1');lsSet('mjSeenVer',APP_VER);lsSet('mjSkipHint','2');lsSet('mjYakuHint','4');
 if(!HERO.origin){HERO=Object.assign(blankHero(),{name:'ソラ',origin:'student',route:'protect',skills:['peek','yomi']});saveHero();}
 lsSet('mjZero',String(ZERO.length));lsSet('mjStory',String(STORY.length));lsSet('mjStage',String((typeof STAGE_LABELS!=='undefined'?STAGE_LABELS.length:40)));
 try{ACHV={};ACH.forEach(a=>{ACHV[a.id]=Date.now()-86400000*3;});lsSet('mjAch',JSON.stringify(ACHV));}catch(e){}   // 実績は全部解除済みに（撮影中に「実績解除」の札を出さない）`,
};
/* --autovn：会話（#vn）を自動で送り、選択肢は最初の物を押す（戦の前の会話を飛ばして卓まで行く） */
const AUTOVN = `window.__vnT=setInterval(()=>{try{const vn=document.getElementById('vn');if(vn&&!vn.hidden){const ch=document.querySelector('#vnChoices button');if(ch)ch.click();else vnAdvance();}}catch(e){}},120);`;
/* 撮った時の様子（立体の卓か・闇か・描く回数など）。シェーダーのつながりも見る */
const STATE = `(()=>{const o={};try{const T=typeof T3D!=='undefined'?T3D:null;o.t3=!!(T&&T.on);if(T){o.t3failed=!!T.failed;o.gmode=T.gmode;
  if(T.R){const i=T.R.info;o.render={calls:i.render.calls,tri:i.render.triangles,geo:i.memory.geometries,tex:i.memory.textures,programs:(i.programs||[]).length};
    try{const gl=T.R.getContext();o.badPrograms=(i.programs||[]).filter(p=>p.program&&!gl.getProgramParameter(p.program,gl.LINK_STATUS)).map(p=>p.name||p.id);}catch(e){o.badPrograms='?'+e.message;}}}}catch(e){o.stateErr=e.message;}
  try{o.mode=typeof MODE!=='undefined'?MODE:null;o.stage=typeof G!=='undefined'&&G?G.stage:null;o.dark=typeof G!=='undefined'&&G?!!G.dark:null;o.tutorial=typeof G!=='undefined'&&G?!!G.tutorial:null;
    o.vn=!document.getElementById('vn').hidden;o.coach=!document.getElementById('coach').hidden;o.overlay=document.getElementById('overlay').style.display;}catch(e){}
  return o;})()`;

(async () => {
  // アプリのフォルダを配る手元のサーバー（撮る間だけ）
  const sv = http.createServer((q, r) => {
    const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
    if (!f.startsWith(ROOT + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': MIME[path.extname(f).slice(1)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); fs.createReadStream(f).pipe(r);
  });
  await new Promise(ok => sv.listen(0, '127.0.0.1', ok));
  const url = `http://127.0.0.1:${sv.address().port}/${A.page}${A.q ? '?' + A.q.replace(/^\?/, '') : ''}`;
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'sui-shot-prof-'));
  const glArgs = A.gl === 'swiftshader' ? ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] : ['--use-angle=metal'];
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, userDataDir: prof,
    args: ['--mute-audio', '--no-first-run', ...glArgs, '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
  console.log('chrome pid', browser.process().pid, ' url', url);
  const logs = [], errs = []; let glErr = 0, code = 0;
  try {
    const page = await browser.newPage();
    page.on('console', async m => { let t = m.text(); const ty = m.type();
      if (/JSHandle@/.test(t)) { try { t = (await Promise.all(m.args().map(a => a.evaluate(v => v instanceof Error ? v.name + ': ' + v.message : String(v))))).join(' '); } catch (e) {} }
      if (/WebGLProgram|WebGLShader|Shader Error/.test(t)) { glErr++; logs.push(`[描画のエラー ${ty}] ${t.slice(0, 600)}`); }   // シェーダーの失敗（例外にならず、平面にも戻らない）
      else if (/THREE\.|GL_INVALID|WebGL:/.test(t)) logs.push(`[描画の注意 ${ty}] ${t.slice(0, 300)}`);
      else if (ty === 'error' || ty === 'warn' || ty === 'warning') { if (!/GPU stall due to ReadPixels|AudioContext was not allowed/.test(t)) logs.push(`[console.${ty}] ${t.slice(0, 300)}`); } });
    page.on('pageerror', e => errs.push(e.message.split('\n')[0].slice(0, 300)));
    page.on('dialog', d => { logs.push('[dialog（取り消した）] ' + d.message().slice(0, 80)); d.dismiss().catch(() => {}); });
    await page.setViewport({ width: W, height: H, deviceScaleFactor: +A.scale });
    await page.goto(url, { waitUntil: 'load', timeout: 30000 });
    await sleep(+A.wait);
    if (A.prep) for (const p of A.prep.split(',')) { if (!PREP[p]) throw new Error('--prep に無い名前: ' + p); await page.evaluate(PREP[p]); }
    if (A.autovn) await page.evaluate(AUTOVN);
    const js = readCode(A.js);
    if (js) { try { await page.evaluate(js); } catch (e) { errs.push('--js: ' + e.message.split('\n')[0]); } await sleep(+A.after); }
    if (A.until) { const t0 = Date.now(); let ok = false;
      while (Date.now() - t0 < +A.untilMs) { try { ok = !!(await page.evaluate(A.until)); } catch (e) {} if (ok) break; await sleep(300); }
      console.log(ok ? `until：${Math.round((Date.now() - t0) / 100) / 10}秒で真になった` : `until：${A.untilMs}ms で真にならなかった（そのまま撮る）`); }
    fs.mkdirSync(path.dirname(OUT), { recursive: true });
    await page.screenshot({ path: OUT, fullPage: !!A.full });
    const st = await page.evaluate(STATE);
    if (A.state) { try { st.extra = await page.evaluate(A.state); } catch (e) { st.extra = 'ERR ' + e.message; } }
    if (Array.isArray(st.badPrograms) && st.badPrograms.length) glErr++;
    console.log('saved', OUT);
    console.log('state', JSON.stringify(st));
  } catch (e) { console.log('撮れなかった:', e.message.split('\n')[0]); code = 1; }
  finally {
    logs.forEach(l => console.log(l)); errs.forEach(e => console.log('[pageerror] ' + e));
    console.log(`描画のエラー ${glErr}件 / ページの例外 ${errs.length}件`);
    await browser.close().catch(() => {}); sv.close();
    try { fs.rmSync(prof, { recursive: true, force: true }); } catch (e) {}
  }
  process.exit(code || (glErr || errs.length ? 3 : 0));
})().catch(e => { console.error(e); process.exit(1); });
