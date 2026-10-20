# Belediye Hizmetleri Tarama

Türkiye'deki il ve ilçe belediyelerinin **e-Devlet hizmetlerini** her gün tarar ve şu soruları cevaplar:

- Hangi belediye **yeni bir hizmet ekledi**, hangisi **kaldırdı**, bu **ne zaman** oldu?
- Bir belediyede olup bizde olmayan hizmetler neler? (**Karşılaştır** ekranı)
- Hangi hizmetler yaygın, hangileri az belediyede bulunan **özgün** hizmetler?

Kaynak: <https://www.turkiye.gov.tr/belediyeler>

## Nasıl çalışır?

```
GitHub Actions (08:00 ve 16:30)      GitHub Pages
┌──────────────────────────────┐      ┌──────────────────────────┐
│ python -m tarayici           │      │ docs/index.html          │
│  1. /belediyeler → iller     │      │  Son değişiklikler       │
│  2. il → belediyeler         │ ───► │  Belediyeler / Detay     │
│  3. belediye → hizmetler     │ JSON │  Hizmetler               │
│  4. önceki durumla karşılaştır│      │  Karşılaştır (+ Excel)   │
│  5. docs/veri/*.json commit  │      │  Taramalar               │
└──────────────────────────────┘      └──────────────────────────┘
```

