# Organizasyona taşıma

Bu rehber, repoyu kişisel hesaptan bir organizasyona (veya başka bir hesaba) **veri kaybı olmadan** ve tarama /
e-posta akışı kesintiye uğramadan taşımak içindir. Aşağıda `<kurum>` organizasyonun GitHub adıdır.

## Neler taşınır, neler taşınmaz?

| Öğe | Nerede | Taşıma ile gelir mi? |
|---|---|---|
| Kod, iş akışları, belgeler | Repo | Evet |
| Tarama verisi (`docs/veri/*.json`) | Repo | Evet |
| Excel çalışması (`excel/*.xlsm`) | Repo | Evet |
| Tarama geçmişi (her tarama bir commit) | Git geçmişi | Evet (tüm geçmiş taşınmalı, aşağıya bakın) |
| Actions **secrets** ve **variables** | Repo ayarları | **Kontrol edin**; eksikse yeniden girin (değerler okunamaz, elinizde olmalı) |
| GitHub Pages ayarı | Repo ayarları | Yeniden yapılandırılır; **site adresi değişir** |
| Workflow permissions | Repo / org ayarları | Yeniden ayarlanır |
| Fine-grained token ("Şimdi tara") | Kişisel hesap | Hayır; organizasyon için yeni token gerekir |
| Cloudflare Worker / n8n ayarları | Dış servis | Hayır; repo adı ve site adresi elle güncellenir |
| Issue, PR, Actions çalıştırma geçmişi | GitHub | Yalnızca **Yöntem A (Transfer)** ile |

## Yöntem seçimi

- **Yöntem A — Transfer (önerilen):** Repo olduğu gibi organizasyona geçer; geçmiş, issue'lar, PR'lar ve Actions
  geçmişi korunur, eski adresler yeni adrese yönlendirilir. Organizasyonda repo oluşturma yetkiniz olmalıdır.
- **Yöntem B — Yeni repo + ayna (mirror) push:** Organizasyonda boş bir repo açılır ve tüm dallar, etiketler ve
  geçmiş oraya kopyalanır. Eski repo olduğu gibi kalır. Issue / PR geçmişi taşınmaz.

Her iki yöntemde de **tüm git geçmişi** taşınır. Geçmişi kesip yalnızca son durumu kopyalamayın: her taramanın
commit'i, verinin geriye dönük tek yedeğidir.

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
3. Son tarama commit'ini not edin:

   ```bash
   git ls-remote https://github.com/<eski-hesap>/belediye-hizmetleri-tarama.git refs/heads/main
   ```

### 2a. Yöntem A — Transfer

**Settings → General → Danger Zone → Transfer ownership** → organizasyonu seçin.

### 2b. Yöntem B — Ayna push

Organizasyonda **boş** bir repo oluşturun (README, .gitignore veya lisans eklemeden; görünürlük: *Private*). Sonra:

```bash
git clone --mirror https://github.com/<eski-hesap>/belediye-hizmetleri-tarama.git
cd belediye-hizmetleri-tarama.git
git push --mirror https://github.com/<kurum>/belediye-hizmetleri-tarama.git
```

### 3. Verinin eksiksiz geldiğini doğrulayın

```bash
git ls-remote https://github.com/<kurum>/belediye-hizmetleri-tarama.git refs/heads/main
```

Çıkan commit kimliği 1. adımda not ettiğinizle **aynı** olmalıdır. Aynı kimlik, tüm dosyaların ve geçmişin birebir
aynı olduğu anlamına gelir. Ek kontrol için:

```bash
git clone https://github.com/<kurum>/belediye-hizmetleri-tarama.git yeni && cd yeni
git log --oneline | wc -l                                  # commit sayısı eski repo ile aynı olmalı
sha256sum docs/veri/*.json excel/*.xlsm                    # eski repodaki çıktı ile karşılaştırın
```

### 4. Yeni repoyu yapılandırın

- [ ] **Settings → Pages:** *Deploy from a branch*, `main`, `/docs`.
- [ ] **Settings → Actions → General → Workflow permissions:** *Read and write permissions*.
- [ ] **Settings → Secrets and variables → Actions:** secret ve değişkenleri kontrol edin, eksikleri girin
      ([liste](kurulum.md#secret-ve-değişkenler)). `SITE_URL` tanımlıysa yeni adresle güncelleyin:
      `https://<kurum>.github.io/belediye-hizmetleri-tarama/`.
- [ ] **Actions** sekmesinde iş akışları devre dışıysa etkinleştirin (*I understand my workflows, go ahead and
      enable them* / *Enable workflow*).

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

- [ ] Eski Actions çalıştırmalarının kayıtlarında e-posta alıcı adresleri yazılı olabilir (bu sürümden önce
      kayda yazılıyordu). Transfer ile kayıtlar da taşınır; gerekmiyorsa **Actions → çalıştırma → ••• →
      Delete all logs** ile silin.
- [ ] Yeni repoda en az bir **zamanlanmış** taramanın başarıyla bittiğini görün.
- [ ] Eski repoyu silmek yerine **arşivleyin** (*Settings → General → Archive this repository*) ve bir süre
      yedek olarak saklayın. (Yöntem A'da eski repo zaten yoktur.)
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
