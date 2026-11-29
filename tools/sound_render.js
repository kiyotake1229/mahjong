#!/usr/bin/env node
/*
 * 音を「鳴らさずに録音して」数字と絵で確かめる道具（docs #0053）
 *   NODE_PATH="$HOME/.cache/sui-shots/node_modules" caffeinate -dimsu node tools/sound_render.js tools/sound_jobs.json
 *   または  node tools/sound_render.js --name tick --run "SND.graph();SND.se.discard({pos:0,at:.2})" --dur 1
 *   （puppeteer-core は tools/screenshots.sh と同じ場所 ~/.cache/sui-shots に入っている前提）
 *
 * index.html を裏の Chrome で開き、OfflineAudioContext（録音だけする仕組み）に音を作らせて、波形を調べる。
 * スピーカーからは鳴らない（Chrome は --mute-audio で起動する）。
 *
 * 仕事（JSON）の形：
 *   { "name":"tick",                 出力ファイル名（<name>.wav / .json / .png）
 *     "dur":1.0,                     録音する長さ（秒）
 *     "sr":44100, "ch":2,            標本化周波数・チャンネル数（省略可）
 *     "bind":"SND.useCtx(ctx);SOUND_ON=true;SND.rng.seed(1);",   録音用の ctx を音の仕組みに渡す式（省略時はこれ）
 *     "seed":1,                      Math.random を種つきに差し替える（省略時 1。0 なら差し替えない）
 *     "run":"SND.graph();SND.se.discard({pos:0,at:.2})"   ctx に音を予約する式（await 可）。startRendering はこの道具が呼ぶ
 *   }
 *   配列で渡せば、1回の起動で順に録音する。tools/sound_jobs.json が、いつも確かめる 23 本。
 *
 * 出力先：~/.cache/sui-sound/（Dropbox の外。環境変数 SOUND_OUT で変えられる）
 *   <name>.wav（16bit）、<name>.json（最大・平均・帯域ごとの割合・立ち上がりの数・左右差・音割れ・作ったノード数など）、
 *   <name>.png（スペクトログラム：横=時間、縦=周波数（対数 40Hz〜20kHz）、明るさ=dB）
 * 別の index.html を調べるときは環境変数 APP_HTML にパスを入れる。Chrome が落ちたら1回だけ立ち上げ直す。
 */
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const puppeteer = require('puppeteer-core');
const LAB = path.resolve(__dirname, '..');   // アプリのフォルダ
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const APP = 'file://' + (process.env.APP_HTML ? path.resolve(process.env.APP_HTML) : path.join(LAB, 'index.html')) + '?t=render';
const OUT = process.env.SOUND_OUT || path.join(require('os').homedir(), '.cache', 'sui-sound');

function parseArgs() {
  const a = process.argv.slice(2), jobs = [];
  if (a[0] && !a[0].startsWith('--')) { for (const f of a) { const j = JSON.parse(fs.readFileSync(path.resolve(f), 'utf8')); jobs.push(...(Array.isArray(j) ? j : [j])); } return jobs; }
  const o = {}; for (let i = 0; i < a.length; i += 2) o[a[i].replace(/^--/, '')] = a[i + 1];
  if (!o.name || !o.run) { console.error('使い方: node tools/sound_render.js 仕事.json … ／ --name 名前 --run "式" [--dur 秒] [--src a.js,b.js] [--bind "式"] [--seed n]'); process.exit(2); }
  return [{ name: o.name, run: o.run, dur: +(o.dur || 1), src: o.src ? o.src.split(',') : [], bind: o.bind, seed: o.seed == null ? 1 : +o.seed, sr: +(o.sr || 44100), ch: +(o.ch || 2) }];
}

