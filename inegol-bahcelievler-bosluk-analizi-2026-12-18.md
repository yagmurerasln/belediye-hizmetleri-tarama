# İnegöl ve Bahçelievler'de Olmayan Hizmetler + Bizim İçin Özgün Öneriler

**Tarih:** 18.12.2026 · **Veri:** `docs/veri/durum.json` (e-Devlet, 564 belediye, 88 farklı hizmet) ve
`docs/veri/ebelediye/durum.json` (e-Belediye, 505 portal, 870 farklı hizmet adı); son tarama 18.12.2026 02:50 UTC.
**"Bizde var mı?" bilgisi:** `excel/e-devlet-calismasi.xlsm` içindeki **"MİS Karşılığı olan/Bilgi"** sütunu
(var / yok / bilgi eksikliği / bilimpte / netcad).

## Özet

İnegöl ve Bahçelievler, e-Devlet'te **45'er hizmetle** Türkiye'nin en kapsamlı ilçe belediyeleri arasında (43 hizmet
ortak). Bu yüzden "onlarda olmayan" liste, ortalama bir belediyenin eksik listesinden çok daha anlamlı: bu ikisini
geçmenin yolu buradaki boşluklardan geçiyor.

| # | Başlık | Türkiye'de kaç belediyede | Bizde (MİS) | Önem |
|---|---|---|---|---|
| A1 | e-Devlet Tahakkuk / Tahsilat Bilgileri Sorgulama | 74 / 74 | var | **7** |
| A2 | Online imar başvuru zinciri (ruhsat, iskan, numarataj, bilirkişi, ekspertiz) | 2-3 (Çorlu, Büyükçekmece, Zeytinburnu) | yok | **8** |
| A3 | İşyeri Ruhsatı Başvuru Sorgulama (e-Devlet) | 1 (Zeytinburnu) | ? | 4 |
| A4 | Belediye taşınmazı "Kira Sözleşmelerim" | 92 portal | satır yok | 6 |
| A5 | Sahipsiz hayvan kısırlaştırma / sahiplenme başvurusu | 3 + 1 (Keçiören) | bilgi eksikliği | 6 |
| A6 | Moloz / tadilat atığı alım talebi | 2-4 | var | 5 |
| A7 | Kreş / çocuk bakımevi başvurusu | 2 | yok | 5 |
| A8 | Sosyal destek talepleri (evde temizlik, taziye evi, masa-sandalye, eşya bağışı) | 1-3 | kısmen | 5 |
| A9 | Zabıta ceza / tutanak sorgulama | 2 (Gaziantep BB, Adana BB) | satır yok | 5 |
| A10 | Online randevu (kentsel dönüşüm, teknik, kütüphane, nikah) | 5 | yok | 5 |
| A11 | Borcu yoktur yazısı, ödeme emri / haciz görüntüleme, bütçe | 1 / 8-13 / 4 | var (gelir verisi) | 5 |
| A12 | Afet gönüllüsü başvurusu | 1 (Beşiktaş) | yok | 6 |
| A13 | Kariyer Kapısı - Kamu İşe Alım (e-Devlet) | 8 | bilgi eksikliği | 3 |
| A14 | Su abonelik hizmetleri | 13-92 | — | 2 (yapılmamalı) |
| B1 | **Temiz Sokak Haritası** (çöp ihbarı + GoPro tespiti) | 0 | — | **8** |
| B2 | Mahalle bazlı proaktif bildirim aboneliği | 0 (yalnız SMS borç bildirimi: 5) | — | 7 |
| B3 | "Başvurum nerede?" tek takip ekranı | 0 (parça parça var) | kısmen | 7 |
| B4 | Afet hazırlık paneli (toplanma alanım, uzman havuzu, "güvendeyim") | 0 | yok | 7 |
| B5 | Emlak / ÇTV / imar harcı hesaplayıcı | 1 (Arnavutköy, yalnız harç) | var (tarife verisi) | 6 |
| B6 | Haybulans mahalle saatleri + hayvan bakım randevusu | 0 | yok | 5 |
| B7 | Hizmet performans panosu (çözüm süreleri, açık veri) | 0 portalda | yok | 5 |
| B8 | Erişilebilir e-Belediye (işaret dili görüntülü destek, sesli menü) | 0 | yok | 5 |
| B9 | Ödünç eşya / alet kütüphanesi rezervasyonu | 0 | yok | 4 |
| B10 | Kurum içi dijital asistan | 0 portalda | yok | 4 |
| B11 | Ücretsiz Wi-Fi noktaları haritası | 0 | yok | 3 |

**Önerilen sıra:** önce az emekle hızlı kazanç (A1, A6, A11, A4), sonra özgün ve görünür işler (B1, B2, B3),
en son büyük entegrasyon işi (A2).

## Yöntem ve sınırlar

- "İkisinde de yok" = taranan verinin hiçbirinde, İnegöl'ün de Bahçelievler'in de bu hizmeti göstermemesi. Tarayıcı
  e-Belediye'de **yalnız portal menüsünü** okur; belediyenin genel sitesinde duran hizmetler (ör. Excel'e göre
  Bahçelievler'in Açık Veri Portalı ve Meclis Canlı Yayını) bu veride görünmez. Excel'de İnegöl'e "X" yazılan
  Moloz, Hava Kalitesi, Nöbetçi Eczane gibi hizmetler de portal menüsünde yok; bu yüzden onları "İnegöl'de yok"
  saymadım.
