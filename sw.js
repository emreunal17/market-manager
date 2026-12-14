/* Market Manager – service worker (v2.2)
   Oyun kabuğunu önbelleğe alır, böylece oyun internetsiz de açılır.
   /api, /pay ve /payment isteklerine ASLA dokunmaz (hesap, elmas, ödeme hep canlı). */
const CACHE = "ucharf-v2.63.0";
const SHELL = ["/", "/manifest.webmanifest", "/icons/icon-192.png", "/icons/icon-512.png",
               "/icons/maskable-512.png", "/icons/apple-touch-icon.png", "/icons/logo.webp",
               "/fonts/inter-latin.woff2", "/fonts/inter-latin-ext.woff2", "/fonts/nunito-latin.woff2", "/fonts/nunito-latin-ext.woff2",
               "/icons/ui/magaza.webp", "/icons/ui/kasa.webp", "/icons/ui/araba.webp", "/icons/ui/sandik.webp", "/icons/ui/depo.webp", "/icons/ui/kamyon.webp", "/icons/ui/calisan.webp", "/icons/ui/musteri.webp", "/icons/ui/cuzdan.webp", "/icons/ui/grafik.webp", "/icons/ui/indirim.webp", "/icons/ui/megafon.webp", "/icons/ui/raf.webp", "/icons/ui/buyut.webp", "/icons/ui/ayar.webp", "/icons/ui/gorev.webp"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith("ucharf-") && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  if (/^\/(api|pay|payment)\//.test(url.pathname)) return;
  if (req.mode === "navigate") {
    // Önce ağ (güncel sürüm), ağ yoksa önbellekteki oyun
    e.respondWith(fetch(req).then(r => {
      if (r.ok && url.pathname === "/") { const copy = r.clone(); caches.open(CACHE).then(c => c.put("/", copy)); }
      return r;
    }).catch(() => caches.match("/")));
    return;
  }
  if (/^\/logos\/m\d\d\.webp$/.test(url.pathname)) {   // v2.63: hazır logolar ilk görülünce önbelleğe
    e.respondWith(caches.match(url.pathname).then(hit => hit || fetch(req).then(r => {
      if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(url.pathname, copy)); }
      return r; })));
    return;
  }
  if (SHELL.includes(url.pathname)) {
    e.respondWith(caches.match(url.pathname).then(hit => hit || fetch(req)));
  }
});
