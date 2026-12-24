# e-Belediye taraması kontrol raporu — 22.12.2026

**Kapsam:** `docs/veri/ebelediye/` verisi (`main`, son e-Belediye taraması 21.12.2026 07:53–09:03 UTC),
`.github/workflows/ebelediye.yml` çalışma geçmişi, son işin kaydı, `tarayici/ebelediye.py` portal seçme mantığı
ve test paketi.

## Genel durum

| Gösterge | Değer |
|---|---|
| Son 4 zamanlanmış çalışma (18–21.12) | Hepsi başarılı; Chromium kurulumu başarılı, `--js` açık |
| 17.12 çalışması | "Sonuçları kaydet" adımında başarısız; sonradan eklenen yeniden deneme döngüsüyle tekrarlanmadı |
| Bugünkü (22.12) çalışma | Henüz başlamadı (kontrol 05:33 UTC). Cron 01:40 UTC, GitHub gecikmesiyle son günlerde 07:00–07:52 UTC arası başlıyor; olağan |
| Taranan / portalı okunan belediye | 1408 / 518 (%37) |
| Toplam hizmet | 5825 |
| Portalı bulunamayan / portalı olup okunamayan | 781 / 137 |
| Tarama hata sayısı (16.12 → 21.12) | 8 → 13 → 18 → 8 → 13 → 22 → **28** |
| Test paketi | 196 geçti, 3 atlandı (Playwright yerelde kurulu değil) |

Altyapı sağlıklı; sorunlar **veri kalitesinde**. Aşağıdaki bulgular ciddiyet sırasına göredir.

---

## 1. Hizmet olaylarının %90'ı gerçek değişiklik değil, portal adresinin değişmesinden doğuyor

> **Durum (22.12): düzeltildi** — ayrı portal açılmazsa site içi sayfaya geçilmiyor; adres değişip liste büyük ölçüde
> başka olduğunda hizmet farkı olay sayılmıyor (`adresi_degisen`). Geçmiş taramalarda denendi: 157 olaydan 104'ü elenirdi.

**Tespit:** `olaylar.json`'daki 145 hizmet olayının (75 eklendi, 69 kaldırıldı, 1 ad değişti) **131'i** yalnız 7
belediye-gününden geliyor. Bunların çoğunda aynı taramada portal adresi değişmiş:

| Belediye | Tarih | Olay | Olaylardaki sunucular |
|---|---|---|---|
| Kilis | 16.12 | 40 | `www.kilis.bel.tr` → `ebelediye.kilis.bel.tr` |
| Muratlı | 18.12 | 36 | `webportal.` / `tahsilat.` / `www.` → `ebelediyem.muratli.bel.tr` |
| Sivrihisar | 16.12 | 15 | `sivrihisar.bel.tr` → `ebelediye.sivrihisar.bel.tr` |
| Ilgaz | 20.12 | 13 | `online.ilgaz.bel.tr` → `www.ilgaz.bel.tr/EBelediye/...` (12 kaldırıldı, 1 eklendi) |
| Ilgaz | 21.12 | 12 | aynı 12 hizmet geri "eklendi" |
| Söke, Pınarhisar | 18–19.12 | 8, 7 | aynı sunucu, hizmet anahtarları değişmiş |

Ilgaz'ın 12 hizmeti 20.12'de "kaldırıldı", 21.12'de birebir aynı adlarla "eklendi" — iki gün üst üste sahte olay.

Mekanizma (`tarayici/ebelediye.py:354-435`): önceki adres (`onceki`) açılamazsa arama baştan yapılır; ayrı portal
bulunamazsa yedekte tutulan **site içi sayfa** (`yedek`) kabul edilir ve hizmet listesi onunla değiştirilir.
Adres değiştiğinde liste `fark.py`'de olağan fark gibi karşılaştırıldığı için eski listenin tamamı "kaldırıldı",
yenisi "eklendi" olur. `HIZMET_SURUMU` için var olan "ilk okumada olay üretme" korumasının portal adresi
değişimi için karşılığı yok.

**Önem: 8/10** — Projenin asıl ürünü "hangi belediye ne zaman hizmet ekledi/kaldırdı" sorusu; olayların onda
dokuzu yanlışsa bu soru şu an güvenilir cevaplanamıyor, her yeni adres değişikliğinde de tekrarlanıyor.

**Neden müdahale edilmeli:** Olaylar sitenin "Son değişiklikler" sayfasını, istatistikleri ve e-posta bildirimlerini
besliyor. Geçici bir ağ hatası (Ilgaz'da `online.ilgaz.bel.tr`'nin bir gün açılmaması) bile, iyi bir portal listesini
daha kötü bir site sayfasıyla değiştiriyor; ertesi gün tersine dönüyor. Yani hata hem veri kaybı (doğru liste
siliniyor) hem de sahte bildirim üretiyor.

**Müdahale edilmezse risk:** Her gün birkaç belediyede adres oynadıkça e-posta alıcıları "X belediyesi 40 hizmeti
kaldırdı" gibi yanlış bildirimler almaya devam eder; birkaç yanlış bildirimden sonra bildirimler okunmaz hale gelir ve
gerçek değişiklikler gözden kaçar. `olaylar.json` geçmişi de kalıcı olarak kirlenir (git geçmişi verinin yedeği olduğu
için temizlemek elle iş gerektirir).

