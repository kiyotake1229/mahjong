const CACHE = 'mahjong-v18';   // v18: 人物の声75本（voice/。マスター・ゲン・トメ。docs #0083）を足した
// v17: 絵を70枚足した（全員の7表情・近い場所 sn-・一枚絵 ev-）・紹介ページの画像の撮り直しと still の追加・立体の卓を広く（docs #0071〜#0081）。v16（v14 から。v15 は作業の途中だけの番号で、公開していない）: 人物と背景をアニメ調の絵に（福寿・トメの笑顔を足し、s-blur・s-table・shino-smile を外した）・立体の卓のアニメ調・物語も立体の卓に・紹介ページの画面写真8枚と support.html・about/index.html も先に控える（通信なしでも開ける。docs #0062〜#0068）。v14: 紹介ページの画像の差し替え（docs #0058）。v13: 人物と背景を写真に（docs #0059）
// 人物（名前-表情）と背景の絵。art/ のファイルを増減したら、ここも直す（tools/art/check.sh で突き合わせる）
const ART_FACES = { 'calm smile laugh angry sad shock serious': 'master hayato shizuka gen nao ren kuroda domoto karasu minato yakumo fukuju tome washio shino hero_gambler hero_student hero_clerk' };
// 場所の絵：s-〜 は引いた部屋、sn-〜 は会話の距離（index.html の SCENE_NAME・VN_NEAR）。ev-〜 は物語の一枚絵
const PLACES = 'store storeNight alley tower kurohai hisui hall hospital'.split(' ');
const EVENTS = 'rainfront sticks tile noren shutter lot dawn car towertable diary flag newsign open'.split(' ');
const ART = Object.keys(ART_FACES).flatMap(f => ART_FACES[f].split(' ').flatMap(id => f.split(' ').map(x => id + '-' + x)))
  .concat('title-l title-p home-l home-p'.split(' '), PLACES.flatMap(k => ['s-' + k, 'sn-' + k]), EVENTS.map(k => 'ev-' + k)).map(n => './art/' + n + '.webp');
// 人物の声（人物-鍵.m4a）。voice/ のファイルや index.html の VOICE_PACK を増減したら、ここも直す（tools/voice/check.sh で突き合わせる）。同じ名前で中身だけ替えた時も、上の CACHE を1つ上げる
const VOICE_KEYS = {
  master: 'riichi ron tsumo pon chi kan start0 start1 myRiichi0 myRiichi1 riichi0 riichi1 win0 win1 winHero0 winHero1 lose0 lose1 heroTsumo0 heroTsumo1 call0 draw0 draw1 south0 south1',
  gen: 'riichi ron tsumo pon chi kan start0 start1 start2 myRiichi0 myRiichi1 myRiichi2 riichi0 riichi1 riichi2 win0 win1 win2 winHero1 winHero2 lose0 lose1 lose2 heroTsumo0 heroTsumo1 call0 draw0 draw1 south0 south1',
  tome: 'riichi ron tsumo pon chi kan start0 start1 start2 myRiichi0 myRiichi1 riichi0 win0 winHero0 lose0 lose1 heroTsumo0 call0 draw0 south0'
};
const VOICES = Object.keys(VOICE_KEYS).flatMap(id => VOICE_KEYS[id].split(' ').map(k => './voice/' + id + '-' + k + '.m4a'));
const ASSETS = [
  './', './index.html', './manifest.json',
  './icon-192.png', './icon-512.png', './icon-512-maskable.png',
  './apple-touch-icon.png', './favicon-32.png',
  './vendor/three.min.js'   // 立体の卓の部品（three.js r128）。index.html の T3_URL と同じ場所
];
// 紹介ページの画面写真（loading="lazy" なので、見ていない物は控えられない。先に控えて、通信なしでも欠けないように。取れなくても起動はできるので、絵と同じ扱い）
const ABOUT_IMG = 'home table story still dojo rank result records og'.split(' ').map(n => './about/img/' + n + '.jpg');
// 紹介ページとサポートページ（アプリの設定から開く）。控えの名前は、下の fetch と同じ「origin＋道」（about/ は about/index.html にそろえる）
const PAGES = ['./support.html', './about/index.html'].map(u => new URL(u, self.location).href);
// アプリ本体の場所（公開先では /mahjong/ と /mahjong/index.html）。ほかのHTML（support.html・about/ など）は、そのページのURLで別に控える
const SCOPE = new URL('./', self.location).pathname;
const isAppPage = p => p === SCOPE || p === SCOPE + 'index.html';
self.addEventListener('install', e => {
  // 絵と声は1つ落ちても起動できるので、取れた分だけ控える（残りは表示した時に控える）
  // cache: 'reload' … ブラウザの手元の写し（GitHub Pages は10分使ってよいと付ける）を通さずに取る。前の版の古い絵を新しい控えに入れないため
  const get = u => new Request(u, { cache: 'reload' });
  e.waitUntil(caches.open(CACHE).then(c => Promise.all([c.addAll(ASSETS.map(get)), ...ART.concat(VOICES, ABOUT_IMG, PAGES).map(u => c.add(get(u)).catch(() => {}))])).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  // 消すのは、このアプリの古い控え（mahjong-〜）だけ。同じ公開先（kiyotake1229.github.io）にあるほかのアプリの控えには触らない
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('mahjong-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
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
    const pth = url.pathname.endsWith('/') ? url.pathname + 'index.html' : url.pathname;   // about/ と about/index.html は同じ控えにする（どちらで見ても、通信なしで開ける）
    const key = app ? './index.html' : url.origin + pth;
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