- **Değişiklik olunca e-posta gelir** (bkz. [E-posta bildirimi](#e-posta-bildirimi)).
- **Günde iki tarama.** ~08:00 ve ~16:30'da (Türkiye saati) yapılır. Her birinin 3 saat sonra bir yedek denemesi
  vardır (~11:00 ve ~19:30); son tarama 4 saatten yeniyse yedek hiçbir şey yapmadan biter. GitHub zamanlanmış
  görevleri ~5 saat geç başlattığı için iş akışında saatler 5 saat erken (02:55, 05:55, 11:25, 14:25) yazılıdır.
  Gecikme değişirse bu saatler `.github/workflows/tarama.yml` dosyasından kaydırılabilir.
- **Sunucu gerekmez.** Tarama GitHub Actions'ta çalışır. Sonuçlar `docs/veri/` klasörüne JSON olarak
  kaydedilir. Site bu dosyaları okur.
- **"Ne zaman?"** Değişikliğin tam anı bilinemez. Bu yüzden her değişiklik
  *önceki tarama – tespit tarihi* aralığıyla gösterilir. Günde iki taramada hata payı en fazla yarım gündür.
- **İlk tarama** başlangıç durumudur. O taramada değişiklik üretilmez.
- **Güvenlik önlemleri:**
  - Bir belediyenin sayfası okunamazsa ya da birden boş gelirse önceki durumu korunur ve hata olarak kaydedilir.
  - Belediyelerin yarısından fazlası okunamazsa (örn. erişim engeli) hiçbir veri değiştirilmez.
- **Belde belediyeleri hariç tutulur.** Bunun için `tarayici/ilceler.json` içindeki 81 il ve 973 ilçe listesi kullanılır.
  Hariç tutulanlar `docs/veri/haric_tutulanlar.json` dosyasına yazılır. Yanlışlıkla belde sayılan bir ilçe olursa
  `ilceler.json` dosyasına eklemek yeterlidir.

## Kurulum (bir kerelik)

1. Bu dalı `main` dalına birleştirin. Zamanlanmış görevler sadece varsayılan dalda çalışır.
2. **Settings → Pages → Build and deployment:** *Deploy from a branch*, dal `main`, klasör `/docs`.
3. **Settings → Actions → General → Workflow permissions:** *Read and write permissions*.
4. **Actions → (soldan) Belediye taraması → Run workflow** ile ilk taramayı başlatın.
   Denemek için *il* kutusuna `bursa` yazabilirsiniz.

Site adresi: `https://yagmurerasln.github.io/belediye-hizmetleri-tarama/`

## Excel çalışması (e-devlet çalışması.xlsm)

Excel çalışmanız `excel/e-devlet-calismasi.xlsm` olarak repoda durur. Site sadece `docs/` klasörünü
yayınladığı için bu dosya **sitede görünmez**. Repo gizli olduğu için başkası da göremez.

Taramada bir değişiklik bulunduğunda dosya otomatik güncellenir ve **değişiklik e-postasına ek olarak** gönderilir:

| Değişiklik | Excel'de yapılan |
|---|---|
| Hizmet eklendi | Belediyenin sütununa **X** |
| Dosyada olmayan yeni hizmet | e-Devlet'teki kategorisinin başlığı altına, aynı biçimde **yeni satır** (kategorisi bulunamazsa "EKLENECEK HİZMETLER"den önceki son bölüme) |
| Hizmet kaldırıldı | **X** silinir |
| Hizmetin adı değişti | Satırdaki ad güncellenir (kısaltılmış adlara dokunulmaz) |
| Hizmet sayısı değişti | 4. satırdaki sayılar, "BŞ E DEVLET" başlıkları, "bölgeler" ve "il belediyeleri" tablolarındaki sayılar |

- Hücrelerin biçimine (renk, kenarlık, yazı tipi, birleştirilmiş hücreler) dokunulmaz. Tek istisna **son
  güncellemenin vurgusudur:** o güncellemede değişen hücrelerin arkası boyanır (yeşil: eklendi, kırmızı: kaldırıldı,
  sarı: ad veya sayı değişti). Bir sonraki güncellemede bu dolgular silinir, hücreler eski rengine döner ve yalnızca
  yeni değişiklikler boyanır. Hücrelerin eski renkleri gizli "_Son Vurgular" sayfasında saklanır.
- Değişen hücrelere **tarihli not** eklenir (hücrenin sağ üst köşesindeki işaret). Notlar da dolgular gibi yalnızca
  son güncellemede kalır, bir sonraki güncellemede silinir; elle yazdığınız notlara dokunulmaz. Tüm değişikliklerin
  listesi dosyanın sonundaki
  **"Otomatik Güncellemeler"** sayfasında tutulur.
- e-Devlet'in kendi hizmetleri sayılır. Başka siteye giden **"Kuruma Ait İnternet Sitesi Üzerinden Sunulan
  Hizmetler"** (örn. CİMER'e giden Bilgi Edinme) e-Devlet'in "N e-hizmet" sayısına girmediği için X verilmez.
- **"EKLENECEK HİZMETLER"** bölümü ve "e-belediye" sayfaları hiç değiştirilmez. "Sorumlu Müdürlük" ve "MİS"
  sütunları da değiştirilmez; yeni eklenen satırlarda bu sütunlar boş kalır.
- Excel'deki kısaltılmış hizmet adları (örn. "Emlak Ver. Bild. Sureti…") `excel/eslesme.json` ile e-Devlet'teki
  adlarla eşleştirilir.

**Dosyada kendiniz değişiklik yapmak isterseniz** (not, müdürlük bilgisi, yeni sütun vb.): son e-postadaki
ya da GitHub'daki güncel dosyayı açın, düzenleyin ve GitHub'da `excel` klasörüne **aynı adla**
(`e-devlet-calismasi.xlsm`) yükleyin (**Add file → Upload files**). Sonraki güncellemeler sizin sürümünüzün üzerine
yapılır. Yeni bir belediye sütunu eklerseniz 3. satıra belediye adını, 2. satıra ilini yazmanız yeterlidir; sütun
otomatik tanınır. Dosya hiç yoksa bu adım atlanır, tarama yine çalışır.

## E-posta bildirimi

Taramada değişiklik bulunursa e-posta gönderilir (Excel güncellendiyse dosya ekte). İki yol var; ikisi birlikte
de kurulabilir:

- **GitHub'dan (SMTP):** GitHub → Settings → Secrets and variables → Actions → *Secrets*:
  `BILDIRIM_EPOSTA` (alıcılar, virgülle), `SMTP_KULLANICI` (Gmail adresi), `SMTP_SIFRE` (Gmail uygulama şifresi).
  İsteğe bağlı *Variables*: `BILDIRIM_FILTRE` (örn. `Bursa, Ankara`), `SMTP_SUNUCU`, `SMTP_PORT`.
- **n8n üzerinden:** `WEBHOOK_URL` ve `WEBHOOK_ANAHTAR` secret'ları; kurulum [`n8n/README.md`](n8n/README.md).

İkisi birlikte kuruluysa önce n8n denenir; n8n e-postayı gönderdiyse GitHub tekrar göndermez, n8n'e
ulaşılamazsa e-posta GitHub'dan gider.

## Siteden tarama başlatma ("Şimdi tara" butonu)

Günlük tarama otomatik çalışır. Ara bir zamanda tarama yapmak için iki yol var:

**A) GitHub'dan (repo'ya erişimi olanlar için):**
[Actions → Belediye taraması](../../actions/workflows/tarama.yml) sayfasında sağdaki **Run workflow** düğmesi.
Düğme, sol menüden "Belediye taraması" seçilince görünür.