- e-Belediye hizmet adları belediyeye göre farklı yazıldığı için (870 ad) konu bazında gruplanmıştır; sayılar
  "en az şu kadar belediye" olarak okunmalı.
- "Bizim" belediyenin adı depoda geçmiyor; bizdeki durum yalnız Excel'deki MİS sütunundan alınmıştır. Sütunun
  güncelliği doğrulanmadı.
- Bazı aynı yazılımı kullanan belediye grupları (ör. "Kira Sözleşmelerim" 92 portal) tek bir yazılım firmasının
  menüsünden geliyor; sayının yüksekliği "92 belediye bu işi bilinçli seçti" değil, "o yazılımda hazır geliyor"
  anlamına gelebilir.

---

## A. İnegöl ve Bahçelievler'de olmayan, Türkiye'de örneği bulunan hizmetler

### A1. e-Devlet'te Tahakkuk Bilgileri Sorgulama ve Tahsilat Bilgileri Sorgulama

1. **Tespit:** e-Devlet'te her biri **74 belediyede** var; İnegöl ve Bahçelievler'de yok (ikisi de bu bilgiyi yalnız
   kendi e-Belediye portalında "Tahakkuk Bilgileri", "Tahsilat Bilgileri" adıyla veriyor). Excel e-Devlet
   sayfasında "Tahakkuk Bilgileri Sorgulama ve Ödeme" satırında MİS = **var**.
2. **Önem: 7/10** — Bütün vergi mükelleflerini ilgilendiriyor, veri MİS'te hazır olduğu için geri dönüşü ve riski
   düşük, kazancı geniş.
3. **Neden müdahale edilmeli:** Vatandaş borcunu e-Devlet'te "Borç İşlemleri"nden görüyor ama bu borcun hangi
   tahakkuktan doğduğunu ve geçmiş ödemelerini görmek için ayrı portala, ayrı girişle gitmek zorunda kalıyor.
   Kopukluk, "bu borç nereden çıktı" sorusunu telefona ve masaya taşıyor.
4. **Müdahale edilmezse risk:** Gelirler müdürlüğüne gelen "ödedim ama borç görünüyor" türü başvurular ve itirazlar
   azalmaz; e-Devlet sayısında 74 belediyenin gerisinde kalınır (karşılaştırma sitesinde "bizde olmayanlar"
   listesinin en üstünde bu iki hizmet çıkar).
5. **Yapılırsa kazanç:** MİS'teki mevcut veri ek yazılım geliştirmeden e-Devlet'e açılır; vatandaş borç, tahakkuk ve
   tahsilatı tek yerde görür, gelirler masasındaki "ödeme kaydı sorma" trafiği düşer, e-Devlet hizmet sayısı 2 artar.

### A2. Online imar başvuru zinciri

1. **Tespit:** İki belediyede de imar tarafında yalnız **sorgulama** var (Askıdaki İmar Planı, İmar Durumu, e-İmar).
   **Başvuru** yapan örnekler: **Çorlu** portalında 15'ten fazla ayrı ekran (yapı denetimli/denetimsiz yeni yapı,
   ilave kat, tadilat, isim değişikliği ruhsatı, yıkım ruhsatı, zemin etüdü onayı, kırmızı kot tutanağı, yapı
   aplikasyon ve yol kotu, riskli yapı ruhsatı, muvakkat ruhsat, resmi imar durumu); **Büyükçekmece**'de E-Ruhsat,
   E-İskan, E-Numarataj, E-Ekspertiz, Online Bilirkişi; e-Devlet'te Zeytinburnu'nun "Online Bilirkişi Dosya
   İnceleme Başvurusu". Excel'de Online Yapı Ruhsatı / Kat İrtifakı / Ön Proje / Statik Proje / Numarataj
   satırlarının hepsinde MİS = **yok**.
2. **Önem: 8/10** — Vatandaşın en çok belediyeye gidip geldiği, en çok evrak taşıdığı süreç; ama İmar, Plan Proje ve
   Bilgi İşlem'i birlikte ilgilendiren, Netcad entegrasyonu isteyen ağır bir iş.
3. **Neden müdahale edilmeli:** Ruhsat süreci şu an dilekçe + fiziksel dosya + müdürlükler arası evrak dolaşımıyla
   yürüyor; hangi aşamada beklediği görünmüyor. Online başvuru, eksik evrakı başvuru anında yakalar ve dosyayı
   EBYS'ye baştan dijital sokar.
4. **Müdahale edilmezse risk:** İmar masasındaki yoğunluk ve "dosyam nerede" başvuruları sürer; müteahhit ve mimarlık
   büroları dijital başvuru alan komşu belediyelerle kıyas yapar. **Dikkat:** Excel'in "Otomatik Güncellemeler"
   sayfasına göre Zeytinburnu 13.10.2026'da e-Devlet'teki online imar başvurularını **kaldırdı** — yani iyi
   tasarlanmazsa açılıp kapanan bir hizmete dönüşme riski de gerçek.
5. **Yapılırsa kazanç:** İnegöl ve Bahçelievler'in hiç olmadığı bir alanda öne geçilir; başvuru anında eksik evrak
   kontrolü yapılır, dosya baştan dijital olur, A2'nin altyapısı B3'teki "Başvurum nerede?" ekranını da besler.
   Zeytinburnu örneği, hizmeti kapatmak zorunda kalmamak için önce tek bir başvuru türüyle (ör. numarataj ya da
   isim değişikliği ruhsatı) pilot yapmayı öneriyor.

