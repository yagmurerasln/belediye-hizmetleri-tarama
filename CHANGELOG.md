# Değişiklik günlüğü

Biçim [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) esas alınarak tutulur.
Tarama verisi güncellemeleri (`Tarama: ...` commit'leri) bu günlüğe yazılmaz.

## [Yayınlanmamış]

### Eklendi
- Site: alt bilgiye hazırlayan bilgisi (ad, üniversite, bölüm).
- Site: Hizmetler sayfasına hizmet türü süzgeci (Tüm hizmetler / Normal hizmetler / Kimlik Doğrulama / Kuruma Ait),
  seçeneklerde adetleriyle; Excel'e aktarma süzülmüş listeyi alıyor. e-Belediye'de (ayrı başlık yok) gösterilmiyor.
- e-Belediye: JavaScript ile çizilen ve yazılıma özel okuyucusu olmayan portallar için tarayıcı
  (`python -m tarayici.ebelediye --js`, `make ebelediye-js`). Sayfa başsız Chromium'da (Playwright) çizilip hizmetler
  çizilmiş HTML'den okunuyor. robots.txt kurallarına uyuluyor (`tarayici/robots.py`, RFC 9309): yasak sayfa açılmıyor,
  sayfanın yasak adreslere yaptığı alt istekler engelleniyor, Crawl-delay uygulanıyor; robots.txt okunamayan sunucu
  taranmıyor. İsteğe bağlı bağımlılık: `requirements-js.txt`. Günlük e-Belediye iş akışı Chromium'u kurup `--js` ile
  çalışıyor; kurulum başarısız olursa `--js` olmadan sürüyor. Elle başlatırken **js** kutusuyla kapatılabilir.
  Tek sayfa denemek için: `python -m tarayici.js_tarayici <adres>`. Ayrıntılar: `belgeler/ebelediye.md`.
- Excel: "Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler" de X alıyor (hücre ayrıca açık yeşile boyanıyor)
  ve satırı olmayan kuruma ait hizmet otomatik ekleniyor. Ana sayfada bu hizmetler "Kimlik Doğrulama Hizmetleri"nden
  sonra kendi başlıkları altında; Kimlik Doğrulama hizmetleri de e-Devlet kategorisi sorgulanmadan kendi başlığı
  altına ekleniyor. Çalışma dosyası eşitlendi: 7 yeni satır (Kariyer Ofisi, KEÇMEK, Kent Bilgi Sistemi, e-Belediye
  Hizmetleri, Numarataj Kayıt Formu, İmar Durumu Sorgulama…), 26 X eklendi, mevcut X'lerin hiçbiri silinmedi.
- e-Belediye: menüsü JavaScript ile çizilen dört portal yazılımı için okuyucu (OLGU, Kent Yazılım, Sampaş, Belsoft;
  `tarayici/ebelediye_okuyucular.py`). Daha önce "portal JavaScript ile çalışıyor" diye okunamayan bu portalların
  hizmetleri, portalın menüyü aldığı yerden okunuyor. Ayrıntılar: `belgeler/ebelediye.md#yazılıma-özel-okuyucular`.
- e-Belediye: 40 ilde elle bulunan 168 portal adresi `ebelediye_adresleri.json`'a eklendi.
- Sitede e-Belediye kaynağında belediye sayfasındaki hizmet adı, portaldaki o ekranı yeni sekmede açar; yanındaki
  "diğer belediyeler" bağlantısı hizmeti sunan belediyeleri gösterir. Hizmet sayfasındaki belediye tablosuna
  "Portalda" sütunu eklendi.
- e-Belediye taraması DETSİS belediye listesini kullanıyor (`tarayici/detsis_belediyeler.json`,
  `python -m tarayici.detsis <csv>`): e-Devlet'te ve `ilceler.json`'da olmayan 359 belde belediyesi listeye
  eklendi (1050 → 1408 belediye) ve portal, DETSİS'teki resmi internet sitesinden de aranıyor. Önceki taramada sitesi
  bilinmediği için portalı aranamayan ~310 belediyenin artık sitesi var. Ayrıntılar: `belgeler/ebelediye.md`.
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
- e-Belediye: Hizmetler sayfasındaki hizmet olmayan ve adı bozuk kayıtlar düzeltildi (`tarayici/ebelediye_duzelt.py`).
  Haber, ihale, proje ve müdürlük sayfaları, form düğmeleri ("Doğrulama Kodu Gönder"), menü başlıkları ("Sorgulama
  İşlemleri") ve yönetici ekranları atılıyor; ada karışan ikon adları, işaretler ve açıklamalar temizleniyor; aynı
  ekrana giden "Sorgula / Sorgulama" gibi tekrarlar birleşiyor. Kayıtlı veri de düzeltildi: 1003 farklı hizmet adı
  828'e indi. Listesi yalnız haber ve ilanlardan oluşan Akşehir, Eğirdir, Gebze, Kazancı ve Ulus "okunamayanlar"a geçti.
- e-Belediye: bilinen portal bir taramada açılmayınca yerine belediye sitesinin tanıtım sayfası geçiyordu; hizmetler
  "kaldırıldı", ilanlar "eklendi" sayılıyordu. Artık önceki kayıt korunuyor. Karabiga'nın 11 hizmeti ve Ilgaz'ın portal
  adresi geri kondu; bu geçişlerden ve hizmet olmayan başlıklardan doğan 271 olay geçmişten silindi.
- e-Belediye: Niğde Bahçeli'nin portalı Gümüşhane Bahçeli'ye de yazılıyordu; Gümüşhane için elle devre dışı bırakıldı.
- e-Belediye: geçici olarak bakıma alınan portalın ("Bakımdayız" sayfası) eksik menüsü gerçek liste sanılıyordu; artık
  önceki kayıt korunuyor. 01.01.2027 taramasında Bakırköy, Esenyurt, Ümraniye gibi belediyeler bundan etkilenmişti.
- e-Belediye: kodlaması bildirilmemiş windows-1254 sayfalarda Türkçe harfler bozulmuyor.
- Excel: bir hizmetin adı yalnız bir belediyede değişince ortak satırın adı herkes için değiştiriliyordu. 09.11.2026'da
  Konak'ta "Tahsilat Bilgileri Sorgulama" "Borç İşlemleri" olunca satır yeniden adlandırılmış, üç e-Devlet sayfasında
  iki "Borç İşlemleri" satırı oluşmuştu; Pursaklar, Atakum, Bursa BŞ ve Sakarya BŞ'nin "Tahsilat Bilgileri
  Sorgulama" X'leri yanlış adlı satırda kalmış, Kayseri, Balıkesir ve Van BŞ'de hizmet "Borç İşlemleri"ne geçtiği
  halde eski X silinmemişti. Artık başka belediyeler hizmeti eski adla sunuyorsa ya da yeni adın kendi satırı varsa
  satır adı değişmez, yalnız o belediyenin X'i taşınır. Çalışma dosyası düzeltildi (kayıtlar "Otomatik
  Güncellemeler" sayfasında).
- e-Belediye: alan adının içinde "ebelediye" geçen belediye sitesi ayrı e-Belediye portalı sanılıyordu; sitedeki
  haber, proje ve ilan başlıkları hizmet diye listeleniyordu (Çanakkale Yenice: `yenicebelediyesi.bel.tr/galeri`).
  Artık `ebelediye` etiketin başında ya da tireden sonra olmalı. Önceki adres doğrulamadan geçmez ve yeni portal
  bulunamazsa kayıt silinir. Yenice'nin yanlış kaydı ve iki sahte olayı veriden çıkarıldı.
- e-Belediye: genel okuyucu hizmet olmayan öğeleri de alıyordu (ör. Büyükçekmece). Artık alınmıyor: alt menüyü açan
  grup başlıkları ("Başvurular", "E-Beyanname", "Dilek Şikayet Talepleri"), bilgi sayfaları ("Ödeme Noktaları",
  "Hizmet Noktalarımız", "Dilekçe ve Formlar", "Telefon Rehberi", "Vergi Takvimi") ve aynı ekrana giden, adı
  diğerinin içinde kalan tekrarlar ("Borç Sorgulama" + "Borç Sorgulama ve Ödeme"). Portal adresi bir giriş sayfasıysa
  (`/Giris/Index/?returnURL=...`, `login.xhtml`) portalın ana sayfası da okunur. Hizmet okuma sürümü
  (`HIZMET_SURUMU`) 2 oldu: portal adresleri korunur, bu düzeltmenin kaldırdığı öğeler "kaldırıldı" olayı üretmez.
- e-Belediye: sitenin içindeki e-Belediye tanıtım sayfası portal seçiliyordu ve ayrı portal hiç aranmıyordu; o
  sayfadaki haber başlıkları ve müdürlük adları hizmet sayılıyordu (ör. Adıyaman: `adiyaman.bel.tr/EBELEDIYE`,
  doğrusu `ebelediye.adiyaman.bel.tr`). Artık ayrı portal önceliklidir, site içi sayfa yalnız ayrı portal yoksa
  kullanılır; sitenin ana sayfası portal sayılmaz (Tekirdağ, Datça, Diyadin). Denenen alt alan adlarına
  `tahsilat.`, `e-tahsilat.`, `eodeme.`, `vatandas.`, `webportal.`, `ebld.`, `ebelediyem.` eklendi. Adıyaman portalı
  `ebelediye_adresleri.json`'a eklendi. e-Belediye ayrıştırıcı sürümü 3: veri ilk taramada yeni kurallarla
  baştan kuruluyor (olay üretilmez).
- Hizmet sayısı e-Devlet'tekiyle aynı hesaplanıyor: Kimlik Doğrulama hizmetleri tek tek sayılıyor, Kuruma Ait
  İnternet Sitesi hizmetleri hiç sayılmıyor (önceki "başlık başına 1" kuralı yanlıştı; örn. Bağcılar sitede 43,
  e-Devlet'te 42 görünüyordu). Kural e-Devlet il sayfalarındaki sayılarla doğrulandı (İstanbul'da 42 belediyenin
  39'u birebir; kalan 3'ünde il listesindeki sayı önbellekten geliyordu, belediye sayfasındaki kategori toplamı bizim
  sayıyla aynı). Site, Excel, özet ve bildirimler bu kurala geçti; Excel çalışmasındaki sayılar eşitlendi.
- e-Devlet: 33 belediyede internet sitesi olarak `detsis.gov.tr` kaydediliyordu (sayfadaki DETSIS künyesi linki).
- e-Belediye: ayrıştırıcı sürümü değişince toplu erişim denetimi atlanıyor ve `durum.json` / `olaylar.json`
  tarama başlamadan siliniyordu; erişim sorunu olan bir günde veri sessizce küçülebilirdi. Denetim artık sürüm
  değişince de yapılıyor, eski dosyalar yalnız kayıt sırasında değiştiriliyor. Sürüm değişmişken `--il` /
  `--belediye` ile kısmi tarama reddediliyor.
- e-Belediye: `ebelediye_adresleri.json`'da sonradan `null` verilen ya da iki belediyede birden bulunan portalın
  önceki verisi siliniyor (önceden "okunamadı" sayılıp eski liste gösterilmeye devam ediyordu).
- e-Belediye taraması e-Devlet taramasından ayrı `concurrency` grubunda: aynı grupta bekleyen iş, yenisi gelince
  GitHub tarafından iptal ediliyordu.
- e-Belediye: crt.sh sorgularına toplam süre bütçesi (`--sertifika-sure`, 15 dk) eklendi, varsayılan sorgu sınırı
  150'den 40'a indi; tarama özetine portalların bulunma yolları (`bulunma_yollari`) yazılıyor.
- Excel: kuruma ait sitedeki hizmet kaldırılınca hücrenin rengi de kaldırılıyor (yalnız otomatik boyanan hücreler,
  gizli `_Kurum Hücreleri` sayfasında tutulur); kuruma ait siteye taşınan hizmetin X'i eşitlemede siliniyor.
- e-Devlet: hizmet grubu (Kimlik Doğrulama / Kuruma Ait) öncelikle hizmet bloğunun başlığından okunuyor; başlık
  yoksa adres kuralı (`-1234` ile biten adres) kullanılıyor. e-Devlet ayrıştırıcı sürümü 2'de kaldı: kuruma ait
  hizmetler 14.12.2026 taramasında bilerek "eklendi" olarak bildirildi.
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
- Hizmet sayısı e-Devlet'teki gibi hesaplanıyor: Kimlik Doğrulama hizmetleri tek tek sayılıyor, Kuruma Ait
  İnternet Sitesi hizmetleri sayılmıyor (site, Excel çalışması, tarama özeti ve bildirimler). 14.12.2026'da kısa süre
  kullanılan "başlık başına 1" kuralıyla hesaplanmış tarama özetleri (`taramalar.json`, 7 kayıt) yeniden hesaplandı.
- Kuruma ait sitelerdeki hizmetler bir sonraki taramada "eklendi" olarak bildirilir; bu değişiklikler sitede ve
  e-postada ayrı renkte gösterilir. Excel çalışmasında bu hizmetlere X konmaz, satır eklenmez, not ve kayıt düşülmez;
  yalnız belediyenin hücresi yeşile boyanır.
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

### Kaldırıldı
- Site: son kullanıcıya yönelik olmayan teknik bilgiler: e-Belediye Belediyeler sayfasındaki okunamayanlar tablosu
  (ham hata metinleriyle), taramalardaki "okunamadı" sayıları/listeleri ve süzgeci, portal "Bulunma yolu",
  okunamayan belediye sayfasındaki geliştirici notu, GitHub Actions talimatları. Ayrıntılar veri dosyalarında ve
  Actions kayıtlarında duruyor. İnceleme: `site-inceleme-raporu-2026-12-21.md`.
- Site: crt.sh alt alan adı önbelleği (`alt_alanlar.json`) artık sitede yayınlanmıyor; `docs/veri/ebelediye/`
  yerine `onbellek/ebelediye/` altında (`--onbellek-dizini`). Dosyada belediyelerin `admin`, `panel`, `webmail` gibi
  yönetim adresleri de vardı. Eski yerdeki dosya ilk taramada taşınır. Not: dosya git geçmişinde durmaya devam eder.
- Site: gereksiz yazılar: "(e-Devlet'in hizmet sayısına girmez)" ve hizmet sayısındaki ipucu, "Aramak için / tuşuna
  basın" (kısayol çalışmaya devam ediyor), e-Belediye'de portal adresinin nasıl bulunduğunu anlatan alt bilgi,
  "sayfadaki firma adından tahmin edilir" ipuçları, "son taramada okunamadı" rozeti, "Tüm belediyelerle"
  karşılaştırmasındaki iç çalışma notları ("Su ve kanalizasyon hizmet standardı", "Kaldırılıp Borç İşlemleri altında
  birleştiriliyor") ve bunların renkleri.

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
