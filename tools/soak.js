#!/usr/bin/env node
/*
 * 連続対局の耐久テスト
 *   node tools/soak.js [分] [同時に回す卓の数]   （既定 5分・4卓。puppeteer-core は tools/screenshots.sh と同じ場所 ~/.cache/sui-shots に入っている前提）
 *   手元の Google Chrome を裏で動かし、自由対局を自分の席も自動で打って何局も回す（リーチ・ポン・チーも混ぜる）。
 *   例外、局ごとの不変条件（牌の総数136枚・点数の合計＋供託＝100000）、60秒以上進まない停滞を報告する。
 *   T3=1 を付けると立体の卓（three.js）で回す：T3=1 node tools/soak.js 2 2（付けなければ平面の卓。自動テストのブラウザでは立体の卓は既定で切れている）
 *   VOICE=1 を付けると、設定の「声（試し）」を ON にして回す（声は file:// では読めないので、回す間だけ 127.0.0.1 に小さいサーバーを立てる。番号は PORT、既定 8971）。鳴らした声の数も出す
 *   終了コード: 0=問題なし / 1=例外・不変条件の崩れ・停滞あり（T3=1 の時は、立体の卓になっていない場合も 1）
 */
const path = require('path');
const puppeteer = require('puppeteer-core');
const MIN = +(process.argv[2] || 5), N = +(process.argv[3] || 4);
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
let GLERR = 0, GLNOTE = 0;   // シェーダーの失敗（THREE.WebGLProgram など）の数と、それ以外の描画の注意の数（コンソール）
const T3 = !!process.env.T3;   // 立体の卓で回す（?t3=1。GPU の無い裏のブラウザなので、ソフトウェア描画の WebGL を使う）
const VO = !!process.env.VOICE, PORT = +(process.env.PORT || 8971), ROOT = path.resolve(__dirname, '..');
if (VO) require('http').createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); require('fs').readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.m4a': 'audio/mp4' }[path.extname(f)] || 'application/octet-stream' }); r.end(e ? '' : b); }); }).listen(PORT, '127.0.0.1');
const URL = (VO ? `http://127.0.0.1:${PORT}/index.html` : 'file://' + path.join(ROOT, 'index.html')) + (T3 ? '?t3=1&t=soak' : '?t=soak');