### A3. e-Devlet'te İşyeri Ruhsatı Başvuru Sorgulama (gerçek + tüzel kişi)

1. **Tespit:** e-Devlet'te yalnız **Zeytinburnu**'nda var. İnegöl ve Bahçelievler bu sorguyu e-Belediye
   portalında veriyor ("İşyeri Ruhsat Sorgulama"). Excel'de MİS = **?**, sorumlu Zabıta.
2. **Önem: 4/10** — Esnafı ilgilendiriyor ama hizmet zaten bir kanaldan veriliyor; kazanç kanal genişletmesi.
3. **Neden müdahale edilmeli:** Esnaf, vergi ve SGK işlemlerini e-Devlet'te yapıyor; ruhsat durumunu da orada görmek
   ayrı portal hesabı açma ihtiyacını kaldırıyor.
4. **Müdahale edilmezse risk:** Büyük bir zarar yok; e-Devlet sayısında küçük bir eksik kalır ve ruhsat durumunu
   sormak için Zabıta'ya telefon gelmeye devam eder.
5. **Yapılırsa kazanç:** Türkiye'de ikinci belediye olunur; ruhsat verisinin MİS'te olup olmadığı netleşir (Excel'deki
   "?" kapanır), bu da A2 için ön çalışma olur.

### A4. Belediye taşınmazı kiracıları için "Kira Sözleşmelerim"

1. **Tespit:** e-Belediye'de **92 portalda** "Kira Sözleşmelerim", ayrıca Muratlı ve Şehzadeler'de "Kira Sözleşme
   Sorgulama" var; İnegöl ve Bahçelievler'de yok. Excel'de bu hizmet için satır yok, bizdeki durumu bilinmiyor.
2. **Önem: 6/10** — Belediyeden dükkan, büfe, otopark kiralayan herkesi ilgilendiriyor; gelir kaybını doğrudan etkiliyor.
3. **Neden müdahale edilmeli:** Kiracı sözleşme bitiş tarihini, artış oranını ve kira borcunu göremeyince ödeme
   gecikiyor ve sözleşme yenileme son güne kalıyor. Bu da Emlak İstimlak müdürlüğünün iş yükünü artırıyor.
4. **Müdahale edilmezse risk:** Kira alacağında gecikme ve sözleşme yenileme yığılması sürer; ecrimisil davalarında
   "bilgilendirilmedim" itirazı kolaylaşır.
5. **Yapılırsa kazanç:** Kiracı sözleşmesini, artışını ve borcunu tek ekranda görür; bitişe 60/30 gün kala bildirim
   (B2) eklenince yenilemeler zamanında yapılır. Excel'e satır eklenip MİS durumu da öğrenilmiş olur.

### A5. Sahipsiz hayvan kısırlaştırma ve evcil hayvan sahiplenme başvurusu

1. **Tespit:** Kısırlaştırma başvurusu **Etimesgut, Nilüfer, Osmangazi** portallarında; sahiplenme e-Devlet'te
   **Keçiören**'de. İki belediye de yalnız e-Devlet'teki "Barınak Hayvanlarına Yönelik İşlemler"i sunuyor.
   Excel'de "Evcil Hayvan Sahiplendirme" ve "Hayvan Kısırlaştırma" MİS = **bilgi eksikliği veri girişi**.
2. **Önem: 6/10** — Toplum sağlığı ve sokak hayvanı nüfusu yasal yükümlülüğü (5199 sayılı Kanun) ile doğrudan bağlı;
   vatandaş hassasiyeti yüksek.
3. **Neden müdahale edilmeli:** Kısırlaştırma talepleri şu an telefon ve sosyal medyadan geliyor; konum ve fotoğraf
   eksik olduğu için ekip aynı hayvanı bulmakta zorlanıyor, talepler kayda geçmiyor.
4. **Müdahale edilmezse risk:** Sokak hayvanı nüfusu kontrolü raporlanamaz, şikayetler CİMER'e taşınır; Veteriner
   İşleri hangi mahallede ne kadar talep olduğunu bilemez.
5. **Yapılırsa kazanç:** Konumlu ve fotoğraflı talep, ekibin rotasını planlamasını sağlar; mahalle bazlı kısırlaştırma
   istatistiği çıkar. B6 (Haybulans) ile aynı altyapıyı paylaşır.

### A6. Moloz / tadilat atığı alım talebi

1. **Tespit:** **Nilüfer** "Tadilat Atığı Toplama ve Ödeme Başvurusu", **Arnavutköy** "Moloz Alım Talebi Başvurusu",
   **Fethiye, Zonguldak** "Katı Atık Başvuru". İki belediyenin portal menüsünde yok. Excel'de "Moloz / Tadilat Atığı
   Hizmetleri" MİS = **var**.
2. **Önem: 5/10** — Süreç bizde zaten var, eksik olan yalnız online başvuru kapısı; emek düşük.
3. **Neden müdahale edilmeli:** Moloz talebi telefonla alınınca adres, hacim ve ücret bilgisi eksik kalıyor; talep
   gecikince vatandaş molozu sokağa bırakıyor.
4. **Müdahale edilmezse risk:** Kaldırım ve yol kenarına bırakılan moloz şikayeti ve zabıta cezası döngüsü sürer.
5. **Yapılırsa kazanç:** MİS'teki süreç online açılır; ücret başvuru sırasında ödenir, ekip talebi adresiyle alır.
   Kaçak moloz, B1'deki haritada da görünür hale gelir.

