# Market Manager – Mobil sürüm (v1.0)

Oyun bir **PWA** (yüklenebilir web uygulaması) olarak çalışır: telefonda tam ekran açılır,
ana ekrana eklenir, **yalnızca yatay ekranda** oynanır (dik tutulunca "yan çevir" ekranı çıkar), internet yokken de oynanır (kayıt telefonda durur; bulut kaydı bağlantı gelince devam eder).

## 1. Telefonda denemek (aynı Wi-Fi)
Service worker yalnızca **https** veya `localhost` üzerinde çalışır. Yerel ağda IP ile açarsan
(`http://192.168.x.x:8765`) oyun çalışır ama "ana ekrana ekle / internetsiz" özellikleri çalışmaz.

```
python server.py --host 0.0.0.0 --port 8765
```

Tam PWA denemesi için sunucuyu https bir adreste yayınla (Render vb.) ya da bilgisayarda
Chrome → `chrome://inspect` → *Port forwarding* ile telefondan `localhost:8765` aç.

## 2. Yükleme
- **Android / Chrome:** Oyunda *İşletme → Mobil uygulama → Yükle* düğmesi çıkar (veya Chrome menüsü → *Uygulamayı yükle*).
- **iPhone / Safari:** *Paylaş → Ana Ekrana Ekle*.

## 3. Google Play (TWA)
Play Store'a koymak için oyun https bir alan adında yayında olmalı.

1. `npm i -g @bubblewrap/cli`
2. `bubblewrap init --manifest https://ALANADI/manifest.webmanifest`
   - Ekran yönü manifestten **landscape** gelir; Bubblewrap sorarsa *landscape* seç.
   - *Start URL* olarak **`/?src=twa`** gir. Bu işaretle oyun mağaza sürümünde olduğunu bilir ve
     gerçek para paketlerini gizler (Google Play, dijital ürünlerde kendi ödeme sistemini şart koşar).
3. `bubblewrap build` → `app-release-signed.aab` Play Console'a yüklenir.
4. Bubblewrap'in verdiği imza parmak iziyle `assetlinks.example.json`'u doldurup **`mobil/assetlinks.json`**
   olarak kaydet. Sunucu bunu `/.well-known/assetlinks.json` adresinde otomatik sunar
   (bu dosya olmazsa uygulamanın üstünde adres çubuğu görünür).

## 4. App Store (iOS)
Apple saf web kabuklarını çoğu zaman reddeder; iOS için Capacitor gibi yerel bir kabuk ve
**StoreKit** ile uygulama içi satın alma gerekir. Kabuk `/?src=ios` ile açılırsa paketler gizlenir.

## Mağaza içi satın alma (v1.2)
Ürün kimlikleri her iki mağazada aynı: `gems50`, `gems150`, `gems500`, `gems1200`, `starter`, v1.3'ten itibaren `pass` (Sezon Kartı, 99,99 ₺) ve v2.6'dan itibaren sermaye paketleri `cap1`, `cap3`, `cap10` — hepsi **tüketilebilir** ürün. Sezon Kartı'nın ayda bir alınabilmesini sunucu denetler.
Fiyatları mağaza konsolunda belirle; oyun mağazanın yerel fiyatını gösterir. Web sürümü iyzico ile devam eder.

### Google Play
1. Play Console → *Para kazanma → Uygulama içi ürünler*: yukarıdaki 6 ürünü oluştur.
2. Bubblewrap'te **Play Billing** özelliğini aç (`twa-manifest.json` → `"features": {"playBilling": {"enabled": true}}`), yeniden derle.
3. Google Cloud'da bir **servis hesabı** oluştur, JSON anahtarını indir; Play Console → *Kullanıcılar ve izinler*'de bu hesaba
   "Finansal verileri görüntüleme" ve "Siparişleri yönetme" izni ver.
