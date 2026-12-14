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
| `kimlik` | Kimlik Doğrulama Hizmetleri (e-Belediye, e-İmar, Talep ve Başvuru Sistemi…) | Adresi sayısal hizmet numarasıyla biter: `e-imar-6403`, `yildirim-belediyesi-e-belediye-8748` |
| `kurum` | Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler (örn. CİMER'e giden Bilgi Edinme) | Hizmet linki `turkiye.gov.tr` dışına gider |

Bu başlıkların altındaki hizmetler belediyenin hizmet sayısına tek tek **+1 eklemez**; her başlık, altında kaç hizmet
olursa olsun toplamda **1** sayılır (12 hizmet + 3 kimlik doğrulama + 1 kuruma ait = 14). Sitedeki ve Excel'deki
hizmet sayıları bu kurala göre hesaplanır; sitede bu hizmetler ve değişiklikleri ayrı renkte gösterilir. Kuruma ait
bir hizmet eklendiğinde olayına da `grup: "kurum"` yazılır.

Kuruma ait hizmetler önceden hiç okunmuyordu. Bir belediyede ilk okunduklarında zaten var olan hizmetlerdir; olay
üretilmeden kaydedilir (bildirim ve e-posta gitmez) ve belediye kaydına `"kurum_okundu": true` yazılır. Bu işareti
taşıyan belediyelerde sonradan eklenen ya da kaldırılan kuruma ait hizmetler normal olarak bildirilir.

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