**Yapılırsa kazanç:** (a) Önceki adres **ayrı portal** iken yalnız ağ hatasıyla açılmadıysa yeni arama yapılmayıp
önceki liste korunursa Ilgaz tipi gidip gelme biter. (b) Portal adresi değiştiği taramada liste farkı olay sayılmazsa
(`hizmet_surumu` gibi belediye kaydına "adres değişti, ilk okuma" işareti) Kilis/Muratlı/Sivrihisar tipi 91 olay
hiç oluşmazdı. Sonuçta olay listesi gerçek değişikliklerden oluşur ve e-posta bildirimleri yeniden anlamlı olur.

---

## 2. Ilgaz kaydı yanlış bir sayfaya ("Nikah İşlemleri") takılı kaldı

> **Durum (22.12): düzeltildi** — Ilgaz elle girildi; ayrıca önceki adresi site içi sayfa olan belediyelerde (şu an 52)
> ayrı portal her taramada yine aranıyor.

**Tespit:** `durum.json`'da Ilgaz'ın adresi şu an
`https://www.ilgaz.bel.tr/EBelediye/Nikahİşlemleri/tabid/18690/Default.aspx`, `kaynak: onceki`. Belgelerde
(`belgeler/ebelediye.md`, "Adres doğrulama") "Evlendirme Hizmetleri sayfası" türü adresler tam da reddedilmesi
gereken örnek olarak geçiyor. 20.12'de yedek olarak alınan bu adres, "önceki adres yeniden araştırılmaz" kuralı
(`ebelediye.py:352-355`) yüzünden kalıcılaştı; asıl portal `online.ilgaz.bel.tr/ebelediye/` bir daha denenmiyor.

**Önem: 6/10** — Tek belediyeyi etkiliyor, ama bulgu 1'deki mekanizmanın kalıcı iz bıraktığını ve kendiliğinden
düzelmeyeceğini gösteriyor.

**Neden müdahale edilmeli:** `onceki` yolu yalnız açılıp açılmadığına ve doğrulamaya bakıyor; site içi sayfanın ayrı
portala göre ikinci sınıf olduğu bilgisi kayıtta saklanmadığı için sonraki taramalar daha iyisini aramıyor. Aynı şey
yedeğe düşen her belediyede olabilir.

**Müdahale edilmezse risk:** Ilgaz'ın listesi site sayfasının içeriğine bağlı kalır; sayfa değiştikçe yeni sahte
olaylar üretir. Benzer şekilde yedeğe düşen başka belediyeler de sessizce kalitesiz adreslere sabitlenir.

**Yapılırsa kazanç:** Kısa vadede `tarayici/ebelediye_adresleri.json`'a
`"ilgaz-belediyesi": "https://online.ilgaz.bel.tr/ebelediye/"` eklenerek düzeltilir. Kalıcı çözüm: `onceki` adres
site içi sayfaysa (`ayri_portal_mi` yanlış) ayrı portal aramasına yine de devam edilmesi; böylece yedeğe düşen
kayıtlar portal yeniden açıldığında kendiliğinden düzelir.

---

## 3. Bazı belediyelerde haber ve ilan başlıkları "hizmet" olarak kayıtlı

**Tespit:** Tek hizmeti olan 11 belediyenin bir kısmında kayıtlı "hizmet" aslında haber/ilan:

| Belediye | Adres | Kayıtlı "hizmet" |
|---|---|---|
| Gebze | `gebze.bel.tr/ebelediye.html` | "Gebze'de 241 Hektar Alanda İmar Uygulaması" (`/haber/...`) |
| Alaplı | `alapli.bel.tr/e-belediye` | "Kurum İçi Zabıta Memuru Alımı Başvuru Listesi" |
| Kazancı | `kazanci.bel.tr/tag/e-belediye/` (etiket sayfası) | "Uygulama İmar Planı Değişikliği Raporu" |
| Akşehir | `aksehir.bel.tr/e-belediye/e-proje` | "Başvuru Klavuzunu Buradan İndirebilirsiniz" |

21.12 olaylarında da Gebze için "Gebze'de 241 Hektar Alanda İmar Uygulaması" **eklendi**, "Araç Kiralama Hizmeti
Alınacaktır" **kaldırıldı** görünüyor. 8 kelime / tarih süzgeci bu başlıkları yakalamıyor; `/haber/` yolu ve
`/tag/` sayfaları ayrıca elenmiyor.

**Önem: 5/10** — Az sayıda belediye, ama her haber yenilendiğinde sahte olay ve sitede "bu belediye bu hizmeti
sunuyor" yanlış bilgisi üretiyor.

**Neden müdahale edilmeli:** Site içi e-Belediye sayfaları haber kutusu içerdiğinde ayrıştırıcı bu linkleri hizmet
sanıyor. Haber akışı her gün değiştiği için bu belediyeler kalıcı bir olay kaynağı.

