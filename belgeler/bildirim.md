# E-posta bildirimi

Taramada değişiklik bulunursa e-posta gönderilir; Excel güncellendiyse dosya ekte olur. İki yol vardır, ikisi
birlikte de kurulabilir.

## GitHub'dan (SMTP)

**Settings → Secrets and variables → Actions** altında `BILDIRIM_EPOSTA`, `SMTP_KULLANICI` ve `SMTP_SIFRE`
secret'larını girin. İsteğe bağlı değişkenler: `BILDIRIM_FILTRE`, `SMTP_SUNUCU`, `SMTP_PORT`, `SITE_URL`.
Tam liste: [kurulum.md](kurulum.md#secret-ve-değişkenler).

Gmail kullanılıyorsa hesapta iki adımlı doğrulama açık olmalı ve **uygulama şifresi** oluşturulmalıdır.

## n8n üzerinden

`WEBHOOK_URL` ve `WEBHOOK_ANAHTAR` secret'larını girin; kurulum adımları [n8n/README.md](../n8n/README.md).

## İkisi birlikte kuruluysa

Önce n8n denenir. n8n e-postayı gönderdiyse GitHub tekrar göndermez; n8n'e ulaşılamazsa e-posta GitHub'dan gider.

## Filtreleme

`BILDIRIM_FILTRE` il adı, belediye adı veya belediye kodu (slug) içerebilir; virgülle ayrılır.
Örn. `Bursa, Ankara, Kadıköy Belediyesi`. Boş bırakılırsa tüm değişiklikler bildirilir.

## Tekrar gönderimi önleme

E-posta adımı, veriler repoya kaydedildikten **sonra** çalışır. Böylece kayıt başarısız olursa e-posta gitmez ve
aynı değişiklik bir sonraki taramada ikinci kez bildirilmez.