// ---------- 数字 ----------
function fft(re, im) { // 長さは2のべき
  const n = re.length; for (let i = 1, j = 0; i < n; i++) { let bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit; if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
  for (let len = 2; len <= n; len <<= 1) { const ang = -2 * Math.PI / len, wr = Math.cos(ang), wi = Math.sin(ang);
    for (let i = 0; i < n; i += len) { let cr = 1, ci = 0; for (let k = 0; k < len / 2; k++) { const a = i + k, b = a + len / 2;
      const xr = re[b] * cr - im[b] * ci, xi = re[b] * ci + im[b] * cr; re[b] = re[a] - xr; im[b] = im[a] - xi; re[a] += xr; im[a] += xi;
      const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t; } } }
}
const dB = x => x > 0 ? +(20 * Math.log10(x)).toFixed(2) : -120;
function stft(mono, sr, N, hop) {
  const win = new Float32Array(N); for (let i = 0; i < N; i++) win[i] = .5 - .5 * Math.cos(2 * Math.PI * i / (N - 1));
  const frames = []; for (let s = 0; s + N <= mono.length; s += hop) { const re = new Float32Array(N), im = new Float32Array(N); for (let i = 0; i < N; i++) re[i] = mono[s + i] * win[i]; fft(re, im);
    const mag = new Float32Array(N / 2); for (let k = 0; k < N / 2; k++) mag[k] = Math.hypot(re[k], im[k]) / (N / 4); frames.push(mag); }
  return frames;
}
function metrics(chs, sr) {
  const n = chs[0].length, mono = new Float32Array(n); let peak = 0, sum = 0, dc = 0, clip = 0;
  for (let i = 0; i < n; i++) { let v = 0; for (const c of chs) { const x = c[i]; v += x; const a = Math.abs(x); if (a > peak) peak = a; if (a >= .999) clip++; } v /= chs.length; mono[i] = v; sum += v * v; dc += v; }
  const rms = Math.sqrt(sum / n);
  // 音が出ている範囲（-60dB 以上）と、10ms ごとの大きさ
  const blk = Math.round(sr * .01), env = []; for (let s = 0; s + blk <= n; s += blk) { let e = 0; for (let i = 0; i < blk; i++) e += mono[s + i] * mono[s + i]; env.push(Math.sqrt(e / blk)); }
  const thr = Math.max(peak * .001, 1e-5); let first = -1, last = -1, silent = 0; env.forEach((e, i) => { if (e > thr) { if (first < 0) first = i; last = i; } else silent++; });
  // 立ち上がりの数（10ms の大きさが前の3倍以上、かつ最大の 5% 以上）
  const emax = Math.max(...env, 1e-9); let onsets = 0, lastOn = -99; for (let i = 1; i < env.length; i++) if (env[i] > emax * .05 && env[i] > env[i - 1] * 3 && i - lastOn > 2) { onsets++; lastOn = i; }
  // 音楽向けの立ち上がり（スペクトルの増え方。10ms ごと、周りの中央値より目立つ山。50ms 以上あける）。上の onsets は和音や持続音が重なると数えられない
  let onsets_flux = 0; { const N2 = 1024, hp = Math.round(sr * .01), fr = stft(mono, sr, N2, hp), fl = [0];
    for (let i = 1; i < fr.length; i++) { let a = 0; for (let k = 2; k < N2 / 2; k++) { const d = Math.log1p(1000 * fr[i][k]) - Math.log1p(1000 * fr[i - 1][k]); if (d > 0) a += d; } fl.push(a); }
    const gmax = Math.max(...fl, 1e-9); let lastF = -99;
    for (let i = 3; i < fl.length - 3; i++) { const w = fl.slice(Math.max(0, i - 15), i + 16).sort((x, y) => x - y), med = w[w.length >> 1];
      if (fl[i] >= Math.max(...fl.slice(i - 3, i + 4)) && fl[i] > 1.5 * med + .04 * gmax && i - lastF >= 5) { onsets_flux++; lastF = i; } } }
  // 帯域ごとのエネルギーと重心
  const N = 2048, frames = stft(mono, sr, N, 1024), bands = { sub: [20, 120], low: [120, 400], mid: [400, 2000], himid: [2000, 6000], high: [6000, 20000] }, be = {}, spec = new Float64Array(N / 2);
  for (const f of frames) for (let k = 0; k < N / 2; k++) spec[k] += f[k] * f[k];
  let tot = 0, cen = 0; for (let k = 1; k < N / 2; k++) { const hz = k * sr / N; tot += spec[k]; cen += spec[k] * hz; }
  for (const b in bands) { let e = 0; for (let k = 1; k < N / 2; k++) { const hz = k * sr / N; if (hz >= bands[b][0] && hz < bands[b][1]) e += spec[k]; } be[b] = tot > 0 ? +(100 * e / tot).toFixed(1) : 0; }
  // 目立つ山（上位8つ。前後より大きく、全体の最大の -30dB 以内）
  const peaks = []; const smax = Math.max(...spec); for (let k = 3; k < N / 2 - 3; k++) if (spec[k] > spec[k - 1] && spec[k] > spec[k + 1] && spec[k] > spec[k - 2] && spec[k] > spec[k + 2] && spec[k] > smax * 1e-3) peaks.push({ hz: Math.round(k * sr / N), db: +(10 * Math.log10(spec[k] / smax)).toFixed(1) });
  peaks.sort((a, b) => b.db - a.db);
  // 左右
  let lr = null; if (chs.length === 2) { let ll = 0, rr = 0, lrc = 0; for (let i = 0; i < n; i++) { ll += chs[0][i] ** 2; rr += chs[1][i] ** 2; lrc += chs[0][i] * chs[1][i]; }
    lr = { balance_db: +(10 * Math.log10((rr + 1e-12) / (ll + 1e-12))).toFixed(2), correlation: +(lrc / Math.sqrt(ll * rr + 1e-18)).toFixed(3) }; }
  // 短い時間の最大の大きさ（400ms の窓）
  const w = Math.round(sr * .4); let st = 0, acc = 0; for (let i = 0; i < n; i++) { acc += mono[i] * mono[i]; if (i >= w) acc -= mono[i - w] * mono[i - w]; if (i >= w - 1 && acc / w > st) st = acc / w; }
  return { peak: +peak.toFixed(4), peak_db: dB(peak), rms_db: dB(rms), crest_db: +(dB(peak) - dB(rms)).toFixed(1), shortterm_max_db: dB(Math.sqrt(st)), dc: +(dc / n).toFixed(5), clipped_samples: clip,
    start_ms: first < 0 ? null : first * 10, end_ms: last < 0 ? null : (last + 1) * 10, active_ms: first < 0 ? 0 : (last - first + 1) * 10, silent_pct: +(100 * silent / Math.max(1, env.length)).toFixed(1),
    onsets, onsets_flux, centroid_hz: tot > 0 ? Math.round(cen / tot) : 0, bands_pct: be, top_peaks: peaks.slice(0, 8), stereo: lr };
}

// ---------- 絵（PNG） ----------
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc32(buf) { let c = 0xffffffff; for (let i = 0; i < buf.length; i++) c = CRC[(c ^ buf[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
function png(w, h, rgb) {
  const raw = Buffer.alloc((w * 3 + 1) * h); for (let y = 0; y < h; y++) { raw[y * (w * 3 + 1)] = 0; rgb.copy(raw, y * (w * 3 + 1) + 1, y * w * 3, (y + 1) * w * 3); }
  const chunk = (type, data) => { const len = Buffer.alloc(4); len.writeUInt32BE(data.length); const td = Buffer.concat([Buffer.from(type), data]); const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(td)); return Buffer.concat([len, td, crc]); };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(raw, { level: 6 })), chunk('IEND', Buffer.alloc(0))]);
}
function spectrogramPng(mono, sr, file) {
  const N = mono.length < sr * 1.5 ? 1024 : 2048, hop = Math.max(64, Math.floor(mono.length / 1100)), frames = stft(mono, sr, N, hop);
  if (!frames.length) return; const H = 360, W = frames.length, fmin = 40, fmax = Math.min(20000, sr / 2), rgb = Buffer.alloc(W * H * 3);
  const col = v => { // 黒→紺→紫→橙→黄（0〜1）
    const s = [[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66], [245, 125, 21], [250, 193, 39], [252, 255, 164]], x = Math.max(0, Math.min(.9999, v)) * (s.length - 1), i = x | 0, f = x - i;
    return [0, 1, 2].map(c => Math.round(s[i][c] + (s[i + 1][c] - s[i][c]) * f)); };
  for (let x = 0; x < W; x++) for (let y = 0; y < H; y++) { const hz = fmin * Math.pow(fmax / fmin, 1 - y / (H - 1)), k = Math.min(N / 2 - 1, Math.max(1, Math.round(hz * N / sr)));
    const v = (20 * Math.log10(frames[x][k] + 1e-9) + 96) / 96, c = col(v), o = (y * W + x) * 3; rgb[o] = c[0]; rgb[o + 1] = c[1]; rgb[o + 2] = c[2]; }
  // 目盛り（100Hz・1kHz・10kHz に細い線）
  for (const hz of [100, 1000, 10000]) { const y = Math.round((1 - Math.log(hz / fmin) / Math.log(fmax / fmin)) * (H - 1)); if (y >= 0 && y < H) for (let x = 0; x < W; x += 4) { const o = (y * W + x) * 3; rgb[o] = rgb[o + 1] = rgb[o + 2] = 200; } }
  fs.writeFileSync(file, png(W, H, rgb));
}
function wav(chs, sr, file) {
  const n = chs[0].length, c = chs.length, b = Buffer.alloc(44 + n * c * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + n * c * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(c, 22);
  b.writeUInt32LE(sr, 24); b.writeUInt32LE(sr * c * 2, 28); b.writeUInt16LE(c * 2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * c * 2, 40);
  for (let i = 0; i < n; i++) for (let k = 0; k < c; k++) b.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(chs[k][i] * 32767))), 44 + (i * c + k) * 2);
  fs.writeFileSync(file, b);
}

