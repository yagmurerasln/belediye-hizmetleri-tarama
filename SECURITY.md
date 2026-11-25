# Güvenlik

## Açık bildirme

Bir güvenlik açığı (ör. sızmış token, yetkisiz tarama tetikleme, siteden veri sızıntısı) fark ederseniz
**herkese açık issue açmayın.** Repo yöneticilerine doğrudan ulaşın ya da GitHub'ın
**Security → Report a vulnerability** özelliğini kullanın (etkinse).

## Gizli bilgiler

- Tüm gizli değerler (SMTP şifresi, webhook anahtarı, GitHub token'ı) **GitHub Secrets**, Cloudflare Worker gizli
  değişkenleri veya sunucudaki `.env` dosyasında tutulur; repoya yazılmaz.
- "Şimdi tara" için kullanılan fine-grained token yalnızca bu repoya ve yalnızca **Actions: Read and write**
  yetkisiyle oluşturulmalıdır.
- Bir gizli bilginin commit edildiğinden şüpheleniyorsanız önce değeri **iptal edip yenileyin**, sonra geçmişten
  temizleyin. Geçmişten silmek tek başına yeterli değildir.

## Erişim

- Repo gizli (private) tutulmalıdır; `excel/` klasöründeki çalışma dosyası yalnızca repo erişimi olanlara açıktır.
- Site (`docs/`) herkese açık yayınlanır; buraya yalnızca e-Devlet'te zaten açık olan belediye hizmet bilgisi konur.
