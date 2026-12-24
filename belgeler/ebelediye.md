# e-Belediye taraması

e-Devlet taramasına ek olarak, belediyelerin **kendi e-Belediye portallarındaki** hizmetler de taranır.
Sitede üstteki **e-Devlet / e-Belediye** düğmesiyle kaynak değiştirilir; Son değişiklikler, Belediyeler,
Hizmetler, Karşılaştır, Taramalar ve İstatistik sayfalarının hepsi seçili kaynağın verisiyle çalışır.
Seçim tarayıcıda hatırlanır; `?kaynak=ebelediye` ile açılan bağlantı doğrudan e-Belediye verisini gösterir.

## Nasıl çalışır?

```
python -m tarayici.ebelediye           # tüm belediyeler
python -m tarayici.ebelediye --il bursa
python -m tarayici.ebelediye --belediye yildirim-belediyesi
make ebelediye IL=bursa                # deneme; .yerel-veri/ebelediye/ altına yazar
```

1. Belediye listesi üç kaynaktan kurulur:
   - e-Devlet taramasındaki belediyeler (`docs/veri/durum.json`). Aynı kısa ad kullanıldığı için belediye
     sayfasından diğer kaynağa geçilebilir.
   - e-Devlet'te olmayan **il ve ilçe belediyeleri** (`tarayici/ilceler.json`). e-Devlet'te sayfası ya da
     e-Belediye hizmeti olmayan belediyelerin de kendi portalı olabilir (ör. Diyarbakır Yenişehir). Adı başka
     ilde de geçen ilçeler il önekiyle adlandırılır (`diyarbakir-yenisehir-belediyesi`).
   - **DETSİS** (Devlet Teşkilatı Merkezi Kayıt Sistemi) belediye listesi (`tarayici/detsis_belediyeler.json`,
     1407 belediye). Listede olmayan belediyeler (çoğu belde) eklenir; diğerlerine DETSİS'teki resmi internet sitesi
     (`detsis_web`) yazılır. Eşleştirme il + ad iledir; boşluklar yok sayılır, e-Devlet'te ön ekle yazılan ilçeler
     ("Karadeniz Ereğli") ve farklı yazılan adlar (`_AD_ESLERI`: "19 Mayıs" = "Ondokuzmayıs") tanınır. Aynı adlı
     belde başka ilde de varsa il önekiyle adlandırılır (`afyonkarahisar-akoren-belediyesi`).
   - `ebelediye_adresleri.json`'a `ad` ve `il` ile elle eklenen belediyeler (DETSİS'te de olmayanlar için).