// ---------- ページの中で録音 ----------
const IN_PAGE = async (job, srcs) => {
  const errs = []; window.addEventListener('error', e => errs.push(String(e.message)));
  for (const code of srcs) { try { (0, eval)(code); } catch (e) { return { error: '部品の読み込みで失敗: ' + e.message }; } }
  if (job.seed) { let s = job.seed >>> 0; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const sr = job.sr || 44100, ch = job.ch || 2, ctx = new OfflineAudioContext(ch, Math.ceil(job.dur * sr), sr);
  // 作ったノードの数を数える（重さの目安）
  const count = {}; ['createOscillator', 'createBufferSource', 'createGain', 'createBiquadFilter', 'createConvolver', 'createStereoPanner', 'createWaveShaper', 'createDelay', 'createDynamicsCompressor'].forEach(k => { const f = ctx[k]; if (typeof f === 'function') ctx[k] = function () { count[k] = (count[k] || 0) + 1; return f.apply(ctx, arguments); }; });
  window.ctx = ctx;
  try { (0, eval)(job.bind || 'SND.useCtx(ctx);SOUND_ON=true;SND.rng.seed(1);'); const r = (0, eval)('(async()=>{' + job.run + '})()'); await r; } catch (e) { return { error: '実行で失敗: ' + e.message + '\n' + (e.stack || '').split('\n').slice(0, 4).join('\n') }; }
  const t0 = performance.now(), buf = await ctx.startRendering(), renderMs = performance.now() - t0, out = [];
  for (let c = 0; c < buf.numberOfChannels; c++) { const d = buf.getChannelData(c), i16 = new Int16Array(d.length); let nan = 0; for (let i = 0; i < d.length; i++) { const v = d[i]; if (v !== v) { nan++; i16[i] = 0; } else i16[i] = Math.max(-32768, Math.min(32767, Math.round(v * 32767))); }
    let bin = ''; const u8 = new Uint8Array(i16.buffer); for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); out.push({ b64: btoa(bin), nan }); }
  return { chs: out, sr, renderMs: Math.round(renderMs), nodes: count, pageErrors: errs };
};

