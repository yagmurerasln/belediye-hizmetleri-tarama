# e-Belediye taraması: Excel çalışmasıyla karşılaştırma (18.12.2026)

**Kapsam:** `excel/e-devlet-calismasi.xlsm` dosyasındaki elle hazırlanmış iki sayfa, e-Belediye taramasının son
durumuyla (`docs/veri/ebelediye/durum.json` ve `okunamayanlar.json`, tarama 18.12.2026 07:11 UTC) karşılaştırıldı:

- **"e-belediye hizmetleri"**: 31 ilçe belediyesi, belediye başına 2–32 hizmet grubu (X işaretli).
- **"BŞ E BELEDİYE"**: 28 büyükşehir belediyesinin sitelerindeki kategori ve hizmet listesi.

Yüklenen dosya repodaki `excel/e-devlet-calismasi.xlsm` ile bayt bayt aynı. Excel'deki işaretler güncel
olmayabilir. Bu yüzden karşılaştırmayı "tarama bu belediyenin portalını buldu mu, makul sayıda hizmet okudu mu?"
sorusuna dayandırdım, hizmetleri tek tek eşleştirmedim. Excel hizmet gruplarını kendi adlarıyla tutuyor
("Arsa/Bina Rayiç Değerleri"), portallar ise kendi adlarını kullanıyor ("Arsa m² Rayiç Değerleri"). Hizmet hizmet
eşleştirmek için bir eşleşme tablosu gerekir (bkz. Bulgu 7).

## Özet

| Excel'deki 31 ilçe | Sayı | Belediyeler |
|---|---|---|
| Portal okunuyor, hizmet sayısı makul | 14 | Arnavutköy (38), Bahçelievler (21), Nilüfer (29), Osmangazi (16), Yıldırım (19), İnegöl (36), Pursaklar (5), Etimesgut (11), Meram (29\*), Karşıyaka (19), Atakum (19), Seyhan (13), Kepez (11), Alanya (9\*) |
| Portal okunuyor ama **yanlış adresten / çok az** | 3 | Fatih (1), Selçuklu (1), Çankaya (3) |
| Portal bulundu, **bağlantı zaman aşımı / 504** | 8 | Bağcılar, Zeytinburnu, Şişli, Keçiören, Konak, Yüreğir, Çukurova, Manavgat |
| Portal bulundu, hizmet listesi okunamadı | 1 | Karatay (giriş gerekiyor olabilir) |
| **Portal bulunamadı** | 4 | Trabzon Ortahisar, İlkadım, Canik, Kadirli |
| Eşleşmeyen | 1 | Excel'de "TRAB/ORTAHİSAR" Trabzon'dur, Nevşehir Ortahisar değil (sorun yok, yalnızca not) |

\* site içi sayfadan okunuyor, listede hizmet olmayan öğeler de var (Bulgu 6).

Büyükşehirlerde 28 belediyenin 12'sinin portalı okunuyor. 16'sı okunamıyor: 9'unda zaman aşımı / 504 / 403
var (İstanbul, Ankara, Kocaeli, Manisa, Aydın, Kahramanmaraş, Eskişehir, Malatya; Antalya'da sertifika hatası),
7'sinde portal bulunamadı ya da JavaScript ile çalışıyor (Şanlıurfa, Mersin, Samsun, Sakarya, Van, Muğla, Mardin,
Ordu). Excel'deki büyükşehir listeleri sitenin tüm hizmetlerini içeriyor (İstanbul 170, Konya 305). e-Belediye
portalının hizmet sayısıyla doğrudan karşılaştırılamaz.

| # | Bulgu | Önem | Durum |
|---|---|---|---|
| 1 | Site içi sayfa bir kez seçilince ayrı portal bir daha aranmıyor (51 belediye; Fatih örneği) | 7/10 | **Düzeltildi** |
| 2 | Yurt dışı IP engeli / zaman aşımı: Excel'deki ilçelerin 8'i, büyükşehirlerin 9'u okunamıyor | 7/10 | Açık |
| 3 | Tekirdağ BŞB'nin elle girilen adresi ana sayfaya düşüyor, haber/ilan başlıkları hizmet sayılıyor | 6/10 | Açık |
| 4 | Ayrı portalın alt sayfası kayıtlı kalınca tek hizmet okunuyor (Selçuklu) | 5/10 | **Düzeltildi, canlı doğrulandı** |
| 5 | Excel'de hizmeti olan 4 ilçenin portalı bulunamıyor (İlkadım, Kadirli, Canik, Trabzon Ortahisar) | 5/10 | Kısmen: 2 adres elle eklendi |
| 6 | Site içi sayfalarda hizmet olmayan öğeler okunuyor (Meram, Alanya) | 4/10 | Açık |
| 7 | Excel'in e-Belediye sayfaları otomatik karşılaştırılamıyor | 3/10 | Açık |

