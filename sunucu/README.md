# Kendi sunucunuza taşıma (GitHub'sız)

Bu klasör, sistemi sürekli açık bir sunucuda **GitHub olmadan** çalıştırmak için gereken her şeyi içerir.
Sunucuda iki program çalışır:

```
┌──────────────── Sunucu (Docker) ────────────────┐
│  tarama servisi  (port 8080)                    │
│   • siteyi yayınlar        http://SUNUCU:8080   │
│   • "Şimdi tara" butonu    → taramayı başlatır  │
│   • tarama → Excel → bildirim                   │
│   • veri, Excel ve yedekler: sunucu/veri/       │
│                     ▲            │ değişiklik   │
│        her gün 06:17│            ▼ (e-posta)    │
│  n8n  (port 5678)                               │
│   • zamanlayıcı                                 │
│   • e-postayı SMTP ile gönderir (Excel ekli)    │
└─────────────────────────────────────────────────┘
```

- **GitHub token'ı, secret, pull request gerekmez.** n8n'i internete açmak da gerekmez; servis ile n8n sunucunun
  içinde konuşur.
- Tarama, Excel güncelleme ve e-posta GitHub'dakiyle **aynı kodla** çalışır.
- Tarama başarısız olursa "Belediye taraması başarısız" konulu e-posta gelir.
- Her taramadan önce veri ve Excel'in yedeği alınır (`sunucu/veri/yedek/`, son 60 yedek).

## Gerekenler

- Docker ve Docker Compose (Linux sunucu ya da Docker kurulu Windows Server)
- Sunucudan `www.turkiye.gov.tr` adresine çıkış izni (tarama için) ve SMTP sunucusuna erişim (e-posta için)

Docker yoksa en alttaki "Docker olmadan" bölümüne bakın.

## Kurulum

**1. Kodu ve güncel veriyi alın.** Taşıma günü yapın; böylece GitHub'daki son tarama verisi ve Excel dosyası
gelir, farklar kaldığı yerden devam eder.

```bash
git clone https://github.com/yagmurerasln/belediye-hizmetleri-tarama.git
cd belediye-hizmetleri-tarama/sunucu
cp .env.ornek .env
```

**2. `.env` dosyasını düzenleyin.** En az şu ikisi:

| Ayar | Değer |
|---|---|
| `WEBHOOK_ANAHTAR` | Uzun, rastgele bir parola (örn. `openssl rand -hex 24` çıktısı). 4. adımda n8n'e de girilecek. |
| `SITE_URL` | Sitenin açılacağı adres, örn. `http://10.0.0.5:8080/` veya Cloudflare ile `https://tarama.alanadiniz.com/`. E-postadaki linkler bu adrese gider. |

**3. Başlatın.**

```bash
docker compose up -d --build
```

İlk açılışta repodaki veri (`docs/veri`) ve Excel (`excel/e-devlet-calismasi.xlsm`) `sunucu/veri/` klasörüne
kopyalanır. Site hemen `http://SUNUCU:8080` adresinde açılır.

**4. n8n'i ayarlayın.** `http://SUNUCU:5678` adresine girin, ilk açılışta yönetici hesabı oluşturun.

1. Sağ üst **⋯ → Import from File** → bu klasördeki `n8n-is-akisi.json`.
   (Komut satırından: `docker compose exec n8n n8n import:workflow --input=/is-akisi/belediye-sunucu.json`)
2. Düğümleri ayarlayın:

   | Düğüm | Ayar |
   |---|---|
   | **Bildirim (tarama servisinden)** | *Credential → Create new* (Header Auth): Name `X-Bildirim-Anahtar`, Value = `.env`'deki `WEBHOOK_ANAHTAR` |
   | **Ayarlar** | `alicilar`: e-postanın gideceği adresler (virgülle). `gonderen`: SMTP hesabının adresi |
   | **E-posta** ve **E-posta (Excel ekli)** | *Credential → Create new* (SMTP). Gmail: User = Gmail adresi, Password = uygulama şifresi, Host `smtp.gmail.com`, Port `465`, SSL/TLS açık. Kurum e-posta sunucusu da olur. İkinci düğümde aynı kimliği seçin. |

3. Sağ üstten iş akışını **Publish / Active** yapın.