### A7. Kreş / çocuk bakımevi başvurusu

1. **Tespit:** **Esenyurt** (Kreş Başvurusu + Başvuru Sorgulama), **Büyükçekmece** (Çocuk Bakımevleri Başvuru
   Sorgulama). Excel'de "Kreş / Bakımevi Hizmetleri" MİS = **yok**; "EKLENECEK HİZMETLER" listesinde "Kreş
   Başvurusu" zaten var.
2. **Önem: 5/10** — Çalışan ebeveynler için önemli ama yalnız belediye kreşi olan yerde anlamlı.
3. **Neden müdahale edilmeli:** Kontenjanlı hizmetlerde elden başvuru, "sıra kimde, neden alınmadım" itirazlarına yol
   açar; online başvuru ve puanlama şeffaflık sağlar.
4. **Müdahale edilmezse risk:** Kayıt dönemlerinde yığılma ve kayırma şüphesi; EKLENECEK listesindeki madde
   sonsuza kadar bekler.
5. **Yapılırsa kazanç:** Başvuru, sıra ve sonuç tek ekranda görünür; itirazlar azalır, EKLENECEK listesinden bir
   madde kapanır. İnegöl ve Bahçelievler'in önüne geçilen bir alan olur.

### A8. Sosyal destek talepleri (evde temizlik, taziye evi, masa-sandalye, eşya bağışı, sosyal kart)

1. **Tespit:** Evde temizlik: **Tekirdağ BB, Trabzon BB, Alanya** ("Hizmet Engelsiz Evde Temizlik"). Taziye evi ve
   masa-sandalye talebi: **Büyükçekmece**. Eşya bağışı: **Silifke, Büyükçekmece**. Sosyal kart: **Beşiktaş** (Semt
   Kart), **Alanya** (Hizmet Destek Kart, Ramazan Kart), **Çeşme** (Çeşmekart). Excel'de Bağış / Taziye = **yok
   veya bilgi eksikliği**, Belediye Kartı = **var** (Excel'e göre Bahçelievler'de de var).
2. **Önem: 5/10** — Yaşlı, engelli ve yas tutan ailelere dokunan, görünürlüğü yüksek ama tek tek küçük hizmetler.
3. **Neden müdahale edilmeli:** Bu hizmetler çoğu belediyede "duyan başvurur" düzeyinde; online form olmayınca
   ihtiyaç sahibine ulaşamıyor, talep sayısı da ölçülemiyor.
4. **Müdahale edilmezse risk:** Hizmet var ama kullanılmıyor görünür; bütçe döneminde "talep yok" denip
   kısılabilir.
5. **Yapılırsa kazanç:** Tek bir "Sosyal Destek Talebi" formu ile beş hizmet birden açılır (tür seçimi); talep
   istatistiği bütçe gerekçesi olur. Eşya bağışı, Pamukkale'nin "Sosyal Market"i ve Atakum'un "Paylaşım Merkezi"
   (Excel ÖRNEK sayfası) ile birleştirilebilir.

### A9. Zabıta ceza / tutanak sorgulama

1. **Tespit:** **Gaziantep BB** (Ceza/Tutanak Sorgula, Ceza Tebliğ Al), **Adana BB** (Ceza-Tutanak Belge Sorgula).
   İki belediyede yok; Excel'de satır yok.
2. **Önem: 5/10** — Esnaf ve vatandaşın hukuki süresini ilgilendiriyor; ama tebliğ hukuku nedeniyle dikkatli
   tasarım istiyor.
3. **Neden müdahale edilmeli:** Ceza kesilen kişi tutanağı ve itiraz süresini görmeden ödeme ya da itiraz kararı
   veremiyor; tutanak sureti için belediyeye gelmesi gerekiyor.
4. **Müdahale edilmezse risk:** İtiraz süresi kaçırıldı / tebliğ usulsüz iddiasıyla açılan davalar; ceza tahsilatında
   gecikme.
5. **Yapılırsa kazanç:** Kişi tutanağı, tutarı ve itiraz süresini görür, isterse öder. **Not:** "e-tebliğ" kısmı
   7201 sayılı Tebligat Kanunu ile uyumlu olmalı; ilk aşamada yalnız "sorgulama" yapılması, hukuk müdürlüğü onayıyla
   tebliğe geçilmesi önerilir.

### A10. Online randevu

1. **Tespit:** **Eyüpsultan** (Kentsel Dönüşüm Müdürlüğü Randevu), **Kayseri BB** (Teknik Uygunluk Randevu),
   **Arnavutköy** (Kütüphane Randevu, Nikah İşlemleri & Randevu), **Denizli BB** (Ticari Araç Randevu), **Trabzon
   BB** (Randevu Hizmetleri). İki belediyede yok. Excel EKLENECEK listesinde "Psikolojik Danışman Randevusu" ve
   "Hayvan Bakım Randevusu" var.
2. **Önem: 5/10** — Masa yoğunluğunu doğrudan düşüren, ortak bir altyapıyla birçok müdürlüğe yayılabilen bir hizmet.
3. **Neden müdahale edilmeli:** Randevusuz sistemde vatandaş aynı saatlerde yığılıyor; uzman (imar, kentsel dönüşüm,
   psikolog) zamanını planlayamıyor.
