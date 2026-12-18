# e-Belediye verisinde yanlış hizmet incelemesi (2026-12-18)

**Kapsam:** `docs/veri/ebelediye/durum.json` dosyası, son e-Belediye taraması 2026-12-16 12:53 UTC,
ayrıştırıcı sürümü 3. Dosyada 505 belediyenin 5.712 hizmet kaydı var (953 farklı ad). Bütün adlar tek tek
okundu, sonra kurallarla gruplandı. Sitelere canlı olarak girilmedi; bulgular kaydedilmiş veriye dayanıyor.
e-Devlet verisine (`docs/veri/durum.json`) bakılmadı. O veri turkiye.gov.tr'nin düzenli hizmet listesinden
geliyor; bu tür bir hata orada beklenmiyor.

## Özet

| # | Bulgu | Kayıt | Belediye | Önem |
|---|---|---|---|---|
| 1 | Ulakbel portallarında hesap ekranları ve ana sayfa linki hizmet sayılıyor | 147 (+87 ana sayfa, +90 şüpheli) | 90 | 7/10 |
| 2 | Site içindeki e-Belediye sayfası portal sayılmış; haber, müdürlük ve bilgi sayfası okunuyor | 49 belediye, 6'sında hiç doğru hizmet yok | 49 | 7/10 |
| 3 | OLGU portallarında kurum ve personel girişleri hizmet sayılıyor | 112 | 85 | 6/10 |
| 4 | Sampaş portallarında yönetim paneli menüsü hizmet sayılıyor | 17 | 3 | 5/10 |
| 5 | Metin temizliği hataları (ikon adı, açıklama, `\|`, bozuk karakter, alan adı) | 43 | 14 | 4/10 |
| 6 | Bilgi sayfaları ve düğmeler hizmet sayılıyor (Stratejik Plan, Vefat İlanları, "Doğrula"...) | 60 | 38 | 3/10 |
| 7 | Büyükşehir sayfasında ilçe belediyelerinin hizmetleri | 4 | 1 | 3/10 |

Bunlar kesin yanlış olan **415 kayıt (231 belediye)** ve ek olarak 87 "Sorgulama İşlemleri" kaydı. Bu, bütün
kayıtların yaklaşık %9'u. Belediye bazında tam liste [Ek](#ek-belediye-bazında-liste) bölümünde.

Kesin yanlış sayılmayan ama şüpheli olanlar: tek kelimelik menü başlıkları "Ödeme" (23), "Başvurular" (14),
"Sorgulama" (12), "İmar" (9), "Harita" (6), "Ruhsat" (6). Bunlar bir menü grubunun başlığı da olabilir, gerçek bir
ekran da; elle bakılması gerekiyor.

---

## 1. Ulakbel portallarında hesap ekranları hizmet sayılıyor

**Tespit:** Adresi `/ebelediye/...xhtml` olan 90 portalın hepsinde aynı kayıtlar var:
- "E-Posta Doğrulama Linki" → `/ebelediye/pages/administrator/user/emailDogrulamaLinkiGonder.xhtml` (90 kayıt)
- "Cep Telefonu Doğrulama" (57 kayıt)
- "Sorgulama İşlemleri" → portalın kendi ana sayfası `/ebelediye/pages/main/index.xhtml` (87 kayıt)
- "İlk e-Başvuru" → `/ebelediye/pages/help/basvuruTek.xhtml` (90 kayıt). Adres `help/` altında; büyük
  olasılıkla portala üyelik başvurusu. Doğrulanmadı.

Sebep: `tarayici/ebelediye_ayristir.py:34` `HIZMET_KOKLERI` listesinde `"dogrula"` kökü var. Bu kök
"Belge Doğrulama" için eklenmiş ama "E-Posta Doğrulama" ve "Cep Telefonu Doğrulama"yı da geçiriyor.
`HIZMET_DEGIL` listesinde (`:43`) "sifre", "uyelik" var ama "e-posta dogrulama" ve "telefon dogrulama" yok.
Ana sayfaya giden link de bir "hizmet" olarak tutuluyor.

**Önem: 7/10.** Hatanın en geniş yayıldığı bulgu bu (90 belediye). Daha da önemlisi, sitenin "en yaygın
hizmetler" sıralamasında 5. sıraya "E-Posta Doğrulama Linki" çıkıyor. Yani kullanıcı en çok görünen sayfada
yanlış veri görüyor.

**Neden müdahale edilmeli:** Sitenin İstatistik ve Hizmetler sayfaları, bir hizmetin kaç belediyede olduğuna
göre "yaygın" ve "özgün" ayrımı yapıyor. Tek yazılım firmasının bütün kurulumlarında aynı menü olduğu için, bir
hesap ekranı bir anda en yaygın 5 "hizmet"ten biri gibi görünüyor. Karşılaştırma sayfasında da her Ulakbel
belediyesi bu kayıtları "bizde olmayan hizmet" diye listeliyor.

**Müdahale edilmezse risk:** Raporu ya da Excel çıktısını kullanan biri, örneğin "Belediyelerin %18'i e-posta
doğrulama hizmeti veriyor" gibi anlamsız bir sonuca varabilir. Excel çalışma dosyası (`excel/`) aynı veriden
beslendiği için hata oraya da geçer. Yeni Ulakbel portalları bulundukça kayıt sayısı da artar.

