# Excel çalışması (`excel/e-devlet-calismasi.xlsm`)

Excel çalışma dosyası repoda `excel/e-devlet-calismasi.xlsm` olarak durur. Site yalnızca `docs/` klasörünü
yayınladığı için bu dosya **sitede görünmez**; repo gizli olduğu sürece yalnızca repo erişimi olanlar görebilir.

Taramada bir değişiklik bulunduğunda dosya otomatik güncellenir ve **değişiklik e-postasına eklenir**.

## Yapılan güncellemeler

| Değişiklik | Excel'de yapılan |
|---|---|
| Hizmet eklendi | Belediyenin sütununa **X** |
| Dosyada olmayan yeni hizmet | e-Devlet'teki kategorisinin başlığı altına, aynı biçimde **yeni satır** (kategorisi bulunamazsa "EKLENECEK HİZMETLER"den önceki son bölüme) |
| Hizmet kaldırıldı | **X** silinir |
| Hizmetin adı değişti | Satırdaki ad güncellenir (kısaltılmış adlara dokunulmaz) |
| Hizmet sayısı değişti | 4. satırdaki sayılar, "BŞ E DEVLET" başlıkları, "bölgeler" ve "il belediyeleri" tablolarındaki sayılar |

## Kurallar

- Hücrelerin biçimine (renk, kenarlık, yazı tipi, birleştirilmiş hücreler) dokunulmaz. Tek istisna **son
  güncellemenin vurgusudur:** o güncellemede değişen hücrelerin arkası boyanır (yeşil: eklendi, kırmızı: kaldırıldı,
  sarı: ad veya sayı değişti). Bir sonraki güncellemede bu dolgular silinir, hücreler eski rengine döner ve yalnızca
  yeni değişiklikler boyanır. Eski renkler gizli `_Son Vurgular` sayfasında saklanır.
- Değişen her hücreye **tarihli not** eklenir. Tüm değişikliklerin listesi dosyanın sonundaki
  **"Otomatik Güncellemeler"** sayfasında tutulur.
- Hizmet sayılarında **"Kimlik Doğrulama Hizmetleri"** ve **"Kuruma Ait İnternet Sitesi Üzerinden Sunulan
  Hizmetler"** (örn. CİMER'e giden Bilgi Edinme) e-Devlet'teki gibi sayılır: Kimlik Doğrulama hizmetleri tek tek,
  Kuruma Ait hizmetler hiç sayılmaz ([ayrıntılar](veri.md#hizmet-grupları-ve-hizmet-sayısı)).
- **"Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler"** e-Devlet'in kendi hizmetleri olmadığı için X verilmez;
  belediyenin o hizmetin satırındaki hücresi yalnız **açık yeşile boyanır** (not, kayıt ve yeni satır eklenmez).
  Hizmet e-Devlet'ten kalkarsa renk de kaldırılır (not ve kayıt düşülür). Yalnız otomatik boyanan hücrelerin rengi
  kaldırılır; bunlar gizli `_Kurum Hücreleri` sayfasında tutulur, aynı renkle elle boyanmış hücrelere dokunulmaz.
  Belediyenin kendi hizmetiyken kuruma ait siteye taşınan hizmetin X'i eşitlemede kaldırılır, hücre boyanır.
- **"EKLENECEK HİZMETLER"** bölümü ve "e-belediye" sayfaları hiç değiştirilmez. "Sorumlu Müdürlük" ve "MİS"
  sütunları da değiştirilmez; yeni eklenen satırlarda bu sütunlar boş kalır.
- Excel'deki kısaltılmış hizmet adları (örn. "Emlak Ver. Bild. Sureti…") `excel/eslesme.json` ile e-Devlet'teki
  adlarla eşleştirilir.
- Excel adımı hata verirse tarama verisi yine kaydedilir; o e-postada Excel eki olmaz.

## Dosyayı elle düzenleme

Not, müdürlük bilgisi, yeni sütun vb. eklemek için:

1. Son e-postadaki ya da GitHub'daki **güncel** dosyayı açın ve düzenleyin.
2. GitHub'da `excel` klasörüne **aynı adla** (`e-devlet-calismasi.xlsm`) yükleyin (**Add file → Upload files**).

Sonraki güncellemeler sizin sürümünüzün üzerine yapılır. Yeni bir belediye sütunu eklerseniz 3. satıra belediye
adını, 2. satıra ilini yazmanız yeterlidir; sütun otomatik tanınır.

> Eski bir kopyayı yüklemek, o tarihten sonraki otomatik güncellemeleri geri alır. Yüklemeden önce GitHub'daki
> dosyanın son güncellenme tarihini kontrol edin.

Dosya hiç yoksa bu adım atlanır, tarama yine çalışır.