4. **Müdahale edilmezse risk:** Bekleme süresi ve "boşuna geldim" şikayetleri sürer; EKLENECEK'teki iki randevu
   maddesi ayrı ayrı ve uyumsuz yapılır.
5. **Yapılırsa kazanç:** Tek randevu altyapısı (müdürlük + hizmet + takvim) EKLENECEK'teki iki maddeyi ve nikah,
   kentsel dönüşüm görüşmelerini birlikte çözer.

### A11. Borcu yoktur yazısı, ödeme emri / haciz görüntüleme, bütçe bilgileri

1. **Tespit:** "Borcu Yoktur Yazısı" yalnız **Didim**'de; "Haciz Varakaları" **13**, "Ödeme Emirleri" **8**
   portalda (Biga, Efeler, Fethiye...); "Bütçe Bilgileri Sorgulama" **4** (Bozkır, Devrek, Silifke, Uzunköprü);
   "Stratejik Plan" **7**. İki belediyenin portalında hiçbiri yok. Gelir verisi bizde MİS'te var.
2. **Önem: 5/10** — Borcu yoktur yazısı tapu, ihale ve ruhsat işlemlerinde sık istenen bir belge; diğerleri
   şeffaflık.
3. **Neden müdahale edilmeli:** Borcu yoktur yazısı için vatandaş belediyeye gelip sıra bekliyor; ödeme emri ve
   haciz bilgisi görünmeyince borçlu sürecin hangi aşamada olduğunu bilmiyor.
4. **Müdahale edilmezse risk:** Gelirler veznesinde basit bir belge için kuyruk; haciz aşamasına gelmiş borçlarda
   "haberim yoktu" itirazı.
5. **Yapılırsa kazanç:** Barkodlu (zaten var olan Barkodlu Belge Doğrulama ile doğrulanabilen) borcu yoktur yazısı
   online alınır; vezne yükü düşer. Ödeme emrini gören borçlu, haciz aşamasına gelmeden öder.

### A12. Afet gönüllüsü başvurusu

1. **Tespit:** Taranan bütün portallarda yalnız **Beşiktaş**'ta "Afet Gönüllü Başvuru Formu" var. Excel ÖRNEK
   sayfasında **Kadıköy**'ün mahalle afet gönüllüsü, uzman havuzu ve 72 saat planı örnekleri var ama bunlar online
   hizmet değil. Excel'de "Acil Toplanma Alanları" ve "Afet Bilgi Sistemi" MİS = **yok**; EKLENECEK listesinde
   "Afet Toplanma Merkezleri" var.
2. **Önem: 6/10** — Deprem riski yüksek bölgelerde (İstanbul, Bursa) afet anındaki ilk 72 saatin kapasitesini
   belirliyor; olasılığı düşük ama etkisi çok büyük.
3. **Neden müdahale edilmeli:** Afet anında gönüllü ve uzman (doktor, mühendis, telsizci) listesi yoksa koordinasyon
   ilk saatlerde kaybolur; listenin afetten **önce** toplanması gerekiyor.
4. **Müdahale edilmezse risk:** Olası bir depremde Afet İşleri, mahalle bazında kimin ne yapabileceğini bilmeden
   çalışır; EKLENECEK'teki toplanma merkezi maddesi tek başına kalır.
5. **Yapılırsa kazanç:** Mahalle, meslek ve uygunluk bilgisiyle gönüllü havuzu oluşur; B4'teki afet panelinin ilk
   parçasıdır. Türkiye'de ikinci, Bursa ve Anadolu'da ilk örnek olunur. **KVKK:** gönüllü verisi kişisel veridir;
   açık rıza ve saklama süresi aydınlatma metninde yazılmalı.

### A13. e-Devlet'te Kariyer Kapısı - Kamu İşe Alım

