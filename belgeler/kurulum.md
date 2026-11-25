# Kurulum

## 1. GitHub ayarları (bir kerelik)

1. Değişiklikleri varsayılan dal olan `main` dalına alın. **Zamanlanmış görevler yalnızca varsayılan dalda çalışır.**
2. **Settings → Pages → Build and deployment:** *Deploy from a branch*, dal `main`, klasör `/docs`.
3. **Settings → Actions → General → Workflow permissions:** *Read and write permissions*.
   Organizasyon repolarında bu seçenek gri görünüyorsa önce organizasyon ayarlarında
   (**Organization → Settings → Actions → General**) izin verilmelidir.
4. **Settings → Secrets and variables → Actions:** aşağıdaki değerleri girin.
5. **Actions → Belediye taraması → Run workflow** ile ilk taramayı başlatın. Denemek için *il* kutusuna `bursa`
   yazabilirsiniz.

Site adresi: `https://<hesap-veya-organizasyon>.github.io/belediye-hizmetleri-tarama/`
(**Settings → Pages** sayfasında da görünür).

## Secret ve değişkenler

**Secrets** (gizli; değerleri bir daha görüntülenemez):

| Ad | Gerekli mi | Açıklama |
|---|---|---|
| `BILDIRIM_EPOSTA` | E-posta için | Alıcılar, virgülle ayrılmış |
| `SMTP_KULLANICI` | E-posta için | Gönderen hesap (Gmail için Gmail adresi) |
| `SMTP_SIFRE` | E-posta için | Gmail için *uygulama şifresi* (normal şifre çalışmaz) |
| `WEBHOOK_URL` | İsteğe bağlı | n8n webhook adresi ([n8n/README.md](../n8n/README.md)) |
| `WEBHOOK_ANAHTAR` | İsteğe bağlı | Webhook isteğine `X-Bildirim-Anahtar` başlığı olarak eklenir |

**Variables** (gizli olmayan ayarlar):

| Ad | Varsayılan | Açıklama |
|---|---|---|
| `SMTP_SUNUCU` | `smtp.gmail.com` | SMTP sunucusu |
| `SMTP_PORT` | `587` | `587` STARTTLS, `465` SSL |
| `BILDIRIM_FILTRE` | (boş = hepsi) | Sadece bu il / belediyeler, örn. `Bursa, Ankara` |
| `SITE_URL` | GitHub Pages adresi | E-postadaki bağlantılar için sitenin adresi |

Secret ve değişkenler organizasyon düzeyinde de tanımlanabilir (**Organization → Settings → Secrets and variables**);
bu durumda repoya erişim verilmesi gerekir.

## Tarama saatleri

Tarama ~08:00 ve ~16:30'da (Türkiye saati) yapılır; her birinin 3 saat sonra bir yedek denemesi vardır
(~11:00 ve ~19:30). Son tarama 4 saatten yeniyse yedek hiçbir şey yapmadan biter.

GitHub zamanlanmış görevleri birkaç saat geç başlatabildiği için `.github/workflows/tarama.yml` dosyasındaki saatler
bilerek erken yazılmıştır (UTC: 23:55, 02:55, 08:25, 11:25). Gecikme değişirse bu satırlar kaydırılabilir.

e-Devlet'e hiç ulaşılamazsa (bakım, kesinti) iş 20 dakika arayla en fazla 3 kez yeniden dener.

## İş akışları

| İş akışı | Tetikleyici | Görevi |
|---|---|---|
| `tarama.yml` | Zamanlanmış, elle, site butonu | Tarama, Excel güncellemesi, sonuçların commit'i, Pages derlemesi, e-posta |
| `test.yml` | Push, pull request, elle | `ruff` denetimi ve `pytest` |
| `teshis.yml` | Elle; `tarayici/` değişen geliştirme dalları | e-Devlet sayfa yapısı teşhisi ve **kaydetmeyen** deneme taraması (artifact) |

## Erişim ve görünürlük

- Repo **gizli (private)** tutulmalıdır: `excel/` klasöründeki çalışma dosyası sitede yayınlanmaz ama repoda durur.
- Gizli repodan GitHub Pages yayınlamak ücretli bir plan (GitHub Team / Enterprise) gerektirir. Ücretsiz
  organizasyonda Pages için repo herkese açık olmalıdır; bu durumda `excel/` klasörünün ayrı, gizli bir yerde
  tutulması gerekir.