---

## Bulgu 1: Site içi sayfa bir kez seçilince ayrı portal bir daha aranmıyor (7/10, düzeltildi)

**Tespit:** Fatih Belediyesi'nin kayıtlı adresi `https://www.fatih.bel.tr/tr/main/pages/online-islemler/1999`.
Bu adres sitenin bir tanıtım sayfası ve buradan tek "hizmet" okunuyor: **"Başvur"**. Oysa bu linkin gittiği yer
asıl portal: `https://ebelediye.fatih.bel.tr/Giris/Index/?returnURL=/Borc/Index`. Aynı yazılımı kullanan
Bahçelievler'den (`ebelediye.bahcelievler.bel.tr/Giris/Index/...`) 21 hizmet okunuyor. Excel'de Fatih için 6 hizmet
grubu işaretli.
Neden `tarayici/ebelediye.py` → `portal_bul` içinde: önceki adres açılıp hizmet verdiği sürece **hiç sorgusuz**
kabul ediliyordu (`if s := await dene(onceki, "onceki"): return s`). "Ayrı portal tercih edilir" kuralı yalnız ilk
aramada uygulanıyordu. İlk tarama günü ayrı portal açılmadıysa (zaman aşımı) site içi sayfa seçiliyor, sonra da
kalıcı oluyordu. `durum.json`'da **51 belediye** (508'in %10'u) site içi sayfadan okunuyor. Bunlardan biri
Tekirdağ'ın ana sayfası (Bulgu 3). Kazancı (`/tag/e-belediye/`) ve Azatlı (`/haber/e-belediye`) haber ya da etiket
sayfası.

**Önem: 7/10.** Belediyelerin onda birini etkiliyor, kendiliğinden hiç düzelmiyor ve hata görünmüyor:
"okunamayanlar" listesine düşmeden yanlış veri gösteriliyor.

**Neden müdahale edilmeli:** Site içi tanıtım sayfası hizmet listesi değil, portala giden link sayfası. Fatih
örneğinde portalın 20 küsur hizmeti yerine bir düğme metni ("Başvur") kaydediliyor. Sitedeki "Karşılaştır" ve
"Hizmetler" sayfaları bu veriyle Fatih'te neredeyse hiç e-Belediye hizmeti yokmuş gibi gösteriyor. Belediye
sitesini yenileyip sayfa adresini değiştirene kadar da durum değişmiyor.

**Müdahale edilmezse risk:** Excel'deki 31 ilçeden ikisi (Fatih, Meram), büyükşehirlerden dördü (Diyarbakır 1,
Kayseri, Denizli, Trabzon) site içi sayfada takılı. Bu belediyelerle ilgili "hangi hizmet bizde yok" sorusunun
cevabı yanlış çıkar. Belediye sitesinin menüsü değiştiğinde de site içi sayfadaki her menü değişikliği sahte
"hizmet eklendi/kaldırıldı" e-postası olarak gelir.

**Yapılırsa kazanç:** Önceki adres site içi sayfaysa artık yedekte tutuluyor ve ayrı portal yine aranıyor.
Bulunursa o alınıyor, bulunamazsa önceki sayfa aynen kullanılmaya devam ediyor (bugünkünden kötü sonuç çıkmaz).
Ayrı portal adresi önceden kayıtlıysa yeniden aranmıyor. Portal başka bir sunucuya geçtiğinde, eski ve yeni
listenin farkı "hizmet eklendi/kaldırıldı" olayı sayılmıyor (`_portal_degisimini_isle`). Böylece 51 belediyenin
geçişi sahte bildirim yağmuruna dönüşmüyor. Testler:
`test_site_ici_sayfa_yerine_ayri_portal_tercih_edilir`, `test_portal_baska_sunucuya_gecince_hizmet_farki_bildirilmez`.