1. **Tespit:** **8 belediyede** (Bağcılar, Bodrum, Hatay BB, İzmir BB, Kocaeli BB...) var; İnegöl ve Bahçelievler'de
   yok (Bahçelievler'in portalında "BİKariyer İş Başvurusu" var). Excel MİS = **bilgi eksikliği**.
2. **Önem: 3/10** — Personel alımı belediyede seyrek; Kariyer Kapısı entegrasyonu daha çok kurumun kendi alım
   duyurusu için.
3. **Neden müdahale edilmeli:** Kamu işe alım ilanlarının resmi kanaldan yayımlanması şeffaflık sağlıyor.
4. **Müdahale edilmezse risk:** Düşük; alımlar yine yapılır, yalnız görünürlük az kalır.
5. **Yapılırsa kazanç:** İK alım ilanları resmi kanalda görünür; düşük maliyetli bir e-Devlet sayısı artışı.

### A14. Su abonelik hizmetleri (yapılmaması önerilir)

1. **Tespit:** İki belediyede olmayan e-Devlet hizmetlerinin en yaygınları su ile ilgili: Abonelik Sözleşme Feshi
   (92), Yeni Abonelik (90), Fatura Bilgileri (34), Sayaç Endeks Beyanı (13). İnegöl (BUSKİ) ve Bahçelievler (İSKİ)
   büyükşehirde olduğu için su işi onların değil.
2. **Önem: 2/10** — Bizim belediye büyükşehir içindeyse yetki alanı dışında.
3. **Neden müdahale edilmeli:** Müdahale **edilmemeli**: listede en üstte göründükleri için yanlışlıkla
   önceliklendirilebilirler.
4. **Müdahale edilmezse risk:** Yok. Asıl risk, yetkisi olmayan bir hizmet için emek harcamak.
5. **Yapılırsa kazanç:** Bu madde listeden çıkarılınca karşılaştırmadaki "eksik" sayısı gerçekçi hale gelir.
   (Bizim belediye büyükşehir dışında ve suyu kendisi dağıtıyorsa bu madde 8/10'a çıkar.)

---

## B. Bizim için özgün öneriler (taranan verilerde örneği yok ya da yok denecek kadar az)

### B1. Temiz Sokak Haritası: fotoğraflı çöp ihbarı + GoPro ile otomatik tespit

1. **Tespit:** Taranan 564 + 505 belediyede **hiçbirinde** çöp / temizlik ihbarı yok ("ihbar" geçen yalnız 2 hizmet
   var: Zonguldak "Kaçak Su İhbar", Bafra "Hayvan İhbarı"). "Çöp Toplama Saatleri / Bilgisi" 24 belediyede var
   ama yalnız takvim. Elimizde `gopro-algilama` projesi var: sokak videolarından çöp torbalarını YOLO + BoT-SORT
   ile bulup CSV, kanıt fotoğrafı ve harita üretiyor.
2. **Önem: 8/10** — Türkiye'de örneği olmayan, görünürlüğü çok yüksek, altyapısının bir kısmı bizde zaten yapılmış bir
   hizmet.
3. **Neden müdahale edilmeli:** Temizlik İşleri bugün şikayet gelince ya da sabit rota ile çalışıyor; çöpün nerede
   biriktiğini sistematik olarak görmüyor. Araç kamerasıyla otomatik tespit + vatandaş ihbarı aynı haritada
   birleşince "sıcak noktalar" ve toplama sonrası temizlenip temizlenmediği ölçülebilir.
4. **Müdahale edilmezse risk:** `gopro-algilama` bir iç analiz aracı olarak kalır, vatandaşa dönük bir hizmete
   dönüşmez; çöp şikayetleri CİMER ve sosyal medyada dağınık kalır.
5. **Yapılırsa kazanç:** Vatandaş fotoğraf + konumla ihbar eder, araç kameraları otomatik tespit eder, ekip haritadan
   rota çıkarır; ihbarın "temizlendi" olarak kapanması vatandaşa bildirilir (B2). Türkiye'de ilk olur.
   **Zorunlu KVKK koşulları (proje kuralları):** vatandaşa açık haritada **ham kare veya kanıt fotoğrafı
   gösterilmez**, yalnız nokta / ısı haritası gösterilir; iç kullanımda da fotoğraflarda yüz ve plaka
   bulanıklaştırılır; ham video ve GPS kaydı dışarı çıkmaz, harici servise yüklenmez.

### B2. Mahalle bazlı proaktif bildirim aboneliği

1. **Tespit:** Bildirim tarafında yalnız "SMS İle Borç Bildirim" ve Nilüfer'in "SMS Bilgilendirme İptal Başvurusu"
   var (toplam 5 belediye). Vatandaşın **kendi mahallesi için konu seçerek** abone olduğu bir hizmet hiçbir yerde yok.
2. **Önem: 7/10** — Bütün vatandaşlara dokunan, diğer hizmetlerin (askı ilanı, çöp saati, kira bitişi, randevu)
   değerini katlayan bir altyapı.
3. **Neden müdahale edilmeli:** Askıdaki imar planı 30 gün askıda kalıyor ama ilgili mahalle sakini haberdar
   olmadığı için itiraz süresini kaçırıyor; çöp saati değişince poşetler sokakta bekliyor; vergi taksitleri son gün
   ödeniyor.
4. **Müdahale edilmezse risk:** "Askıya çıktığını duymadım" itirazları ve imar planı davaları; son gün vezne
   yoğunluğu ve gecikme zammı şikayetleri sürer.
5. **Yapılırsa kazanç:** Vatandaş "Mahallem: X; Konular: askı ilanı, çöp saati, yol çalışması, vergi taksiti" seçer;
   ilgili olay olunca SMS / e-posta / uygulama bildirimi gelir. Askı itirazları zamanında yapılır, vezne yükü
   dağılır. **Not:** gönderimler test aşamasında Mailpit gibi bir test sunucusunda denenmeli; abonelik açık rızaya
   dayanmalı ve tek tıkla iptal edilebilmeli.

### B3. "Başvurum nerede?" tek takip ekranı

1. **Tespit:** Takip hizmetleri parça parça: "Evrak Takip" (5), "EBYS Evrak Sorgulama" (10), "İstek & Şikayet
   Sorgula", "Ruhsat Durum Sorgulama" (12), "Kreş Başvuru Sorgulama"... İnegöl'de "E-Başvuru Sorgula" var. Hiçbir
   belediyede **bütün başvuru türleri için tek numara + beklenen bitiş tarihi + hangi masada** gösteren bir ekran
   yok. Excel'de "Evrak Takibi" MİS = **bilgi eksikliği / bilimpte**.
2. **Önem: 7/10** — Bütün müdürlüklerin başvuru yükünü ve "dosyam nerede" telefon trafiğini aynı anda azaltır.
3. **Neden müdahale edilmeli:** Vatandaş hangi başvurusunun hangi sistemde (EBYS, Bilimpte, MİS, Netcad) olduğunu
   bilemiyor; her biri ayrı ekranda ayrı numarayla sorgulanıyor.
4. **Müdahale edilmezse risk:** Çağrı merkezi ve müdürlüklere "başvurum ne oldu" telefonları sürer; A2 ve A7 gibi
   yeni başvuru hizmetleri eklendikçe takip ekranı sayısı da artar.
5. **Yapılırsa kazanç:** Tek ekranda bütün başvurular, aşaması ve beklenen süre görünür; aşama değişince B2 ile
   bildirim gider. A2, A5, A7, A8 hizmetlerinin hepsi bu ekrana bağlanır.

### B4. Afet hazırlık paneli

1. **Tespit:** Afet ile ilgili online hizmet yalnız Beşiktaş'ın gönüllü formu (A12). "Acil Toplanma Alanları" Excel'e
   göre 3 belediyede ama portal menülerinde görünmüyor. "Binamın riski / toplanma alanım / afet sonrası güvendeyim"
   birleşik hizmeti hiçbir yerde yok.
2. **Önem: 7/10** — Olasılığı düşük, etkisi en büyük senaryoya hazırlık; A12 ile birlikte yapılınca maliyeti düşer.
3. **Neden müdahale edilmeli:** Vatandaş en yakın toplanma alanını, binasının kentsel dönüşüm / riskli yapı durumunu
   ve afet sonrası nereye başvuracağını bilmiyor; bu bilgiler afet anında aranınca sistemler zaten çökmüş olur.
4. **Müdahale edilmezse risk:** Afet anında toplanma alanlarında yığılma ve yanlış yönlendirme; afet sonrası hasar
   tespiti için belediyeye kontrolsüz başvuru.
5. **Yapılırsa kazanç:** Adresini giren vatandaş toplanma alanını (adres verisi MİS'te "var"), binası için açılmış
   kentsel dönüşüm / riskli yapı dosyası olup olmadığını görür; afet sonrası "güvendeyim / hasar bildir" formu
   önceden hazır olur. Hafif, statik bir sayfa olarak hazırlanırsa afet anındaki yoğunlukta da açılır.

### B5. Emlak / ÇTV / imar harcı hesaplayıcı

1. **Tespit:** Tarife ve rayiç **sorgulama** her yerde var (Arsa m² değeri 89, ÇTV tarifesi 89 portal...). Bunlardan
   **"vergim / harcım ne kadar olur?"** sonucunu hesaplayan tek örnek Arnavutköy'ün "İmar Durumu & Harç Hesabı".
   Emlak vergisi ve ÇTV hesaplayıcı hiçbir yerde yok. Tarife verisi MİS'te **var**.
2. **Önem: 6/10** — Ev alacak, kiralayacak, inşaat yapacak herkesin sorduğu soru; veri hazır, emek orta.
3. **Neden müdahale edilmeli:** Vatandaş rayiç tablosunu görse bile aşınma payı, kullanım türü ve oranı birleştirip
   hesap yapamıyor; bu yüzden gelirler masasına soruyor.
4. **Müdahale edilmezse risk:** Gelirler masasında "bu ev için ne kadar vergi çıkar" soruları ve beyan hataları sürer.
5. **Yapılırsa kazanç:** Mahalle, cadde, m², yapı yılı ve kullanım türü girilince tahmini emlak vergisi ve ÇTV
   çıkar; beyan öncesi hatalar azalır. Kişisel veri gerektirmez, girişsiz çalışabilir.

### B6. Haybulans mahalle saatleri + hayvan bakım randevusu

1. **Tespit:** Excel EKLENECEK listesinde "Haybulans Mahalle Saat Bilgisi" ve "Hayvan Bakım Randevusu İşlemleri"
   (MİS = yok) var; taranan verilerde **hiçbir belediyede** yok. Excel ÖRNEK sayfasında Ataşehir'in VetMobil'i
   (mahallede mobil muayene) offline örnek olarak duruyor.
2. **Önem: 5/10** — Zaten planlanmış, örneği olmayan, maliyeti düşük bir hizmet.
3. **Neden müdahale edilmeli:** Mobil veteriner aracının hangi gün hangi mahallede olduğu bilinmeyince araç boş
   dönüyor, hayvan sahibi merkeze geliyor.
4. **Müdahale edilmezse risk:** Mobil hizmetin kullanım oranı düşük kalır, aracın verimliliği sorgulanır.
5. **Yapılırsa kazanç:** Takvim + randevu ile araç dolu çalışır; A5 ve A10 altyapısını paylaşır. EKLENECEK
   listesinden iki madde birden kapanır ve Türkiye'de ilk olur.

### B7. Hizmet performans panosu

1. **Tespit:** Portallarda "performans" ya da "açık veri" geçen hizmet **yok** (Excel'e göre Bahçelievler'in Açık
   Veri Portalı sitesinde var ama portal menüsünde yok). İstek / şikayet sistemi 17+ belediyede var ama çözüm
   sürelerini yayımlayan yok.
2. **Önem: 5/10** — Şeffaflık ve iç yönetim aracı; doğrudan vatandaş işlemi değil.
3. **Neden müdahale edilmeli:** Hangi müdürlüğün talepleri kaç günde çözdüğü ölçülmeden iyileştirme hedefi
   konamıyor; vatandaş da talebinin ne kadar süreceğini bilmiyor.
4. **Müdahale edilmezse risk:** Stratejik plan ve faaliyet raporundaki hedefler ölçülemez kalır.
5. **Yapılırsa kazanç:** Talep türü ve mahalle bazında ortalama çözüm süresi, açık / kapalı talep sayısı
   yayımlanır. **KVKK:** yalnız sayım ve ortalama; ad, adres, T.C. kimlik no gibi alanlar hiçbir şekilde
   yayımlanmaz.

### B8. Erişilebilir e-Belediye

1. **Tespit:** Portallarda "engelli", "işaret dili", "sesli" geçen hizmet **yok**. Excel ÖRNEK sayfasında Çankaya'nın
   offline "Sesli Kütüphane"si var. Excel'de "Engelli ve Özel Destek Hizmetleri" MİS = **yok**.
2. **Önem: 5/10** — Nüfusun küçük ama hizmete en çok ihtiyaç duyan kesimi; yasal erişilebilirlik yükümlülüğü var.
3. **Neden müdahale edilmeli:** İşitme engelli vatandaş çağrı merkezini, görme engelli vatandaş karmaşık portal
   menüsünü kullanamıyor.
4. **Müdahale edilmezse risk:** Bu vatandaşlar e-Belediye'nin dışında kalıyor; işlem için yakınlarına bağımlı oluyor.
5. **Yapılırsa kazanç:** Belirli saatlerde işaret dili bilen personelle görüntülü destek, ekran okuyucuya uygun
   basit menü; Türkiye'de örneği olmayan bir hizmet.

### B9. Ödünç eşya / alet kütüphanesi rezervasyonu

1. **Tespit:** Taranan verilerde yok. Excel ÖRNEK sayfasında Çankaya'nın "Oyuncak Kütüphanesi" offline örnek. Kütüphane
   tarafında MİS = **var** (üyelik altyapısı hazır).
2. **Önem: 4/10** — Hoş, görünür, ama hayati olmayan bir hizmet.
3. **Neden müdahale edilmeli:** Matkap, merdiven, çocuk oyuncağı, kamp malzemesi gibi az kullanılan eşyaların
   paylaşımı hane harcamasını ve atığı azaltıyor.
4. **Müdahale edilmezse risk:** Düşük; yalnız fırsat kaçar.
5. **Yapılırsa kazanç:** Mevcut kütüphane üyelik ve katalog altyapısına "eşya" türü eklenerek az emekle açılır;
   iklim / atık hedefleriyle bağ kurulur.

### B10. Kurum içi dijital asistan

1. **Tespit:** Portallarda "asistan" geçen hizmet yok (Excel'e göre Hatay Belen'in sitesinde "Belen Asistan" var).
   Excel'de "Dijital Asistan" MİS = **yok**.
2. **Önem: 4/10** — Faydalı ama yanlış bilgi verme riski olan, dikkatli kurulması gereken bir hizmet.
3. **Neden müdahale edilmeli:** Vatandaş hangi hizmetin hangi ekranda olduğunu bulamıyor; Keçiören'in e-Devlet'teki
   "Hangi Hizmeti Nasıl Alabilirim?" hizmeti aynı ihtiyacın sonucu.
4. **Müdahale edilmezse risk:** "Nereden yapacağım" telefonları sürer; ama aceleyle kurulan bir asistan yanlış
   bilgi verirse daha büyük zarar doğar.
5. **Yapılırsa kazanç:** Asistan yalnız hizmet rehberini arayan, kişisel veri istemeyen ve vatandaşı doğru ekrana
   yönlendiren bir yardımcı olarak kurulursa risk düşük kalır. **Kural:** vatandaş mesajları harici yapay zekâ
   servisine gönderilmeden önce kurum onayı alınmalı; mümkünse kurumun kendi sunucusunda çalışmalı.

### B11. Ücretsiz Wi-Fi noktaları haritası

1. **Tespit:** Excel EKLENECEK listesinde "Ücretsiz Wi-Fi Noktaları" (MİS = yok); taranan verilerde yok. Excel
   ÖRNEK sayfasında Arnavutköy ve Zara'nın offline örnekleri var.
2. **Önem: 3/10** — Yalnız Wi-Fi altyapısı varsa anlamlı, küçük bir bilgi hizmeti.
3. **Neden müdahale edilmeli:** Kurulan Wi-Fi noktaları bilinmeyince yatırım kullanılmıyor.
4. **Müdahale edilmezse risk:** Düşük; altyapı az kullanılır.
5. **Yapılırsa kazanç:** Kent rehberine bir katman olarak eklenir (Netcad); EKLENECEK listesinden bir madde düşük
   maliyetle kapanır.

---

## Ek: İki belediye arasındaki farklar (bilgi için)

- **e-Devlet:** 43 hizmet ortak. Yalnız İnegöl'de: Mezar Yeri Sorgulama (Türkiye'de tek). Yalnız Bahçelievler'de:
  e-Belediye Hizmetleri yönlendirmesi. ÇTV bildirimi ikisinde de var, yalnız adı farklı yazılıyor.
- **e-Belediye portalı:** İnegöl 36, Bahçelievler 21 hizmet. İnegöl'ün öne çıkanları: Online Nikah Başvurusu,
  Mezarlık Bilgi Sistemi (MEBİS), Faaliyet / Etkinlik Başvurusu, Kurs Başvurusu, Meclis / Encümen gündem ve kararları,
  İhaleler, Dijital İmar. Bahçelievler'in öne çıkanları: BİKariyer İş Başvurusu, Bilgi Edinme Başvurusu, İşyeri
  Ruhsat Başvurusu, İmar Durumu, Ödeme Noktaları.
