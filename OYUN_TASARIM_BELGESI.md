# MARKET MANAGER – Market Zinciri Simülasyonu
**Oyun Tasarım Belgesi (GDD) · v2.17 · Aralık 2026** · *(eski adlar: Üç Harf, Market Menajer)*

---

## 1. Özet
Türkiye'deki "üç harfli" indirim marketi zincirlerinden esinlenen, **ücretsiz oynanan** (free‑to‑play) bir işletme simülasyonu. Oyuncu kendi **market markasını** (2–16 karakter, logolu) kurar, tek bir mahalle marketiyle başlar ve **Türkiye haritası üzerindeki 81 ilin gerçek ilçelerinde** şube açarak ülke çapında bir zincire dönüşmeye çalışır.

> **Marka notu:** BİM, A101, ŞOK tescilli markalardır. Oyunda bu isimler, logolar veya renk düzenleri **kullanılmaz**. Oyuncu kendi markasını ve logosunu yaratır; rakipler de kurgusal markalardır (TAM, KAR, DEM). Bu, mağaza (App Store / Google Play) onayı ve hukuki risk açısından zorunludur.

| | |
|---|---|
| Tür | İşletme / tycoon simülasyonu |
| Platform | Web (HTML5) → sonra mobil (Capacitor / PWA) |
| Hedef kitle | 16–45 yaş, Türkiye; "Market Simulator", "Supermarket Together" oyuncuları |
| Oturum süresi | 5–20 dk; arka planda ilerleme (v1.5) |
| Gelir modeli | Ücretsiz + uygulama içi satın alma (IAP) + isteğe bağlı ödüllü reklam |

## 2. Temel Döngü
1. **Gün akar** (▶ 1 oyun günü = 4 sn, 1 ay ≈ 2 dk; ▶▶ ×2, ×4 ve ×8 ile hızlandırılabilir).
2. Her şube; ilçe nüfusu, rakip sayısı, fiyat politikası, memnuniyet, stok ve marka itibarına göre **müşteri** çeker.
3. Müşteri × sepet = **ciro**; ciro × marj = brüt kâr; kira, maaş, elektrik, lojistik, tır sevkiyatı düşülür → **net kâr**.
4. Oyuncu kârla: şube açar, şubeyi büyütür, ekipman alır, bölge deposu kurar, kampanya yapar.
5. Aylık **enflasyon**, Ocak/Temmuz **asgari ücret zammı**, bayram dönemleri ve rakip açılışları dengeyi sürekli değiştirir.

## 3. Harita ve Konum
- **81 il**, gerçek koordinatlarla Türkiye haritasında. Daire büyüklüğü nüfusu gösterir.
- Her ilde **gerçek ilçeler** (İstanbul 40, Ankara 12, İzmir 17; diğer illerde 3–8 büyük ilçe). İlçe nüfusu talebi belirler.
- İl özellikleri: **gelir endeksi** (sepet büyüklüğü), **kira endeksi** (açılış ve kira maliyeti).
- 7 coğrafi bölge; her bölgeye **Bölge Deposu** kurulabilir (lojistik ve tır maliyetini düşürür).
- Strateji: büyükşehirde yüksek ciro ama yüksek kira ve yoğun rekabet; Anadolu'da düşük kira, daha az rakip ama daha küçük sepet.

## 4. Şube Yönetimi
| Ayar | Etki |
|---|---|
| **Fiyat politikası** (Çok ucuz → Pahalı) | Ucuz = daha çok müşteri, düşük marj, memnuniyet ↑ |
| **Personel sayısı** | Yetersizse kapasite ve memnuniyet düşer; fazlası maaş yükü |
| **Sevkiyat sıklığı** (1–4 günde bir tır) | Seyrek = ucuz ama stok tükenme riski |
| **Büyüklük** (Seviye 1–5) | Günlük müşteri kapasitesi 700 → 2.600 |
| **Ekipman** | Ek kasa (kapasite), soğuk reyon (sepet + memnuniyet), fırın (trafik), otopark (sepet) |

### 4.1 Ürün kategorileri / reyonlar (v0.2)
Her şubenin raf alanı sınırlıdır: **Sv1 = 4, Sv2 = 5, Sv3+ = 6 reyon**. Reyon eklemek raf ve ilk stok için 60.000 ₺ × enflasyon tutar, kaldırmak ücretsizdir.

| Reyon | Sepet payı | Marj* | Müşteri çekimi | Özellik |
|---|---|---|---|---|
| 🍞 Temel Gıda | %30 | %13 | Çok yüksek | Zorunlu reyon |
| 🥛 Süt & Kahvaltılık | %18 | %17 | Yüksek | Bozulabilir, Ramazan öncesi +%20 |
| 🥩 Et & Şarküteri | %14 | %20 | Orta | **Soğuk reyon ekipmanı gerekir**, bozulabilir, Kurban öncesi +%60 |
| 🥤 İçecek & Atıştırmalık | %15 | %24 | Düşük | Yazın +%40, kışın −%15 |
| 🧴 Temizlik & Bakım | %13 | %22 | Düşük | Stoğu yavaş tükenir |
| 📦 Aktüel Ürünler | %10 | %28 | Orta | Stoğu hızlı tükenir; Aktüel Kampanyası'nda satışı ×1,8 |

\*"Normal" fiyat politikasında. Fiyat politikası tüm reyonların marjını aynı oranda kaydırır.

- Her reyonun **kendi stoğu** vardır; tır geldiğinde hepsi dolar. Bir reyon tükenirse hem o reyonun satışı hem müşteri çekimi düşer.
- **Fire:** Süt ve et ürünleri, sevkiyat aralığı uzadıkça bozulur (her ek gün için fire artar). Soğuk reyon fireyi yarıya indirir. Sık tır = yüksek nakliye, seyrek tır = yüksek fire.
- Reyon sayısı arttıkça tır maliyeti biraz artar; çeşit fazlalığı memnuniyeti yükseltir.
- **Aylık fiyat şoku:** Her ay %50 ihtimalle bir kategoride tedarikçi zammı (marj −3 puan) ya da toptan fiyat düşüşü (marj +2 puan) olur.
- Finans ekranında aylık **kategori satış dağılımı** ve **fire** kalemi görünür.

### 4.2 Tedarikçi pazarlığı (v0.2)
Satın alma merkezidir; her kategorinin bir (kurgusal) tedarikçisi vardır ve kazanılan indirim **tüm şubelere** uygulanır.
- **Hacim limiti:** Ulaşılabilecek en yüksek indirim, o reyonu taşıyan şube sayısına bağlıdır: 1+ şube → 2 puan, 5+ → 4, 15+ → 6, 40+ → 8 puan.
- **Pazarlık tarzı** (aynı kategoride 30 günde bir):

| Tarz | Kazanç | Temel başarı şansı | Başarısızlıkta |
|---|---|---|---|
| Yumuşak | +0,5 puan | %90 | Kayıp yok |
| Normal | +1 puan | %70 | Kayıp yok |
| Sert | +2 puan | %45 | Tedarikçi kızar: −1 puan (en düşük −2) |

  Şans, marka itibarı ve hacimle artar.
- **Yıllık yenileme:** Her Ocak'ta sözleşmeler yenilenir, indirimler yarıya iner ve pazarlık yeniden açılır (enflasyon ortamına uygun bir döngü).

### 4.3 Özel markalı ürünler (v0.2)
Oyuncu kendi markasıyla (ör. "KEM Temel Gıda") ürün serisi geliştirir. Aktüel hariç tüm kategorilerde yapılabilir.
- **Ar-Ge:** 1,5 Mn ₺ × enflasyon, 30 gün sürer. Hazır olunca raf payı %25 ile başlar.
- **Raf payı** (%0 / 25 / 50 / 75): Pay arttıkça marj +6 puan × pay (kalite başına +2 puan daha) ve müşteri çekimi artar.
- **Kalite:** Ekonomik → Standart (2 Mn ₺) → Premium (4 Mn ₺). Ekonomik kalitede yüksek pay memnuniyeti belirgin düşürür, Standart nötrdür, Premium memnuniyeti artırır.
- Yeni başarımlar: *Pazarlık ustası*, *Kendi markam*, *Premium marka*.

Sabit "aktüel ürün" günü yerine marka çapında **Aktüel Kampanyası** (3 gün tüm şubelerde trafik +%10, aktüel reyonu olan şubelerde aktüel satışı ×1,8; marj −2 puan) ve **Reklam Kampanyası** (itibar ↑) vardır.

### 4.4 Mağaza içi görünüm (v0.3)
Şube ekranındaki **🏪 Mağazaya gir** butonu, şubenin canlı kuşbakışı 2D görünümünü açar. Görünüm simülasyonu değiştirmez; şubenin o anki durumunu görselleştirir, böylece oyuncu sorunları sayılara bakmadan görür.
- **Raflar:** Taşınan her reyon bir raf ünitesidir. Dolu kutu sayısı stoğu gösterir; özel markalı ürünler marka renginde kutularla görünür. Stok %25'in altında "⚠ stok az", %8'in altında "BOŞ RAF!" uyarısı çıkar. Rafa tıklayınca stok, dünkü ciro, marj, tedarikçi ve özel marka bilgisi görünür.
- **Ekipman:** Soğuk reyon (dolap sırası), fırın, otopark (dışarıda park alanı), depo odası ve marka tabelası çizilir. Aktüel Kampanyası sırasında girişte afiş olur.
- **Müşteriler:** Gelme hızı, dünkü müşteri sayısının kapasiteye oranından gelir. Müşteriler sepet payına göre 1–3 rafı gezer, ürün alır (kırmızı sepet = normal ürün, marka renkli sepet = özel marka), boş rafta 😞 olur, en kısa kuyruğa girer, ödeyip çıkar.
- **Kasalar ve kuyruk:** Kasa sayısı = seviyeye göre temel kasa (2/2/3/3/4) + ek kasa ekipmanı. Açık kasa sayısı personelin yarısıyla sınırlıdır. Personel yetersizse kasalar yavaşlar, kuyruk büyür; uzun kuyrukta ⏳/😤 baloncukları çıkar.
- **Personel karakterleri:** Her çalışanın adı ve görevi vardır: 1 Müdür, açık kasa kadar Kasiyer, kalanlar Reyon görevlisi. Reyon görevlileri stoğu en düşük rafa gidip ürün dizer (📦). Personel yetersizse ekip 😓 "yorgun" görünür.
- Oyun duraklatılınca sahne de durur.

### 4.5 Sezon etkinlikleri (v1.1)
Yılda üç sezon gelir; her biri belli reyonların talebini değiştirir ve bir **sezon hedefi** koyar.

