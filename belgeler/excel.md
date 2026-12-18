# Excel çalışması (`excel/e-devlet-calismasi.xlsm`)

Excel çalışma dosyası repoda `excel/e-devlet-calismasi.xlsm` olarak durur. Site yalnızca `docs/` klasörünü
yayınladığı için bu dosya **sitede görünmez**; repo gizli olduğu sürece yalnızca repo erişimi olanlar görebilir.

Taramada bir değişiklik bulunduğunda dosya otomatik güncellenir ve **değişiklik e-postasına eklenir**.

## Yapılan güncellemeler

| Değişiklik | Excel'de yapılan |
|---|---|
| Hizmet eklendi | Belediyenin sütununa **X** |
| Dosyada olmayan yeni hizmet | e-Devlet'teki kategorisinin başlığı altına, aynı biçimde **yeni satır** (kategorisi bulunamazsa "EKLENECEK HİZMETLER"den önceki son bölüme; Kimlik Doğrulama ve Kuruma Ait hizmetler kendi başlıkları altına) |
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
- **"Kimlik Doğrulama Hizmetleri"** (e-Belediye, e-İmar, Talep ve Başvuru Sistemi…) ve **"Kuruma Ait İnternet
  Sitesi Üzerinden Sunulan Hizmetler"** (örn. CİMER'e giden Bilgi Edinme, Keçiören'in Kent Bilgi Sistemi) de diğer
  hizmetler gibi **X** alır; satırı olmayan hizmet otomatik eklenir. Ana sayfada ("e-devlet hizmetleri") yeni satırlar
  e-Devlet'teki başlıklarının altına girer: "Kimlik Doğrulama Hizmetleri" ve "Kuruma Ait İnternet Sitesi Üzerinden
  Sunulan Hizmetler" bölümleri ("EKLENECEK HİZMETLER"den önce; Kuruma Ait başlığı yoksa otomatik oluşturulur). Diğer
  sayfalarda yeni satırlar sona eklenir.
- Kuruma ait sitedeki hizmetin hücresi X'e ek olarak **açık yeşile boyanır**; böylece belediyenin kendi e-Devlet
  hizmetinden ayırt edilir (aynı satırda biri kendi hizmeti, biri kuruma ait olabilir: örn. Bilgi Edinme). Hizmet
  e-Devlet'ten kalkarsa X ve renk birlikte kaldırılır; belediyenin kendi hizmetine dönerse X kalır, renk kaldırılır.
  Yalnız otomatik boyanan hücrelerin rengi kaldırılır; bunlar gizli `_Kurum Hücreleri` sayfasında tutulur, aynı
  renkle elle boyanmış hücrelere dokunulmaz.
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
