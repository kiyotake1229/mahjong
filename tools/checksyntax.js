#!/usr/bin/env node
// HTML の中の <script>（src の無い物）を取り出して、構文が通るかを見る（node --check 相当）
//   node tools/checksyntax.js [HTML]   （既定はアプリ本体 index.html。紹介ページなら about/index.html・support.html）
const fs = require('fs'), path = require('path'), vm = require('vm');
const f = process.argv[2] || path.resolve(__dirname, '..', 'index.html');
const html = fs.readFileSync(f, 'utf8');
const re = /<script(\s[^>]*)?>([\s\S]*?)<\/script>/gi; let m, n = 0, bad = 0;
while ((m = re.exec(html))) {
  const attr = m[1] || ''; if (/\bsrc=/.test(attr) || /type=["'](?!text\/javascript|module)/.test(attr)) continue;
  n++; const line = html.slice(0, m.index).split('\n').length;
  try { new vm.Script(m[2], { filename: 'script@' + line }); } catch (e) { bad++; console.log('NG script（' + line + '行目から）:', e.message); }
}
console.log(bad ? `構文エラーあり（${bad}/${n}）` : `構文OK（script ${n}個）`); process.exit(bad ? 1 : 0);