| Sezon | Tarih | Talep etkisi | Müşteri | Anahtar reyonlar | Hedef |
|---|---|---|---|---|---|
| 🌙 Ramazan | Ramazan Bayramı'ndan önceki 30 gün | Temel gıda +%20, süt +%25, içecek −%10 | — | Temel gıda, süt | +%32 |
| 🎒 Okula Dönüş | 1–21 Eylül | Aktüel +%50, içecek +%15, temizlik +%5 | +%3 | Aktüel, içecek | +%28 |
| 🎄 Yılbaşı | 15–31 Aralık | İçecek +%30, et +%20, aktüel +%30, süt +%10 | +%5 | İçecek, et, aktüel | +%42 |

- **Hedef ölçümü:** anahtar reyonların sezon boyu günlük ortalama cirosu, sezondan önceki 7 günün ortalamasıyla karşılaştırılır. Yaz, bayram ve aktüel kampanyası etkileri iki taraftan da çıkarılır; ölçülen şey sezon etkisi + kampanya + stok yönetimi + büyümedir.
- **Sezon kampanyası** (Ramazan kolisi / Kırtasiye fırsatları / Yılbaşı sepeti): 300 bin ₺ × √şube × enflasyon. Sezon sonuna kadar anahtar reyonlar ek ×1,25, müşteri +%5. Talep arttığı için raflar daha hızlı boşalır; teslimat sıklığı önemlidir.
- **Denge (simülasyonla ayarlandı):** kampanyasız büyüme ≈ Ramazan %24, Okul %19, Yılbaşı %33 (hedefin altında); kampanyayla ≈ %53 / %45 / %62.
- **Ödül:** hedef tutarsa sezon boyu anahtar reyon cirosunun %2'si tedarikçi ciro primi olarak kasaya girer, itibar +2 puan. Başarımlar: *Sezonun yıldızı* (1 hedef, 10 💎), *Her mevsimin marketi* (üç sezonun da hedefi, 25 💎), *Sezon ustası* (10 hedef, 50 💎).
- **Duyurular:** sezon başlamadan 7 gün önce haber gelir; başlangıç ve bitişte haber + bildirim. İşletme sekmesinde aktif sezon kartı (hedef çubuğu, kampanya), sezon takvimi ve geçmiş sonuçlar; başlıkta sezon simgesi; mağaza içi görünümde sezon afişi.
- Bayram tarihleri 2029'dan sonra ay yılına göre (354,37 gün) yaklaşık hesaplanır, Kurban = Ramazan + 68 gün. Ramazan Aralık sonuna denk gelirse aynı anda yalnızca bir sezon işler (önce başlayan).

### 4.6 Günlük görevler ve Sezon Kartı (v1.3)
Hesabı olan oyuncu her gün (Türkiye saatiyle gece yarısı yenilenir) **3 görev** alır. Görevler sunucuda oyuncuya ve güne göre seçilir; aynı gün her cihazda aynıdır.

| Görev | Hedef |
|---|---|
| 📅 Oyun günü işlet | 30 / 60 / 90 gün |
| 💰 Günü kârla kapat | 15 / 30 gün |
| 😊 Ortalama memnuniyet %70 üstündeyken gün geçir | 10 / 20 gün |
| 📦 Hiçbir reyon %20'nin altına düşmeden gün geçir | 20 / 40 gün |
| 🏪 Yeni şube aç | 1 / 2 |
| 🤝 Tedarikçiyle pazarlık yap | 1 |
| 📣 Kampanya başlat (aktüel, TV reklamı, sezon kampanyası) | 1 |
| 🔧 Yatırım yap (seviye, geliştirme, reyon, bölge deposu) | 1 / 2 |
| 👀 Bir şubenin içine gir | 1 |