**5. GitHub'daki taramayı kapatın.** İki sistem aynı anda taramasın: GitHub → **Actions → Belediye taraması →
⋯ → Disable workflow**. İsterseniz **Settings → Pages**'ten GitHub sitesini de kapatın.

## Deneme

- **Site ve buton:** `http://SUNUCU:8080` → **Şimdi tara**. Son 30 dakikada tarama yapıldıysa "bekleyin" der.
  Tarama 15–25 dakika sürer; durum: `http://SUNUCU:8080/api/durum`.
- **E-posta:** Sunucuda (parolayı kendi değerinizle değiştirin):
  ```bash
  curl -X POST http://localhost:5678/webhook/belediye-bildirim \
    -H "X-Bildirim-Anahtar: PAROLA" -H "Content-Type: application/json" \
    -d '{"konu":"Deneme","metin":"Deneme e-postası","html":"<b>Deneme</b>","excel":null}'
  ```
- **Kayıtlar:** `docker compose logs -f tarama` (taramanın tüm çıktısı), n8n → *Executions*.

## Excel dosyası

Güncel dosya: `sunucu/veri/excel/e-devlet-calismasi.xlsm`. Her değişiklikte e-postaya da eklenir.

- Elle düzenlemek için dosyayı açıp kaydedin; sonraki taramalar sizin sürümünüzün üzerine yazar.
  Tarama sürerken (sabah 06:17'den sonraki ~20 dakika) dosyayı açık tutmayın.
- Dosyanın ağdaki ortak bir klasörde durmasını isterseniz `docker-compose.yml`'de `tarama` servisine şu satırı
  ekleyin: `- /ortak/klasor/yolu:/veri/excel` (ilk açılışta dosya oraya kopyalanır).

## Dışarıdan erişim (isteğe bağlı)

Site sadece kurum ağında kullanılacaksa bir şey yapmanıza gerek yok. İnternetten açılması için
**Cloudflare Tunnel**:

1. Cloudflare → **Zero Trust → Networks → Tunnels → Create a tunnel** → token'ı `.env`'de
   `CLOUDFLARE_TUNNEL_TOKEN` satırına yazın.
2. Tünelde **Public hostname**: örn. `tarama.alanadiniz.com` → Service `http://tarama:8080`.
   n8n'i dışarı açmanız gerekmez.
3. `docker compose --profile cloudflare up -d` ile başlatın, `.env`'deki `SITE_URL`'yi bu adres yapın.

## Güncelleme ve bakım

```bash
git pull
docker compose up -d --build     # veri, Excel ve n8n ayarları korunur
```

- Veri, Excel ve yedekler `sunucu/veri/` klasöründe; n8n ayarları `n8n_verisi` Docker biriminde.
  Sunucu yedeğine bu ikisini dahil edin.
- Bir yedeğe dönmek için: `docker compose stop tarama`, `sunucu/veri/yedek/yedek-....zip` içindeki
  `veri/*.json` dosyalarını `sunucu/veri/site-verisi/`'ne, Excel'i `sunucu/veri/excel/`'e çıkarın,
  `docker compose start tarama`.

## Docker olmadan

Python 3.12 ve n8n'i sunucuya ayrı ayrı kurun.

```bash
pip install -r requirements.txt
# Ortam değişkenleri (Windows'ta: set AD=deger)
export VERI_DIZINI=/srv/belediye/veri EXCEL_DOSYA=/srv/belediye/excel/e-devlet-calismasi.xlsm \
       YEDEK_DIZINI=/srv/belediye/yedek SITE_URL=http://SUNUCU:8080/ \
       WEBHOOK_URL=http://localhost:5678/webhook/belediye-bildirim WEBHOOK_ANAHTAR=PAROLA
python -m tarayici.servis
```

- n8n iş akışındaki **Taramayı başlat** düğümünün adresini `http://localhost:8080/api/tara?tur=gunluk` yapın.
- Servisin sunucu açılınca kendiliğinden başlaması için Linux'ta systemd, Windows'ta NSSM kullanılabilir
  (`nssm install BelediyeTarama` → Path: `python.exe`, Arguments: `-m tarayici.servis`, Startup directory: repo klasörü,
  ortam değişkenleri *Environment* sekmesinde).
- n8n ayrı kurulumda IPv6 kapalıysa `N8N_LISTEN_ADDRESS=0.0.0.0` ortam değişkeniyle başlatın.