// ページの中で動かす準備（自分の席の自動打ち、確認の自動応答、結果画面の自動送り、不変条件の検査）
const SETUP = `
localStorage.removeItem('mjSaveGame'); lsSet('mjHelpSeen','1');
SPEED='fast'; SPEEDS.fast={draw:30,react:30,call:40,think:[15,30]}; think=()=>20;
window.__soak={hands:0,games:0,errors:[],invariant:[],riichi:0,calls:0,aborts:0,nagashi:0,t0:Date.now()};
window.onerror=(m,src,l)=>{__soak.errors.push(String(m)+' @'+l);};
window.addEventListener('unhandledrejection',e=>{__soak.errors.push('rej '+(e.reason&&e.reason.message||e.reason));});
humanTurn=function(){const pid=VIEW,p=G.players[pid];if(!G||G.over||G.turn!==pid||G.phase!=='discard')return;
  if(p.drawn>=0&&isAgari(p.hand,p.melds.length)){const ev=evaluate(p.hand,p.melds,buildCtx(pid,true,p.drawn));if(ev)return win(pid,pid,true,p.drawn);}
  if(!p.riichi&&p.melds.every(m=>m.concealed)&&p.score>=1000&&G.wall.length>=4&&shanten(p.hand,p.melds.length)===0&&Math.random()<.7){const idx=chooseTenpaiDiscard(p);if(idx>=0){p.pendingRiichi=true;__soak.riichi++;return humanDiscard(idx,true);}}
  if(p.riichi){const i=p.hand.indexOf(p.drawn);return humanDiscard(i>=0?i:0,true);}
  if(!p.riichi&&G.wall.length>0){const ks=kanOptions(p);if(ks.length&&Math.random()<.5)return doKan(pid,ks[0].tile,ks[0].kind);}
  humanDiscard(chooseBestDiscard(p),true);};
askDecision=function(pid,req,cb){setTimeout(()=>{if(req.kind==='ron')return cb({a:'ron'});if(req.kind==='pon'&&Math.random()<.5){__soak.calls++;return cb({a:req.canKan&&Math.random()<.3?'kan':'pon'});}if(req.kind==='chi'&&Math.random()<.3){__soak.calls++;return cb({a:'chi',k:0});}cb({a:'pass'});},20);};
const chk=()=>{try{const tiles=G.players.reduce((a,p)=>a+p.hand.length+p.melds.reduce((b,m)=>b+(m.k||3),0)+p.discards.length,0)+G.wall.length+G.dead.length;const claimed=G.players.reduce((a,p)=>a+p.discards.filter(d=>typeof d==='object'&&d.claimed).length,0);const total=tiles-claimed;const sum=G.players.reduce((a,p)=>a+p.score,0)+(G.riichiSticks||0)*1000;if(total!==136)__soak.invariant.push('tiles '+total+' hand#'+__soak.hands);if(sum!==100000)__soak.invariant.push('score '+sum+' hand#'+__soak.hands);if(G.abort)__soak.aborts++;}catch(e){__soak.errors.push('chk '+e.message);}};
const _ec=endCheck;endCheck=function(){chk();return _ec.apply(null,arguments);};
const _sr=showResult;showResult=function(){_sr.apply(null,arguments);__soak.hands++;setTimeout(()=>{const b=document.getElementById('nextBtn');if(b&&document.getElementById('overlay').style.display==='flex'){b.classList.remove('hidden');b.click();}},250);};
const _sd=showDraw;showDraw=function(t,nag){_sd.apply(null,arguments);__soak.hands++;if(nag&&nag.some(Boolean))__soak.nagashi++;setTimeout(()=>{const b=document.getElementById('nextBtn');if(b)b.click();},250);};
const _sf=showFinal;showFinal=function(){__soak.games++;_sf.apply(null,arguments);setTimeout(()=>{const b=document.getElementById('nextBtn');if(b)b.click();},250);};
showHome();startFreeGame();
`;
const STATE = `({t3:(typeof T3D!=='undefined'&&T3D.on)?1:0,hands:__soak.hands,games:__soak.games,errors:__soak.errors,inv:__soak.invariant,riichi:__soak.riichi,calls:__soak.calls,aborts:__soak.aborts,nagashi:__soak.nagashi,round:document.getElementById('roundName').textContent,turn:G&&G.turn,phase:G&&G.phase,wall:G&&G.wall.length,over:G&&G.over,overlay:document.getElementById('overlay').style.display})`;