**Yapılırsa ne kazanç olacak:** `HIZMET_DEGIL` listesine "e posta dogrulama", "telefon dogrulama", "ilk e
basvuru" eklenir, portalın kendi ana sayfasına giden linkler atılırsa yaklaşık 234 yanlış kayıt tek seferde
silinir. En yaygın hizmetler listesinde yalnız gerçek belediye hizmetleri kalır. Kuralı değiştirirken
`HIZMET_SURUMU` (`ebelediye_ayristir.py:30`) artırılmalı; yoksa kaybolan kayıtlar 90 belediyede sahte "hizmet
kaldırıldı" olayı ve e-posta bildirimi üretir.

## 2. Site içindeki e-Belediye sayfası portal sayılmış

**Tespit:** 49 belediyenin portal adresi ayrı bir portal değil, belediyenin genel sitesindeki bir sayfa
(`www.x.bel.tr/e-belediye` gibi). Bu sayfalarda hizmet yerine haber, müdürlük adı ve bilgi sayfası
okunuyor. Bazı örnekler:

| Belediye | Portal adresi | Okunan "hizmetler" |
|---|---|---|
| Kazancı (Karaman) | `kazanci.bel.tr/tag/e-belediye/` (etiket sayfası) | "Sulama göletimiz su toplamaya başladı" |
| Gebze (Kocaeli) | `gebze.bel.tr/ebelediye.html` | "Araç Kiralama Hizmeti Alınacaktır" (ihale ilanı) |
| Alaplı (Zonguldak) | `alapli.bel.tr/e-belediye` | "KURUM İÇİ ZABITA MEMURU ALIMI BAŞVURU LİSTESİ" |
| Akşehir (Konya) | `aksehir.bel.tr/e-belediye/e-proje` | "BAŞVURU KLAVUZUNU BURADAN İNDİREBİLİRSİNİZ" |
| Fatih (İstanbul) | `fatih.bel.tr/.../online-islemler/1999` | "Başvur" |
| Boyabat (Sinop) | `boyabat.bel.tr/icerik/e-belediye` | "MEZARLIKLAR MÜDÜRLÜĞÜ VE HACI ERGÜN GÜRBÜZ CAMİİ", "GÜNCEL İLANLAR Boyabat Belediyesi", "Zabıta Amirliği"... |
| Fatsa (Ordu) | `fatsa.bel.tr/sayfalar/e-belediye` | iki haber başlığı: "HALK OYUNLARI ... FATSA'DA YAPILDI", "KURTULUŞ MAHALLESİ ... KONFORA KAVUŞUYOR" |
| Talas (Kayseri) | `talas.bel.tr/tr/e-belediye` | 6 müdürlük adı ("Zabıta Müdürlüğü", "Temizlik İşleri Müdürlüğü"...) |
| Azatlı (Niğde) | `azatli.bel.tr/haber/e-belediye` (haber sayfası) | "Fen İşleri İmar Müdürlüğü", "Zabıta Memurluğu" |

İlk 6 belediyede (Kazancı, Gebze, Alaplı, Akşehir, Fatih, Boyabat) **hiç doğru hizmet yok**; portal adresi
fiilen yanlış. 49 belediyenin hepsinin `kaynak` değeri `onceki`. `belgeler/ebelediye.md` bunu şöyle anlatıyor:
"Bir kez bulunan adres sonraki taramalarda yeniden araştırılmaz." Yani bu belediyelerin ayrı portalı
sonradan bulunabilir hale gelse bile tarayıcı bir daha aramıyor.

**Önem: 7/10.** Bulgu 1'den daha az kaydı etkiliyor ama bir belediyenin verisini baştan sona yanlış
yapıyor. Üstelik kendi kendine düzelmiyor, çünkü adres kilitli kalıyor.

**Neden müdahale edilmeli:** Site içi sayfa, ayrı portal bulunamayınca son çare olarak kullanılıyor. Kayıt
bir kez yapıldığında ise kalıcı oluyor. Haber başlıkları her gün değiştiği için bu belediyelerde her
taramada sahte "hizmet eklendi" ve "hizmet kaldırıldı" olayları çıkabilir (Fatsa'nın haberleri, Kazancı'nın
etiket sayfası buna örnek).

**Müdahale edilmezse risk:** Bu 49 belediye için sitede "hizmeti yok" ya da "hizmeti haber başlığı" gibi
yanlış bir tablo kalır. Sahte olaylar `olaylar.json` dosyasına ve e-posta bildirimlerine geçer; bildirimi
alan kişi, örneğin "Fatsa'da 'Halk Oyunları ... Yapıldı' hizmeti eklendi" e-postası görür.

**Yapılırsa ne kazanç olacak:** (a) Site içi sayfadan okunan adresler `onceki` olarak kilitlenmez, her
taramada (ya da haftada bir) ayrı portal yeniden aranır. (b) `/tag/`, `/haber/`, `/kategori/` gibi yollar
portal adayı olarak reddedilir. (c) Hizmet sayısı 1-2 olan site içi sayfalar "okunamadı" sayılır. Bu
yapılırsa en az 6 belediyenin yanlış verisi silinir, diğer 43 belediyede de gerçek portal bulunma şansı
doğar.

## 3. OLGU portallarında kurum ve personel girişleri hizmet sayılıyor

