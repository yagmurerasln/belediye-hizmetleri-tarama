# Belediye Hizmetleri Tarama

Türkiye'deki il ve ilçe belediyelerinin **e-Devlet hizmetlerini** her gün tarar ve şu soruları cevaplar:

- Hangi belediye **yeni bir hizmet ekledi**, hangisi **kaldırdı**, bu **ne zaman** oldu?
- Bir belediyede olup bizde olmayan hizmetler neler? (**Karşılaştır** ekranı)
- Hangi hizmetler yaygın, hangileri az belediyede bulunan **özgün** hizmetler?

Kaynak: <https://www.turkiye.gov.tr/belediyeler>

## Nasıl çalışır?

```
GitHub Actions (her gün 06:17)        GitHub Pages
┌──────────────────────────────┐      ┌──────────────────────────┐
│ python -m tarayici           │      │ docs/index.html          │
│  1. /belediyeler → iller     │      │  Son değişiklikler       │
│  2. il → belediyeler         │ ───► │  Belediyeler / Detay     │
│  3. belediye → hizmetler     │ JSON │  Hizmetler               │
│  4. önceki durumla karşılaştır│      │  Karşılaştır (+ CSV)     │
│  5. docs/veri/*.json commit  │      │  Taramalar               │
└──────────────────────────────┘      └──────────────────────────┘
```

- **Değişiklik olunca e-posta gelir** (bkz. [E-posta bildirimi](#e-posta-bildirimi)).
- **Sunucu gerekmez.** Tarama GitHub Actions'ta çalışır. Sonuçlar `docs/veri/` klasörüne JSON olarak
  kaydedilir. Site bu dosyaları okur.
- **"Ne zaman?"** Değişikliğin tam anı bilinemez. Bu yüzden her değişiklik
  *önceki tarama – tespit tarihi* aralığıyla gösterilir. Günlük taramada hata payı en fazla 1 gündür.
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

Site adresi: `https://<kullanıcı-adı>.github.io/belediye-hizmetleri-tarama/`

> GitHub Pages ücretsiz planda sadece **public** repolarda çalışır. Toplanan veriler zaten herkese açık
> e-Devlet sayfalarından gelir.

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
   - **n8n** (internetten erişilebilir olmalı, örn. n8n Cloud veya sunucudaki n8n):
     1. *Webhook* düğümü: HTTP Method `POST`, Path `belediye-tarama`, Respond `Immediately`,
        Options → **Allowed Origins (CORS)** = `https://yagmurerasln.github.io`
     2. *HTTP Request* düğümü: Method `POST`, URL
        `https://api.github.com/repos/yagmurerasln/belediye-hizmetleri-tarama/actions/workflows/tarama.yml/dispatches`
        - Authentication: *Generic → Header Auth*, Name `Authorization`, Value `Bearer <token>`
        - Header: `Accept` = `application/vnd.github+json`
        - Body (JSON): `{"ref": "main", "inputs": {"kaynak": "site"}}`
     3. Workflow'u **Active** yapın ve Webhook düğümündeki **Production URL**'yi kopyalayın.
   - **Cloudflare Worker** (ücretsiz, n8n internete açık değilse): `tetikleyici/cloudflare-worker.js` dosyasının
     içeriğini yeni bir Worker'a yapıştırın ve dosyanın başında yazan üç değişkeni ekleyin. Worker adresini kopyalayın.
3. **Adresi siteye yazın:** `docs/ayarlar.json` dosyasında `"tetikleme_url": "<kopyaladığınız adres>"`.
   Kaydedince başlıkta **Şimdi tara** butonu görünür. Tarama bitince sayfada "Sayfayı yenile" uyarısı çıkar.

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

## E-posta bildirimi

Bir belediye hizmet eklediğinde veya kaldırdığında e-posta gelir. Değişiklik yoksa e-posta gelmez.
Aynı günkü tüm değişiklikler belediyelere göre gruplanıp tek e-postada toplanır.

**1. Gmail uygulama şifresi alın** (gönderen hesap için; normal Gmail şifresi çalışmaz)
- Google hesabında **2 adımlı doğrulama** açık olmalı.
- <https://myaccount.google.com/apppasswords> adresine gidin, bir ad verin (örn. "belediye tarama") ve
  oluşturulan 16 haneli şifreyi kopyalayın.

**2. GitHub'a ekleyin:** **Settings → Secrets and variables → Actions → New repository secret**

| Secret | Örnek |
|---|---|
| `SMTP_KULLANICI` | `gonderen.hesap@gmail.com` |
| `SMTP_SIFRE` | 16 haneli uygulama şifresi |
| `BILDIRIM_EPOSTA` | `ben@gmail.com, arkadas@gmail.com` (birden fazla alıcı virgülle) |

**3. (İsteğe bağlı) Sadece belirli belediyeler için bildirim:** Aynı sayfada **Variables** sekmesi →
`BILDIRIM_FILTRE` = `Bursa, Ankara, Kadıköy Belediyesi`. İl adı, belediye adı veya ikisi birlikte yazılabilir.
Boş bırakılırsa tüm belediyeler bildirilir.

Gmail dışı bir sunucu (örn. kurumsal e-posta) için `SMTP_SUNUCU` ve `SMTP_PORT` değişkenleri eklenebilir.
Port 465 ise SSL, diğerlerinde STARTTLS kullanılır.

> Tarama başarısız olursa (örn. e-Devlet erişimi engellerse) GitHub, iş akışını en son değiştiren kişiye
> otomatik olarak "workflow failed" e-postası gönderir.

### n8n gerekli mi?

**Hayır.** Zamanlamayı GitHub Actions, arayüzü GitHub Pages, bildirimleri e-posta karşılıyor. İsterseniz n8n'i
ek bir kanal olarak bağlayabilirsiniz (Teams, WhatsApp vb. için). Bunun için `WEBHOOK_URL` secret'ına bir n8n *Webhook*
adresi eklemeniz yeterli. Değişiklik olduğunda bu adrese `konu`, `metin` ve `olaylar` alanlarıyla JSON gönderilir.

Not: e-Devlet, GitHub'ın yurt dışındaki sunucularından gelen istekleri engellerse tarama güvenli şekilde
durur ve veri değişmez. Bu durumda tarama, Türkiye'deki bir bilgisayardan (veya n8n'in *Execute Command*
düğümüyle) `python -m tarayici` çalıştırılıp `docs/veri` klasörü commit edilerek yapılabilir.

## Veri dosyaları (`docs/veri/`)

| Dosya | İçerik |
|---|---|
| `durum.json` | Her belediyenin güncel hizmet listesi ve her hizmetin ilk görülme zamanı |
| `olaylar.json` | Tüm değişiklikler (yeniden eskiye): `HIZMET_EKLENDI`, `HIZMET_KALDIRILDI`, `HIZMET_ADI_DEGISTI`, `BELEDIYE_EKLENDI`, `BELEDIYE_CIKARILDI` |
| `taramalar.json` | Tarama geçmişi, sayılar ve hatalar |
| `haric_tutulanlar.json` | Belde olduğu için taranmayan belediyeler |

Hizmetler belediyeler arasında **e-Devlet'teki standart adlarına** göre eşleştirilir. Aynı hizmet farklı
belediyelerde farklı adreslerde olabiliyor; örneğin "Borç İşlemleri" Yıldırım'da `borc-islemleri-v3`, Nilüfer'de
`tahsilat-sorgulama-v2` adresinde. Adı değişen bir hizmet, adresi aynı kaldığı için "adı değişti" olarak tanınır.
