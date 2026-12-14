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
   - `ebelediye_adresleri.json`'a `ad` ve `il` ile elle eklenen belediyeler (belde belediyelerinin resmi bir
     listesi olmadığı için e-Devlet'te olmayan beldeler bu yolla eklenir).
2. Her belediyenin portal adresi şu sırayla aranır; hizmetleri okunabilen ve **doğrulamadan geçen** ilk adres
   kullanılır:
   1. `tarayici/ebelediye_adresleri.json` (elle girilen adres; doğrulanmaz)
   2. önceki taramada bulunan adres
   3. e-Devlet'teki **e-Belediye** hizmetinin yönlendirdiği adres. Bu hizmetlerin çoğu kimlik doğrulama
      (e-Devlet girişi) istediği için giriş sayfasına düşer ve portal adresi buradan okunamaz; o zaman sonraki
      yollar denenir.
   4. belediyenin sitesindeki "e-Belediye" / "Online İşlemler" linki. Site adresi sırayla: elle girilen `site`,
      e-Devlet'te yazan adres, `<ad>.bel.tr` tahmini (tahmin edilen sitede belediyenin adı, aynı adlı başka
      belediye varsa il adı da geçmeli)
   5. `ebelediye.`, `e-belediye.`, `e-islem.`, `eislem.`, `online.`, `onlineislem.`, `e-hizmet.`, `ebys.` + sitenin
      alan adı / tahmin edilen alan adı — yalnız sayfada belediyenin adı geçiyorsa. Örnekler:
      `ebelediye.yildirim.bel.tr`, `e-islem.nilufer.bel.tr`, `e-belediye.bursa-yenisehir.bel.tr`. Yeni bir önek
      `tarayici/ebelediye_ayristir.py` içindeki `PORTAL_ONEKLERI` listesine eklenir.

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

## Veri dosyaları (`docs/veri/ebelediye/`)

| Dosya | İçerik |
|---|---|
| `durum.json` | Portalı okunan belediyeler: portal adresi (`url`), bulunma yolu (`kaynak`), yazılım (`saglayici`), e-Devlet sayfası (`edevlet`), hizmetler |
| `olaylar.json` | Değişiklikler (e-Devlet'tekiyle aynı biçim) |
| `taramalar.json` | Tarama geçmişi; ek olarak `portalsiz_sayisi`, `okunamayan_portal_sayisi` |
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
- `null`: belediye taranmaz.

Anahtar, belediyenin kısa adıdır (sitede belediye sayfasının adresinde görünür).

## Sınırlar

- **JavaScript ile çalışan portallar** (tek sayfa uygulamaları) hizmet listesini HTML'de vermez; bunlar
  "portal JavaScript ile çalışıyor" nedeniyle `okunamayanlar.json`'a yazılır. Bunlar için tarayıcı
  (Playwright) desteği ileride eklenebilir.
- Hizmetleri yalnız **giriş yaptıktan sonra** gösteren portallar okunamaz.
- Hizmet adları portal yazılımına göre değişir ("Borç Sorgulama" / "Borç Ödeme"); belediyeler arası
  karşılaştırma e-Devlet'teki kadar düzgün değildir.
- Bazı belediye siteleri **yurt dışı IP adreslerini engeller**. GitHub Actions sunucuları yurt dışında olduğundan
  bu belediyeler okunamayabilir; gerekirse tarama [kendi sunucunuzda](kurulum.md) çalıştırılabilir.

## Güvenlik önlemleri

- Portal bulma/okuma kuralları değişince `AYRISTIRICI_SURUMU` artırılır; bir sonraki tarama eski portal
  adreslerini ve hizmet listelerini taşımaz, veriyi baştan kurar (olay üretmez).

- Daha önce okunan bir portal açılmazsa ya da birden boş gelirse önceki hizmet listesi korunur ve hata yazılır.
- Daha önce okunan portalların yarısından azı okunabilirse (toplu erişim sorunu) hiçbir veri değiştirilmez.
- `--belediye` ile yapılan kısmi taramada listede olmayan belediyeler silinmez.

## Zamanlama

`.github/workflows/ebelediye.yml` günde bir kez (Türkiye saatiyle sabah) çalışır; elle de başlatılabilir
(**Actions → e-Belediye taraması → Run workflow**). e-Devlet taramasıyla aynı eşzamanlılık grubundadır, aynı anda
çalışmazlar. Sitedeki **Şimdi tara** düğmesi yalnız e-Devlet taramasını başlatır.
