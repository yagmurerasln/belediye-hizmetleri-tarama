# Veri dosyaları ve eşleştirme

Tarama sonuçları `docs/veri/` klasöründe JSON olarak tutulur ve site bu dosyaları doğrudan okur.
Bu dosyaları **tarama iş akışı** yazar; elle düzenlemeyin. Her tarama ayrı bir commit olduğu için git geçmişi aynı
zamanda verinin tam yedeğidir.

| Dosya | İçerik |
|---|---|
| `durum.json` | Her belediyenin güncel hizmet listesi, her hizmetin ilk görülme zamanı ve (e-Devlet sayfasında yazıyorsa) internet sitesi (`web`) |
| `olaylar.json` | Tüm değişiklikler (yeniden eskiye): `HIZMET_EKLENDI`, `HIZMET_KALDIRILDI`, `HIZMET_ADI_DEGISTI`, `BELEDIYE_EKLENDI`, `BELEDIYE_CIKARILDI` |
| `taramalar.json` | Tarama geçmişi, sayılar ve hatalar (son 365 tarama) |
| `haric_tutulanlar.json` | Belde olduğu için taranmayan belediyeler (yalnız `--belde-haric` ile çalıştırılınca dolar; varsayılan olarak boştur) |
| `ebelediye/` | e-Belediye portal taramasının dosyaları ([ayrıntılar](ebelediye.md)) |
| `adresler.json` | İl il belediye adres sözlüğü: il, ilçe ve belde belediyelerinin "Tüm Hizmetler" adresleri |

## Hizmet eşleştirme

Hizmetler belediyeler arasında **e-Devlet'teki standart adlarına** göre eşleştirilir. Aynı hizmet farklı
belediyelerde farklı adreslerde olabilir; örneğin "Borç İşlemleri" Yıldırım'da `borc-islemleri-v3`, Nilüfer'de
`tahsilat-sorgulama-v2` adresindedir. Adı değişen bir hizmet, adresi aynı kaldığı için "adı değişti" olarak tanınır.

## Hizmet grupları ve hizmet sayısı

e-Devlet, belediye sayfasında bazı hizmetleri ayrı başlıklar altında listeler. Tarayıcı bu hizmetlere `grup`
alanını yazar; belediyenin kendi hizmetlerinde bu alan yoktur.

| `grup` | e-Devlet'teki başlık | Nasıl tanınır |
|---|---|---|
| `kimlik` | Kimlik Doğrulama Hizmetleri (e-Belediye, e-İmar, Talep ve Başvuru Sistemi…) | Hizmet bloğunun başlığı (`li.agencyServiceBlock > h4`); başlık yoksa adresin sayısal hizmet numarasıyla bitmesi: `e-imar-6403` |
| `kurum` | Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler (örn. CİMER'e giden Bilgi Edinme) | Hizmet linki `turkiye.gov.tr` dışına gider |

e-Devlet'in "N e-hizmet" sayısına **Kimlik Doğrulama hizmetleri tek tek girer**, **Kuruma Ait İnternet Sitesi
hizmetleri hiç girmez** (12 hizmet + 3 kimlik doğrulama + 1 kuruma ait = 15). Kural e-Devlet il sayfalarındaki
sayılarla doğrulandı (15.12.2026: İstanbul'daki 42 belediyenin 39'u birebir tuttu; kalan 3'ünde il listesindeki
sayı önbellekten geliyordu, belediyenin kendi sayfasındaki kategori toplamı bizim sayıyla aynıydı: Avcılar 15).
İl listesindeki "N e-hizmet" yeni eklenen hizmetleri bir süre geç gösterebilir. Sitedeki ve Excel'deki hizmet sayıları bu kurala göre hesaplanır; sitede bu hizmetler ve değişiklikleri ayrı renkte gösterilir. Kuruma ait
bir hizmet eklendiğinde olayına da `grup: "kurum"` yazılır.

## Güvenlik önlemleri

- Bir belediyenin sayfası okunamazsa ya da birden boş gelirse önceki durumu korunur ve hata olarak kaydedilir.
- Belediyelerin yarısından fazlası okunamazsa (örn. erişim engeli) hiçbir veri değiştirilmez.
- Belediye türü (il / ilçe / belde) `tarayici/ilceler.json` ile belirlenir. Yanlışlıkla belde sayılan bir ilçe olursa
  bu dosyaya eklemek yeterlidir.

## Geçmişten veri geri alma

Herhangi bir tarihteki durumu görmek için:

```bash
git log --oneline -- docs/veri/durum.json        # tarama commit'leri
git show <commit>:docs/veri/durum.json > eski-durum.json
```
