/* Market Manager – service worker (v2.2)
   Oyun kabuğunu önbelleğe alır, böylece oyun internetsiz de açılır.
   /api, /pay ve /payment isteklerine ASLA dokunmaz (hesap, elmas, ödeme hep canlı). */
const CACHE = "ucharf-v2.66.0";
const SHELL = ["/", "/manifest.webmanifest", "/icons/icon-192.png", "/icons/icon-512.png",
               "/icons/maskable-512.png", "/icons/apple-touch-icon.png", "/icons/logo.webp",
               "/fonts/inter-latin.woff2", "/fonts/inter-latin-ext.woff2", "/fonts/nunito-latin.woff2", "/fonts/nunito-latin-ext.woff2",
               "/icons/ui/magaza.webp", "/icons/ui/kasa.webp", "/icons/ui/araba.webp", "/icons/ui/sandik.webp", "/icons/ui/depo.webp", "/icons/ui/kamyon.webp", "/icons/ui/calisan.webp", "/icons/ui/musteri.webp", "/icons/ui/cuzdan.webp", "/icons/ui/grafik.webp", "/icons/ui/indirim.webp", "/icons/ui/megafon.webp", "/icons/ui/raf.webp", "/icons/ui/buyut.webp", "/icons/ui/ayar.webp", "/icons/ui/gorev.webp",
               "/icons/ui/sepet.webp", "/icons/ui/tamir.webp", "/icons/ui/buyume.webp", "/icons/ui/vip.webp", "/icons/ui/madalya.webp", "/icons/ui/takvim.webp", "/icons/ui/kupa.webp", "/icons/ui/harita.webp", "/icons/ui/rota.webp", "/icons/ui/anlasma.webp", "/icons/ui/kalkan.webp", "/icons/ui/analiz.webp", "/icons/ui/hediye.webp", "/icons/ui/sezon.webp", "/icons/ui/taze.webp", "/icons/ui/podyum.webp", "/icons/ui/zil.webp", "/icons/ui/strateji.webp", "/icons/ui/insaat.webp",
               "/icons/ui/kurugida.webp", "/icons/ui/kahvalti.webp", "/icons/ui/sarkuteri.webp", "/icons/ui/icecek.webp", "/icons/ui/temizlik.webp", "/icons/ui/aktuel.webp", "/icons/ui/kredi.webp", "/icons/ui/kmh.webp", "/icons/ui/belge.webp", "/icons/ui/halkaarz.webp", "/icons/ui/sirket.webp", "/icons/ui/anahtar.webp", "/icons/ui/rakip.webp", "/icons/ui/fiyatsavasi.webp", "/icons/ui/pazarpayi.webp", "/icons/ui/tedarik.webp", "/icons/ui/ozelmarka.webp", "/icons/ui/bolgemudur.webp", "/icons/ui/proje.webp", "/icons/ui/lojistik.webp", "/icons/ui/genisleme.webp", "/icons/ui/ilan.webp", "/icons/ui/memnun.webp", "/icons/ui/stokuyari.webp", "/icons/ui/ramazan.webp", "/icons/ui/okul.webp", "/icons/ui/yilbasi.webp", "/icons/ui/elmas.webp", "/icons/ui/enerji.webp", "/icons/ui/palet.webp",
               "/icons/ui/tile_temizlik.webp", "/icons/ui/tile_aktuel.webp", "/icons/ui/tile_tekel.webp", "/icons/ui/tile_temel.webp", "/icons/ui/tile_sut.webp", "/icons/ui/tile_et.webp", "/icons/ui/tile_icecek.webp", "/icons/ui/bossf_TAM.webp", "/icons/ui/bossf_KAR.webp", "/icons/ui/bossf_DEM.webp", "/icons/ui/bossf_BRK.webp", "/icons/ui/bossf_loc.webp",
               "/icons/ui/fx_kasa.webp", "/icons/ui/fx_firin.webp", "/icons/ui/fx_tekel.webp", "/icons/ui/fx_sans.webp", "/icons/ui/fxi_kasa.webp", "/icons/ui/fxi_firin.webp", "/icons/ui/fxi_tekel.webp", "/icons/ui/fxi_sans.webp", "/icons/ui/para.webp", "/icons/ui/sikke.webp", "/icons/ui/hero_genel.webp", "/icons/ui/fx_raf.webp", "/icons/ui/fx_sut.webp", "/icons/ui/fx_et.webp", "/icons/ui/fx_manav.webp", "/icons/ui/fx_icdol.webp", "/icons/ui/fx_dondurucu.webp", "/icons/ui/fx_unlu.webp", "/icons/ui/fx_hazir.webp", "/icons/ui/fx_ofis.webp", "/icons/ui/fx_kamera.webp", "/icons/ui/fx_klima.webp", "/icons/ui/fxi_raf.webp", "/icons/ui/fxi_sut.webp", "/icons/ui/fxi_et.webp", "/icons/ui/fxi_manav.webp", "/icons/ui/fxi_icdol.webp", "/icons/ui/hero_ekipman.webp", "/icons/ui/auth_hero.webp", "/icons/ui/auth_market.webp", "/icons/ui/auth_bulut.webp", "/icons/ui/auth_cihaz.webp", "/icons/ui/auth_lig.webp", "/icons/ui/auth_elmas.webp", "/icons/ui/ach_c10.webp", "/icons/ui/ach_tut.webp", "/icons/ui/ach_s2.webp", "/icons/ui/ach_s5.webp", "/icons/ui/ach_s10.webp", "/icons/ui/ach_s25.webp", "/icons/ui/ach_s50.webp", "/icons/ui/ach_s100.webp", "/icons/ui/ach_p3.webp", "/icons/ui/ach_p10.webp", "/icons/ui/ach_p40.webp", "/icons/ui/ach_p81.webp", "/icons/ui/ach_dep1.webp", "/icons/ui/ach_dep7.webp", "/icons/ui/ach_lvl5.webp", "/icons/ui/ach_c100.webp", "/icons/ui/ach_y1.webp", "/icons/ui/ach_neg4.webp", "/icons/ui/ach_pl1.webp", "/icons/ui/ach_pl3.webp", "/icons/ui/ach_ss1.webp", "/icons/ui/ach_ss3.webp", "/icons/ui/ach_ss10.webp", "/icons/ui/ach_war1.webp", "/icons/ui/ach_war5.webp", "/icons/ui/ach_acq1.webp", "/icons/ui/ach_mgr1.webp", "/icons/ui/ach_mgr5.webp", "/icons/ui/ach_mgr10.webp", "/icons/ui/ach_lead1.webp", "/icons/ui/hiz.webp", "/icons/ui/egitim.webp", "/icons/ui/yatirimci.webp", "/icons/ui/sahis.webp", "/icons/ui/ltd.webp", "/icons/ui/anonim.webp"];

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
