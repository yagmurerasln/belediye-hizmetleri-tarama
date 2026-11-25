# Organizasyona taşıma

Bu rehber, repoyu kişisel hesaptan bir organizasyona (veya başka bir hesaba) **veri kaybı olmadan** ve tarama /
e-posta akışı kesintiye uğramadan taşımak içindir. Aşağıda `<kurum>` organizasyonun GitHub adıdır.

## Yöntem: temiz başlangıç (geçmişsiz)

Yeni repoya yalnızca projenin **son çalışan hâli** (kod, belgeler, tarama verisi ve Excel dosyası) tek bir ilk
commit olarak konur. Eski commit geçmişi taşınmaz; eski repo **arşivlenerek** geçmişin yedeği olarak saklanır.

| Öğe | Yeni repoya gelir mi? |
|---|---|
| Kod, iş akışları, belgeler | Evet |
| Tarama verisi (`docs/veri/*.json`): güncel durum, tüm değişiklik olayları, tarama listesi | Evet |
| Excel çalışması (`excel/*.xlsm`) | Evet |
| Eski commit geçmişi | Hayır; eski (arşivlenmiş) repoda kalır |
| Issue, PR, Actions çalıştırma geçmişi | Hayır |
| Actions **secrets** ve **variables** | Hayır; yeniden girilir (değerler elinizde olmalı) |
| Pages, workflow permissions | Hayır; yeniden ayarlanır. **Site adresi değişir** |
| Fine-grained token, Cloudflare Worker / n8n ayarları | Hayır; elle güncellenir |

Değişiklik geçmişi `olaylar.json` içinde tutulduğu için sitede ve e-postalarda önceki değişiklikler görünmeye devam
eder; yalnız `git log` ile eski bir günün dosyasına bakmak için eski repoya gitmek gerekir.

## Adımlar

### 0. Hazırlık

- [ ] Organizasyonun planını kontrol edin: **gizli repodan GitHub Pages** için GitHub Team veya Enterprise gerekir.
- [ ] Organizasyonda Actions'a izin verildiğini ve iş akışlarının *Read and write* yetkisi alabildiğini doğrulayın
      (**Organization → Settings → Actions → General**).
- [ ] Mevcut secret değerlerinin (SMTP şifresi, alıcılar, webhook adresi ve anahtarı) elinizde olduğundan emin olun.
- [ ] Taşımayı iki tarama arasında yapın (örn. 12:00–15:00 veya 20:00 sonrası, Türkiye saati).

### 1. Eski repoda taramayı durdurun

İki repo aynı anda tarama yaparsa veri ikiye ayrılır ve **aynı değişiklik için iki e-posta** gider.

1. **Actions → Belediye taraması → ••• → Disable workflow.**
2. Devam eden bir çalıştırma varsa bitmesini bekleyin.

Taramayı durdurduktan **sonra** son hâli alın; aksi hâlde aradaki tarama verisi yeni repoya gelmez.

### 2. Son hâli yeni klasöre alın

Eski repo sayfasında **Code → Download ZIP** ile `main` dalını indirin ve masaüstünde yeni bir klasöre açın
(ör. `belediye-hizmetleri-tarama`). Ya da komutla:

```bash
git clone --depth 1 https://github.com/<eski-hesap>/belediye-hizmetleri-tarama.git eski-kopya
mkdir belediye-hizmetleri-tarama
git -C eski-kopya archive HEAD | tar -x -C belediye-hizmetleri-tarama
```

### 3. Yeni repoya ilk commit olarak gönderin

Organizasyonda **boş** bir repo oluşturun (README, .gitignore veya lisans eklemeden; görünürlük: *Private*). Sonra
klasörün içinde:

```bash
git init -b main
git add .
git commit -m "İlk sürüm"
git remote add origin https://github.com/<kurum>/belediye-hizmetleri-tarama.git
git push -u origin main
```

`git status` çıktısında `.env` veya başka bir gizli dosya görünmediğinden emin olun (`.gitignore` bunları dışlar).

**Verinin eksiksiz geldiğini doğrulayın.**

Eski ve yeni kopyada aynı komutu çalıştırıp çıktıları karşılaştırın; satırlar birebir aynı olmalıdır:

