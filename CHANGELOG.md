# Değişiklik günlüğü

Biçim [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) esas alınarak tutulur.
Tarama verisi güncellemeleri (`Tarama: ...` commit'leri) bu günlüğe yazılmaz.

## [Yayınlanmamış]

### Eklendi
- "Kimlik Doğrulama Hizmetleri" ve "Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler" başlıkları altındaki
  hizmetler sitede ayrı renkte gösteriliyor (belediye sayfası, Hizmetler, Karşılaştır ve bunların Excel'leri).
  Tarayıcı bu hizmetlere `grup` alanını (`kimlik`, `kurum`) yazıyor; kuruma ait sitelerdeki hizmetler (örn. CİMER'e
  giden Bilgi Edinme) artık atlanmıyor. Ayrıntılar: `belgeler/veri.md`.
- Teşhis aracı hizmet listesinin başlık yapısını da yazdırıyor.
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

### Düzeltildi
- e-Belediye taraması yanlış adresleri portal sayıyordu (haber sayfaları, "Evlendirme Hizmetleri" gibi genel
  sayfalar, sitenin ana sayfası, `belediye.gov.tr`, `aski.gov.tr`, aynı adlı başka ildeki belediyenin portalı).
  Artık otomatik bulunan her adres doğrulanıyor: portala benzemeli, alan adı belediyenin olmalı, aynı adlı başka
  belediye varsa il adı geçmeli; aynı portal iki belediyede bulunursa hiçbirine yazılmıyor.
- Belediye sitesinin içindeki e-Belediye sayfalarında üst menü, alt bilgi ve yan sütun okunmuyor; tarih/yıl içeren
  haber ve ilan başlıkları hizmet sayılmıyor.
- `ebelediye.<ad>.bel.tr` tahmini, adres "zaten denendi" sayıldığı için hiç kullanılmıyordu.
- e-Devlet'teki e-Belediye hizmeti kimlik doğrulama sayfasına düşünce bu sayfa portal aranmadan atlanıyor; portal
  alt alan adı tahminine `e-islem.`, `eislem.`, `onlineislem.`, `e-hizmet.`, `ebys.` önekleri eklendi.
- Hizmet adlarındaki "↗ (yeni sekmede açılır)" ve sondaki sayaç sayıları ("Nikâh Hizmetleri 2") temizleniyor.
- Yıldırım, Nilüfer ve Bursa Yenişehir portalları `ebelediye_adresleri.json`'a eklendi.
- Portal adresi her belediyede farklı olabildiği için portal artık içerikten tanınıyor (`portal_puani`): sitedeki
  bütün alt alan adı linkleri, menü sayfaları ve sertifika kayıtlarındaki (crt.sh) alt alan adları adres biçimine
  bakılmadan puanlanıyor. crt.sh yanıtları `docs/veri/ebelediye/alt_alanlar.json`'da 30 gün saklanıyor;
  `--sertifika-sinir` ile bir taramadaki sorgu sayısı sınırlanıyor.
- e-Belediye ayrıştırıcı sürümü 2: önceki (yanlış adresli) veri ilk taramada baştan kuruluyor, sahte değişiklik
  olayı üretilmiyor.

### Değişti
- e-Belediye ayrıştırıcısı (sürüm 3) portaldaki hizmet listelerini/ızgaralarını tanıyor: listedeki tüm hizmetler
  alınıyor, adı kelime listesinde olmasa da (ör. İnegöl'de 39 yerine ızgaradaki 48 hizmet ve menüdeki diğerleri).
  "Eğitim Yardımı" gibi adlar artık "Yardım" sayfası sanılıp atılmıyor; simge yazıları ("chevron_right") ve sıra
  numaraları hizmet adından temizleniyor. Sürüm değiştiği için bir sonraki e-Belediye taramasında veri yeni
  kurallarla baştan kurulur (sahte "eklendi" bildirimi gitmez; e-Belediye değişiklik geçmişi sıfırlanır).
- Hizmet sayısı e-Devlet'teki gibi hesaplanıyor: yukarıdaki iki başlığın altındaki hizmetler +1 eklemiyor, her
  başlık toplamda 1 sayılıyor (site, Excel çalışması, tarama özeti ve bildirimler).
- Kuruma ait sitelerdeki hizmetler bir belediyede ilk okunduklarında zaten var olan hizmetler olarak sessizce
  kaydedilir: sitede ayrı renkte görünür, "eklendi" bildirimi ve e-posta gitmez (belediye kaydına `kurum_okundu`
  yazılır). Sonra eklenen ya da kaldırılan kuruma ait hizmetler bildirilir; bu değişiklikler sitede ve e-postada ayrı
  renkte gösterilir. Aynı taramadaki diğer gerçek değişiklikler her zamanki gibi bildirilir. Excel çalışmasında bu
  hizmetlere X konmaz, satır eklenmez, not ve kayıt düşülmez; yalnız belediyenin hücresi yeşile boyanır.
- Excel çalışmasındaki hizmet sayıları her güncellemede yalnız değişiklik olan belediyeler için değil, tüm
  belediyeler için taramadaki duruma eşitleniyor. Çalışmadaki 89 sayı hücresi yeni kurala göre güncellendi.
- e-Belediye taraması yalnız e-Devlet'teki belediyeleri değil, `ilceler.json`'daki tüm il ve ilçe belediyelerini
  tarıyor (ör. e-Devlet'te olmayan Diyarbakır Yenişehir). `ebelediye_adresleri.json` artık belediyenin sitesini
  (`site`) ve e-Devlet'te olmayan belde belediyelerini (`ad`, `il`) de alabiliyor.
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