**Tespit:** OLGU okuyucusu (`tarayici/ebelediye_okuyucular.py:166` `olgu_hizmetleri`) portal menüsündeki
bütün yaprak öğeleri alıyor. Bu yüzden vatandaşa değil kuruma ya da personele açık girişler de hizmet
sayılıyor. Örnek, Atakum: "Paydaş Kurum Sistemi" → `/paydaskurum`, "Personel Portalı" → `/personel`.
Sayılar: Paydaş Kurum Sistemi 34, Tapu Giriş / Tapu Dairesi Girişi / Tapu Girişi 46, Personel Portalı 18,
Üye Gözlem 13, Hakediş Evrak 1. Toplam 112 kayıt, 85 belediye.

**Önem: 6/10.** Yayılımı Bulgu 1'e yakın. Ancak bu adlar hesap ekranı kadar göze batmıyor; "Tapu Girişi"
okuyana bir hizmet gibi gelebilir. Bu da yanlışın fark edilmesini zorlaştırıyor.

**Neden müdahale edilmeli:** Bu ekranlar tapu müdürlüğü memurunun, yüklenici firmanın ya da belediye
personelinin girişi. Vatandaşın kullanabileceği bir hizmet değiller. Karşılaştırma sayfasında, OLGU
kullanmayan belediyelerde "eksik hizmet" gibi görünüyorlar.

**Müdahale edilmezse risk:** "Bizde olmayan hizmetler" listesine bakan bir belediye çalışanı "Paydaş Kurum
Sistemi" ya da "Tapu Dairesi Girişi"ni eksik bir vatandaş hizmeti sanıp boş yere araştırma yapabilir.

**Yapılırsa ne kazanç olacak:** Okuyucuların ortak süzgecine (`MENU_DISI`, `ebelediye_okuyucular.py:50`)
"personel", "paydas kurum", "tapu dairesi", "tapu giris", "uye gozlem", "hakedis" eklenirse 112 kayıt silinir.
Karşılaştırma ve istatistik yalnız vatandaş hizmetlerini gösterir. `HIZMET_SURUMU` artırılmalı.

## 4. Sampaş portallarında yönetim paneli menüsü hizmet sayılıyor

**Tespit:** Efeler, Söke (Aydın) ve Zonguldak'ın Sampaş portallarında `/api/MenuListe` yanıtında yönetim
paneli öğeleri de geliyor ve hizmet sayılıyor: "Admin İşlemleri - Duyurular", "Kullanıcı Yönetimi", "Menü
Ayarları", "Web Sabit Bilgileri", "E Bordro İşlemleri". Zonguldak'ta ek olarak "İK İşlemleri", "İzin Başvuru",
"İzin Talep İşlem" var. `sampas_hizmetleri` (`ebelediye_okuyucular.py:287`) yalnız `aktifPasif` ve yayın
tarihine bakıyor; menünün kime açık olduğuna bakmıyor. Toplam 17 kayıt.

**Önem: 5/10.** Yalnız 3 belediye etkileniyor, ama kayıtlar açıkça yanlış ve sitede utanç verici duruyor.
Aynı sorun her yeni Sampaş kurulumunda tekrar edebilir.

**Neden müdahale edilmeli:** Sitede "Zonguldak Belediyesi'nin hizmetleri: Kullanıcı Yönetimi, Menü
Ayarları..." gibi bir liste görünüyor. Yanıtta bir yetki ya da rol alanı varsa okuyucu bunu kullanmıyor demek.

**Müdahale edilmezse risk:** Sampaş kullanan belediye sayısı arttıkça (şu an 22) aynı öğeler başka
belediyelerde de çıkar. Bu ekranların adları kamuya açık sitemizde listelenmeye devam eder.

**Yapılırsa ne kazanç olacak:** Bir Sampaş yanıtı incelenip yönetim menülerini ayıran alan (rol ya da üst
menü) bulunursa ve bu alana göre süzülürse ya da "admin", "kullanici yonetimi", "menu ayarlari", "bordro",
"ik islemleri", "izin talep" `MENU_DISI`ye eklenirse 17 kayıt silinir. İleride eklenecek Sampaş
belediyelerinde de bu kayıtlar çıkmaz.

## 5. Metin temizliği hataları

**Tespit:** Hizmet doğru, ama adı bozuk okunmuş:
- **Ikon adları ada karışmış:** Muratpaşa (Antalya), 10 kayıt: "credit_card Hızlı Ödeme chevron_right",
  "school Kurs Başvurusu open_in_new". Bunlar Material Icons yazısı.
- **Açıklama metni ada yapışmış:** Kemer (Burdur) "Online Ödeme Hizmete Git", Meram "Hızlı Ödeme Online &
  Güvenli", Mahmudiye "Hizmet bul Başvuru şartları, belgeler, birimler", Bayraklı "Yapılandırma Başvurusu
  Borçlarınızı yapılandırmak için online başvuru yapın.", Borçka "BORÇKA BELEDİYE BAŞKANLIĞI E-BELEDİYE
  UYGULAMASI".
- **`|` artığı:** Arnavutköy, 9 kayıt ("| İşyeri Ruhsatı"); Seydikemer ve Kıbrıscık "Hızlı Tahsilat |".
- **Bozuk karakter:** Karaman (Sampaş) "?deme Bilgileri", "?deme Ekrani", "G?venlik Metni", "Haciz
  Varakalari". API yanıtındaki Türkçe karakterler `?` olmuş.
- **Ad yerine alan adı:** Kiraz "online.kiraz.bel.tr", "webtapu.kiraz.bel.tr".

Toplam 43 kayıt, 14 belediye.