- İlerleme oyunda sayılır (o günün sayaçları kayıtta tutulur); ödül alma sunucudadır. Her görev **100 XP**, günün üç görevi de alınınca **+3 💎**.
- **Sezon Kartı** (aylık): 20 kademe, kademe başına 250 XP (her gün 3 görevle ≈ 17 günde bitir). Ay bitince XP sıfırlanır; alınmamış ödüller kaybolur.
- **Ücretsiz yol:** çift kademelerde 3 💎, 5/10/15. kademelerde kasa desteği (1/2/3 Mn ₺ × oyundaki enflasyon), 20. kademede 10 💎 → toplam 34 💎 + 6 Mn ₺.
- **Premium yol:** her kademede ödül (8 💎; 5/10/15'te 2/4/6 Mn ₺), 20. kademede 30 💎 + kalıcı **🏅 Altın Tabela** rengi → toplam 158 💎 + 12 Mn ₺. Premium **200 💎** ya da **99,99 ₺** (web: iyzico, mobil: mağaza içi satın alma, ürün kimliği `pass`). Ay içinde geç alınsa da önceki kademelerin premium ödülleri alınabilir. Aynı ay ikinci kez satın alınamaz.
- Hile önleme: XP ve ödüller sunucu defterinde, her ödül bir kez (`UNIQUE` kayıt). Görev ilerlemesi istemcide sayıldığı için oynanarak değiştirilebilir; bu yüzden görev ödülü küçük (XP + günde 3 💎) tutuldu.
- Görevler sekmesinde (🎯) bekleyen ödül varsa sekme adında 🔴 görünür.

### 4.7 Rakip zincirler (v1.4)
Her ilçede rekabet iki katmandır: **yerel marketler/bakkallar** (dağınık, çekicilik 1) ve üç kurgusal zincirin şubeleri. Müşteri payı çekicilik ağırlığıyla bölünür: sizin şubeniz *A* (fiyat, büyüklük, memnuniyet, itibar, reyon çeşidi), yerel market 1, zincir şubesi zincirin gücü kadar.

| Zincir | Tarz | Güç | Aylık yeni şube | Fiyat savaşı eğilimi | Tercih ettiği yerler |
|---|---|---|---|---|---|
| 🟧 TAM Market | Ucuzcu | 1,15 | 3–5 | yüksek | büyükşehirler |
| 🟦 KAR Market | Yaygın | 1,00 | 5–7 | orta | düşük gelirli iller, küçük ilçeler |
| 🟪 DEM Market | Kaliteli | 1,30 | 2–4 | düşük | yüksek gelirli iller |

- **Başlangıç:** büyük ilçelerde rakiplerin %15–55'i zincir şubesidir; toplam rekabet ağırlığı eski sürümle aynı tutuldu. Eski kayıtlar açılınca zincirler aynı kuralla dağıtılır.
- **Aylık yapay zekâ:** her zincir rastgele 40 ilçeden en cazibine şube açar (nüfus × tercih ÷ kalabalık; şubenizin olduğu, hele kârlı olduğu ilçeler daha cazip). Ayrıca şube sayınızla orantılı olarak doğrudan kârlı şubelerinizin karşısına açar (≈ 0,04 × şube × saldırganlık / ay). Aşırı kalabalık ilçelerde kapatır. Bir ilçede payınız %35'i geçerse oradaki zayıf zincir şubeleri kapanabilir.
- **Fiyat savaşı:** zincir, en yüksek paya sahip şubelerinizden birini seçer (en fazla 2 savaş aynı anda; açılıştan 60 gün sonra). 40 gün boyunca o ilçede çekiciliği ×1,7 olur. Şubenin fiyatını *Ucuz* veya *Çok ucuz* yapıp **15 gün** dayanırsanız zincir çekilir ve oradaki 2 şubesini kapatır (memnuniyet +5, itibar +1). Süre dolarsa zincir ilçeye 2 şube daha açar (memnuniyet −5, itibar −1).
- **Şube satın alma teklifi:** ayda %20 olasılıkla (2+ şubeniz varsa) bir zincir, sizin olmadığınız bir ilçedeki şubesini satışa çıkarır. Fiyat açılış maliyetinin 1,4 katı; Sv2, 7 personel, %70 memnuniyetle gelir (sıfırdan açıp büyütmek ≈ 1,8 kat). Teklif 20 gün geçerli.
- **Pazar payı:** ilçe payları ilçe nüfusuyla tartılarak il ve Türkiye payı hesaplanır; aylık geçmiş tutulur. ⚔️ Rakipler sekmesi: ülke payı, zincir kartları, aktif savaşlar, teklif, 6 aylık geçmiş. Haritadaki ⚔️ düğmesi illeri pazar liderinin rengine boyar.
- **Denge (3 yıllık otomatik oyuncu, 4 tohum):** savaşlara karşılık vermeyen oyuncu eski modele göre ≈ %15 daha az kâr eder; savaşlara karşılık veren oyuncu karşılık vermeyenden ≈ %29 daha fazla toplam kâr ve ≈ %30 daha fazla şubeye ulaşır.
- **Başarımlar:** *Fiyat savaşı galibi* (15 💎), *Fiyat kırıcı* (5 savaş, 40 💎), *Rakipten devraldım* (10 💎), *İlin lideri* (bir ilde en az %25 payla tüm zincirlerin önünde, 20 💎).

### 4.8 Arka planda ilerleme (v1.5)
Oyun kapalıyken (ya da sekme/uygulama arka plandayken) zaman işler: **her 20 gerçek dakika = 1 oyun günü**, en fazla **30 gün** (🧑‍💼 Bölge Müdürü sahiplerinde 60 gün; müdür personeli de otomatik ayarlar). Örnek: 8 saatlik bir gece = 24 gün.
- Dönüşte (oyun açılınca veya sekmeye geri gelince) günler gerçek simülasyonla işlenir: satışlar, sevkiyatlar, enflasyon, ay sonu, sezonlar, rakip zincirlerin büyümesi.
- **Koruma:** siz yokken yeni fiyat savaşı açılmaz ve satış teklifi gelmez; süren savaşların ve teklifin süresi durur. Görev ilerlemesi sayılmaz (görevler oynayarak yapılır). Kasa eksiye düşerse işlem o gün durur; çevrimdışıyken iflas olunmaz.
- **🌙 Sen yokken özeti:** geçen süre, işlenen gün, net kâr, kasa değişimi, ciro, müşteri, yeni başarımlar, şubelerin yanına açılan rakip şubeler, uyarılar (üst sınır, düşük stok, eksik personel, bekleyen savaşlar, durma nedeni) ve son 8 haber.
- İşletme → Oyun'dan kapatılabilir. Zaman, kayıttaki son görülme anına (`G.seen`) göre hesaplanır; saat geri alınırsa bir şey olmaz.

### 4.9 Şube müdürleri (v1.6)
Her şubeye bir müdür atanabilir. Müdürün tek uzmanlığı ve 1–5 yıldız seviyesi vardır; etki seviye ile çarpılır.

| Uzmanlık | Seviye başına etki | En iyi olduğu yer |
|---|---|---|
| 🛒 Satış uzmanı | müşteri çekiciliği +%5 | kapasitesi boş, rekabeti yoğun şubeler |
| ⚙️ Operasyon uzmanı | kasa/kapasite +%6 | kapasite sınırındaki şubeler |
| 👥 İnsan kaynakları | personel verimi +%10, memnuniyet +3 puan | büyük, kalabalık şubeler |
| 🚚 Lojistikçi | tır −%15, lojistik payı −%10, fire −%15 | depo olmayan bölgeler, süt/et satan şubeler |
| 💡 Tasarrufçu | elektrik/diğer −%15, maaşlar ve kira −%6 | pahalı illerdeki büyük şubeler |
| 🛡️ Rekabet uzmanı | rakip çekiciliği −%5; Sv2+ ise fiyat savaşında Normal fiyat da direniş sayılır | zincirlerin saldırdığı şubeler |

- **Aday havuzu:** 3 aday, her ay yenilenir (çoğu Sv1, bazen Sv2–3). **🎯 Kafa avcısı (10 💎):** biri en az Sv3, biri Sv2 olan yeni liste.
- **Maaş:** asgari ücret × 0,9 × (1 + 0,25 × (seviye − 1)); Sv1 ≈ 34 bin ₺, Sv5 ≈ 69 bin ₺ (2027 başı). İşe alırken bir aylık maaş peşin ödenir; maaş, personel giderine yazılır.
- **Deneyim:** her gün +1 XP, şube kâr ettiyse +2. **🎓 Eğitim:** +45 XP, 150 bin ₺ × seviye, 30 günde bir. Seviye eşikleri 90 / 240 / 450 / 720 XP (kârlı şubede ≈ 1,5 / 4 / 7,5 / 12 ay). Görevden alınan müdürün deneyimi kaybolur.
- **Ayartma:** rakip zincirler Sv3+ müdürlere ayda %5 olasılıkla iş teklif eder (aynı anda bir teklif). 10 gün içinde **zam (+%30 maaş, kalıcı)** yapılmazsa müdür ayrılır. Her zam yeni teklif olasılığını yarıya indirir. Çevrimdışıyken teklif gelmez, süre durur.
- **Denge (180 gün, 10 farklı ilde tek şube, rakip hamleleri sabit):** Sv1 müdür maaşını aşağı yukarı çıkarır (aylık 0 ile −35 bin ₺); doğru uzmanlıkta Sv3+ müdür ayda +50–200 bin ₺ kazandırır. Kapasite sınırındaki şubede müşteri çeken uzmanlıklar zarar ettirir; şube ekranı bunu ipucu olarak gösterir.
- **Başarımlar:** *İlk müdür* (5 💎), *Usta müdür* (Sv5, 20 💎), *Kadro* (10 müdür, 15 💎).

### 4.10 Kozmetik mağaza (v1.7)
Mağaza sekmesinde **🎨 Görünüm** bölümü. Yalnızca görünüş; oyuna hiçbir etkisi yoktur (pay‑to‑win değil). Satın alınan her öğe kalıcıdır ve istenildiği zaman ücretsiz değiştirilebilir.

| Tür | Öğeler (💎) | Nerede görünür |
|---|---|---|
| Tabela stili | Düz (ücretsiz), Gradyan 15, Ahşap 25, Neon 30, Işıklı kutu 40 | üst çubuk, şube ekranı, mağaza içi tabela |
| Mağaza teması | Klasik (ücretsiz), Bahar 30 (çiçekler), Kış masalı 30 (kar yağışı), Gece pazarı 35 (renkli ışıklar), Lüks mermer 60 (mermer zemin, altın raf kenarı) | 🏪 mağaza içi görünüm: dış alan, zemin, raflar, duvar, yazı rengi |
| Maskot | Tekir 🐱 20, Pamuk 🐻 25, Bilge 🦉 25, Vızvız 🐝 30, Robo 🤖 40 | üst çubukta logonun yanında; mağaza içinde girişte dolaşır |

- Tabela stilleri marka rengini (ve Sezon Kartı'nın Altın Tabela rengini) kullanır.
- **Hesapta:** sunucu elmas ürünü `cos_<tür>_<id>`, kalıcı hak `cos:<tür>:<id>`; ikinci kez satın alınamaz (409), her cihazda geçerlidir. **Hesapsız:** cihazdaki elmasla alınır, kayıtta tutulur.
- Hepsini almak 405 💎 tutar; uzun vadeli bir elmas harcama hedefi.

### 4.11 Eğitici başlangıç (v1.8)
Yeni oyunda ekranın altında bir **📘 rehber kartı** 9 adımda temel döngüyü öğretir. Her adım oyunun durumundan algılanır (oyuncu gerçekten yapınca ilerler), ilgili düğme parlak bir çerçeveyle işaretlenir.

| # | Adım | Tamamlanma koşulu |
|---|---|---|
| 1 | Hoş geldin | ilk şubenin **Yönet** ekranını aç |
| 2 | Personeli ayarla | personel sayısını değiştir |
| 3 | Sevkiyat sıklığı | tır sıklığını seç |
| 4 | Mağazanın içine gir | 🏪 iç görünümü aç |
| 5 | Zamanı akıt | 7 gün işlet |
| 6 | Tedarikçiyle pazarlık | Tedarik sekmesinde bir reyon için pazarlık yap |
| 7 | Büyümek için kredi | İşletme → Banka kredisi'nden kredi çek (ya da doğrudan 2. şubeyi aç) |
| 8 | İkinci şube | bir ilçede yeni şube aç |
| 9 | İlk müdür | herhangi bir şubeye müdür ata |

- Her adım **150.000 ₺ × enflasyon** eğitim desteği verir; tamamlayınca **"Çırak tüccar"** başarımı (10 💎).
- Rehber sürerken Rakipler ve Görevler sekmeleri gizlidir (Tedarik 6. adıma kadar); rakip savaşları, satın alma teklifleri ve müdür ayartma kapalıdır.
- Kart küçültülebilir ve "Rehberi atla" ile (onaylı) kapatılabilir.
- **İşletme → Oyun → 📘 Rehber · Yeniden başlat:** mevcut oyuncular da rehberi açabilir; bu modda ödül verilmez.

### 4.12 Arayüz iyileştirmeleri (v1.9)
- **Şube penceresi:** oyun akarken artık en üste atlamıyor (kaydırma yeri korunur). Üstte yapışkan bölüm çubuğu var: Özet · Reyonlar · Müdür · Fiyat · Personel · Sevkiyat · Yatırım. Başlığın altında **uyarı rozetleri** gösterilir; her biri ne yapılacağını da söyler:
  - kırmızı: fiyat savaşı, zarar, eksik personel, düşük memnuniyet;
  - sarı: kapasite dolu, raf boşalıyor, fire yüksek.
- **Şubeler sekmesi:** özet kartları (toplam dünkü ciro ve kâr, ortalama memnuniyet, dikkat isteyen şube sayısı), sıralama (Kâr / Ciro / Memnuniyet / Sorunlu önce) ve şube adının yanında uyarı simgeleri. Kırmızı uyarılı şube varsa sekmede 🔴 rozeti çıkar.
- **Finans:** yeni kasa grafiği (net çizgi, dolgu, kılavuz çizgiler, ay işaretleri, son değer). Aylık tabloda en yeni ay solda; "Bu ay" kaydırmadan görünür.
- **Haberler:** alttaki haber şeridine tıklayınca son 60 haber açılır.
- **Mobil alt menü:** 10 düğmenin hepsi kaydırmadan sığar; bildirim rozetleri metin yerine kırmızı nokta olarak gösterilir.
- **Masaüstü:** yan panel sekmeleri düzenli 5 sütunlu ızgarada. Bildirimler artık sekmelerin ve harita düğmelerinin üstüne binmiyor.
- **Geliştirici:** `?sandbox=1` ayrı kayıtla açılır ve buluta bağlanmaz.

### 4.13 Yayına hazırlık: KVKK ve mağaza şartları (v2.0)
- **Yasal sayfalar** (`yasal/`, sunucu sunar):
  - `/gizlilik`: Gizlilik Politikası ve KVKK Aydınlatma Metni. Hangi veri, ne amaçla, hangi hukuki sebeple işleniyor; aktarımlar, saklama süreleri, md. 11 hakları, çocuklar.
  - `/kosullar`: Kullanım Şartları. Elmasın değeri yok; dijital içerikte cayma hakkı istisnası (Mesafeli Sözleşmeler Yön. md. 15/1-ğ); iadeler; hile; uygulanacak hukuk.
  - `/hesap-sil`: web'den hesap silme (Google Play şartı).
  - Metinler **taslaktır**. Köşeli parantezli alanlar ([ŞİRKET UNVANI], [E-POSTA]…) doldurulmalı ve bir hukukçuya kontrol ettirilmelidir.
- **Kayıtta onay:** "Kullanım Şartları'nı kabul ediyorum, Gizlilik Politikası'nı okudum" kutusu işaretlenmeden hesap açılmaz. Sunucu da `accept:true` ister.
- **Hesap & bulut kaydı kartı:**
  - 📥 **Verilerimi indir:** hesap, bulut kaydı, cüzdan, elmas hareketleri, siparişler, mağaza satın almaları, görev ve sezon verisini içeren JSON dosyası.
  - 🗑️ **Hesabımı sil:** parola ve onay ister. Hesap, oturumlar, bulut kaydı, cüzdan, haklar, görev ve sezon verisi silinir.
    - Siparişler ve mağaza satın almaları vergi mevzuatı için `user_id=0` ile anonim saklanır; bekleyen siparişler iptal edilir.
    - Aynı mağaza makbuzu başka hesapta kullanılamaz.
    - Cihazdaki yerel oyun sürer.
- **Web satın alma:** iyzico fatura formunda "dijital içerik hemen teslim edilsin, cayma hakkım sona ersin" onayı zorunlu.
- **Hata raporlama:** `window.onerror` ve yakalanmayan Promise hataları `/api/clientlog`'a gider.
  - İçerik: yalnızca mesaj, kaynak, satır, yığın, sürüm ve düzen türü. IP veya kullanıcı adı yok.
  - Sınırlar: oturum başına en fazla 5 rapor; IP başına 10 dakikada 20 rapor.
  - Kayıtlar `state/client-errors.log` dosyasına yazılır; dosya 1 MB'ı aşınca `.1`'e döner.
- Mağaza formları (Play Data safety, App Privacy) için özet: `mobil/README.md`.

### 4.14 Ses ve müzik (v2.1)
Bütün sesler Web Audio ile tarayıcıda üretilir: ses dosyası yok, indirme boyutu değişmez. Ses, oyunun rastgele sayı üretecini kullanmaz; simülasyon sonuçları sesten etkilenmez.

| Olay | Ses |
|---|---|
| Düğmeye dokunma | kısa, kısık tık |
| Bildirim (toast) | iki notalı çan; özel bir ses az önce çaldıysa çalmaz |
| Şube açma | yazar kasa "ka-çing" |
| Mağazayı büyütme, ekipman | inşaat vuruşu + çan |
| Başarım | yükselen arpej |
| Elmas kazanma (hesapta) | ışıltı |
| Kasa eksiye düştü | alçalan uyarı |
| Fiyat savaşı başladı | davul |
| İflas | alçalan kapanış |
| 🏪 Mağaza içi | kapı zili (müşteri girişi), kasa bip sesi (her ödeme), arada bir bozuk para; müşteri sayısıyla artan kalabalık uğultusu |

- **Müzik:** kendi kendine üretilen, sakin lo-fi döngü.
  - Fa majör, 84 BPM, 4 akor (Fmaj7–Dm7–Gm7–C7).
  - Pad, bas ve hafif ritim çalar; pentatonik melodi her seferinde farklı.
  - Mağaza içine girilince müzik kısılır, ortam sesi açılır.
- **Ayarlar** (cihaza özel, `ucharf_audio`):
  - Ses aç/kapat: başlıkta 🔊/🔇 düğmesi, **M** kısayolu.
  - İşletme → Oyun → 🔊 Ses ve müzik: Efektler ve Müzik için Kapalı / Düşük / Orta / Yüksek.
  - Varsayılan: efektler Orta, müzik Düşük.
- **Tarayıcı kuralları:** ses ilk dokunuşta başlar (tarayıcılar sesi otomatik başlatmaya izin vermez). Sekme arka plana geçince ses durur. "Sen yokken" hesaplaması sırasında ses çalmaz.

## 5. Ekonomi (başlangıç değerleri, 2027 fiyatları)
- Başlangıç: 1 şube (ücretsiz) + **750.000 ₺** nakit.
- Şube açılışı: 1,5 Mn ₺ × il kira endeksi × enflasyon.
- Sepet: 240 ₺ × gelir endeksi × enflasyon. Brüt marj %12–%22.
- Personel maliyeti: 38.000 ₺/ay (zamlarla artar).
- Banka kredisi: aylık %3 faiz, limit şube sayısıyla artar.
- 30 gün üst üste eksi bakiyede kalmak = **iflas**.
- Hedef tempo: 2. şube ≈ 4–6 dk, 10 şube ≈ 45–60 dk, 81 il ≈ uzun vadeli hedef.

## 6. İlerleme ve Başarımlar
Başarımlar **Elmas (💎)** kazandırır: ilk şube, 5/10/25/50 şube, 10/40/81 il, ilk depo, 7 bölge, aylık 100 Mn ciro vb. Günlük girişte +2 💎.

## 6.1 Hesap, bulut kaydı ve liderlik (v0.4)
Sunucu: `server.py` — yalnızca Python standart kütüphanesi (HTTP sunucusu + SQLite), HARFİNGO sunucusuyla aynı yapıda.

| Uç nokta | Görevi |
|---|---|
| `POST /api/register`, `/api/login` | Kullanıcı adı (3–20) + parola (6+) → oturum anahtarı (30 gün) |
| `POST /api/logout`, `GET /api/me` | Oturumu kapatma / doğrulama |
| `GET /api/save`, `POST /api/save` | Bulut kaydını okuma / yazma (sürüm numaralı) |
| `GET /api/leaderboard` | Şirket değerine göre ilk 25 oyuncu |
| `GET /api/health` | Oyun sunucuyu bu uçla algılar |

- **Güvenlik:** Parolalar PBKDF2-SHA256 (200.000 tur, kullanıcıya özel tuz) ile saklanır; oturum anahtarı veritabanında yalnızca özet olarak durur. IP başına giriş (10 dk'da 10) ve hesap açma (saatte 5) sınırı vardır. Kayıt boyutu 2 MB ile sınırlıdır.
- **Otomatik kayıt:** Giriş yapılmışsa oyun her 30 oyun gününde bir, sekme arka plana alındığında ve yeni oyun başlarken buluta yazılır. Yerel (tarayıcı) kaydı da sürer; sunucuya ulaşılamazsa oyun çevrimdışı devam eder.
- **Çakışma:** Her kaydın bir sürüm numarası (rev) vardır. Başka cihaz daha yeni bir kayıt yazdıysa sunucu reddeder (409) ve oyuncuya "Buluttakini yükle / Bu cihazdakini buluta yaz" seçimi sorulur. Girişte bulutta kayıt varsa aynı seçim yapılır.
- **Liderlik:** Şirket değeri = kasa − kredi borcu + şube sayısı × 1,5 Mn ₺ × enflasyon. Tutarsız kayıtlar (aşırı kasa, imkânsız şube sayısı, iflas etmiş oyun) listeye alınmaz.
- **Bilinen sınır:** Simülasyon hâlâ istemcide çalışır; sunucu kaydı yalnızca kaba kontrollerle doğrular (liderlik tablosu için). Elmas ise v0.5'ten itibaren sunucudadır.

## 6.2 Elmas ekonomisi ve satın almalar (v0.5)
Hesapla oynayan oyuncunun **elmas bakiyesi yalnızca sunucuda** tutulur (`economy.py`); oyundaki sayı sadece gösterimdir. Her hareket bir defter (`ledger`) tablosuna yazılır.

**Kazanım** (sunucu verir, sınırlıdır):
| Kaynak | Miktar | Sınır |
|---|---|---|
| Hesap açılışı | 10 💎 | Bir kez |
| Başarım | 5–150 💎 | Her başarım hesap başına bir kez (toplam ≈ 600 💎) |
| Günlük giriş | 2 💎 | Günde bir (Türkiye saati) |
| Ödüllü reklam | 1 💎 | Günde 5; reklam en az 15 sn sürmeli (sunucu ölçer) |

**Harcama** (fiyatlar sunucudaki listeden; istemcinin söylediği fiyata güvenilmez):
| Öğe | Fiyat | Not |
|---|---|---|
| Hız ×8 | 25 💎 | Kalıcı, hesaba bağlı |
| **Bölge Müdürü** | 150 💎 | Kalıcı, hesap gerekir. Her gün şubelerin personelini dünkü ihtiyaca göre ayarlar; Mağaza'dan açılıp kapatılabilir |
| Anında stok / Acil tır | 3 / 1 💎 | |
| Personel eğitimi / Yatırımcı desteği / Tabela rengi | 8 / 20 / 5 💎 | |

**Elmas paketleri** (gerçek para): 50 💎 29,99 ₺ · 150 💎 79,99 ₺ · 500 💎 199,99 ₺ · 1200 💎 399,99 ₺ · **Başlangıç Paketi** 89,99 ₺ (120 💎 + kalıcı Hız ×8 + aktif oyuna 3 Mn ₺, hesap başına bir kez).

**Ödeme akışı:** Oyun sipariş açar → ödeme sayfası yeni sekmede açılır → sağlayıcı sonucu sunucuya bildirir → sunucu sonucu sağlayıcıdan **tekrar sorgulayıp** tutar, para birimi, sipariş no ve dolandırıcılık durumunu doğrular → elmas **bir kez** yüklenir (aynı ödeme ikinci kez gelirse yok sayılır). Oyun 2,5 sn'de bir sipariş durumuna bakar ve elmas gelince bildirir.

Ödeme modu sunucuda seçilir (`--payments` veya `UCHARF_PAYMENTS`):
- `off` (varsayılan): paketler görünür ama satın alınamaz.
- `sandbox`: **TEST** — sahte ödeme sayfası, kart istenmez, gerçek para alınmaz. Yalnızca geliştirme içindir; açıkken herkes ücretsiz elmas alabilir.
- `iyzico`: iyzico Checkout Form (HARFİNGO entegrasyonundan uyarlandı). `IYZICO_API_KEY`, `IYZICO_SECRET_KEY`, `UCHARF_PUBLIC_URL` (https) gerekir; `IYZICO_MODE=live` değilse iyzico sandbox ortamı kullanılır. iyzico'nun istediği fatura bilgileri (ad, soyad, e-posta, T.C. kimlik no, adres) oyunda sorulur ve sadece iyzico'ya iletilir, sunucuda saklanmaz. Kart bilgisi oyuna hiç gelmez.

**Hesapsız oyun:** Elmaslar eskisi gibi tarayıcıda tutulur, paket alınamaz, Bölge Müdürü alınamaz. Bu yerel elmaslar hesaba aktarılmaz (kolayca değiştirilebildikleri için); giriş yapınca başarım ödülleri hesaba yeniden verilir.

**Mağaza içi satın alma (v1.2):** App Store / Google Play sürümlerinde dijital ürünler mağazanın kendi ödeme sistemiyle satılmak zorundadır; iyzico yalnızca web sürümündedir. Paketler ve içerikleri aynıdır (ürün kimlikleri: `gems50`, `gems150`, `gems500`, `gems1200`, `starter`, v1.3'ten itibaren `pass` = Sezon Kartı); fiyatlar mağaza konsolunda belirlenir ve oyunda mağazanın yerel fiyatı gösterilir.
- **Google Play (TWA):** Digital Goods API + Payment Request ile satın alınır → `purchaseToken` sunucuya gider → sunucu Google Play Developer API'ye sorar (servis hesabı, RS256 JWT) → satın alma tamamsa elmas yüklenir ve satın alma onaylanır (acknowledge) → oyun ürünü tüketir (consume), böylece tekrar alınabilir. Beklemedeki ödemeler (ör. nakit) tamamlanınca yüklenir; açılışta tüketilmemiş satın almalar yeniden doğrulanır, yani bağlantı kopsa da satın alma kaybolmaz.
- **App Store (iOS kabuğu):** yerel StoreKit köprüsü (`window.webkit.messageHandlers.ucharfStore`) → `transactionId` → sunucu App Store Server API'ye sorar (ES256 JWT; önce canlı, bulunamazsa sandbox: Apple incelemesi sandbox'ta satın alır) → elmas → oyun işlemi bitirir (finish). Köprünün sözleşmesi `mobil/README.md`'dedir.
- **Güvenlik:** sunucu satın almayı mağazanın kendisine sorar; oyunun "aldım" demesine güvenilmez. Her mağaza satın alması dünyada bir kez kullanılır: aynı hesaba tekrar gelirse yok sayılır, başka bir hesaba gelirse reddedilir. İptal/iade edilmiş, başka uygulamaya veya başka ürüne ait satın almalar reddedilir. Test satın almaları kayıtta işaretlenir.
- **TEST:** `--store-sandbox` ile sahte mağaza açılır (gerçek para alınmaz; yayında kullanılmaz).

## 6.3 Mobil sürüm (v1.0)
Oyun yüklenebilir bir web uygulaması (PWA) olarak telefona kurulur; ayrı bir kod tabanı yoktur.
- **Telefonda yalnızca yatay oyun.** Telefon = dokunmatik ekran ve kısa kenarı ≤ 600 px (tabletler hariç). Telefon dik tutulursa oyunun üstüne "📱 Telefonunu yan çevir" ekranı gelir ve simülasyon durur; yan çevrilince kaldığı yerden devam eder. Yüklü uygulamada (PWA / Play Store) manifest `orientation: landscape` ile ekran yatay kilitlenir.
- **Yatay telefon düzeni:** tek satır bilgi çubuğu (dar ekranda ikincil göstergeler gizlenir), solda dikey menü şeridi (🗺️ Harita, İl, Şubeler, Finans, Tedarik, İşletme, Mağaza, Başarım), ortada harita, sağda panel (genişliğin en çok %46'sı). 🗺️ düğmesi paneli kapatıp haritayı tam genişlik yapar; bir sekmeye veya ile dokunmak paneli açar. Pencereler alttan açılır; mağaza içi görünümde çizim solda, bilgiler sağda durur. Şube tablosunda ikincil sütunlar gizlenir.
- **Dar masaüstü penceresi (≤820 px, fare ile):** harita veya panel tam ekran, altta menü.
- **Harita:** iki parmakla yakınlaştırma, tek parmakla kaydırma, fare tekerleği, +/−/⟲ düğmeleri. Küçük illere dokunmak kolay olsun diye dokunulan noktaya en yakın il (≈22 px) seçilir. Harita alanı dar ise oyun ilk şubeye yakınlaşmış açılır. Yazılar yakınlaştırınca okunur boyda kalır.
- **Kurulum ve internetsiz oyun:** `manifest.webmanifest` + `sw.js`. Oyun kabuğu önbelleğe alınır; internet yokken oyun açılır, kayıt telefonda durur. Hesap, elmas ve ödeme istekleri (`/api`, `/pay`, `/payment`) asla önbellekten verilmez. Android'de *İşletme → Mobil uygulama → Yükle*, iPhone'da *Paylaş → Ana Ekrana Ekle*.
- **Arka plan:** uygulama arka plana atılıp dönülünce oyun günlerce ileri sarılmaz (kare süresi sınırlı).
- **Mağaza sürümleri:** Google Play (TWA, Bubblewrap) ve App Store kabukları `?src=twa` / `?src=ios` ile açılır; bu sürümlerde gerçek para paketleri gizlenir, çünkü mağazalar dijital ürünlerde kendi ödeme sistemlerini şart koşar. Adımlar: `mobil/README.md`.

## 7. Gelir Modeli
Oyun tamamen ücretsiz bitirilebilir olmalı (**pay‑to‑win değil, pay‑for‑convenience**).

| Ürün | Tür | Fiyat önerisi |
|---|---|---|
| Elmas paketleri (50 / 150 / 500 / 1200) | Tüketilebilir | 29,99 – 399,99 ₺ |
| **Reklamsız + Başlangıç Paketi** | Tek seferlik | 89,99 ₺ |
| **Bölge Müdürü** (şubeleri otomatik yönetir; v1.5'ten itibaren çevrimdışı ilerleme 60 güne çıkar) | Elmas / abonelik | 150 💎 veya 59,99 ₺/ay |
| Hız ×8 | Elmas ile kalıcı | 25 💎 |
| Anında stok (tüm şubeler) | Elmas | 3 💎 |
| Kafa avcısı (deneyimli müdür adayları, v1.6) | Elmas | 10 💎 |
| Kozmetik: tabela stilleri, mağaza temaları, maskot ✅ v1.7 | Elmas | 15–60 💎 |
| Sezon Kartı (aylık görev zinciri) ✅ v1.3 | Battle pass | 99,99 ₺ veya 200 💎 |
| Ödüllü reklam: "Tırı hızlandır", "+1 💎" | Reklam | — |

**Teknik not:** Web sürümünde ödeme için iyzico (HARFİNGO sunucusundaki altyapı yeniden kullanılabilir); mobilde Apple/Google'ın kendi IAP sistemleri **zorunludur**. Elmas bakiyesi istemcide değil **sunucuda** tutulmalı (hile önleme).

## 8. Yol Haritası
| Sürüm | İçerik |
|---|---|
| **v0.1 (bu prototip)** | 81 il + ilçeler, şube aç/yönet, enflasyon, depo, kredi, kampanya, başarımlar, elmas mağazası (IAP kapalı), yerel kayıt |
| **v0.2** ✅ | Ürün kategorileri / reyonlar, fire, mevsimsellik, kategori fiyat şokları, tedarikçi pazarlığı, özel markalı ürünler |
| **v0.3** ✅ | Mağaza içi 2D görünüm (raflar, kasa kuyruğu), personel karakterleri |
| **v0.4** ✅ | Sunucu kaydı, hesap, bulut kaydı, liderlik tablosu (en büyük zincir) |
| v0.5 ✅ | Sunucu taraflı elmas cüzdanı, elmas paketleri (sandbox / iyzico), ödüllü reklam, Bölge Müdürü otomasyonu |
| v1.0 ✅ | Mobil sürüm: PWA (kurulum, internetsiz oyun), telefon arayüzü, dokunmatik harita, Play Store (TWA) hazırlığı |
| v1.1 ✅ | Sezon etkinlikleri: Ramazan, Okula Dönüş, Yılbaşı (talep etkileri, hedef, kampanya, prim, başarımlar) |
| v1.2 ✅ | Mağaza içi satın alma: Google Play Billing (TWA) ve App Store (StoreKit köprüsü), sunucu doğrulaması |
| v1.3 ✅ | Günlük görevler (3/gün) ve aylık Sezon Kartı (20 kademe, ücretsiz + premium yol, Altın Tabela) |
| v1.4 ✅ | Rakip zincirler: TAM, KAR, DEM (yapay zekâ ile büyüme, fiyat savaşı, şube satın alma, pazar payı, rakip haritası) |
| v1.5 ✅ | Arka planda ilerleme: 20 dk = 1 gün (en fazla 30, Bölge Müdürü ile 60), "Sen yokken" özeti |
| v1.6 ✅ | Şube müdürleri: 6 uzmanlık, 5 seviye, deneyim ve eğitim, kafa avcısı (💎), rakiplerin müdür ayartması |
| v1.7 ✅ | Kozmetik mağaza: 5 tabela stili, 5 mağaza teması, 5 maskot (kalıcı, yalnızca görünüş) |
| v1.8 ✅ | Eğitici başlangıç: 9 adımlı rehber, adım ödülleri, sekme kilitleri, yeniden başlatma |
| v1.9 ✅ | Arayüz: şube penceresi kaydırma hatası, bölüm çubuğu, uyarılar, Şubeler özeti/sıralama, yeni kasa grafiği, haber penceresi |
| v2.0 ✅ | Yayına hazırlık: gizlilik/KVKK, kullanım şartları, hesap silme (oyun içi + web), verimi indir, kayıt onayı, cayma onayı, hata raporlama |
| v2.1 ✅ | Ses ve müzik: olay sesleri, mağaza içi ortam sesi, üretilen arka plan müziği, ses ayarları (M kısayolu) |
| v2.2 ✅ | Oyunun adı **Market Menajer** oldu; oyun zamanı yavaşladı (▶ 1 gün 1,5 sn → 4 sn; ▶▶ 2 sn, ×4 1 sn, ×8 0,5 sn) |
| v2.3 ✅ | 81 ilin **tüm 973 ilçesi** (2024 nüfuslarıyla) haritada; eski kayıtlarda yeni ilçelere yerel market ve zincir şubeleri otomatik yerleşir. İlçe sırası sabit (eski ilçeler başta, yeniler sonda) |
| v2.4 ✅ | Marka adı 2–16 karakter (3 harf sınırı kalktı); logo: 36 hazır simge × 5 şekil (daire, kare, kalkan, altıgen, zeminsiz) veya kendi görselini yükleme (128 px WebP, kayıtta saklanır); İşletme → Görünüm → "Ad, renk ve logo" ile ücretsiz değişim. Harita gerçek il sınırlarıyla yeniden çizildi (tr-geojson), 7 coğrafi bölge renkli, bölge sınırları ve adları görünür; yakınlaşınca tüm il adları çıkar |
| v2.5 ✅ | **318 belde** eklendi (Wikidata, TÜİK 2022–2024 nüfusu; büyükşehirlerde 2014'ten beri belde yok). Beldeler ayrı şube konumu: ilçelerden sonra eklenir (kayıt uyumu), İl panelinde ilçelerinin altında listelenir; nüfusları ilçeden düşülür; kira %60 (BELDE_RENT), müşteri havzası nüfusun 3 katı (BELDE_REACH, çevre köyler) |
| v2.6 ✅ | **Kayıt ve açılış akışı:** ilk girişte e-posta + parola ya da Google ile kayıt (GOOGLE_CLIENT_ID; yoksa düğme gizli; --google-sandbox TEST), ardından **profil** (oyuncu adı, 24 avatar, şehir; /api/profile). Eski kullanıcı adı hesapları çalışır; "Hesapsız dene" seçeneği korunur (App Store 5.1.1). **Başlangıç sermayesi** 2 Mn ₺; **sermaye paketleri** cap1/cap3/cap10 (+1/+3/+10 Mn ₺, sunucuda cash_grants, /api/cash/claim ile kasaya bir kez). **Dükkân kiralama:** il/ilçe/belde listesi işyeri m² fiyat endeksine göre (m2Price = 360 × il kira endeksi × belde 0,6 × talep (nüfus/80 bin)^0,15), boyut Sv1–Sv5, peşin depozito (2 ay) + tadilat (900 ₺/m² × endeks); kira kiralama anındaki m² fiyatına bağlanır (s.ri). **Demirbaş (FIX):** gıda rafı, süt dolabı, et dolabı, kasa bankosu, ekmek fırını; zemin alanı (m² × 0,55) sınırlı, 3 seviye (geliştirme tüm birimleri yükseltir); kapasite = kasa sayısı × kasa verimi (380/460/540), alan sınırı CAP × 1,45. Eski ek kasa/soğuk reyon/fırın demirbaşa taşındı. **Tedarikçi siparişi:** açılan reyonun ilk stoğu siparişle gelir (fillCost), sonra tır otomatik doldurur. Mağaza kurulumdayken satış yok, kira işler; "Mağazayı aç" ile açılır. **Şube açma şartı:** toplam ciro ≥ 15 Mn × n^1,4 ve toplam net kâr ≥ 1 Mn × n^1,4 (× enflasyon). Rehber 10 adım (kurulumdan başlar), adım ödülü 120 bin ₺ |
| v2.6.1 ✅ | **+381 belde** (toplam 699): tr.wikipedia "Türkiye'nin beldeleri listesi" (2014 sonrası 398 belde) oyundakilerle karşılaştırıldı, eksikler eklendi. Nüfuslar her beldenin Vikipedi maddesinden (yıllık tablo / bilgi kutusu); 34 beldede veri yoktu → tahmini (çoğu 2.500). Kayıt uyumu için yalnızca il sonuna eklendi; eski kayıtlarda initNewDistricts rakip kurar. Not: oyundaki v2.5 beldelerinin çoğu bu listede yok (Wikidata'da 2014'te köye dönen eski beldeler de var); kayıt indeksleri bozulmasın diye kaldırılmadı. |
| v2.7 ✅ | **Gerçekçi mağaza içi:** sabit katmanlar ekran dışı tuvalde önbellekli (karo zemin + tavan ışığı yansımaları, duvar gölgeleri, vitrin camı, depo paletleri, fırın, duvar dolapları, gondol ve buzdolabı adaları, kasa bankoları, kaldırım, araba parkı, ağaç/saksı, otoparkta kuşbakışı arabalar); raf ürünleri reyona özgü (çuval/paket, şişe, et tepsisi, deterjan, koli; özel marka renkli) ve stok değişince yeniden çizilir; otomatik kayar kapılar, kasa bandı + okuyucu lazeri, fırın ışığı ve buharı, dolap camı parıltısı; insanlar kuşbakışı (yön, yürürken sallanan kollar, saç/başörtüsü, ten rengi, sepet ya da araba), derinlik sıralı; asma reyon tabelaları, isim etiketleri, konuşma balonları; vinyet ve gece temasında sıcak ışık. HiDPI (dpr ≤ 2), kare başına ~5 ms. Çok kasada bankolar daralır. |
| v2.8 ✅ | **Sekmeli şube yönetim ekranı:** uzun kaydırmalı liste yerine 5 sekme (📊 Genel, 🛒 Reyonlar, 🛠️ Demirbaş, 👥 Ekip, 🚚 Sevkiyat); sekmelerde uyarı noktası. Genel: 📌 Şimdi yapılacaklar (her uyarı ilgili sekmeye 'Git →'), 30 günlük mini grafikli KPI kartları (ciro, kâr, müşteri/kapasite, memnuniyet; 7 günlük eğilim), 💸 dünkü ciro dökümü (ürün maliyeti, maaş, kira, sevkiyat, gider, fire, kâr), fiyat politikası, konum. Reyonlar: renkli stok çubukları, eksik demirbaşta Demirbaş sekmesine yönlendirme. Demirbaş: seviye noktalı ve birim kutulu kartlar. Ekip: gereken personel işaretli gösterge + boşa giden maaş uyarısı, kadro, müdür. Sevkiyat: aylık tır maliyetli sıklık seçimi, raf doluluğu. Şube başına 30 günlük geçmiş s.h ve gider dökümü s.t.br. Rehber adımın öğesi başka sekmedeyse sekme düğmesini vurgular. |
| v2.9 ✅ | **Mağaza içi yakınlaştırma:** fare tekerleği (imleç noktasına), ＋/－/⤢ düğmeleri, çift tıklama (2,2× / sıfırla), telefonda iki parmakla yakınlaştırma ve sürükleyerek gezinme (1–3×, yumuşak kamera geçişi, sınırlar mağaza dışına taşmaz). Kişiye dokununca sarı halka + bilgi kartı ve kamera takibi: müşteri (alışverişte / kasa n kuyruğunda kaçıncı / çıkıyor, sepetteki reyon ve özel marka sayısı, ruh hali: kuyruk bekleme süresi ve boş raf), reyon görevlisi (hangi rafa gidiyor/dolduruyor, yorgunluk), kasiyer (kasa no, kuyruk, bu ekranda okutulan müşteri), müdür. Kart ve yakınlık rozeti dar ekranda büyür. Arka plan ve raf önbellekleri yakınlaşınca net kalsın diye daha yüksek çözünürlükte. Yalnızca görsel; simülasyon değişmedi. |
| v2.10 ✅ | **Harita, finans, gün sonu, mobil:** 📍 haritada logolu şube iğneleri (marka rengi + logo/harfler, durum noktası yeşil/sarı/kırmızı; uzakta il başına sayılı tek iğne, yakınlaşınca her şube ayrı, ekranda sabit aralıklı sarmal; iğneye dokununca şube penceresi). 🔥 ısı haritası: Fırsat (yerel marketlerdeki müşteri = ilin nüfusu × yerel pay) ya da dünkü ciro. 📊 Finans: Kasa/Kâr/Ciro/Müşteri grafiği, 30/90/365 gün, 7 günlük ortalama çizgisi, üzerine gelince/dokununca gün ayrıntısı, dönem özeti; aylık net kâr sütunları ve seçili ayın kâr köprüsü (brüt kâr → kira, maaş, lojistik, fire, diğer → net). 📅 Haritada gün sonu özeti (küçültülebilir) + Gün sonu raporu (dünle ve 7 gün ortalamasıyla karşılaştırma, şube tablosu, en iyi/en zayıf şube, kapasite ve raf uyarıları, günün haberleri). ⚡ Mobilde hızlı işlemler düğmesi (kırmızı uyarı sayılı): hız, tüm bekleyen siparişler, aktüel kampanya, mağaza içi, gün raporu, şubeler, finans, görevler, kaydet, dikkat isteyen şubeler doğru sekmeyle açılır. |
| v2.11 ✅ | **Gün saati ve tırlar:** 🌅 mağaza içinde oyun günü 08:00–22:00 saatine eşlenir (sağ üstte saat ve gün çubuğu): sabah sıcak ışık, öğle aydınlık, ikindi/akşam turuncu ve yatık güneş huzmeleri, akşamüstü mor, gece karanlık dış alan + yanan tavan lambaları + kaldırıma taşan vitrin ışığı. Müşteri gelişi öğle (12:30) ve akşam (18:30) yoğunlaşır; günlük ortalama aynı kalır (yalnızca görsel). 🚚 Haritada her sevkiyatta (ve acil tırda) bölge deposundan, depo yoksa merkezden (ilk şubenin ili) şubeye kavisli yolda tır gider; kesik çizgili rota, varınca iğnede halka. Aynı anda en çok 40 tır, oyun durunca durur. |
| v2.12 ✅ | **Yan panel ve İl sekmesi:** sekme çubuğu simge üstte/etiket altta düzenli ızgara (kesik yazı yok, uyarı kırmızı nokta). İl sekmesi: plaka rozetli başlık (bölge, depo, şube sayısı), 4 kısa istatistik kartı (nüfus 'milyon/bin', gelir ×, kira ×, açılış bütçesi), 'Bu ildeki şubeleriniz' (durum noktası, dünkü kâr, memnuniyet, 👀 içeri bak, Yönet), renk anahtarlı pazar payı, boş yerler için arama kutusu + sıralama (🔥 Fırsat / Nüfus / Ucuz kira / Sıra) + İlçe/Belde süzgeci, her satırda nüfus, kira, rakip çipleri ve fırsat çubuğu (rakip başına nüfus); ilk 12 yer, 'daha göster'. Harita ipucu kenarda imlecin öbür yanına geçer, panele taşmaz. |
| v2.13 ✅ | **Yan panel sekmeleri yenilendi:** tüm sekmelerde simgeli başlık + 4 kısa istatistik kartı ve açılır 'Nasıl çalışır?' yardım kutuları (uzun açıklamalar gizli). Şubeler: geniş tablo yerine şube kartları (durum noktası, uyarı simgeleri, ciro/kâr/müşteri-kapasite/memnuniyet/stok mini çubukları, müdür rozeti, 👀), 6+ şubede arama, düğme grubu sıralama. Tedarik: reyon kartlarında indirim/limit çubuğu, özel marka kutusu. İşletme: simgeli kampanyalar, bölge renkli depo ızgarası, kredi limit çubuğu. Rakipler: pay, sıra, savaş kartları, renk şeritli zincir listesi. Finans: ciro/net kâr/kasa/geçen ay kartları. Mağaza: elmas bakiye kartı, simgeli güçlendirmeler. Görevler: kademe/süre rozetleri. Başarımlar: ilerleme çubuğu, açılanlar önde kart ızgarası. |
| v2.14 ✅ | **Planlı büyüme ve yatırım:** zaman %50 yavaş (▶ 1 gün = 6 sn). Yeni şube şartı artık *son şubeden bu yana* ciro (12 Mn × n^1,15) + net kâr (0,6 Mn × n^1,15) + en az 8+3n gün (≤60) + ort. memnuniyet %55 ve aynı anda tek kurulum; birikimli ciro yüzünden hızlanan açılış zinciri bitti. Yeni 🏗️ **Yatırım** sekmesi: şube binasını satın alma (≈14 yıllık kira, kira biter, depozito iade, değer enflasyon + bölgesel artışla büyür, aylık binde 0,9 vergi/bakım), arsa al + inşa et (bina fiyatının %74'ü, 52–100 gün, bitince kurulum), çatı GES (gider −%40), sat ve geri kirala (%3 masraf), proje ekibi (2 paralel kurulum, bekleme −%40, inşaat −%15), bölge depoları buraya taşındı. Mülkte büyütme bina değerine eklenir; kapatınca bina değerinin %95'i geri gelir. Arayüz: SVG sekme/başlık simgeleri (sekme renkleri), alt başlıklar büyük harf yerine cümle düzeninde, haritada bölge adları il adlarına/iğnelere binmeyecek şekilde kayar, sezon takvimi çipleri artık üst üste binmez. |
| v2.15 ✅ | **Görsel yenileme:** Harita: Türkiye dışı artık deniz değil — Karadeniz/Marmara, Ege ve Akdeniz yaklaşık kıyı poligonlarıyla mavi (dalga deseni), komşu ülkeler gri kara (Bulgaristan, Yunanistan, Gürcistan, Ermenistan, İran, Irak, Suriye adları; Kıbrıs), kıyıda parıltı, kara gölgesi, kuzeybatıdan ışıklı kabartma ve tane dokusu, kesik çizgili enlem/boylam ağı ve etiketleri, deniz adları, pusula (yakınlaşınca söner), seçili il parlar, ilin üstüne gelince aydınlanır. Mağaza içi: 60'lık büyük karolar (dama tonu, taş dokusu, derz parlaması), marka renkli ana koridor ve yön okları, kasa bölgesi zemini, kuyruk bariyerleri, kasalar arası atıştırmalık standları, soğuk dolap yoksa arka duvarda kuru gıda rafları, boş reyon yerlerinde palet kampanya adaları (Yeni ürün / % Fırsat), raf kenarı ışık-gölge, insanlar %12 büyük ve konturlu. Kartlara hafif degrade ve gölge. |
| v2.16 ✅ | **Hesap penceresi yenilendi:** marka başlığı (logo, kırmızı-mavi ışıltılı ızgara), Kayıt ol / Giriş yap kaydırmalı sekme, avantaj rozetleri (bulut kayıt, liderlik, sermaye paketleri), simgeli giriş alanları, parolayı göster/gizle, parola gücü çubuğu, özel onay kutusu, degrade ana düğme, "Hesapsız dene" ayrı düğme; alçak ekranda (yatay telefon) sıkı düzen. İlk Render yayını: market-menajer.onrender.com. |
| v2.16.1 ✅ | Hesap penceresi kaydırma çubuğu olmadan ekrana sığar: daha sıkı ölçüler, kısa ekranlarda açıklama/rozetler gizlenir, yatay telefonda iki sütunlu düzen (solda marka + Hesapsız dene, sağda form). |
| v2.17 ✅ | Oyunun adı **Market Manager** oldu (logo, ikonlar, uygulama adı, yasal sayfalar); adres market-manager.onrender.com, GitHub deposu market-manager. İç kimlikler (ucharf_* kayıt anahtarları) değişmedi. |
| v2.60 ✅ | **Şube açma 2.0:** (1) *Dükkân ilanları* — ilk dükkândan sonra yalnızca ilandaki dükkân kiralanır; her hafta açılabilir illerde 3–6 ilan çıkar (6–14 gün geçerli, en fazla 10), büyüklüğü ilanda sabit; özellikler: köşe başı, ana cadde, otoparklı, market devri (demirbaş hazır + devir bedeli), sahibi acele ediyor, ara sokak, yeni bina, bakımsız. Emlakçıya ücretle (40 B₺) belirli bir yerde ilan aratılır, 2–5 günde sonuç. Arsa alıp inşa etmek ilan istemez. (2) *Fizibilite raporu* (25 B₺, 180 gün) — olgun dönem günlük müşteri, aylık ciro/kâr aralığı, geri dönüş süresi ve değerlendirme; sapma payı aynı ilde ±%12, aynı bölgede ±%20, yeni bölgede ±%30. (3) *Açılış dönemi* — yeni şube bilinirliği %45'ten (ilk dükkân %70) başlayıp her gün artar, müşteri sayısı bilinirlikle çarpılır; açılış kampanyası: broşür (+15 puan), indirim haftası (7 gün müşteri +%20, marj −4 puan, 2 kat hızlı), açılış şenliği (+30 puan, memnuniyet +5). |
| v2.61 ✅ | **Genişleme planı:** kiralama ekranında *📌 Plana ekle* (en fazla 5 hedef); plan kartı Şubeler ve il ekranında, her hedefin durumu (ilan var / emlakçı arıyor / depo ya da komşu il gerek / ilan bekleniyor). Plandaki yerlerde haftalık ilan çıkma ağırlığı ×6, ilan çıkınca haber + bildirim; şube hedefleri dolunca bildirim. Hedef kartında son 14 günün ortalama kârına göre *tahmini süre*. **Şube kopyala:** kurulumdaki şubeye en kârlı 3 açık şubeden birinin reyonları, fiyat düzeyi, çalışma saatleri, vardiya ve sevkiyat düzeni tek tıkla alınır; eksik demirbaş alınır ve ilk sipariş verilir (zemin alanı yetmezse kapalı). |
| v2.62 ✅ | **3D grafik:** oyunun içine yazılmış küçük bir WebGL çizici (harici kütüphane yok). *Mağazaya gir* artık 3D: çift yüzlü gondollar ve stoka göre dolan ürünler (paket, şişe, karton, deterjan), camlı süt dolabı, şarküteri vitrini, soğuk duvar, fırın bölümü, depo paletleri, kasalar (akan bant, POS ekranı, şerit lambası), kayar kapılar, dışarıda otopark/arabalar ve ağaçlar; yürüyen 3D müşteriler, kasiyerler, reyon görevlileri ve müdür. Kamera: sürükle döndür, sağ tık/Shift ya da iki parmak kaydır, tekerlek/iki parmak yakınlaş, çift tık odaklan; kameraya bakan duvarlar alçalır. Gün saati ve gece teması ışığı değiştirir. Tabelalar, uyarılar, isimler ve balonlar 3D konumdan ekrana yazılır; kişiye ve rafa tıklama çalışır. *2D* düğmesiyle eski kuşbakışı görünüme dönülür (tercih cihazda saklanır). Özet sekmesindeki mağaza önizlemesi 3D anlık görüntü (raf etiketleri tıklanır, resme tıklayınca mağazaya girilir); reyon ve demirbaş simgeleri 3D. WebGL yoksa her yer eski 2D/SVG çizime döner. **Düzeltme:** şube penceresinde demirbaş alırken (ve her yeniden çizimde) ekran artık başa kaymıyor: bölüm şeridi `scrollIntoView` yerine yalnız kendi içinde kayar, pencere/sayfa kaydırması korunur. **Enflasyon gerçek veriye göre:** aylık TÜFE, TÜİK 2026 aylık kalıbıyla (Ocak %4,84, Nisan %4,18, Haziran %0,99, Kasım %1,11…) mevsimsel; 2026'da yıllık ~%30, sonra dezenflasyon (2027 ≈ %26, 2028 ≈ %22, en az ≈ %17), her ay ±%20 sapma. Haberde aylık ve yıllık oran birlikte. **Asgari ücret:** Ocak'ta yıllık enflasyon + ~2 puan; Temmuz ara zammı yalnız ilk 6 ay enflasyonu %20'yi aşarsa (eskiden sabit %20 + %12). **Yaklaşan ödemeler:** bu ayın maaş + SGK ve kira toplamı (ödenen kısmıyla) ve tahmini zam oranı. **Kira (TBK 344):** kira artık her ay enflasyonla kaymıyor; sözleşme 1 yıl sabit, her kira yılı dolunca önceki 12 ayın TÜFE ortalamasındaki değişim kadar artar (2027 sonu ≈ %28). 5. yıl dolunca kira piyasa değerine çekilir (yalnız TÜFE artışından yüksekse). Şube kartında ve yaklaşan ödemelerde (90 gün kala) artış tarihi ve tahmini oranı görünür; eski kayıtlarda sözleşme yılı açılış gününden hesaplanır. **Vergi ve prim takvimi (2026 mevzuatı):** personel maliyeti = asgari ücret işveren maliyeti 40.214 ₺ (brüt 33.030 × 1,2175; işveren SGK %19,75 + işsizlik %2, imalat dışı 2 puan indirim); Bağ-Kur en düşük 10.156,73 ₺ (5 puan indirimli); AŞ'de yönetim kurulu üyesi ortak da Bağ-Kur öder. Maaş ve kira gider olarak her gün yazılır, kasadan gerçek tarihlerde çıkar: net maaş (maliyetin %69,8'i) ve kiranın %80'i ay sonunda; SGK primleri + %20 kira stopajı (muhtasar) ertesi ayın 26'sında; KDV ertesi ayın 28'inde; geçici vergi çeyreği izleyen 2. ayın 17'sinde (17 Mayıs/Ağustos/Kasım); gelir vergisi Mart ve Temmuz sonunda iki eşit taksit; kurumlar vergisi 30 Nisan. Yaklaşan ödemeler bu tarihleri ve kesinleşmiş tutarları gösterir. Değişmeyenler (zaten 2026 ile aynı): gelir vergisi dilimleri 190 B / 400 B / 1 Mn / 5,3 Mn ₺ (%15–40), kurumlar vergisi %25, asgari kurumlar vergisi %10 (ilk 3 yıl muaf), KDV %1 / %10 / %20, kira damga vergisi ‰1,89, 5 yıl zarar mahsubu. **Yazı ve grafik cilası:** oyunla birlikte gelen yazı tipleri (Nunito başlık/sayı, Inter metin; OFL, /fonts/*.woff2, Türkçe karakterli latin-ext dahil), tablo hizalı rakamlar, kart/panel/tablo/modal cilası, canvas yazıları Nunito. Ay sonu grafiği hep 6 ay yeri, degrade çubuk ve ciro etiketi; Finans kasa eğrisi altın rengi. Harita: Kıbrıs adlı ve görünür, Tuz Gölü yarı saydam. 3D: piksel başına ışık (yarım küre ortam ışığı, alt kısım gölgesi, hafif parlama, kenar ışığı, ton eşleme). Telefonda üst çubuk sıkılaştırıldı (taşma giderildi). |
| v2.63 | **Hazır market logoları:** başlangıçta ve İşletme › Ad, renk ve logo ekranında eski tasarım/simge logoların yerine 20 resimli logo (logos/m01–m20.webp, 256 px, saydam; G.logo={t:"i",id}). Kendi logonu yükle ve logosuz seçeneği duruyor; eski kayıtlardaki logolar "şu anki logon" olarak korunur. Seçicinin altında logo + market adı önizlemesi: yan yana, alt alta ve tabelada. Logo 3D mağaza tabelasında ve harita iğnesinde de görünür. Logolar ilk görüldüklerinde service worker önbelleğine alınır. **Resimli oyun simgeleri:** 16 simge (icons/ui/*.webp, 128 px; SW SHELL'de). Menü: Şubeler=mağaza, Finans=grafik, Tedarik=sandık, Yatırım=büyüt, Görevler=liste (ICO_IMG). Şube sekmeleri: Özet=grafik, Reyonlar=araba, Demirbaş=raf, Ekip=çalışan, Sevkiyat=kamyon, Kâr-zarar=cüzdan (TGI). Metindeki emojiler EIMG ile resme döner: 🏪 🧾 🛒 📦 🚚 👔 💰 📊 📣 🏗️ ⚙️ 🎯; gizli işaretler 🫂 müşteri, 🏬 bölge deposu, 🉐 indirim. Aktüel kampanyası indirim, Reklam kampanyası megafon simgesi aldı. | **Harita yeni görünüm:** canlı bölge renkleri, il başına koyu yan yüzle 3B kara kenarı, altın bölge sınırı (parıltılı), sepet simgeli bölge rozetleri, bölgeye göre ağaç/çam/zeytin/palmiye/tepe/karlı dağ süsleri, köşe bulutları, mavi deniz ve yeşil komşu kara; bölge deposu harita üzerinde depo resmiyle; masaüstünde alt şeritte 7 bölge düğmesi (tıklayınca o bölgeye yakınlaşır). Hepsi durağan; yakınlaştırma hızı öncekiyle aynı.
| v2.64 | **İkinci simge seti (21 resim):** tüm menü sekmeleri resimli — Genel Bakış büyüteç-grafik, Gelen Kutusu zil, İl haritada iğne, Harita rota haritası, İşletme banka, Tedarik el sıkışma, Rakipler hedef, Mağaza VIP taç, Başarım kupa; şube penceresinde Strateji deney panosu. Metindeki 🔔📥🤝🏦🏆🏅👑📅🗓️🎁🗺️📍🔍📈🛡️🥬🧺👷🛠️🔧🧪 emojileri resme dönüşür. Sezon Kartı başlığında 'Sezon Kartı' rozeti, Haftalık lig başlığında kürsü. 🎟️ (şans oyunu bayiliğinde de geçtiği için) ve 🥇 (Altın kademesi) bilerek eşlenmedi. | **Üçüncü set (30 resim):** reyon kategorileri (Temel Gıda, Süt & Kahvaltılık, Et & Şarküteri, İçecek, Temizlik, Aktüel — Aktüel'in simgesi 📦→🛍️), kredi 🏦, KMH 💳, satış belgesi 📜, halka arz (🪙), şirket 🏢 (İşletme sekmesi de), dükkân kiralama 🔑, Rakipler sekmesi iki market, fiyat savaşı ⚔️, Tedarik sekmesi el sıkışma+indirim, özel marka (🥫), bölge direktörü 🧭/🧑‍💼, büyütme 📐, bölge deposu metni 🏬 forkliftli depo, genişleme planı 📌 ve genişleme haritası düğmesi, kiralık dükkân ilanları/boş yerler (🪧), memnuniyet 😊, 'raf boşalıyor' uyarısı (📛), sezonlar 🌙🎒🎄, elmas 💎, güçlendirme ⚡, marka görünümü 🎨; rakip haritası düğmesi pasta grafik. banka ve hedef resimleri kaldırıldı (yerlerini daha uygunları aldı). **Tedarik kartları:** kullanıcının tasarımına göre her reyon kartında solda renkli çerçeveli reyon karosu (icons/ui/tile_*.webp, 7 reyon, tekel dahil), büyük başlık, tedarikçi adı ve şube sayısı; sağda çerçeveli puan kutusu (0 iken sarı). Kart kenarı karonun rengiyle parlar. **Demirbaş kartları:** kullanıcının tasarımına göre yeniden düzenlendi — çerçeveli küçük simge, büyük başlık, seviye noktaları ve seviye adı kutusu, yeşil onay rozeti; solda simgeli ADET / ALAN kutuları, sağda büyük illüstrasyon (kasa, fırın, tekel kabini, şans köşesi resimli; raf, süt ve et dolabında büyük 3B simge); simgeli etki satırı; yeşil çerçeveli 'SONRAKİ – …' kutusu; Sat ve '+1 adet' satırı; tam genişlikte yeşil 'Geliştir' ve kırmızı 'Satın al' düğmeleri (fiyat ayraçla sağda). Sahip olunan kart yeşil, olunmayan mavi. **Arayüz yenilemesi (kullanıcının tam ekran tasarımı):** lacivert zemin + yeşil vurgu; üst çubukta simgeli değer kutuları (para, büyüme, mağaza, VIP, elmas, takvim), yeşil Duraklat ve oynat düğmesi; sol menüde yeşil bölüm başlıkları ve parlayan yeşil seçili düğme; Genel Bakış'ta büyük simgeli başlık, markanın adını taşıyan dükkân çizimi (icons/ui/hero_genel.webp), büyük simgeli özet kartları (ilki yeşil çerçeveli), sarı bayraklı hedef şeridi, simgeli kart başlıkları ve yeşil çerçeveli düğmeler. Görseldeki 'Football Manager' logosu bir markaya ait olduğu için kullanılmadı; Market Manager logosu korundu. **Mağaza Ekipmanları menüsü:** Demirbaş sekmesi kullanıcının tasarımına göre yenilendi — başlıkta markanın adını taşıyan mağaza içi çizimi, sekmeler (Ekipmanlar / Sahip olduklarım / Yükseltmeler / Yeni ekipman), ekipman arama, sağda kategori listesi, üstte 4 temel ekipman kartı, sahip olunan ek ekipmanlar için küçük kartlar ve sayfalı 'Önerilen Ekipmanlar' şeridi. **8 yeni ekipman** (fiyatlar 2026 sonu Türkiye piyasa fiyatlarına göre, montaj dahil): Sebze-Meyve reyonu 55 B ₺ (müşteri +%4/6/8), İçecek dolabı 55 B ₺ ×3 (dolap başı içecek satışı +%5/7/9, ~800 ₺/ay elektrik), Dondurucu 60 B ₺ ×3 (dondurucu başı sepet +%2–3, ~1.000 ₺/ay), Unlu mamul standı 30 B ₺ ×2 (stand başı müşteri +%1,5–2,5, fırınla ×1,5), Hazır gıda dolabı 110 B ₺ (sepet +%4–6, müşteri +%2–3, ~2.200 ₺/ay), Ofis masası 45 B ₺ (maaş+elektrik −%2–4), Güvenlik kamerası 80 B ₺ (fire/kayıp −%10–20, memnuniyet +1–2), Klima 85 B ₺/ünite ×12 (ünite ~100 m²; kapsama göre memnuniyet +3–5, yazın ×2 ve müşteri +%2; elektrik yazın 3.500, kışın 1.500, baharda 600 ₺/ay). **Giriş ekranı yeniden (kullanıcı tasarımı):** üstte Market Manager afişi (gerçek sürüm etiketi üstüne), mavi panelde "Yeni Hesap / Giriş Yap" sekmeleri, sarı "Hesabımı Oluştur" düğmesi, resimli "Hesapla neler kazanırsın?" kartı + "Senin Marketin" vitrini, altta Gizlilik/Şartlar/Hesap Silme. **Harita:** bölge adları, rozetleri ve alt bölge düğmeleri kaldırıldı. **Menüler tam genişlik:** Harita ve İller dışındaki tüm sekmeler ve şube penceresi sol menünün yanına kadar uzanır; şube penceresinden iç şube listesi çıkarıldı (‹ › ile geçiş sürüyor). **Ekipmanlar sayfası (2. tasarım):** "<şube> / Ekipmanlar" başlığı, kategori düğmeleri (Tüm, Raflar, Dolaplar, Kasa & POS, Fırın & Sıcak, Özel Alanlar), 4'lü temel + 3'lü diğer kart ızgarası, sahip olunan çok adetli ekipmanda − +1 adet + fiyat çubuğu, mavi Geliştir düğmesi. **Yazı boyutu:** Nunito başlık yazı tipi %15 küçültüldü. **Tüm menüler tek tasarım dili:** seçili sekme/düğmeler (alt sekmeler, şube sekmeleri, fiyat/vardiya/sevkiyat/kredi seçimleri, reyon fiyat çubuğu, harita düğmeleri) eski açık mavi yerine yeşil; sekme çubukları lacivert kart düğmeleri; Gelen Kutusu listesi ve başarım kartları lacivert; sayfa başlık simgeleri büyütüldü; açılır pencereler lacivert degrade + mavi çerçeve. **Başarımlar (kullanıcı tasarımı):** 30 başarımın her birine kendi resimli simgesi (icons/ui/ach_*.webp), lacivert kartlar, sağ üstte elmas ödül rozeti, kazanılanlarda yeşil çerçeve + onay; Başarımlar/Madalyalar/Lig sekmeleri büyük, seçili sekme açık mavi (tasarımdaki gibi). **Liste tasarımları (kullanıcı):** alt sekmelerde seçili sekme açık mavi; Mağaza güçlendirmeleri, Şirket türü satırları ayrı kartlar + büyük simge kutusu + elmaslı/çerçeveli fiyat düğmesi (yeni simgeler: hiz, egitim, yatirimci, sahis, ltd, anonim); şu anki şirket türü yeşil çerçeve + onay; Gelir tablosunda her satıra simge, brüt kâr yeşil, alt kutularda büyük simge; Rakipler'de her zincir renkli sol kenarlı ayrı kart.
| v2.65 | **Sadeleştirme ve cila:** şube Özet'indeki Strateji/Kâr-zarar kısayolu, Halka arz'daki 'Şirket türüne git' ve Genel Bakış kart başlıklarındaki kısayol düğmeleri kaldırıldı (üst sekmelerde zaten var). Şube içi 3D/2D tabelalarda, Özet stok rozetlerinde ve Reyonlar kartlarında yeni reyon resimleri (tile_*). Tüm yazı boyutları %10 küçültüldü (gövde 12,5 px). Demirbaş kartları kompakt tasarım (fx3: ince bilgi satırları, küçük resim, −/+ adet kutusu, fiyatlı Geliştir/Satın al). Rehber: son adımda hedef kartı açık gelir, 'Mağazayı aç' adımının metni düğmenin gerçek yerini tarif eder. |
| v2.66 | **Karar kartları ve zincir patronları:** karar kartı artık haritanın üstünde açılır (küçültülebilir), haftada ~1 kart gelir, 23 kart (11 yeni + Cemal Kurul'un Yerel Marketler Birliği kartı) ve birkaç gün sonra gelen sonuçlar (G.decQ); Ayarlar'da Açık/Kapalı. Rakip zincirlerin patronları (Vedat Ucuzcan, Huriye Abla, Şef Levent Gurme, Hasan Bereket, Cemal Kurul): Rakipler sayfasında rozet kartları, olaylarda konuşma balonu, haberlerde yüz simgesi. **4. zincir Bereket Market** (taze/yerel, küçük şehirler; pow 1.05); eski kayıtlarda yerel marketlerin bir kısmı Bereket şubesine döner (G.brk). |

## 9. Dosyalar
- `index.html` — oyun (tek dosya). Dosyadan açılırsa çevrimdışı çalışır; bulut özellikleri kapalıdır.
- `server.py` — oyun sunucusu. Çalıştırma: `python server.py` → http://127.0.0.1:8765 (Render vb. için `--host 0.0.0.0`, `PORT` ve `UCHARF_STATE_DIR` ortam değişkenleri).
- `economy.py` — elmas cüzdanı, defter, satın alımlar ve ödeme sağlayıcıları (server.py tarafından yüklenir). Ödeme modu: `python server.py --payments sandbox` (test) veya `--payments iyzico` (gerçek; anahtarlar ortam değişkeninden).
- `manifest.webmanifest`, `sw.js`, `icons/` — mobil uygulama (PWA) dosyaları; sunucu tarafından sunulur.
- `mobil/` — telefonda deneme, Google Play (TWA) ve App Store yayın notları; `assetlinks.json` buraya konursa `/.well-known/assetlinks.json` olarak sunulur.
- `appstores.py` — Google Play ve App Store satın alma doğrulaması (yalnızca standart kütüphane; RS256/ES256 imzalama dahil). Ayarlar: `UCHARF_PLAY_PACKAGE`, `UCHARF_PLAY_SERVICE_ACCOUNT` (JSON dosya yolu); `UCHARF_APPLE_BUNDLE_ID`, `UCHARF_APPLE_ISSUER_ID`, `UCHARF_APPLE_KEY_ID`, `UCHARF_APPLE_KEY_FILE` (.p8), `UCHARF_APPLE_ENV` (production|sandbox), `UCHARF_APPLE_PRODUCT_PREFIX`. Eksik ayar → o mağaza kapalı.
- `state/` — sunucu veritabanı (`ucharf.sqlite3`); ilk çalıştırmada oluşur. Kullanıcı verisi içerir, paylaşılan zip'lere konmamalı.
- `OYUN_TASARIM_BELGESI.md` — bu belge.