**Müdahale edilmezse risk:** "Hizmetler" ve "Karşılaştır" sayfalarında olmayan hizmetler (zabıta alımı, imar
haberi) "özgün hizmet" gibi görünür; Gebze tipi her haber değişikliği bildirime düşer.

**Yapılırsa kazanç:** `ebelediye_ayristir.py`'de URL yolunda `/haber/`, `/haberler/`, `/duyuru/`, `/ilan/`, `/tag/`
geçen linklerin ve "alınacaktır", "alımı", "ihale" gibi ilan kalıplarının elenmesi, ayrıca `/tag/` sayfalarının
portal adayı olmaması. Bu belediyelerin kaydı ya doğru portala gider ya da "okunamadı" olur; sahte hizmet ve olay
kalkar.

---

## 4. Hata sayısı artıyor; 4 belediye 5 gündür okunamıyor

**Tespit:** Tarama başına hata 16.12'de 8 iken 21.12'de 28. 21.12 hatalarının 18'i "e-Belediye portalı bulunamadı",
çoğu daha önce okunan **site içi sayfalar** (Beyoğlu `beyoglu.bel.tr/e-belediye/`, Fatsa, Siverek...). Liste
korunuyor (`son_basarili_tarama` 20.12), veri kaybı yok. Son 3 taramanın hepsinde hata veren: Çardak, İyidere,
Tavşanlı, Tirebolu (son başarılı okuma 16.12). Güzelbahçe ve Söke'de `ConnectTimeout`, Orhangazi'de `500` hatası var.

**Önem: 4/10** — Koruma mekanizması çalışıyor; şimdilik yalnız tazelik sorunu.

**Neden müdahale edilmeli:** Site içi sayfalardan okunan belediyeler, site yeniden tasarlandığında ya da sayfa
GitHub'ın yurt dışı IP'lerine kapandığında "bulunamadı"ya düşüyor; bulgu 1 nedeniyle de ertesi gün başka bir adres
bulunursa toplu sahte olay üretiyor. Artış eğilimi bu belediyelerin sayısının büyüdüğünü gösteriyor.

**Müdahale edilmezse risk:** Hata sayısı büyüdükçe "daha önce okunanların yarısından azı okunabildi" toplu erişim
korumasına yaklaşılmaz (518'in yarısı uzak), ama okunamayan belediyelerin listesi sitede günlerce eskimiş olarak
"güncel" görünür. Çardak/Tirebolu gibi kalıcı arızalar kimse bakmazsa haftalarca böyle kalır.

**Yapılırsa kazanç:** 3 günden uzun süredir okunamayan belediyeler için iş özetine ayrı bir uyarı satırı eklenirse
kalıcı arızalar görünür olur ve elle adres girilerek (`ebelediye_adresleri.json`) hızla kapatılır.

---

## 5. 21 JavaScript portalı robots.txt 401 döndürdüğü için hiç okunmuyor

**Tespit:** `okunamayanlar.json`'daki "portal JavaScript ile çalışıyor; tarayıcıyla taranmadı" kayıtlarının **21'inin
tamamı** aynı nedenle: "robots.txt erişimi reddedildi (HTTP 401); sunucu taranmadı". Adresler aynı yazılımın izini
taşıyor (`/page/AnaSayfa`; Kozan, Yumurtalık, Çay, İspir, Oltu, Yahşihan, Ç. Ayvacık...). JS ile okunan belediye
sayısı 4–6'da kalıyor.

**Önem: 3/10** — Bilinçli, belgelenmiş ve temkinli bir tercih; hata değil, kapsam kaybı.

**Neden müdahale edilmeli:** RFC 9309 (2.3.1.3) robots.txt'nin 4xx ile alınamamasını "dosya yok" sayar ve taramaya
izin verir; proje 401/403'ü daha katı yorumlayıp sunucuyu hiç taramıyor (`belgeler/ebelediye.md` tablosu). Bu,
tek bir yazılım ailesinin tümünü kapsam dışında bırakıyor.

**Müdahale edilmezse risk:** Bu 21 belediyenin hizmetleri hiç görünmez; JS desteği için kurulan Chromium adımı
pratikte birkaç belediyeye yarar.

**Yapılırsa kazanç:** İki seçenek var, karar size ait: (a) mevcut temkinli tutumu korumak; (b) bu yazılımın menüyü
aldığı API'yi bulup Sampaş/Belsoft gibi yazılıma özel okuyucu yazmak — bu, tarayıcı açmadan ve robots.txt kuralını
gevşetmeden 21 belediyeyi kapsama alabilir. 401/403'ü "izin var" saymayı önermiyorum: sunucu açıkça erişimi
reddediyor.

---

## Önerilen sıra

1. **Hemen:** Ilgaz için elle adres (bulgu 2) — tek satırlık değişiklik.
2. **Bu hafta:** Portal adresi değişiminde olay üretmeme ve ayrı portal geçici açılmadığında yedeğe düşmeme (bulgu 1).
3. Haber/ilan süzgeci (bulgu 3), ardından kronik hata uyarısı (bulgu 4).
4. JS portalları için karar (bulgu 5).