2. Her belediyenin portal adresi şu sırayla aranır; hizmetleri okunabilen ve **doğrulamadan geçen** ilk adres
   kullanılır:
   1. `tarayici/ebelediye_adresleri.json` (elle girilen adres; doğrulanmaz)
   2. önceki taramada bulunan adres
   3. e-Devlet'teki **e-Belediye** hizmetinin yönlendirdiği adres. Bu hizmetlerin çoğu kimlik doğrulama
      (e-Devlet girişi) istediği için giriş sayfasına düşer ve portal adresi buradan okunamaz; o zaman sonraki
      yollar denenir.
   4. belediyenin sitesindeki "e-Belediye" / "Online İşlemler" linki — ana sayfada ve "Online İşlemler",
      "e-Hizmetler" gibi menü sayfalarında. Site adresi sırayla: elle girilen `site`, e-Devlet'te yazan adres,
      DETSİS'te yazan adres (açılan ilk adres kullanılır), `<ad>.bel.tr` tahmini (tahmin edilen sitede belediyenin adı, aynı adlı başka belediye varsa il adı da geçmeli)
   5. **alt alan adı adayları:** sitedeki başka alt alan adlarına giden bütün linkler (metni ne olursa olsun) ve
      yaygın önekler (`ebelediye.`, `e-belediye.`, `e-islem.`, `online.`... — `PORTAL_ONEKLERI`)
   6. **sertifika kayıtları:** belediyenin alan adı için alınmış SSL sertifikalarındaki bütün alt alan adları
      ([crt.sh](https://crt.sh), herkese açık Certificate Transparency günlükleri). Önek ne olursa olsun
      (`vatandas.`, `ebelediyev2.`, `eislem2.`) burada görünür.

### Portal içerikten tanınır

Her belediyenin portal adresi farklı olabildiği için 5. ve 6. adımlarda adres biçimine bakılmaz; aday sayfanın
**içeriği** puanlanır (`ebelediye_ayristir.portal_puani`) ve puanı yüksek olandan başlanarak hizmetler okunur:

| İz | Puan |
|---|---|
| Sayfa başlığında (title/h1) "e-Belediye", "Online İşlemler", "e-Hizmetler", "Vatandaş Portalı"... | +3 |
| Her temel hizmet türü: borç, beyan, tahakkuk, tahsilat, emlak, sicil, rayiç, ödeme, makbuz, vergi | +1 (en çok 4) |
| Bilinen portal yazılımının izi (`SAGLAYICILAR`) | +2 |
| T.C. kimlik no / vergi no ile giriş alanı | +1 |

En az **4** puan gerekir (`PORTAL_ESIGI`). Belediyenin genel sitesinde de "Online Ödeme" linki olduğu için birkaç
hizmet linki tek başına yetmez. Sitenin alan adı dışındaki adaylarda ayrıca sayfada belediyenin adı geçmelidir.

crt.sh yanıtları `onbellek/ebelediye/alt_alanlar.json` dosyasında 30 gün saklanır (sitede yayınlanmaz: belediyelerin yönetim adreslerini de içerir); bir taramada en fazla
`--sertifika-sinir` (varsayılan 40) yeni alan adı sorgulanır, kalanlar sonraki günlere kalır. crt.sh askıda
kalırsa günlük iş süre sınırını aşmasın diye sorgular toplam `--sertifika-sure` dakikayla (varsayılan 15) sınırlıdır.
Her taramanın özetinde (`taramalar.json` → `bulunma_yollari`) portalların hangi yoldan bulunduğu yazılır; sertifika
kayıtları işe yaramıyorsa sınır düşürülebilir ya da `0` yapılabilir. crt.sh'e yalnız
belediyenin alan adı (ör. `nilufer.bel.tr`) gönderilir. Portalı bir kez bulunan belediye sonraki taramalarda
doğrudan önceki adresten okunur; bu adımlara inmez.

### Adres doğrulama

Belediye sitelerinin yapısı birbirinden çok farklı olduğu için "e-Belediye" linki aramak tek başına yanlış
adresler buluyordu (haber sayfaları, "Evlendirme Hizmetleri" sayfası, sitenin ana sayfası, `belediye.gov.tr`,
su idaresinin sitesi, aynı adlı başka ildeki belediyenin portalı). Elle girilmeyen her adres şu denetimlerden geçer:

| Denetim | Geçen | Geçmeyen |
|---|---|---|
| Portala benziyor mu? Ayrı alan adı ya da yol parçası tam olarak `e-belediye`, `online-islemler`, `e-hizmet`... | `ebelediye.x.bel.tr`, `x.bel.tr/e-belediye` | `x.bel.tr/evlendirme-hizmetleri`, `x.bel.tr/manset/...`, `x.bel.tr` |
| Alan adı belediyenin mi? Sitesiyle aynı alan adı ya da alan adında belediyenin adı | `e-belediye.bursa-yenisehir.bel.tr` | `belediye.gov.tr`, `onlineislem.aski.gov.tr` |
| Aynı adda başka ilde belediye varsa portalda/sitede il adı geçiyor mu? | Antalya Kepez → `kepez.bel.tr` (sitede "Antalya") | Çanakkale Kepez → `kepez.bel.tr` |
| Aynı portal başka bir belediyede de bulundu mu? | — | iki Hacılar aynı adrese çıkarsa ikisine de yazılmaz |

| Adres sitenin ana sayfası mı? (ör. `ebelediye.x.bel.tr` ana sayfaya yönleniyorsa) | — | `www.tekirdag.bel.tr` |

**Ayrı portal önceliklidir.** Portallar çoğunlukla ayrı bir alt alan adındadır (`ebelediye.adiyaman.bel.tr`).
Sitenin içindeki e-Belediye sayfası (`adiyaman.bel.tr/EBELEDIYE`) genellikle portala link veren bir tanıtım
sayfasıdır; hizmet yerine haber ve müdürlük adları okunur. Bu yüzden site içi sayfa yalnız ayrı portal bulunamazsa
kullanılır. Bir kez bulunan ayrı portal sonraki taramalarda yeniden araştırılmaz. Önceki adres site içi bir sayfaysa
ayrı portal her taramada yine aranır; bulunursa ona geçilir, bulunamazsa site içi sayfa kullanılmaya devam eder.
İçerik puanıyla bulunan ve adresi biçimce portala benzemeyen portallar (`interaktif.atakum.bel.tr`) sonraki
taramalarda adres biçimine değil yine içeriğe göre doğrulanır (portal puanı ya da yazılıma özel okuyucunun menüyü
tanıması) ve ayrı portal sayılır; her gün reddedilip baştan aranmaz.

Ayrı alan adı, etiketin başındaki ya da tireden sonraki `ebelediye` / `e-belediye` ile tanınır
(`ebelediye.x.bel.tr`, `x-ebelediye.gov.tr`). Etiketin içinde geçmesi yetmez: `yenicebelediyesi.bel.tr`
(`yenic`+`ebelediye`+`si`) belediyenin genel sitesidir.

Reddedilen adresler ve nedeni `okunamayanlar.json`'da görünür; doğru adres biliniyorsa elle girilir.

3. Portalın ana sayfasındaki ve en fazla 3 alt sayfasındaki ("Online İşlemler", "Tüm Hizmetler"...) linkler ve
   düğmeler okunur. Metni bir belediye hizmetine benzeyenler (borç, ödeme, sorgulama, beyan, ruhsat, imar, nikah,
   su, fatura...) alınır; "Giriş", "İletişim", "KVKK", sosyal medya gibi gezinme linkleri ve e-Devlet'e giden
   linkler atılır. Tarih ya da yıl içeren, 8 kelimeden uzun haber/ilan başlıkları da alınmaz. Portal ayrı bir
   alan adında değil de sitenin bir sayfasındaysa sitenin üst menüsü, alt bilgisi ve yan sütunu okunmaz.
   Kelime listeleri `tarayici/ebelediye_ayristir.py` başındadır.
4. Değişiklikler e-Devlet taramasıyla aynı şekilde (`fark.py`) bulunur: hizmet eklendi / kaldırıldı / adı değişti.
   "Belediye eklendi" olayı burada **portal eklendi** (ilk kez okundu) anlamındadır.

Portal yazılımı (Ulakbel, Sampaş, Univera, Netcad, İnnova) sayfada firma adı geçiyorsa **tahmini** olarak yazılır;
yeni bir firma `SAGLAYICILAR` sözlüğüne eklenebilir.

## Yazılıma özel okuyucular

Menüsü JavaScript ile çizilen portallarda hizmet linkleri HTML'de yoktur; genel ayrıştırıcı bunlarda hiçbir şey
bulamaz. Yaygın dört yazılımın menüsü, portalın menüyü aldığı yerden okunur (`tarayici/ebelediye_okuyucular.py`):

| Yazılım | Nasıl tanınır | Menü nereden okunur |
|---|---|---|
| OLGU (`e-hizmet.<ad>.bel.tr`) | Sayfada `window.B2CMenuItems` | Sayfadaki menü dizisi; öğe adları `/<sürüm>/b2c-app.js` paketindeki Türkçe sözlükten |
| Kent Yazılım | Sayfada `eb_kurum` izi | `POST <ApiUrl>/EBelediyeController/EBelediyeSv.svc/MenuListe` (`ApiUrl`: `/config.json`) |
| Sampaş | Sayfada iz yok; genel ayrıştırıcı boş dönerse denenir | `GET /api/MenuListe` |
| Belsoft (Next.js) | Sayfada iz yok; `/_next/static/` varsa ve genel ayrıştırıcı boş dönerse denenir | `POST /Service/api/RetrieveMenusByParentMenuCodeWithoutAuthorization` |

Okuyucular portalın kendi menü kurallarını uygular: etkin olmayan, yayını bitmiş ya da üst menüsü gösterilmeyen
öğeler alınmaz; yalnız alt menüsü olmayan öğeler (asıl hizmet ekranları) hizmet sayılır. Aynı ad iki menüde
geçiyorsa ya da tek kelimeyse üst menünün adı eklenir ("Emlak Vergisi - Bildirimlerim", "Çevre Temizlik Vergisi -
Tarife"). Hesap ve bilgilendirme öğeleri (üyelik, şifre, KVKK, güvenlik metni) alınmaz.

**Yanlış okumaya karşı:** API yanıtının biçimi beklenenle birebir uymazsa okuyucu hiçbir hizmet yazmaz. Sampaş ve
Belsoft'ta bu "bu yazılım değil" sayılır ve eski neden ("portal JavaScript ile çalışıyor") yazılır; izden tanınan
OLGU ve Kent'te `okunamayanlar.json`'a "OLGU menüsü okunamadı: ..." yazılır. OLGU menüsünde adı sözlükte olmayan bir
öğe varsa menünün tamamı okunmamış sayılır: eksik liste sahte "hizmet kaldırıldı" olayı üretir.

Her hizmete portaldaki ekranının adresi yazılır; sitede hizmet adına tıklayınca o ekran açılır. Belsoft ve Kent
uygulamaları menü kodlarını kendi içlerindeki sabit bir listeyle ekranlara bağlar ve listede olmayan kodu göstermez;
okuyucu da aynı listeyi kullanır (`BELSOFT_EKRANLARI`, `KENT_EKRANLARI`). Yazılımın yeni sürümünde yeni bir ekran
eklenirse bu listelere de eklenmelidir.

Kent Yazılım'da yalnız belediyenin tanımladığı menü (tarifeler, başvurular) okunur; borç ödeme gibi her kurulumda
aynı olan sabit ekranlar uygulamanın içindedir ve okunmaz.

Yeni bir yazılım eklemek için: portalın menüyü aldığı isteği tarayıcının geliştirici araçlarında (Ağ sekmesi) bulun,
yanıtı `tests/ornekler_ebelediye/` altına örnek olarak koyun, okuyucuyu ve beklenen listeyi içeren testi yazın.

## Tarayıcıyla çizme (`--js`)

Yazılıma özel okuyucusu olmayan JavaScript portalları (BELSAŞ, DigiSmart, OMİS, CityPlus...) için son çare: sayfa
başsız Chromium'da (Playwright) açılır, JavaScript çalışıp menü çizildikten sonra hizmetler çizilmiş HTML'den genel
ayrıştırıcıyla okunur (`tarayici/js_tarayici.py`). Yalnız `--js` verilince ve yalnız diğer yolların hepsi boş
döndüğünde, sayfada tek sayfa uygulaması izi olan (`js_ile_mi`) portallarda devreye girer.

Günlük iş akışında (`ebelediye.yml`) açıktır: iş Playwright ve Chromium'u kurup taramayı `--js` ile çalıştırır.
Kurulum başarısız olursa tarama `--js` olmadan sürer ve iş kaydına uyarı yazılır; o gün bu portallar okunamaz,
önceki listeleri korunur. Elle başlatırken **js** kutusunun işareti kaldırılarak kapatılabilir.

```
make kur-js                            # pip install -r requirements-js.txt && python -m playwright install chromium
make ebelediye-js IL=adana             # deneme; .yerel-veri/ebelediye/ altına yazar
python -m tarayici.ebelediye --js      # tüm belediyeler; aynı anda 2 sayfa (--js 4: 4 sayfa)
python -m tarayici.js_tarayici https://ebelediye.ornek.bel.tr/ --html cizilmis.html   # tek sayfa denemesi
```

Chromium Playwright'ın indirdiği yerde değilse yolu `JS_TARAYICI_YOLU` ortam değişkeniyle verilir.

**robots.txt'ye uyulur** (`tarayici/robots.py`, [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309)):

| Durum | Ne yapılır |
|---|---|
| Sayfa `Disallow` ile yasak | Sayfa hiç açılmaz; `okunamayanlar.json`'a "robots.txt taramaya izin vermiyor" yazılır |
| Sayfanın kendi istekleri (betik, XHR/fetch, iframe) yasak adrese gidiyor | O istek tarayıcıda engellenir, sunucuya ulaşmaz |
| Yönlendirme sonrası adres yasak | Çizilen sayfa kullanılmaz |
| `Crawl-delay` var | Aynı sunucuda iki sayfa arasında o kadar beklenir (en çok 60 sn); yoksa 1 sn |
| robots.txt 404 (yok) | Her yere izin var |
| robots.txt 401/403, 5xx, zaman aşımı | Sunucu taranmaz ("robots.txt okunamadı") |

Kurallar tarayıcının ürün adına (`BelediyeHizmetleriTarama`) uyan gruptan, yoksa `User-agent: *` grubundan alınır;
en uzun kural geçerlidir, `*` ve `$` desteklenir. Resim, yazı tipi ve video indirilmez. Kullanıcı ajanı projenin adını
taşır; giriş yapılmaz, form doldurulmaz, CAPTCHA geçilmez.

Tarayıcıyla okunan belediyenin kaydına `"okuma": "js"` yazılır; tarama özetinde `js_ile_okunan` sayısı vardır.
`--js` bir taramada verilip sonrakinde verilmezse bu portallar o taramada okunamaz; önceki liste korunur, hata
yazılır. Bu yüzden `--js` ya hep ya hiç kullanılmalıdır.

**Not:** robots.txt denetimi yalnız `--js` ile açılan tarayıcı için yapılır. Portal bulma ve httpx ile yapılan
olağan okuma (`Getirici`) robots.txt'ye bakmaz.

## DETSİS listesini güncelleme

DETSİS'ten alınan belediye listesi (CSV, `;` ile ayrılmış: `birim_id`, `ad`, `web`, `il`, `ilce`, ...) şu komutla
çevrilir:

```
python -m tarayici.detsis detsis_belediyeler.csv
```

Dosyaya yalnız DETSİS no, ad, il, ilçe ve internet sitesi yazılır; CSV'deki e-posta, telefon ve adres alanları
alınmaz (bazı belde belediyeleri kişisel e-posta adresi kullanır). CSV'nin kendisi depoya eklenmez. Adresler `https`
ile yazılır (açılmazsa tarayıcı `http`'yi dener); `www@mut.bel.tr` gibi yanlış girilmiş adresler alan adına indirgenir.

## Veri dosyaları (`docs/veri/ebelediye/`)

| Dosya | İçerik |
|---|---|
| `durum.json` | Portalı okunan belediyeler: portal adresi (`url`), bulunma yolu (`kaynak`), yazılım (`saglayici`), e-Devlet sayfası (`edevlet`), hizmetler |
| `olaylar.json` | Değişiklikler (e-Devlet'tekiyle aynı biçim) |
| `taramalar.json` | Tarama geçmişi; ek olarak `portalsiz_sayisi`, `okunamayan_portal_sayisi`, `adresi_degisen` |
| `okunamayanlar.json` | Portalı bulunamayan ya da hizmet listesi okunamayan belediyeler ve nedeni |

crt.sh önbelleği (`alt_alanlar.json`) bu klasörde değil, sitede yayınlanmayan `onbellek/ebelediye/` altındadır
(`--onbellek-dizini`). Eski yerde dosya kalmışsa ilk taramada oraya taşınır.

Okuma hataları, hatanın nedeni, portalın bulunma yolu ve tarama hata sayıları sitede gösterilmez (son kullanıcıya
yönelik değildir); bunlar için yukarıdaki dosyalara ve GitHub Actions kayıtlarına bakılır. Sitede yalnız portalın
bulunamadığı ya da hizmet listesinin okunamadığı, teknik ayrıntı olmadan belirtilir.

## Elle adres girme

Otomatik bulunamayan ya da yanlış bulunan portal için `tarayici/ebelediye_adresleri.json`:

```json
{
 "yildirim-belediyesi": "https://ebelediye.yildirim.bel.tr/",
 "bahcelievler-belediyesi": {"site": "https://www.bahcelievler.istanbul"},
 "ornek-belde-belediyesi": {"ad": "Örnek Belediyesi", "il": "Bursa", "portal": "https://ebelediye.ornek.bel.tr/"},
 "ornek-belediyesi": null
}
```

- Metin değer: portal adresi; doğrulanmadan kullanılır.
- `site`: belediyenin resmi sitesi `.bel.tr` değilse ya da tahmin yanlış siteye gidiyorsa. Portal bu siteden aranır.
- `ad` + `il`: e-Devlet'te ve `ilceler.json`'da olmayan (belde) belediyeyi listeye ekler.
- `null`: belediye taranmaz. Daha önce otomatik bulunmuş (yanlış) bir portal varsa bir sonraki taramada verisi de
  silinir; bunun için "Belediye çıkarıldı" bildirimi gönderilmez.

Anahtar, belediyenin kısa adıdır (sitede belediye sayfasının adresinde görünür).

## Sınırlar

- **JavaScript ile çalışan portallar** (tek sayfa uygulamaları) hizmet listesini HTML'de vermez. OLGU, Kent,
  Sampaş ve Belsoft [yazılıma özel okuyucularla](#yazılıma-özel-okuyucular) okunur; diğerleri (BELSAŞ, DigiSmart,
  OMİS, CityPlus...) "portal JavaScript ile çalışıyor" nedeniyle `okunamayanlar.json`'a yazılır;
  bunlar [`--js`](#tarayıcıyla-çizme---js) ile Chromium'da çizilerek okunabilir.
- Hizmetleri yalnız **giriş yaptıktan sonra** gösteren portallar okunamaz.
- Hizmet adları portal yazılımına göre değişir ("Borç Sorgulama" / "Borç Ödeme"); belediyeler arası
  karşılaştırma e-Devlet'teki kadar düzgün değildir.
- Bazı belediye siteleri **yurt dışı IP adreslerini engeller**. GitHub Actions sunucuları yurt dışında olduğundan
  bu belediyeler okunamayabilir; gerekirse tarama [kendi sunucunuzda](kurulum.md) çalıştırılabilir.

## Güvenlik önlemleri

- Portal bulma/okuma kuralları değişince `AYRISTIRICI_SURUMU` artırılır; bir sonraki tarama eski portal
  adreslerini ve hizmet listelerini taşımaz, veriyi baştan kurar (olay üretmez). Eski dosyalar ancak tarama bitip
  aşağıdaki toplu erişim denetiminden geçince değiştirilir. Sürüm değişmişken `--il` / `--belediye` ile kısmi tarama
  yapılmaz (diğer illerin verisi silinmesin diye); önce tam tarama gerekir.
- Yalnız hizmet okuma/süzme kuralları değişince (portal bulma aynı kalırken) `HIZMET_SURUMU` artırılır. Portal
  adresleri korunur; her belediyenin yeni kurallarla ilk okunduğu taramadaki hizmet farkları "eklendi/kaldırıldı"
  olayı sayılmaz. Sürüm belediye kaydında (`hizmet_surumu`) tutulur, bu yüzden o gün okunamayan belediye de ilk
  okunduğu taramada sahte olay üretmez. Kısmi tarama serbesttir.

- Daha önce okunan bir portal açılmazsa ya da birden boş gelirse önceki hizmet listesi korunur ve hata yazılır.
  Önceki adres ayrı bir portalsa o gün site içi sayfaya geçilmez ("önceki portal okunamadı"): geçici bir hatada iyi
  liste daha kötüsüyle değiştirilir, ertesi gün tersine döner ve her ikisinde de bütün hizmetler sahte
  "kaldırıldı/eklendi" olayı olurdu (Ilgaz, 20–21.12.2026). Başka bir ayrı portal bulunursa ona geçilir.
- Portal adresi değişen ve ortak hizmetleri eski ya da yeni listenin yarısından az olan belediyede iki liste farklı
  sayfalardan okunmuştur; o taramadaki hizmet farkları olay sayılmaz. Bu belediyeler tarama özetinde
  (`taramalar.json` → `adresi_degisen`) listelenir. Adres değişip liste büyük ölçüde aynı kalıyorsa (aynı portal başka
  alt alan adından açılıyor) olaylar korunur.
- Önceki adres açılıyor ama artık doğrulamadan geçmiyorsa (kurallar düzeltildi) ve yeni portal bulunamazsa
  kayıt olay üretmeden silinir; yanlış adresten okunan liste korunmaz.
- Daha önce okunan portalların yarısından azı okunabilirse (toplu erişim sorunu) hiçbir veri değiştirilmez. Bu
  denetim ayrıştırıcı sürümü değiştiğinde de yapılır.
- Aynı portal iki belediyede bulunursa ikisine de yazılmaz; önceki taramalardan kalan kayıtları da silinir.
- `--belediye` ile yapılan kısmi taramada listede olmayan belediyeler silinmez.

## Zamanlama

`.github/workflows/ebelediye.yml` günde bir kez (Türkiye saatiyle sabah) çalışır, JavaScript portalları için
Chromium kurar (`--js`); elle de başlatılabilir
(**Actions → e-Belediye taraması → Run workflow**). e-Devlet taramasıyla aynı eşzamanlılık grubundadır, aynı anda
çalışmazlar. Sitedeki **Şimdi tara** düğmesi yalnız e-Devlet taramasını başlatır.

**Deneme taraması:** `.github/workflows/ebelediye-deneme.yml`, e-Belediye tarayıcısı değiştirilen geliştirme
dallarında (push ile) ya da elle başlatılınca o daldaki kodla, gerçek verinin kopyası üzerinde tarama yapar. Veri
değiştirmez, commit yapmaz; üretilecek olaylar, hatalar ve adresi değişen belediyeler iş kaydında (`OLAY`, `HATA`,
`ADRESI_DEGISEN` satırları) ve indirilebilir dosyada görünür. JavaScript portalları (`--js`) bu denemede okunmaz.