> **Canlı kontrol (Fatih):** `ebelediye.fatih.bel.tr/` ve `.../Giris/Index/?returnURL=/Borc/Index` artık
> `www.turkiye.gov.tr/fatih-belediyesi` adresine yönleniyor. Fatih kendi portalını kapatmış, e-Belediye işlemleri
> e-Devlet'e taşınmış. Sitedeki tek "Başvur" linki de bu yüzden e-Devlet'e çıkıyor. Fatih e-Belediye taramasından
> çıkarıldı (`ebelediye_adresleri.json`: `"fatih-belediyesi": null`). Kayıt bir sonraki taramada olay
> üretmeden silinir, Fatih'in hizmetleri e-Devlet kaynağında izlenmeye devam eder. Düzeltme yine gerekli:
> kalan 50 site içi kayıttan ayrı portalı olanlar (ör. Alanya → `webportal.alanya.bel.tr`) bu kuraldan yararlanır.

## Bulgu 2: Yurt dışı IP engeli / zaman aşımı (7/10, açık)

**Tespit:** Excel'deki ilçelerden 8'inin portalı bulunmuş ama açılmıyor:
Bağcılar (504), Zeytinburnu, Şişli, Keçiören, Konak, Çukurova, Manavgat (ConnectTimeout), Yüreğir (504).
Büyükşehirlerde İstanbul (`fys.ibb.istanbul`), Ankara, Kocaeli, Manisa, Aydın, Kahramanmaraş, Eskişehir ve Malatya
aynı durumda. Bu oturumdan (yurt dışındaki bir sunucudan) denedim: Bağcılar, Keçiören ve Arnavutköy 13–15 saniyede
zaman aşımına uğradı, Manavgat bağlantıyı hemen kesti. Aynı sunucudan Meram'ın sitesi 1,3 saniyede açıldı. Bu
tablo engelin ağ katmanında, büyük olasılıkla yurt dışı IP filtresinde olduğunu gösteriyor. `belgeler/ebelediye.md`
→ "Sınırlar" bölümünde bu durum zaten yazılı.

**Önem: 7/10.** Excel çalışmasının odaklandığı büyük ilçe ve büyükşehirlerin dörtte biri ile yarısı arasında bir
kısmı hiç okunamıyor. Kodla çözülemez, altyapı kararı gerektirir.

**Neden müdahale edilmeli:** GitHub Actions sunucuları yurt dışında. İstanbul ve Ankara'nın büyük ilçe
belediyeleri ile büyükşehir belediyeleri tam da Excel çalışmasının karşılaştırma yaptığı belediyeler. Bunlar
okunamayınca karşılaştırma küçük belde ve ilçelerle sınırlı kalıyor. Arnavutköy bugün okunuyor ama kaydı
`onceki` kaynaklı. Engel kalıcılaşırsa kayıt "açılmadı" hatasıyla dondurulur, yeni hizmetler görünmez.

**Müdahale edilmezse risk:** Bu belediyeler hizmet eklese ya da kaldırsa da hiçbir bildirim gelmez. Sitede bu
belediyeler "portal okunamadı" olarak kalır ve çalışmanın en çok ilgilenilen kısmı boş görünür.

**Yapılırsa kazanç:** e-Belediye iş akışını Türkiye'deki bir sunucuda çalıştırmak bu engeli kaldırır.
`belgeler/tasima.md` ve `sunucu/` altındaki Docker kurulumu bunun için hazır. GitHub'da kendi sunucusunda
çalışan bir runner (self-hosted runner) da olur. Böylece 8 ilçe ve 9 büyükşehir için hizmet listesi ve değişiklik
bildirimi gelmeye başlar. Kurum sunucusu kullanılacaksa bilgi işlem onayı gerekir.

## Bulgu 3: Tekirdağ BŞB'nin elle girilen adresi ana sayfaya düşüyor (6/10, açık)