**Önem: 4/10.** Kayıtların arkasında gerçek bir hizmet var. Sorun sayımı ve eşleştirmeyi bozması; veri
yanlış değil, kirli.

**Neden müdahale edilmeli:** Hizmetler ada göre gruplanıyor. "credit_card Hızlı Ödeme chevron_right" ile
"Hızlı Ödeme" ayrı hizmet sayılıyor; bu yüzden Muratpaşa'nın bütün hizmetleri "özgün hizmet" gibi görünüyor.
Karaman'ın "?deme" kayıtları da hiçbir "Ödeme" hizmetiyle eşleşmiyor.

**Müdahale edilmezse risk:** Özgün hizmet listesi sahte kayıtlarla dolar. Muratpaşa sitesinde ikon yazısı
olmayan bir sürüm yayınlanırsa 10 hizmet için sahte "adı değişti" olayı çıkar.

**Yapılırsa ne kazanç olacak:** `_metin` (`ebelediye_ayristir.py:130`) ikon elemanlarını (`<i>`,
`.material-icons`, `<span class="...icon...">`) atlar, kart içindeki açıklama paragrafını almaz, baştaki ve
sondaki `|` ile `-` işaretlerini siler. Sampaş yanıtı UTF-8 olarak zorla çözülür. Bu yapılırsa 43 kayıt doğru
adla sayılır ve diğer belediyelerdeki aynı hizmetle eşleşir.

## 6. Bilgi sayfaları ve düğmeler hizmet sayılıyor

**Tespit:**
- **Bilgi sayfaları (33 kayıt, 26 belediye):** "Stratejik Plan" (7 belediye), "Vefat İlanları", "Nöbetçi
  Eczaneler", "Çöp Toplama Saatleri", "Bugün Evlenenler", "Su Kesintileri", "Erişilebilirlik Beyanı",
  "Ödenek Cetveli".
- **Düğme ve form öğeleri (27 kayıt, 17 belediye):** "Doğrulama Kodunu Gönder", "Kodu Doğrula", "Toplam
  Tutarı Öde", "TC No İle Sorgula", "Ad Soyad İle Sorgula", "Sayfa yapısını kapat" (Denizli), "Makbuz Test"
  (bir test ekranı).
- **Haber ve ilan başlıkları (19 kayıt, 9 belediye):** Tekirdağ Büyükşehir'de "HPV AŞISI BAŞVURU FORMLARI",
  "KONYA MEVLANA KÜLTÜR GEZİLERİ BAŞVURU FORMU", "Otopark Yönetmenliği", "Harcıraha Esas ... Ücret Tarifesi";
  Kartal'da "Deri Giyim Aksesuar Yapımı" (bir kurs adı).

Bunların çoğu Bulgu 2'deki site içi sayfalardan geliyor. Düğmeler ise portal ana sayfasındaki giriş
formlarından okunuyor. Sebep yine `"dogrula"`, `"sorgu"`, `"plan"`, `"ilan"` gibi geniş kökler.

**Önem: 3/10.** Kayıt başına etkisi küçük ve her belediyede birkaç tane var. Ama toplamı 60 kayıt ediyor.

**Neden müdahale edilmeli:** "Stratejik Plan" 7 belediyede çıktığı için orta yaygınlıkta bir hizmet gibi
görünüyor. Düğmeler de ("TC No İle Sorgula") Karşılaştırma'da "eksik hizmet" olarak listeleniyor.