(async () => {
  const jobs = parseArgs(); fs.mkdirSync(OUT, { recursive: true });
  const launch = () => puppeteer.launch({ executablePath: CHROME, headless: 'shell', args: ['--mute-audio', '--no-first-run', '--disable-gpu', '--autoplay-policy=no-user-gesture-required'] });
  let browser = await launch(), failed = 0;
  for (const job of jobs) {
    const srcs = (job.src || []).map(f => fs.readFileSync(path.resolve(LAB, f), 'utf8'));
    let res = null;
    for (let attempt = 0; attempt < 2 && !res; attempt++) {
      let page;
      try { page = await browser.newPage(); page.on('dialog', d => d.dismiss().catch(() => { })); await page.goto(APP, { waitUntil: 'load', timeout: 30000 }); res = await page.evaluate(IN_PAGE, job, srcs); await page.close(); }
      catch (e) { if (attempt === 0) { try { await browser.close(); } catch (e2) { } browser = await launch(); } else res = { error: 'ブラウザ: ' + e.message }; }
    }
    if (res.error) { failed++; console.log(`NG  ${job.name}: ${res.error}`); fs.writeFileSync(path.join(OUT, job.name + '.json'), JSON.stringify({ name: job.name, error: res.error }, null, 1)); continue; }
    const chs = res.chs.map(c => { const b = Buffer.from(c.b64, 'base64'), i16 = new Int16Array(b.buffer, b.byteOffset, b.length / 2), f = new Float32Array(i16.length); for (let i = 0; i < f.length; i++) f[i] = i16[i] / 32767; return f; });
    const m = metrics(chs, res.sr); m.name = job.name; m.dur_s = job.dur; m.nan_samples = res.chs.reduce((a, c) => a + c.nan, 0); m.render_ms = res.renderMs; m.realtime_ratio = +(res.renderMs / (job.dur * 1000)).toFixed(3); m.nodes_created = res.nodes; m.page_errors = res.pageErrors;
    wav(chs, res.sr, path.join(OUT, job.name + '.wav')); fs.writeFileSync(path.join(OUT, job.name + '.json'), JSON.stringify(m, null, 1));
    const mono = new Float32Array(chs[0].length); for (let i = 0; i < mono.length; i++) { let v = 0; for (const c of chs) v += c[i]; mono[i] = v / chs.length; } spectrogramPng(mono, res.sr, path.join(OUT, job.name + '.png'));
    const nodes = Object.values(res.nodes).reduce((a, b) => a + b, 0);
    console.log(`OK  ${job.name}: peak ${m.peak_db}dB  rms ${m.rms_db}dB  ${m.active_ms}ms  立ち上がり${m.onsets}/${m.onsets_flux}  重心${m.centroid_hz}Hz  帯域 ${Object.entries(m.bands_pct).map(([k, v]) => k + v).join(' ')}  ノード${nodes}  録音${m.render_ms}ms${m.clipped_samples ? '  ★音割れ' + m.clipped_samples : ''}${m.nan_samples ? '  ★壊れた値' + m.nan_samples : ''}${m.page_errors.length ? '  ★ページのエラー' + m.page_errors.length : ''}`);
  }
  await browser.close(); process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
