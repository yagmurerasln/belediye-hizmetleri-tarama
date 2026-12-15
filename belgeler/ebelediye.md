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

crt.sh yanıtları `docs/veri/ebelediye/alt_alanlar.json` dosyasında 30 gün saklanır; bir taramada en fazla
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
kullanılır. Bir kez bulunan adres sonraki taramalarda yeniden araştırılmaz.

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
| `taramalar.json` | Tarama geçmişi; ek olarak `portalsiz_sayisi`, `okunamayan_portal_sayisi` |
| `alt_alanlar.json` | crt.sh'ten öğrenilen alt alan adları (30 gün önbellek) |
| `okunamayanlar.json` | Portalı bulunamayan ya da hizmet listesi okunamayan belediyeler ve nedeni |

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

- **JavaScript ile çalışan portallar** (ör. `e-hizmet.<ad>.bel.tr`, `ebelediye.<ad>.bel.tr/page/AnaSayfa`)
  hizmet listesini HTML'de vermez. `--tarayici` verilirse (iş akışında verilir) hizmeti okunamayan her portal
  gerçek bir tarayıcıda (Playwright, Chromium) açılır ve JavaScript çalıştıktan sonraki sayfa okunur
  (`tarayici/ebelediye_js.py`; durum kaydında `"tarayici": true`). Tarayıcıda başka bir alan adına yönlenen sayfa
  kullanılmaz. Yerelde: `pip install -r requirements-js.txt && python -m playwright install chromium`.
  Tarayıcıda da okunamayanlar "portal JavaScript ile çalışıyor" nedeniyle `okunamayanlar.json`'a yazılır.
- **Sampaş "Online Belediyem" portalları** (`ebelediye.<ad>.bel.tr/anasayfa`; Efeler, Söke, Selçuk, Kula,
  Burhaniye, Bornova, Adıyaman...) menüyü JavaScript ile çizer ve hizmetleri link değil kart olarak gösterir. Menü,
  giriş gerektirmeyen `/api/MenuListe` servisinden JSON olarak okunur (`ebelediye_ayristir.menu_hizmetleri`):
  yalnız vatandaş menüsü (`uyeTipi` 2), yayındaki (`aktifPasif` A) ve alt menüsü olmayan öğeler alınır; yönetici
  ve personel menüleri, güvenlik/KVKK metinleri alınmaz. Servis yazılımın bütün kataloğunu döndürür; üst menüsü
  listede olmayan öğeler o belediyede gizlidir ve sayılmaz (Efeler: 42 kayıttan 13 hizmet).
- **İç çerçevede (iframe) liste gösteren portallar** (ör. CityPlus: `eybs.kadikoy.bel.tr/ebelediye`, liste
  `epa.process.doms?_ekey=...` adresli çerçevede): tarayıcıyla açılınca çerçevelerin gövdesi de okunur; çerçevedeki
  göreli bağlantılar çerçevenin adresine göre mutlak yapılır.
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

- Daha önce okunan bir portal açılmazsa ya da birden boş gelirse önceki hizmet listesi korunur ve hata yazılır.
- Daha önce okunan portalların yarısından azı okunabilirse (toplu erişim sorunu) hiçbir veri değiştirilmez. Bu
  denetim ayrıştırıcı sürümü değiştiğinde de yapılır.
- Aynı portal iki belediyede bulunursa ikisine de yazılmaz; önceki taramalardan kalan kayıtları da silinir.
- `--belediye` ile yapılan kısmi taramada listede olmayan belediyeler silinmez.

## Zamanlama

`.github/workflows/ebelediye.yml` günde bir kez (Türkiye saatiyle sabah) çalışır; elle de başlatılabilir
(**Actions → e-Belediye taraması → Run workflow**). e-Devlet taramasıyla aynı eşzamanlılık grubundadır, aynı anda
çalışmazlar. Sitedeki **Şimdi tara** düğmesi yalnız e-Devlet taramasını başlatır.

## Bekleyen konular

- **İçişleri Bakanlığı e-Belediye Bilgi Sistemi (`belediye.gov.tr`) kullanan belediyeler.** Aşağıdaki 26 belediyenin
  sitesindeki "e-Belediye" linki kendi portalına değil Bakanlığın ortak sistemine (`https://www.belediye.gov.tr/`)
  gider. Ana sayfada belediyeye özel hizmet listesi görünmüyor; hizmetlerin giriş yapmadan görülebildiği bir sayfa
  olup olmadığı henüz incelenmedi (site otomatik isteklere "Access Denied" döndürüyor). Şimdilik portalsız
  sayılıyorlar. 15.12.2026 araştırmasından:
  Bala, Finike, Erdek, Osmancık, Kocaköy, Kayapınar, Palu, Yavuzeli, Güce (link: `/belediyeler`), Hakkari,
  Yenişarbademli, Kağızman, Sarıoğlan, Mardin Büyükşehir, Yeşilli, Nusaybin, Muş, Harran,
  Ceylanpınar (link: `/e-belediye-giris`), Baykan, Kurtalan, Gölova, Sulusaray, Özalp, Van Saray, Yozgat Aydıncık.
  Kars bu listedeydi; sitedeki "e-Belediye" linki belediye.gov.tr'ye gitse de asıl portalı "e-Fatura" linkindeki
  `odeme.kars.bel.tr` (OSAK) çıktı ve elle eklendi. Listedeki diğerlerinde de sitenin başka bir linkinde ayrı portal
  olabilir.
- **Portalı olmayan belediyeler (elle `null`).** Balya (e-Belediye hizmetleri İçişleri sistemine ve turkiye.gov.tr'ye
  taşınmış) ve Ağlı (sayfa "Güncelleniyor", hizmetler turkiye.gov.tr'de) taranmaz; portal açılırsa
  `ebelediye_adresleri.json`'dan çıkarılmalı.
