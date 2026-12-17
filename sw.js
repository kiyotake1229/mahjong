const CACHE = 'mahjong-v14';   // v14: 紹介ページの画像の差し替え（docs #0058）。v13: 人物と背景を写真に（docs #0059）
// 人物（名前-表情）と背景の写真。art/ のファイルを増減したら、ここも直す（tools/art/check.sh で突き合わせる）
const ART_FACES = { 'calm smile laugh angry sad shock': 'master hayato shizuka gen nao ren', 'calm smile angry shock': 'kuroda domoto karasu washio minato yakumo shino',
  'calm angry shock': 'fukuju tome', 'calm smile': 'hero_gambler hero_student hero_clerk' };
const ART = Object.keys(ART_FACES).flatMap(f => ART_FACES[f].split(' ').flatMap(id => f.split(' ').map(x => id + '-' + x)))
  .concat('title-l title-p home-l home-p s-store s-storeNight s-alley s-tower s-kurohai s-hisui s-hall s-hospital s-table s-blur'.split(' ')).map(n => './art/' + n + '.webp');
const ASSETS = [
  './', './index.html', './manifest.json',
  './icon-192.png', './icon-512.png', './icon-512-maskable.png',
  './apple-touch-icon.png', './favicon-32.png',
  './vendor/three.min.js'   // 立体の卓の部品（three.js r128）。index.html の T3_URL と同じ場所
];
// アプリ本体の場所（公開先では /mahjong/ と /mahjong/index.html）。ほかのHTML（support.html・about/ など）は、そのページのURLで別に控える
const SCOPE = new URL('./', self.location).pathname;
const isAppPage = p => p === SCOPE || p === SCOPE + 'index.html';
self.addEventListener('install', e => {
  // 写真は1枚落ちても起動できるので、取れた分だけ控える（残りは表示した時に控える）
  e.waitUntil(caches.open(CACHE).then(c => Promise.all([c.addAll(ASSETS), ...ART.map(u => c.add(u).catch(() => {}))])).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  // 別ドメイン（CDNの通信部品・接続の仲介サーバー）はキャッシュせず、そのまま通す
  if (url.origin !== self.location.origin) return;
  const isHTML = e.request.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('.html');
  if (isHTML) {
    // HTMLは常に最新をサーバーから（オフライン時のみキャッシュ）。アプリ本体は './index.html'、ほかのページはそれぞれのURLで控える
    const app = isAppPage(url.pathname);
    const key = app ? './index.html' : url.origin + url.pathname;
    e.respondWith(
      fetch(e.request, { cache: 'no-cache' }).then(resp => {
        if (resp.ok) { const cp = resp.clone(); caches.open(CACHE).then(c => c.put(key, cp)); }
        return resp;
      }).catch(() => caches.match(key).then(r => r || (app ? caches.match('./') : undefined)).then(r => r || Response.error()))
    );
    return;
  }
  // その他アセットはキャッシュ優先＋裏で更新
  e.respondWith(
    caches.match(e.request).then(r => r || fetch(e.request).then(resp => {
      if (!resp.ok) return resp;
      const cp = resp.clone();
      caches.open(CACHE).then(c => c.put(e.request, cp));
      return resp;
    }))
  );
});
