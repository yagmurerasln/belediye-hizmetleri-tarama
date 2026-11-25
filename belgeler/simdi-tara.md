# Siteden tarama başlatma ("Şimdi tara" butonu)

Günlük tarama otomatik çalışır. Ara bir zamanda tarama yapmak için iki yol vardır.

## A) GitHub'dan (repo erişimi olanlar için)

**Actions → Belediye taraması** sayfasında sağdaki **Run workflow** düğmesi. Düğme, sol menüden
"Belediye taraması" seçilince görünür.

## B) Sitedeki "Şimdi tara" butonu (GitHub hesabı gerekmez)

Repo gizli olduğu ve GitHub token'ı sitede açıkça duramayacağı için araya token'ı saklayan küçük bir aracı konur.
Site butonu aracıya istek atar, aracı da GitHub API'si ile taramayı başlatır. Son 30 dakika içinde tarama
yapıldıysa yeni tarama başlatılmaz; bu yüzden adres başkasının eline geçse bile kötüye kullanılamaz.

1. **Token oluşturun:** GitHub → Settings → Developer settings → **Fine-grained tokens** → Generate new token
   - *Resource owner:* repoyu barındıran hesap veya organizasyon
     (organizasyonlarda token, yönetici onayı gerektirebilir)
   - *Repository access:* Only select repositories → `belediye-hizmetleri-tarama`
   - *Permissions → Repository →* **Actions: Read and write** (başka yetki gerekmez)
2. **Aracıyı kurun (ikisinden biri):**
   - **n8n** (Cloudflare Tunnel vb. ile internete açık olmalı): hazır iş akışı ve adımlar
     [n8n/README.md](../n8n/README.md). Aynı iş akışı değişiklik e-postalarını da gönderir.
   - **Cloudflare Worker** (ücretsiz, n8n internete açık değilse): `tetikleyici/cloudflare-worker.js` dosyasının
     içeriğini yeni bir Worker'a yapıştırın ve dosyanın başında yazan üç değişkeni ekleyin. Worker adresini kopyalayın.
3. **Adresi siteye yazın:** `docs/ayarlar.json` dosyasında `"tetikleme_url": "<kopyaladığınız adres>"`.
   Kaydedince başlıkta **Şimdi tara** butonu görünür. Tarama bitince sayfada "Sayfayı yenile" uyarısı çıkar.