**Müdahale edilmezse risk:** Haber ve ilan başlıkları değiştikçe sahte ekleme ve kaldırma olayları çıkar
(Tekirdağ'ın başvuru formları dönemlik). Bu olaylar e-posta bildirimine de gider.

**Yapılırsa ne kazanç olacak:** `HIZMET_DEGIL` listesine "stratejik plan", "vefat", "nobetci eczane", "toplama
saatleri", "evlenenler", "kesinti", "erisilebilirlik", "kod gonder", "kodu dogrula", "ile sorgula", "test"
eklenirse 60 kaydın çoğu silinir ve olay akışındaki gürültü azalır.

## 7. Büyükşehir sayfasında ilçe belediyelerinin hizmetleri

**Tespit:** Denizli Büyükşehir'in (`denizli.bel.tr/e-belediye`) kayıtları arasında "e-İmar Sorgulama —
Merkezefendi", "e-İmar Sorgulama — Pamukkale", "İlçe Belediyeleri Ödeme — Merkezefendi", "İlçe Belediyeleri
Ödeme — Pamukkale" var. Adresleri `ebelediye.merkezefendi.bel.tr`, `keos.pamukkale.bel.tr`. Toplam 4 kayıt.

**Önem: 3/10.** Tek belediye etkileniyor. Ama aynı yapı başka büyükşehir sayfalarında da çıkabilir.

**Neden müdahale edilmeli:** Bu hizmetler Merkezefendi'nin ve Pamukkale'nin; Denizli Büyükşehir'e yazılmaları
yanlış. Aynı hizmet hem büyükşehirde hem ilçede sayıldığı için iki kez görünüyor.

**Müdahale edilmezse risk:** Başka bir büyükşehir sitesi ilçe portallarını listelemeye başlarsa (bu yaygın
bir tasarım) her ilçe hizmeti büyükşehire de yazılır.

**Yapılırsa ne kazanç olacak:** Linki başka bir belediyenin alan adına (`*.bel.tr`, ama portalın alan adından
farklı) giden hizmetler alınmazsa 4 kayıt silinir ve bu hata başka büyükşehirlerde de önlenir. Muratpaşa
(`ebelediye.muratpasa.bel.tr`) ve Edremit (`mebis.edremit.bel.tr`) gibi belediyenin kendi alt alan adlarına
giden linkler bu kuraldan etkilenmez.

---

## Önerilen sıra

1. Bulgu 1, 3, 4 ve 6 için süzgeç listeleri genişletilir (tek PR, `HIZMET_SURUMU` 2 → 3). Bu yaklaşık 400
   kaydı siler.
2. Bulgu 5: metin temizliği yapılır (aynı sürüm artışına dahil edilebilir).
3. Bulgu 2: site içi sayfalar için kilit kaldırılır ve ayrı portal yeniden aranır. Kazancı, Gebze, Alaplı,
   Akşehir, Fatih ve Boyabat için doğru adres elle (`ebelediye_adresleri.json`) girilir ya da bu belediyeler
   "portal bulunamadı" olarak işaretlenir.
4. Bulgu 7: başka belediyeye giden linkler süzülür.

Her adımdan sonra `make ebelediye IL=...` ile deneme taraması yapılır ve hizmet sayılarının yalnız beklenen
kadar düştüğü kontrol edilir.

## Ek: belediye bazında liste

Gruplar: A Ulakbel hesap ekranı (Bulgu 1), B kurum/personel girişi (Bulgu 3), C yönetim paneli (Bulgu 4),
D haber/ilan, E bilgi sayfası, G düğme/form (Bulgu 6), F müdürlük adı (Bulgu 2), H metin temizliği (Bulgu 5),
I başka belediye (Bulgu 7). "Sorgulama İşlemleri" (87) ve "İlk e-Başvuru" (90) kayıtları aynı Ulakbel
belediyelerinde oldukları için tabloya ayrıca yazılmadı.

| İl | Belediye | Grup | Kayıtlar |
|---|---|---|---|
| Adana | Karataş Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Adana | Pozantı Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi ; Personel Portalı |
| Adıyaman | Adıyaman Belediyesi | E Bilgi sayfası | Çöp Toplama Saatleri |
| Adıyaman | Kahta Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Aksaray | Eskil Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Aksaray | Eşmekaya Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Aksaray | Güzelyurt Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Aksaray | Sultanhanı Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Amasya | Göynücek Belediyesi | B Kurum/personel girişi | Tapu Girişi |
| Amasya | Suluova Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Amasya | Taşova Belediyesi | B Kurum/personel girişi | Tapu Girişi |
| Ankara | Çamlıdere Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Antalya | Antalya Kemer Belediyesi | E Bilgi sayfası | Ödenek Cetveli |
| Antalya | Gazipaşa Belediyesi | E Bilgi sayfası | Stratejik Plan |
| Antalya | Konyaaltı Belediyesi | G Düğme/form ögesi | Sms İle Doğrulama Kodu Gönder |
| Antalya | Korkuteli Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Antalya | Muratpaşa Belediyesi | H Metin temizliği hatası | business İnşaat Maliyetleri chevron_right ; credit_card Hızlı Ödeme chevron_right ; description Vergi Affı open_in_new ; favorite Nikah Başvurusu open_in_new ; find_in_page Evrak Takip open_in_new ; image_search Rayiç Bedel Sorgulama chevron_right ; login Ödeme (Üye Girişi) chevron_right ; school Kurs Başvurusu open_in_new ; verified Evrak Doğrula open_in_new ; work_outline İş Başvurusu open_in_new |
| Artvin | Arhavi Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi ; Personel Portalı |
| Artvin | Borçka Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Artvin | Borçka Belediyesi | H Metin temizliği hatası | BORÇKA BELEDİYE BAŞKANLIĞI E-BELEDİYE UYGULAMASI |
| Artvin | Murgul Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Artvin | Yusufeli Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Artvin | Şavşat Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Aydın | Bozdoğan Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Aydın | Buharkent Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Aydın | Didim Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Aydın | Efeler Belediyesi | C Yönetim paneli menüsü | Admin İşlemleri - Duyurular ; Kullanıcı Yönetimi ; Menü Ayarları ; Web Sabit Bilgileri |
| Aydın | Karpuzlu Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Aydın | Söke Belediyesi | C Yönetim paneli menüsü | Admin İşlemleri - Duyurular ; E Bordro İşlemleri ; Kullanıcı Yönetimi ; Menü Ayarları ; Web Sabit Bilgileri |
| Ağrı | Ağrı Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Balıkesir | Altıeylül Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Balıkesir | Bandırma Belediyesi | H Metin temizliği hatası | Meclis Encümen Kararlari |
| Balıkesir | Bigadiç Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Balıkesir | Gönen Belediyesi | G Düğme/form ögesi | Ad Soyad İle Sorgula ; Kişi Kodu İle Sorgula ; Makbuz Test ; TC No İle Sorgula ; Toplam Tutarı Öde ; Vergi No İle Sorgula ; Ünvan İle Sorgula |
| Balıkesir | Manyas Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Balıkesir | Susurluk Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Balıkesir | İvrindi Belediyesi | G Düğme/form ögesi | Doğrula |
| Bartın | Bartın Belediyesi | E Bilgi sayfası | Doğrudan Temin İlanları ; Otobüs Rayiç Listesi ; Vefat İlanları |
| Bartın | Kurucaşile Belediyesi | E Bilgi sayfası | Vefat İlanları |
| Bayburt | Aydıntepe Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Bayburt | Bayburt Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Bolu | Kıbrıscık Belediyesi | H Metin temizliği hatası | Hızlı Tahsilat \| |
| Burdur | Bucak Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Burdur | Kemer Belediyesi | G Düğme/form ögesi | Başvuruyu Güvenle Gönder |
| Burdur | Kemer Belediyesi | H Metin temizliği hatası | Nikah İşlemleri Hizmete Git ; Online Ödeme Hizmete Git ; İmar Durumu Hizmete Git |
| Burdur | Tefenni Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Bursa | Gemlik Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Bursa | Mustafakemalpaşa Belediyesi | H Metin temizliği hatası | E-Belediye Hizmetleri Hızlı Tahsilat Online Ödeme |
| Denizli | Denizli Bozkurt Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Denizli | Denizli Büyükşehir Belediyesi | E Bilgi sayfası | Su Kesintileri |
| Denizli | Denizli Büyükşehir Belediyesi | G Düğme/form ögesi | Sayfa yapısını kapat |
| Denizli | Denizli Büyükşehir Belediyesi | I Başka belediyenin hizmeti | e-İmar Sorgulama — Merkezefendi ; e-İmar Sorgulama — Pamukkale ; İlçe Belediyeleri Ödeme — Merkezefendi ; İlçe Belediyeleri Ödeme — Pamukkale |
| Denizli | Honaz Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Denizli | Merkezefendi Belediyesi | G Düğme/form ögesi | Sms İle Doğrulama Kodu Gönder |
| Denizli | Serinhisar Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Denizli | Tavas Belediyesi | B Kurum/personel girişi | Tapu Girişi |
| Denizli | Çal Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Denizli | Çardak Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Denizli | Çivril Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Diyarbakır | Bağlar Belediyesi | E Bilgi sayfası | Çöp Toplama Saatleri |
| Diyarbakır | Bismil Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Diyarbakır | Sur Belediyesi | E Bilgi sayfası | Bugün Evlenenler |
| Düzce | Kaynaşlı Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Edirne | İpsala Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Elazığ | Arıcak Belediyesi | E Bilgi sayfası | Stratejik Plan |
| Elazığ | Ağın Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Erzincan | Kemaliye Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Erzincan | Refahiye Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Erzurum | Tortum Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Eskişehir | Mahmudiye Belediyesi | G Düğme/form ögesi | Borç sorgulamaya başla |
| Eskişehir | Mahmudiye Belediyesi | H Metin temizliği hatası | Hizmet bul Başvuru şartları, belgeler, birimler ; Talep oluştur Öneri, şikâyet ve hizmet talebi ; Talep takibi Takip kodu ile durum sorgulama |
| Eskişehir | Mihalıççık Belediyesi | E Bilgi sayfası | İlanlar |
| Eskişehir | Sivrihisar Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Gaziantep | Nizip Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Gaziantep | İslahiye Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Gaziantep | Şahinbey Belediyesi | F Müdürlük/birim adı | Zabıta Karakolları |
| Gaziantep | Şehitkamil Belediyesi | G Düğme/form ögesi | Sms İle Doğrulama Kodu Gönder |
| Giresun | Alucra Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Giresun | Aydındere Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Giresun | Giresun Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Giresun | Görele Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Giresun | Kovanlık Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Giresun | Piraziz Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Giresun | Tirebolu Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Giresun | Yavuzkemal Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Giresun | Çavuşlu Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Giresun | Şebinkarahisar Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Gümüşhane | Gümüşgöze Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Gümüşhane | Gümüşhane Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Gümüşhane | Kelkit Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Gümüşhane | Söğütlü Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Gümüşhane | Torul Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Gümüşhane | Özkürtün Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Hakkari | Şemdinli Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Hatay | Altınözü Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Hatay | Defne Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Hatay | Kumlu Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Hatay | Samandağ Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Isparta | Uluborlu Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Iğdır | Iğdır Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Kahramanmaraş | Andırın Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Kahramanmaraş | Pazarcık Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Kahramanmaraş | Türkoğlu Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Karaman | Akçaşehir Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Karaman | Ermenek Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Karaman | Karaman Belediyesi | G Düğme/form ögesi | G?venlik Metni |
| Karaman | Karaman Belediyesi | H Metin temizliği hatası | ?deme Bilgileri ; ?deme Ekrani ; Haciz Varakalari ; Istek Sikayet Basvuru ; Meclis Kararlari ; Sicil Arama Ekrani |
| Karaman | Kazancı Belediyesi | D Haber/ilan başlığı | Sulama göletimiz su toplamaya başladı |
| Karaman | Sudurağı Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Kastamonu | Azdavay Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Kastamonu | Cide Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Kastamonu | Hanönü Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Kastamonu | İnebolu Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Kayseri | Felahiye Belediyesi | G Düğme/form ögesi | Doğrulama Kodunu Gönder ; Kodu Doğrula |
| Kayseri | Kayseri Büyükşehir Belediyesi | E Bilgi sayfası | Vefat İlanları |
| Kayseri | Talas Belediyesi | E Bilgi sayfası | Stratejik Plan |
| Kayseri | Talas Belediyesi | F Müdürlük/birim adı | Harita ve Planlama Müdürlüğü ; Mezarlıklar Müdürlüğü ; Temizlik İşleri Müdürlüğü ; Zabıta Müdürlüğü ; İmar ve Şehircilik Müdürlüğü ; İmar ve Şehircilik Müdürlüğü Gerekli Evraklar |
| Kayseri | Tomarza Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Kayseri | Yeşilhisar Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Kayseri | İncesu Belediyesi | G Düğme/form ögesi | Adres Bilgileriniz * |
| Kilis | Kilis Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Kocaeli | Gebze Belediyesi | D Haber/ilan başlığı | Araç Kiralama Hizmeti Alınacaktır |
| Konya | Akören Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Konya | Akşehir Belediyesi | G Düğme/form ögesi | BAŞVURU KLAVUZUNU BURADAN İNDİREBİLİRSİNİZ |
| Konya | Beyşehir Belediyesi | E Bilgi sayfası | Stratejik Plan |
| Konya | Derbent Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Konya | Derebucak Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Konya | Hadim Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Konya | Kadınhanı Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Konya | Kulu Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Konya | Meram Belediyesi | G Düğme/form ögesi | Başvuru Kılavuzu ; Doğrula ve Borçlarımı Göster ; Doğrulama Kodu Gönder ; Sayfa Yapısı |
| Konya | Meram Belediyesi | H Metin temizliği hatası | Hızlı Ödeme Online & Güvenli ; Nikah İşlemleri Evlilik için Bilgiler ; Talep ve Öneri Sizi Dinliyoruz |
| Konya | Sarayönü Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Konya | Yunak Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Kütahya | Altıntaş Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Kütahya | Gediz Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Kütahya | Kütahya Tavşanlı Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Kütahya | Simav Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Kırşehir | Mucur Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Malatya | Arapgir Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Malatya | Doğanşehir Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Manisa | Alaşehir Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Manisa | Gördes Belediyesi | D Haber/ilan başlığı | VEFAT EDENLER Güncel vefat ilanları için tıklayın. |
| Mardin | Artuklu Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Mardin | Dargeçit Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Mardin | Nusaybin Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Mersin | Akdeniz Belediyesi | G Düğme/form ögesi | Doğrula |
| Mersin | Gülnar Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi ; Personel Portalı |
| Mersin | Mut Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Muğla | Ortaca Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Muğla | Seydikemer Belediyesi | H Metin temizliği hatası | Hızlı Tahsilat \| |
| Muş | Bulanık Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Muş | Muş Belediyesi | B Kurum/personel girişi | Üye Gözlem |
| Muş | Varto Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Nevşehir | Avanos Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Nevşehir | Göreme Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Nevşehir | Ürgüp Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi ; Personel Portalı |
| Niğde | Azatlı Belediyesi | E Bilgi sayfası | Güncel İlanlar |
| Niğde | Azatlı Belediyesi | F Müdürlük/birim adı | Fen İşleri İmar Müdürlüğü ; Zabıta Memurluğu |
| Niğde | Orhanlı Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Ordu | Aybastı Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Ordu | Fatsa Belediyesi | D Haber/ilan başlığı | HALK OYUNLARI BÖLGE BİRİNCİLİĞİ YARIŞMALARI FATSA’DA YAPILDI ; KURTULUŞ MAHALLESİ HAL BÖLGESİNDE YOLLAR KONFORA KAVUŞUYOR |
| Ordu | Fatsa Belediyesi | E Bilgi sayfası | Vefat İlanları |
| Ordu | Gölköy Belediyesi | B Kurum/personel girişi | Tapu Girişi |
| Ordu | Gülyalı Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Ordu | Korgan Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Ordu | Kumru Belediyesi | B Kurum/personel girişi | Tapu Girişi |
| Ordu | Mesudiye Belediyesi | B Kurum/personel girişi | Tapu Girişi |
| Ordu | Perşembe Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Rize | Ardeşen Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Rize | Büyükköy Belediyesi | D Haber/ilan başlığı | GÜNCEL İLANLAR Güncel İlanlar |
| Rize | Büyükköy Belediyesi | E Bilgi sayfası | Güncel İlanlar ; Tüm İlanlar |
| Rize | Büyükköy Belediyesi | F Müdürlük/birim adı | Zabıta Amirliği |
| Rize | Büyükköy Belediyesi | H Metin temizliği hatası | E-Belediye Online Ödemelerinizi Yapabilirsiniz |
| Rize | Derepazarı Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Rize | Fındıklı Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Rize | Güneysu Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Rize | Hemşin Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Rize | Kalkandere Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Rize | Kendirli Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Rize | Madenli Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Rize | Rize Belediyesi | E Bilgi sayfası | Nöbetçi Eczaneler ; Çöp Toplama Saatleri |
| Rize | Çamlıhemşin Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Rize | İyidere Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Sakarya | Arifiye Belediyesi | G Düğme/form ögesi | Doğrula |
| Samsun | Atakum Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi ; Personel Portalı |
| Samsun | Ayvacık Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Samsun | Terme Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Samsun | Vezirköprü Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Sinop | Boyabat Belediyesi | D Haber/ilan başlığı | GÜNCEL İLANLAR Boyabat Belediyesi ; MEZARLIKLAR MÜDÜRLÜĞÜ VE HACI ERGÜN GÜRBÜZ CAMİİ ; İMAR PLANI VE 18 UYGULAMALARI |
| Sinop | Boyabat Belediyesi | E Bilgi sayfası | Güncel İlanlar |
| Sinop | Boyabat Belediyesi | F Müdürlük/birim adı | Zabıta Amirliği ; İmar ve Şehircilik Müdürlüğü |
| Sivas | Divriği Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Sivas | Gürün Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Sivas | Kangal Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi ; Personel Portalı |
| Tekirdağ | Muratlı Belediyesi | B Kurum/personel girişi | Hakediş Evrak |
| Tekirdağ | Tekirdağ Büyükşehir Belediyesi | D Haber/ilan başlığı | HPV AŞISI BAŞVURU FORMLARI ; Harcıraha Esas Tekirdağ'dan Diğer İllere Ücret Tarifesi ; KAPAKLI SOSYAL YAŞAM MERKEZİ BAŞVURULARI ; KONYA MEVLANA KÜLTÜR GEZİLERİ BAŞVURU FORMU ; Otopark Yönetmenliği ; TEMEK MESLEK KURSLARI BAŞVURU ; Yerel Yönetimlerde Çocuk Hakları Stratejisi ve Politika Belgesi |
| Tekirdağ | Tekirdağ Büyükşehir Belediyesi | E Bilgi sayfası | Stratejik Plan ; Tüm İlanlar |
| Tekirdağ | Çorlu Belediyesi | G Düğme/form ögesi | D-İmar Kullanım Kılavuzu |
| Tokat | Baydarlı Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Tokat | Başçiftlik Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Tokat | Turhal Belediyesi | B Kurum/personel girişi | Tapu Dairesi Girişi ; Tapu Giriş |
| Trabzon | Araklı Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Trabzon | Beşikdüzü Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Trabzon | Düzköy Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Trabzon | Maçka Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Trabzon | Of Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Trabzon | Tonya Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Trabzon | Vakfıkebir Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Trabzon | Yomra Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Trabzon | Çarşıbaşı Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Trabzon | Çaykara Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Trabzon | Şalpazarı Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Tunceli | Pertek Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Yalova | Koru Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Yalova | Tavşanlı Belediyesi | E Bilgi sayfası | Bugün Evlenenler |
| Yalova | Yalova Altınova Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Yalova | Yalova Kadıköy Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Yalova | Yalova Taşköprü Belediyesi | B Kurum/personel girişi | Personel Portalı |
| Yozgat | Boğazlıyan Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| Zonguldak | Alaplı Belediyesi | D Haber/ilan başlığı | KURUM İÇİ ZABITA MEMURU ALIMI BAŞVURU LİSTESİ |
| Zonguldak | Gülüç Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Zonguldak | Kilimli Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Zonguldak | Zonguldak Belediyesi | C Yönetim paneli menüsü | Admin İşlemleri - Duyurular ; E Bordro İşlemleri ; Kullanıcı Yönetimi ; Menü Ayarları ; Web Sabit Bilgileri ; İK İşlemleri ; İzin Başvuru ; İzin Talep İşlem |
| Zonguldak | Zonguldak Belediyesi | E Bilgi sayfası | Nöbetçi Eczaneler |
| Zonguldak | Çatalağzı Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Çankırı | Atkaracalar Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Çankırı | Ilgaz Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Çankırı | Yaylakent Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Çorum | Bayat Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Çorum | Dodurga Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Çorum | Kargı Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Çorum | Sungurlu Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| Çorum | Uğurludağ Belediyesi | A Üyelik hesabı ekranı | E-Posta Doğrulama Linki |
| Çorum | İskilip Belediyesi | A Üyelik hesabı ekranı | Cep Telefonu Doğrulama ; E-Posta Doğrulama Linki |
| İstanbul | Arnavutköy Belediyesi | H Metin temizliği hatası | \| E-Başvuru ; \| E-Beyanname ; \| Harç & Ücret Tarife Sorgulama ; \| Kent Rehberi & E-Plan ; \| Nikah İşlemleri ; \| Vergi İşlemleri ; \| Yapı Denetim ; \| Yapı Ruhsatı ; \| İşyeri Ruhsatı |
| İstanbul | Fatih Belediyesi | G Düğme/form ögesi | Başvur |
| İstanbul | Kartal Belediyesi | D Haber/ilan başlığı | Deri Giyim Aksesuar Yapımı ; Masal Müzesi Pazar Atölyeleri Ön Kayıt Formu |
| İstanbul | Kartal Belediyesi | E Bilgi sayfası | İlanlar |
| İstanbul | Küçükçekmece Belediyesi | E Bilgi sayfası | PAZAR GÜN VE ADRESLERİ |
| İzmir | Bayraklı Belediyesi | H Metin temizliği hatası | Yapılandırma Başvurusu Borçlarınızı yapılandırmak için online başvuru yapın. |
| İzmir | Güzelbahçe Belediyesi | B Kurum/personel girişi | Personel Portalı |
| İzmir | Karşıyaka Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi ; Personel Portalı |
| İzmir | Kiraz Belediyesi | E Bilgi sayfası | Erişilebilirlik Beyanı |
| İzmir | Kiraz Belediyesi | H Metin temizliği hatası | online.kiraz.bel.tr ; webtapu.kiraz.bel.tr |
| İzmir | Kınık Belediyesi | B Kurum/personel girişi | Paydaş Kurum Sistemi |
| İzmir | Menderes Belediyesi | E Bilgi sayfası | Nikah Sarayı Kongre ve Sanat Merkezi ; Stratejik Plan ; Çevreci Belediye |
| İzmir | Menderes Belediyesi | F Müdürlük/birim adı | Zabıta Amirliği |
| İzmir | Menemen Belediyesi | B Kurum/personel girişi | Personel Portalı |
| İzmir | Narlıdere Belediyesi | E Bilgi sayfası | Stratejik Plan |
| Şanlıurfa | Birecik Belediyesi | B Kurum/personel girişi | Üye Gözlem |