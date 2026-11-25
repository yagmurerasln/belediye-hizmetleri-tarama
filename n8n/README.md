# n8n ile "Şimdi tara" butonu ve e-posta

`belediye-tarama.json`, n8n'e içe aktarılacak tek bir iş akışıdır. İçinde iki bölüm var:

| Bölüm | Ne yapar |
|---|---|
| **Şimdi tara** | Sitedeki butona basılınca GitHub'da taramayı başlatır. GitHub token'ı n8n'de saklanır, sitede görünmez. |
| **Bildirim** | Tarama değişiklik bulunca GitHub, e-postanın hazır hâlini (konu, metin, HTML ve güncellendiyse Excel dosyası) buraya gönderir; n8n e-postayı kendi SMTP hesabınızla yollar. |

GitHub'daki SMTP ayarlarını silmenize gerek yok, **yedek** olarak kalır: n8n e-postayı gönderdiyse GitHub
ikinci kez göndermez; n8n kapalıysa ya da hata verirse e-posta GitHub'dan gider. Tarama ve Excel güncellemesi
GitHub'da çalışmaya devam eder; n8n kapalı olsa bile veri kaybolmaz.

## 1. n8n'i internete açın (Cloudflare Tunnel)

GitHub ve site n8n'e internetten ulaşmalı. Cloudflare'de bir alan adınız varsa:

1. Cloudflare → **Zero Trust → Networks → Tunnels → Create a tunnel** (Cloudflared). Gösterilen komutla
   n8n'in çalıştığı bilgisayara `cloudflared` kurun.
2. **Public hostname** ekleyin: örn. `n8n.alanadiniz.com` → Service `http://localhost:5678`.
3. n8n'i şu ortam değişkeniyle başlatın, yoksa n8n webhook adreslerini `localhost` olarak gösterir:
   ```
   WEBHOOK_URL=https://n8n.alanadiniz.com/
   ```

> `cloudflared tunnel --url http://localhost:5678` ile açılan hızlı tünelin adresi her yeniden başlatmada
> değişir. Denemek için uygundur, kalıcı kullanım için yukarıdaki adlandırılmış tüneli kullanın.

## 2. İş akışını içe aktarın

n8n → sağ üst **⋯ → Import from File** → `belediye-tarama.json`.

Sonra şu düğümleri açıp ayarlayın:

| Düğüm | Ayar |
|---|---|
| **GitHub: taramayı başlat** | *Credential* → **Create new** (Header Auth): Name `Authorization`, Value `Bearer github_pat_...` (token oluşturma: [`belgeler/simdi-tara.md`](../belgeler/simdi-tara.md)) |
| **Bildirim (GitHub'dan)** | *Credential* → **Create new** (Header Auth): Name `X-Bildirim-Anahtar`, Value: kendi uydurduğunuz uzun bir parola (örn. `k8Fz...`). Aynı parolayı 3. adımda GitHub'a da yazacaksınız. |
| **Ayarlar** | `alicilar`: e-postanın gideceği adresler (virgülle). `gonderen`: SMTP hesabınızın adresi. |
| **E-posta** ve **E-posta (Excel ekli)** | *Credential* → **Create new** (SMTP). Gmail için: User = Gmail adresi, Password = uygulama şifresi, Host `smtp.gmail.com`, Port `465`, SSL/TLS açık. İkinci düğümde aynı kimliği seçin. |

Site adresi farklıysa (örn. siteyi Cloudflare Pages'e taşıdıysanız) **Şimdi tara (site butonu)** düğümünde
*Options → Allowed Origins (CORS)* değerini sitenin adresiyle değiştirin.

En son sağ üstten iş akışını **Active** yapın.

## 3. Adresleri yazın

İki webhook düğümünü açıp **Production URL**'yi kopyalayın:

- **Şimdi tara** adresi (`https://n8n.alanadiniz.com/webhook/belediye-tara`) →
  repodaki `docs/ayarlar.json`: `{"tetikleme_url": "https://n8n.alanadiniz.com/webhook/belediye-tara"}`.
  Kaydedince sitede **Şimdi tara** butonu görünür.
- **Bildirim** adresi (`https://n8n.alanadiniz.com/webhook/belediye-bildirim`) →
  GitHub → **Settings → Secrets and variables → Actions → New repository secret**:
  - `WEBHOOK_URL` = bildirim adresi
  - `WEBHOOK_ANAHTAR` = 2. adımda uydurduğunuz parola

## Deneme

- **Buton:** Sitede *Şimdi tara*'ya basın. GitHub → Actions'ta yeni bir "Belediye taraması" başlamalı.
  Son 30 dakikada tarama yapıldıysa tarama başlar ama hemen "atlandı" diye biter (art arda tetiklemeye karşı koruma).
- **E-posta:** Terminalden (parolayı ve adresi kendi değerlerinizle değiştirin):
  ```bash
  curl -X POST https://n8n.alanadiniz.com/webhook/belediye-bildirim \
    -H "X-Bildirim-Anahtar: PAROLA" -H "Content-Type: application/json" \
    -d '{"konu":"Deneme","metin":"Deneme e-postası","html":"<b>Deneme</b> e-postası","excel":null}'
  ```
  Birkaç saniye içinde alıcılara "Deneme" konulu e-posta gelmeli. Parola yanlışsa n8n `403` döner.

## Sorun olursa

- **Buton "Tarama başlatılamadı (HTTP 502)" diyor:** GitHub token'ı yanlış ya da yetkisi eksik. n8n →
  *Executions* sekmesinde hatayı görürsünüz.
- **Buton hiç cevap vermiyor / CORS hatası:** Allowed Origins değeri sitenin adresiyle aynı olmalı
  (sonunda `/` olmadan).
- **E-posta gelmedi:** GitHub → Actions → son tarama → *E-posta bildirimi* adımında "webhook bildirimi
  gönderilemedi" yazıyorsa n8n'e ulaşılamamıştır; e-posta bu durumda GitHub'dan (SMTP) gönderilir.