```bash
sha256sum docs/veri/*.json excel/*.xlsm
```

### 4. Yeni repoyu yapılandırın

- [ ] **Settings → Pages:** *Deploy from a branch*, `main`, `/docs`.
- [ ] **Settings → Actions → General → Workflow permissions:** *Read and write permissions*.
- [ ] **Settings → Secrets and variables → Actions:** secret ve değişkenleri kontrol edin, eksikleri girin
      ([liste](kurulum.md#secret-ve-değişkenler)). `SITE_URL` tanımlıysa yeni adresle güncelleyin:
      `https://<kurum>.github.io/belediye-hizmetleri-tarama/`.
- [ ] **Actions** sekmesinde iş akışlarının etkin olduğunu kontrol edin.

### 5. Deneme taraması

**Actions → Belediye taraması → Run workflow**, *il*: `bursa`. Kontrol edin:

- [ ] Çalıştırma yeşil bitti ve `Tarama: ...` commit'i `main` dalına geldi.
- [ ] Site yeni adreste açılıyor, eski değişiklikler görünüyor.
- [ ] Değişiklik varsa e-posta geldi (yoksa e-posta adımı "değişiklik yok" der; bu normaldir).

Tek il taraması diğer illerin verisine dokunmaz.

### 6. Dış servisleri güncelleyin ("Şimdi tara" kullanılıyorsa)

- [ ] Organizasyon için yeni **fine-grained token** oluşturun (*Resource owner:* `<kurum>`, yalnız bu repo,
      *Actions: Read and write*). Organizasyon token onayı istiyorsa yöneticinin onaylaması gerekir.
- [ ] **Cloudflare Worker:** `GITHUB_TOKEN` (yeni token), `GITHUB_REPO` = `<kurum>/belediye-hizmetleri-tarama`,
      `IZINLI_ADRES` = `https://<kurum>.github.io`.
- [ ] **n8n:** iş akışındaki GitHub adresini (`/repos/<kurum>/belediye-hizmetleri-tarama/...`), izinli kaynağı
      (`https://<kurum>.github.io`) ve token kimlik bilgisini güncelleyin. Repodaki şablonlar:
      `n8n/belediye-tarama.json`, `sunucu/n8n-is-akisi.json`.
- [ ] `docs/ayarlar.json` içindeki `tetikleme_url` değişmediyse dokunmayın.
- [ ] Sunucu kurulumu varsa sunucudaki `origin` adresini güncelleyin:
      `git remote set-url origin https://github.com/<kurum>/belediye-hizmetleri-tarama.git`

### 7. Eski repoyu kapatın

- [ ] Eski repodaki Actions çalıştırma kayıtlarında e-posta alıcı adresleri yazılı olabilir (bu sürümden önce
      kayda yazılıyordu). Arşivlemeden önce **Actions → çalıştırma → ••• → Delete all logs** ile silin.
- [ ] Yeni repoda en az bir **zamanlanmış** taramanın başarıyla bittiğini görün.
- [ ] Eski repoyu silmek yerine **arşivleyin** (*Settings → General → Archive this repository*); commit geçmişinin
      tek yedeği odur.
- [ ] Yerel kopyaların adresini güncelleyin:

  ```bash
  git remote set-url origin https://github.com/<kurum>/belediye-hizmetleri-tarama.git
  ```

## Repo adına bağlı yerler

Kod repo adını çalışma anında GitHub Actions'tan (`GITHUB_REPOSITORY`) alır; e-postadaki site bağlantısı ve
tarayıcının kimlik bilgisi kendiliğinden güncellenir. Elle güncellenmesi gerekenler yalnızca dış servis
ayarlarıdır:

| Dosya / yer | Değer |
|---|---|
| Cloudflare Worker değişkenleri (`tetikleyici/cloudflare-worker.js` başındaki açıklama) | `GITHUB_REPO`, `IZINLI_ADRES` |
| `n8n/belediye-tarama.json` | `allowedOrigins`, GitHub API adresi |
| `SITE_URL` değişkeni (tanımlıysa) | Yeni Pages adresi |