(async () => {
  const launch = () => puppeteer.launch({ executablePath: CHROME, headless: 'shell',
    args: ['--mute-audio', '--no-first-run', ...(VO ? ['--autoplay-policy=no-user-gesture-required'] : []), ...(T3 ? ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] : ['--disable-gpu']), '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
  let browser = await launch();
  const pages = [];
  const tot = { hands: 0, games: 0, riichi: 0, calls: 0, aborts: 0, nagashi: 0, errors: 0, inv: 0 };
  const add = f => { tot.hands += f.hands; tot.games += f.games; tot.riichi += f.riichi; tot.calls += f.calls; tot.aborts += f.aborts; tot.nagashi += f.nagashi; tot.errors += f.errors.length; tot.inv += f.inv.length; };
  let restarts = 0;
  async function open(i) {   // 卓ごとに別の保存領域（記録が混ざらない）
    const ctx = await browser.createBrowserContext();
    const page = await ctx.newPage();
    await page.setViewport({ width: 932, height: 430, deviceScaleFactor: 1 });
    page.on('pageerror', e => console.log(`卓${i + 1} pageerror:`, e.message));
    page.on('console', async m => { let t = m.text(); if (!/THREE\.WebGL|WebGLProgram|WebGLShader|Shader Error|GL_INVALID/.test(t)) return;
      if (/JSHandle@/.test(t)) { try { t = (await Promise.all(m.args().map(a => a.evaluate(v => v instanceof Error ? v.name + ': ' + v.message : String(v))))).join(' '); } catch (e) {} }
      if (/WebGLProgram|WebGLShader|Shader Error/.test(t)) { GLERR++; if (GLERR <= 3) console.log(`卓${i + 1} 描画のエラー（console.${m.type()}）:`, t.slice(0, 300)); }   // シェーダーの失敗は例外にならないので、コンソールで見る（これは不合格にする）
      else { GLNOTE++; if (GLNOTE <= 3) console.log(`卓${i + 1} 描画の注意（console.${m.type()}。不合格にはしない）:`, t.slice(0, 300)); } });   // file:// では床の写真が貼れず THREE.WebGLState の SecurityError と glGenerateMipmap の警告が出る（127.0.0.1 から開けば出ない）
    page.on('dialog', async d => { console.log(`卓${i + 1} dialog（キャンセル扱い）:`, d.message().slice(0, 60)); try { await d.dismiss(); } catch (e) {} });
    await page.goto(URL + i, { waitUntil: 'load', timeout: 30000 });
    if (VO) await page.evaluate(`VOICE.on=true;SOUND_ON=true;window.__vo=0;{const p=AudioBufferSourceNode.prototype,s=p.start;p.start=function(){Promise.all(Object.values(VOICE.buf)).then(L=>{if(L.includes(this.buffer))__vo++;});return s.apply(this,arguments);};}`);
    await page.evaluate(SETUP);
    return { page, ctx, sig: '', sigAt: Date.now(), lastHands: -1, last: null };
  }
  for (let i = 0; i < N; i++) pages.push(await open(i));
  const t0 = Date.now();
  let bad = false;
  outer: while (Date.now() - t0 < MIN * 60000) {
    await new Promise(r => setTimeout(r, 5000));
    for (let i = 0; i < pages.length; i++) {
      const P = pages[i];
      let s;
      try { s = await P.page.evaluate(STATE); P.last = s; }
      catch (e) {   // Chrome 側でページが外れた（画面が消えている時などに起きる）。そこまでの数を足して、卓を開き直す
        if (!/detached|Target closed|Session closed|Connection closed/i.test(e.message)) throw e;
        restarts++;
        if (!browser.isConnected()) {   // Chrome ごと落ちた：全部の卓の数を足して、立ち上げ直す
          console.log('再起動（ブラウザが落ちた）');
          pages.forEach(Q => { if (Q.last) add(Q.last); });
          try { await browser.close(); } catch (e2) {}
          browser = await launch();
          for (let k = 0; k < pages.length; k++) pages[k] = await open(k);
          break;
        }
        console.log(`卓${i + 1} 再起動（ブラウザ側でページが外れた）`);
        if (P.last) add(P.last);
        try { await P.ctx.close(); } catch (e2) {}
        pages[i] = await open(i); continue;
      }
      const now = `${s.round}|${s.turn}|${s.phase}|${s.wall}|${s.hands}|${s.overlay}`;
      if (now !== P.sig) { P.sig = now; P.sigAt = Date.now(); }
      if (s.hands !== P.lastHands) { P.lastHands = s.hands;
        console.log(`${Math.round((Date.now() - t0) / 1000)}s 卓${i + 1}  局 ${s.hands}  半荘 ${s.games}  リーチ ${s.riichi}  鳴き ${s.calls}  途中流局 ${s.aborts}  流し満貫 ${s.nagashi}  例外 ${s.errors.length}  不変条件 ${s.inv.length}`); }
      if (T3 && !s.t3 && s.hands > 0) { console.log(`卓${i + 1} 立体の卓になっていません（WebGL か three.js の読み込みを確認）`); bad = true; break outer; }
      if (s.errors.length || s.inv.length) { console.log(`卓${i + 1} 問題:`, JSON.stringify({ errors: s.errors, inv: s.inv, state: now })); bad = true; break outer; }
      if (Date.now() - P.sigAt > 60000) { console.log(`卓${i + 1} 停滞（60秒以上進まない）:`, now); bad = true; break outer; }
    }
  }
  for (const P of pages) { let f; try { f = await P.page.evaluate(STATE); } catch (e) { f = P.last; } if (!f) continue; tot.hands += f.hands; tot.games += f.games; tot.riichi += f.riichi; tot.calls += f.calls; tot.aborts += f.aborts; tot.nagashi += f.nagashi; tot.errors += f.errors.length; tot.inv += f.inv.length; }
  console.log('結果（合計' + (T3 ? '・立体の卓' : '') + '）:', JSON.stringify(tot) + (restarts ? `（途中でページが外れて ${restarts} 回開き直した）` : ''));
  if (VO) for (let i = 0; i < pages.length; i++) try { console.log(`卓${i + 1} 鳴らした声: ` + await pages[i].page.evaluate('__vo+"（読んだファイル "+Object.keys(VOICE.buf).length+"）"')); } catch (e) {}
  console.log('描画のエラー（THREE.WebGLProgram など）: ' + GLERR + '件 / 描画の注意: ' + GLNOTE + '件');
  await browser.close();
  process.exit(bad || tot.errors || tot.inv || GLERR ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