4. Sunucu ortam değişkenleri: `UCHARF_PLAY_PACKAGE=com.ornek.marketmanager`, `UCHARF_PLAY_SERVICE_ACCOUNT=/gizli/yol/servis.json`
   (JSON dosyasını depoya/zip'e koyma).
5. Test: Play Console'da lisans test kullanıcısı ekle; bu hesapların satın almaları ücretsizdir ve sunucuda "test" olarak işaretlenir.

### App Store
iOS için yerel bir kabuk gerekir (ör. WKWebView veya Capacitor). Kabuk `https://ALANADI/?src=ios` açar ve şu köprüyü sağlar:

- Oyun → kabuk: `window.webkit.messageHandlers.ucharfStore.postMessage(msg)`
  - `{action:"products", ids:[...]}` → StoreKit'ten ürünleri yükle
  - `{action:"buy", productId}` → `Product.purchase()`
  - `{action:"finish", transactionId}` → sunucu doğruladıktan sonra `transaction.finish()`
- Kabuk → oyun: `window.ucharfStoreEvent(ev)`
  - `{type:"products", items:[{id, price:"₺79,99"}]}`
  - `{type:"purchased", productId, transactionId}` (uygulama açılışında bitmemiş işlemler için de gönder)
  - `{type:"failed", productId, error}` · `{type:"cancelled", productId}`

Sunucu ortam değişkenleri: `UCHARF_APPLE_BUNDLE_ID`, `UCHARF_APPLE_ISSUER_ID`, `UCHARF_APPLE_KEY_ID`,
`UCHARF_APPLE_KEY_FILE` (App Store Connect → *Users and Access → Integrations → In-App Purchase* anahtarı, .p8),
`UCHARF_APPLE_ENV=production`. Ürün kimlikleri farklıysa (ör. `com.ornek.marketmanager.gems50`) `UCHARF_APPLE_PRODUCT_PREFIX=com.ornek.marketmanager.`.

### Test
`python server.py --store-sandbox` → oyunu `?src=twa` veya `?src=ios` ile aç: gerçek mağaza bulunamazsa sahte
mağaza penceresi çıkar (gerçek para alınmaz). **Yayında bu bayrağı kullanma.**

## Mağaza başvurusu: gizlilik ve hesap silme (v2.0)
Sunucu aşağıdaki sayfaları sunar. Yayındaki alan adıyla mağaza formlarına bu adresleri gir:

| Mağaza alanı | Adres |
|---|---|
| Gizlilik politikası (Play + App Store, zorunlu) | `https://<alan-adı>/gizlilik` |
| Hesap silme bağlantısı (Play "Data safety" → hesap silme, zorunlu) | `https://<alan-adı>/hesap-sil` |
| Kullanım şartları / EULA | `https://<alan-adı>/kosullar` |

- **Uygulama içi hesap silme** (Apple 5.1.1(v) ve Google Play şartı): İşletme → Hesap & bulut kaydı → "Hesabımı sil". Bu yol parola ister. Hesap, bulut kaydı, elmaslar, haklar ve görevler silinir. Satın alma kayıtları anonimleştirilerek saklanır.
- **Verimi indir:** aynı karttaki "Verilerimi indir" düğmesi JSON dosyası verir (KVKK md. 11).
- **Play "Data safety" formu için özet:**
  - Toplanan veriler:
    - Kullanıcı adı: hesap yönetimi.
    - Uygulama etkinliği / oyun kaydı: uygulama işlevi.
    - Satın alma geçmişi: uygulama işlevi.
    - Teşhis: kişisel veri içermeyen hata raporları.
  - Bunlar üçüncü taraflarla paylaşılmaz (ödeme kuruluşları hariç).
  - Aktarım HTTPS ile şifrelenir. Silme talebi uygulama içinden ve web'den yapılabilir.
  - Reklam kimliği kullanılmaz.
- **App Store "App Privacy" özeti:** aynı veriler "Data Linked to You" altında, takip (tracking) yok.
- `yasal/gizlilik.html` ve `yasal/kosullar.html` içindeki **[ŞİRKET UNVANI], [ADRES], [E-POSTA], [TARİH]** alanlarını doldurmadan ve bir hukukçuya kontrol ettirmeden yayına çıkma.
