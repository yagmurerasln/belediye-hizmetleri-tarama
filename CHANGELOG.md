# Değişiklik günlüğü

Biçim [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) esas alınarak tutulur.
Tarama verisi güncellemeleri (`Tarama: ...` commit'leri) bu günlüğe yazılmaz.

## [Yayınlanmamış]

### Eklendi
- e-Belediye taraması (`python -m tarayici.ebelediye`, `e-Belediye taraması` iş akışı): belediyelerin kendi
  e-Belediye portalları bulunur, hizmetleri okunur ve değişiklikler `docs/veri/ebelediye/` altına kaydedilir.
  Ayrıntılar: `belgeler/ebelediye.md`.
- Sitede **e-Devlet / e-Belediye** kaynak seçimi: tüm sorgulama ekranları seçili kaynağın verisiyle çalışır.
  e-Belediye'de belediye listesinde portal yazılımı süzgeci ve hizmetleri okunamayan belediyeler tablosu var.
- e-Devlet taraması belediyenin internet sitesi adresini (`web`) de kaydediyor.
- Organizasyona taşıma rehberi (`belgeler/tasima.md`).
- `pyproject.toml`, `Makefile`, `.editorconfig`, `.gitattributes`.
- `ruff` kod denetimi ve Testler iş akışında ayrı denetim adımı.
- Issue ve pull request şablonları, Dependabot yapılandırması.
- `CONTRIBUTING.md`, `SECURITY.md`.
- Karşılaştır sayfasına "Tüm belediyelerle" seçeneği: ana belediyede olmayıp diğer belediyelerde bulunan
  hizmetleri, sunan belediye sayısı ve oranıyla listeler; tüm / aynı türdeki / aynı ildeki belediyelerle
  sınırlanabilir, Excel'e aktarılabilir.

### Değişti
- e-Belediye ayrıştırıcısı (sürüm 2): kurumsal site sayfalarında menü/haber/duyuru okunmuyor, ayrı portal
  sunucusuna geçiliyor; ilan, tarih, birim adı ve kart açıklamaları hizmet sayılmıyor; giriş sayfaları tanınıyor;
  okunamayan belediyeler için denenen adresler kaydediliyor. Adresteki "…ve-hizmet-…" gibi parçaların
  "e-hizmet" sanılması düzeltildi. İlk taramada bu sürümle durum sıfırdan kurulur.
- Belde belediyeleri artık varsayılan olarak taranıyor ve sitede "Belde" türüyle listeleniyor; böylece
  karşılaştırmalardaki "kaç belediyede var" sayıları beldeleri de kapsıyor. Eski davranış için `--belde-haric`.
  `adresler.json` dosyasına `belde_belediyeleri` grubu eklendi.
- README sadeleştirildi; ayrıntılar `belgeler/` klasörüne taşındı (`PLAN.md` → `belgeler/yol-haritasi.md`).
- Tarayıcının kimlik bilgisindeki repo adresi sabit yazılmak yerine `GITHUB_REPOSITORY` değişkeninden alınıyor.
- Teşhis iş akışı, `tarayici/` değişen tüm geliştirme dallarında (varsayılan dal hariç) çalışıyor.
- `make tara` yerel deneme sonuçlarını `docs/veri/` yerine `.yerel-veri/` klasörüne yazıyor.

### Düzeltildi
- Excel testleri canlı veriye bağımlıydı; gerçek taramada değişen hücreler testleri bozuyordu. Testler artık
  dosyanın kopyasını bilinen bir başlangıç durumuna getirerek çalışıyor.

## [1.0.0] - 2026-11-20

### Eklendi
- e-Devlet tarayıcısı: il, belediye ve hizmet listesi, tekrar deneme, nazik hız sınırı.
- Fark hesabı: hizmet eklendi / kaldırıldı / adı değişti, belediye eklendi / çıkarıldı.
- Hata koruması: okunamayan sayfada önceki durumu koruma, toplu erişim hatasında veriyi değiştirmeme.
- Belde ayıklama (81 il, 973 ilçe).
- GitHub Actions: günde iki tarama ve yedek denemeler, testler, teşhis.
- Site: son değişiklikler, belediyeler, hizmetler, karşılaştırma (CSV dışa aktarma), taramalar, istatistik.
- E-posta bildirimi (SMTP) ve isteğe bağlı n8n webhook bildirimi.
- Excel çalışmasının biçimi bozulmadan otomatik güncellenmesi ve e-postaya eklenmesi.
- Sitede "Şimdi tara" butonu (n8n veya Cloudflare Worker, 30 dk koruma).
- Docker ile kendi sunucunda çalıştırma.