**Tespit:** `tarayici/ebelediye_adresleri.json:157` →
`"tekirdag-buyuksehir-belediyesi": "https://ebelediye.tekirdag.bel.tr/"`. Bu adres `https://www.tekirdag.bel.tr`
ana sayfasına yönleniyor. Elle girilen adresler doğrulanmadığı için ana sayfa portal gibi okunuyor. 24 "hizmet"in
arasında "Stratejik Plan", "Otopark Yönetmenliği", "Tüm İlanlar", "KONYA MEVLANA KÜLTÜR GEZİLERİ BAŞVURU FORMU",
"HPV AŞISI BAŞVURU FORMLARI" var, aynı hizmetin büyük ve küçük harfli iki kopyası da var ("Hızlı Borç Öde" / "HIZLI
BORÇ ÖDEME"). Otomatik aramadaki "sitenin ana sayfası portal sayılmaz" kuralı (`test_sitenin_ana_sayfasi_portal_sayilmaz`)
tam bu Tekirdağ örneğiyle yazılmış, ama elle girilen adreste uygulanmıyor.

**Önem: 6/10.** Tek belediye, ama büyükşehir. Hata her gün tekrarlanıyor ve ana sayfadaki duyuru değişiklikleri
sahte olay üretiyor.

**Neden müdahale edilmeli:** Ana sayfadaki duyuru ve kampanya linkleri haftalık değişir. Her değişiklik
"Tekirdağ BŞB hizmet ekledi/kaldırdı" olayı olarak e-postaya ve "Son değişiklikler" sayfasına düşer.

**Müdahale edilmezse risk:** Değişiklik e-postalarında Tekirdağ'dan gelen "Konya Mevlana Kültür Gezileri Başvuru
Formu eklendi" gibi olaylar bildirimlere güveni azaltır. Gerçek bir değişiklik bu gürültünün arasında gözden kaçar.

**Yapılırsa kazanç:** Doğru portal adresi biliniyorsa (ör. Tekirdağ'ın Belsoft ya da Kent portalı) elle girilir,
bilinmiyorsa kayıt `null` yapılır. Bu oturumdan `tekirdag.bel.tr` açılamadığı için doğru adresi doğrulayamadım.
İsterseniz ek bir güvenlik olarak elle girilen adres sitenin ana sayfasına yönleniyorsa uyarı yazılabilir.

## Bulgu 4: Ayrı portalın alt sayfası kayıtlı kalınca tek hizmet okunuyor (5/10, düzeltildi)

**Tespit:** Selçuklu'nun kayıtlı adresi `https://ebelediye.selcuklu.bel.tr/FastPayment` (hızlı ödeme ekranı). Tek
hizmet okunuyor: **"Sorgula"** (bir form düğmesi). Aynı yazılımı kullanan Seyhan'ın kökünden
(`ebelediye.seyhan.bel.tr/`) 13 hizmet okunuyor ve bunların biri `/FastPayment`. Aynı durumda iki kayıt daha var:
`tahsilat.kibriscik.bel.tr/login.aspx` ve `tahsilat.seydikemer.bel.tr/login.aspx` (birer hizmet).

**Önem: 5/10.** Az belediyeyi etkiliyor ama Selçuklu Konya'nın en büyük ilçesi. Sonuç sessizce yanlış: portal
"okundu" görünüyor.

**Neden müdahale edilmeli:** Mevcut `giris_sayfasi_koku` yalnız `/Giris/Index`, `login.xhtml` gibi bilinen giriş
yollarında ana sayfaya çıkıyor. `/FastPayment` gibi başka alt ekranlar kapsam dışında kalıyordu.

**Müdahale edilmezse risk:** Selçuklu'da "e-Belediye hizmeti: Sorgula" görünmeye devam eder. Karşılaştırmada
Selçuklu'nun bütün hizmetleri "bizde var, onlarda yok" tarafında çıkar.

**Yapılırsa kazanç:** Ayrı portalın alt sayfasından 2 ya da daha az hizmet okunursa portalın ana sayfası da
okunuyor. Ana sayfa aynı sunucudaysa ve daha çok hizmet veriyorsa o kullanılıyor, açılmazsa alt sayfadakiler
korunuyor. Elle girilen adreslere dokunulmuyor. Test: `test_ayri_portalin_alt_sayfasi_yerine_ana_sayfasi_okunur`.
**Canlı kontrol (Selçuklu):** `/FastPayment` → 1 hizmet ("Sorgula"). Kök adres → 8 hizmet: Belge Doğrula,
e-Beyanname, E-Dilekçe, Hızlı Ödeme, İhaleler, İmar, Ödeme, Rayiçler ve Tarifeler. Bir sonraki taramada
Selçuklu'nun kaydı bu 8 hizmetle güncellenir. Adres aynı sunucuda kaldığı için fark "hizmet eklendi" olayı
olarak görünür.

## Bulgu 5: Excel'de hizmeti olan 4 ilçenin portalı bulunamıyor (5/10, açık)

**Tespit:** Excel'e göre İlkadım'da 15, Kadirli'de 12, Canik'te 7, Trabzon Ortahisar'da 5 e-Belediye hizmet grubu
var. Tarama dördünde de "e-Belediye portalı bulunamadı" diyor. Canik'te tarama doğru sayfaları buluyor ama
reddediyor: `www.canik.bel.tr/e-belediye-hizmetleri` ve `www.canik.bel.tr/e-belediye-rayic-sorgulama` için
"portal adresine benzemiyor" yazıyor. Kural yol parçasının tam olarak `e-belediye` olmasını istiyor.

**Önem: 5/10.** Dört belediye, ama Excel'de işaretli oldukları için çalışmada karşılaştırma yapılan
belediyelerden. Elle adres girilerek çözülebilir.

**Neden müdahale edilmeli:** Portal bulunamayan belediye sitede "e-Belediye yok" gibi görünür. Oysa Excel'deki
işaretler bu belediyelerde ödeme, imar, ruhsat gibi temel hizmetlerin bulunduğunu söylüyor.

**Müdahale edilmezse risk:** Samsun ilçeleri (İlkadım, Canik; Atakum okunuyor) birbiriyle karşılaştırılamaz.
Samsun BŞB de bulunamadığı için il bazında bakışta eksik kalır.

**Yapılırsa kazanç:** Doğru adresler bir tarayıcıda açılıp `ebelediye_adresleri.json`'a elle girilebilir.
Canik için `e-belediye-hizmetleri` gibi yolların da "portal yolu" sayılması değerlendirilebilir. Ama bu
kural gevşetilirse haber sayfaları geri gelebilir (bkz. `test_sitedeki_haber_linki_portal_sayilmaz`), önce
`okunamayanlar.json`'daki benzer adreslere bakmak gerekir. Bu oturumdan bu sitelere erişim yok, doğrulayamadım.

> **Güncelleme (18.12.2026):** Adresler kullanıcıdan alındı:
> - **İlkadım:** `https://webportal.ilkadim.bel.tr/engine/saysis.php?szbrtys=Ddmbew` elle eklendi. Aynı yazılımı
>   kullanan İskenderun'un (`engine/saysis.php`) adresi açılıyor ama genel ayrıştırıcı hizmet listesi bulamıyor.
>   İlkadım'da da aynı sonuç çıkabilir. O zaman bu yazılım için bir okuyucu gerekir.
> - **Trabzon Ortahisar:** `https://onlineislemler.trabzonortahisar.bel.tr/omis/#/anasayfa` elle eklendi. OMİS
>   JavaScript ile çalışıyor ve henüz okuyucusu yok (Esenler de aynı yazılımda).
> - **Canik:** sitenin "E-BELEDİYE" menüsünde Rayiç Sorgulama, E-Belediye Hizmetleri, e-Devlet Borç Ödeme,
>   SMS ile Borç Ödeme, E-İmar Sorgulama, E-Belediye (İçişleri Bakanlığı, yani `belediye.gov.tr`),
>   E-Belediye (BELBİS) ve Evrak Doğrulama var. Asıl portal büyük olasılıkla BELBİS linki, ama adresi ekran
>   görüntüsünde görünmüyor.
>
> Üç site de bu oturumun sunucusunu engelliyor. İlkadım ve Ortahisar zaman aşımına uğruyor, Canik "The URL you
> requested has been blocked" sayfası döndürüyor. Yani bu belediyeler de Bulgu 2'deki yurt dışı IP engeline
> takılıyor. GitHub Actions'ta da açılmamaları beklenir. Elle girilen adres sayesinde `okunamayanlar.json`'da
> "portal bulunamadı" yerine gerçek neden (bağlantı hatası) görünecek. Tarama Türkiye'deki bir sunucuda
> çalıştırılırsa bu portallar doğrudan okunur.

## Bulgu 6: Site içi sayfalarda hizmet olmayan öğeler okunuyor (4/10, açık)

**Tespit:** Meram'da (29 öğe) "Sayfa Yapısı", "Doğrulama Kodu Gönder", "Doğrula ve Borçlarımı Göster", "Beyanname
Formları Kaynak Dosyalar" hizmet sayılıyor. Aynı ekranın iki kopyası da var ("Ruhsat İşlemleri" /
"Ruhsat İşlemleri Online", "İmar Durumu" / "İmar Durum Sorgulama"). Alanya'da "Çevre Hizmetleri", "Kentsel Altyapı
ve Yapım Hizmetleri" gibi **kategori başlıkları** hizmet gibi okunuyor. Asıl portal (`webportal.alanya.bel.tr`)
yalnız "Hızlı Ödeme" linkinde görünüyor.

**Önem: 4/10.** Sayılar şişiyor ama hizmetlerin çoğu gerçek. Bulgu 1'deki düzeltme Alanya gibi asıl portalı
ayrı olanları kendiliğinden düzeltebilir.

**Neden müdahale edilmeli:** Form düğmeleri ve kategori başlıkları belediyeler arası hizmet sayısı
karşılaştırmasını bozar. Meram, Excel'deki 7 gruba karşılık 29 öğeyle olduğundan zengin görünüyor.

**Müdahale edilmezse risk:** İstatistik sayfasında site içi sayfadan okunan belediyeler üst sıralara çıkar.
Sayfa tasarımı değiştikçe bu öğeler sahte olay üretir.

**Yapılırsa kazanç:** "gönder", "doğrula ve ...", "sayfa yapısı" gibi form ve düğme metinleri
`ebelediye_ayristir.py` başındaki eleme listesine eklenebilir. Bunun için `HIZMET_SURUMU` artırılır, böylece
okuma farkı olay sayılmaz. Önce Bulgu 1 düzeltmesinin Alanya'da ayrı portalı bulup bulmadığını görmek iyi olur.

## Bulgu 7: Excel'in e-Belediye sayfaları otomatik karşılaştırılamıyor (3/10, açık)

**Tespit:** `belgeler/excel.md`'ye göre "e-belediye" sayfaları bilerek hiç değiştirilmiyor. Excel'de hizmetler
gruplanmış ("Kütüp. Üyelik/Katalog/Rezervasyon"), portallarda tek tek ve her yazılımda farklı adlarla geçiyor.
Bu karşılaştırmayı elle yaptım: hangi grubun hangi portal hizmetine denk geldiğini gösteren bir tablo yok.

**Önem: 3/10.** Veri doğruluğunu etkilemiyor. Yalnız Excel ile tarama arasındaki uyumu kontrol etmeyi
zorlaştırıyor.

**Neden müdahale edilmeli:** Excel'deki işaretler eskidikçe (dosyada da "güncel olmayabilir" deniyor)
taramanın bulduğu yeni hizmetler Excel'e yansımıyor. İki kaynak birbirinden uzaklaşıyor.

**Müdahale edilmezse risk:** Rapor ve sunumlarda Excel'deki eski e-Belediye sayıları kullanılmaya devam eder.
Örneğin Arnavutköy'de Excel 21 grup gösteriyor, portalda 38 hizmet var.

**Yapılırsa kazanç:** e-Devlet'teki `excel/eslesme.json` gibi bir "grup → anahtar kelimeler" tablosuyla
("rayiç", "arsa m2" → "Arsa/Bina Rayiç Değerleri") e-Belediye sayfasındaki X'ler önerilebilir. Önce yalnız
rapor olarak (Excel'e yazmadan) yapılırsa elle düzenlenen sayfaya dokunmadan farklar görülür.

---

## Düzeltmeler (bu dal)

- `tarayici/ebelediye.py`
  - `portal_bul`: önceki adres site içi sayfaysa yedekte tutuluyor, ayrı portal yine aranıyor (Bulgu 1).
  - `dene`: ayrı portalın alt sayfasından ≤ `ALT_SAYFA_HIZMET_SINIRI` (2) hizmet okunursa ana sayfa da okunuyor
    (Bulgu 4).
  - `_portal_degisimini_isle`: portal başka sunucuya geçince hizmet farkı olay sayılmıyor.
- `tarayici/ebelediye_adresleri.json`: `"fatih-belediyesi": null` (portal e-Devlet'e yönleniyor).
- `tests/test_ebelediye.py`: bir test güncellendi, iki test eklendi. `pytest` 180 test geçiyor, `ruff check`
  temiz.

Değişiklikler bir sonraki e-Belediye taramasında devreye girer. Site içi sayfadan okunan 51 belediye o gün
yeniden araştırılacağı için tarama biraz uzayabilir (crt.sh yanıtları önbellekte).
