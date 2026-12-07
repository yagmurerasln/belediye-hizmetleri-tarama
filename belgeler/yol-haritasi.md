# Yol haritası

Amaç: Türkiye'deki il ve ilçe belediyelerinin e-Devlet hizmetlerini düzenli tarayıp
**hangi belediye, hangi hizmeti, ne zaman ekledi / kaldırdı** sorusunu cevaplamak ve
belediyeleri birbiriyle **karşılaştırabilmek**.

## Kararlar

| Konu | Karar |
|---|---|
| Barındırma | **GitHub Pages** (statik site, sunucu yok) |
| Zamanlama | **GitHub Actions**, günde iki tarama (~08:00 ve ~16:30), her biri için 3 saat sonra yedek deneme |
| Veri saklama | Repo içinde `docs/veri/*.json` (git geçmişi = ek yedek) |
| Tarayıcı | Python 3.12 + httpx + selectolax |
| Arayüz | Saf HTML/CSS/JS, derleme adımı yok |
| Bildirim | E-posta (Gmail SMTP). İsteğe bağlı n8n webhook |
| n8n | Gerekli değil |
| Kapsam | İl, ilçe ve belde belediyeleri. İlk sürümde beldeler hariç tutulmuştu; karşılaştırmalardaki "kaç belediyede var" sayıları eksik kalmasın diye Aralık 2026'da eklendi. `--belde-haric` ile eski davranış seçilebilir |
| Başlangıç | İlk tarama başlangıç durumu, farklar sonraki taramalardan itibaren |
| Tasarım | turkiye.gov.tr renk ve düzeni (lacivert, kırmızı vurgu, beyaz kartlar). Resmî logo ve marka kullanılmaz |

## Yapılanlar (1. sürüm)

- [x] e-Devlet tarayıcısı: il, belediye ve hizmet listesi, tekrar deneme, nazik hız sınırı
- [x] Fark hesabı: hizmet eklendi, kaldırıldı ve adı değişti; belediye eklendi ve çıkarıldı
- [x] Hata koruması: okunamayan veya boş gelen sayfada önceki durumu koruma, toplu engellemede veriyi değiştirmeme
- [x] Belde ayıklama (81 il, 973 ilçe referans listesi)
- [x] GitHub Actions: günde iki tarama, yedek denemeler ve testler
- [x] Arayüz: son değişiklikler, belediyeler, belediye detayı, hizmetler, hizmet detayı, taramalar
- [x] **Karşılaştır**: ana belediye ve istenen kadar belediye, ✓/– matrisi, "bizde olmayanlar",
      "sadece bizde olanlar", Türkiye geneli yaygınlık oranı (özgün hizmetler), CSV (Excel) dışa aktarma
- [x] Belediye detayında "burada olmayan yaygın hizmetler" önerisi
- [x] E-posta bildirimi (Gmail/SMTP), il veya belediye filtresi
- [x] İsteğe bağlı webhook (n8n vb.) bildirimi
- [x] Excel çalışmasının (xlsm) biçimi bozulmadan otomatik güncellenmesi ve e-postaya eklenmesi
- [x] Sitede "Şimdi tara" butonu (n8n veya Cloudflare Worker üzerinden, 30 dk koruma)

## Sonraki adımlar

- [ ] İlk gerçek taramadan sonra e-Devlet sayfa yapısını doğrulamak ve gerekirse ayrıştırıcıyı ayarlamak
- [ ] Renk kodlarını turkiye.gov.tr'den birebir almak (`docs/stil.css` başındaki değişkenler)
- [ ] Hizmetleri kategorilere ayırmak (vergi, imar, sosyal, …)
- [ ] Seçili belediyelerin kendi sitelerindeki e-belediye hizmetlerini taramak (belediye başına ayar)
- [ ] Zaman içinde hizmet sayısı grafiği (belediye ve hizmet bazında)
- [ ] Araştırma Excel'i elde edilince içe aktarmak