**B) Sitedeki "Şimdi tara" butonuyla (herkes için, GitHub hesabı gerekmez):**
Repo private olduğu ve GitHub token'ı sitede açıkça duramayacağı için araya token'ı saklayan küçük bir aracı
konur. Site butonu aracıya istek atar, aracı da GitHub API'si ile taramayı başlatır. Son 30 dakika içinde tarama
yapıldıysa yeni tarama başlatılmaz; bu yüzden adres başkasının eline geçse bile kötüye kullanılamaz.

1. **Token oluşturun:** GitHub → Settings → Developer settings → **Fine-grained tokens** → Generate new token
   - Repository access: *Only select repositories* → `belediye-hizmetleri-tarama`
   - Permissions → Repository → **Actions: Read and write** (başka yetki gerekmez)
2. **Aracıyı kurun (ikisinden biri):**
   - **n8n** (Cloudflare Tunnel vb. ile internete açık olmalı): hazır iş akışı ve kurulum adımları
     [`n8n/README.md`](n8n/README.md) dosyasında. Aynı iş akışı değişiklik e-postalarını da n8n üzerinden gönderir.
   - **Cloudflare Worker** (ücretsiz, n8n internete açık değilse): `tetikleyici/cloudflare-worker.js` dosyasının
     içeriğini yeni bir Worker'a yapıştırın ve dosyanın başında yazan üç değişkeni ekleyin. Worker adresini kopyalayın.
3. **Adresi siteye yazın:** `docs/ayarlar.json` dosyasında `"tetikleme_url": "<kopyaladığınız adres>"`.
   Kaydedince başlıkta **Şimdi tara** butonu görünür. Tarama bitince sayfada "Sayfayı yenile" uyarısı çıkar.

## Kendi sunucunuza taşıma

Sistem GitHub olmadan, sürekli açık bir sunucuda da çalışır (tarama servisi + n8n, Docker ile tek komut).
Site, "Şimdi tara" butonu, Excel güncellemesi ve e-posta aynı şekilde çalışır; GitHub token'ı gerekmez.
Adımlar: [`sunucu/README.md`](sunucu/README.md).

## Kendi bilgisayarınızda çalıştırma

```bash
pip install -r requirements.txt
python -m tarayici --il bursa          # sadece Bursa (deneme)
python -m tarayici                     # tüm iller
python -m tarayici --html-kaydet html-kayit   # indirilen sayfaları da kaydet (hata ayıklama)

# Siteyi görmek için:
python -m http.server -d docs 8000     # http://localhost:8000
```

Testler: `pip install -r requirements-dev.txt && python -m pytest`


## Veri dosyaları (`docs/veri/`)

| Dosya | İçerik |
|---|---|
| `durum.json` | Her belediyenin güncel hizmet listesi ve her hizmetin ilk görülme zamanı |
| `olaylar.json` | Tüm değişiklikler (yeniden eskiye): `HIZMET_EKLENDI`, `HIZMET_KALDIRILDI`, `HIZMET_ADI_DEGISTI`, `BELEDIYE_EKLENDI`, `BELEDIYE_CIKARILDI` |
| `taramalar.json` | Tarama geçmişi, sayılar ve hatalar |
| `haric_tutulanlar.json` | Belde olduğu için taranmayan belediyeler |
| `adresler.json` | İl il belediye adres sözlüğü: il belediyesi ve ilçe belediyelerinin "Tüm Hizmetler" adresleri |

Hizmetler belediyeler arasında **e-Devlet'teki standart adlarına** göre eşleştirilir. Aynı hizmet farklı
belediyelerde farklı adreslerde olabiliyor; örneğin "Borç İşlemleri" Yıldırım'da `borc-islemleri-v3`, Nilüfer'de
`tahsilat-sorgulama-v2` adresinde. Adı değişen bir hizmet, adresi aynı kaldığı için "adı değişti" olarak tanınır.
