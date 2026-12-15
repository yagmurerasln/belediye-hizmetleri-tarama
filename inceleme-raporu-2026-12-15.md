# Kod İncelemesi — belediye-hizmetleri-tarama (7–14 Aralık 2026 değişiklikleri)

**Kapsam:** `030159b..ffb2c8a` (PR #26–#35 ve Dependabot #25). Yeni e-Belediye taraması (`tarayici/ebelediye.py`,
`tarayici/ebelediye_ayristir.py`, `.github/workflows/ebelediye.yml`), e-Devlet'te "Kimlik Doğrulama" / "Kuruma Ait"
hizmet grupları (`ayristir.py`, `fark.py`, `excel.py`, `bildirim.py`), sitede kaynak seçimi (`docs/uygulama.js`),
httpx 0.28.1 → 0.29.0.

**Genel durum:**
- 126 test geçiyor (`pytest`), `ruff check` temiz; httpx 0.29.0 ile sorun çıkmadı.
- Değişikliklerde gizli bilgi ya da kişisel veri yok: veri yalnız kurumların herkese açık adreslerinden oluşuyor.
- Sitede dış kaynaklardan gelen metinler (`neden`, `portal`, `saglayici`) `kacis()` ile kaçışlanıyor. Linkler
  yalnız `http/https` olarak kabul ediliyor. XSS riski görmedim.
- Son e-Devlet taramasındaki (14.12 18:04) 22 grupsuz "eklendi" olayını geçmişle karşılaştırdım. Hiçbiri daha
  önce kaldırılıp geri gelmiş değil, yani gerçek değişiklik gibi görünüyorlar. 42 "kurum" olayı ise 48fffec'de
  bilerek seçilen davranış.
- `gopro-algilama` deposunda 23 Ekim'den beri değişiklik yok; orada yalnız klasör iskeleti var, incelenecek kod yok.

> **Düzeltme durumu (15.12.2026):** 7 bulgunun hepsi `claude/exciting-bardeen-j0fmtl` dalında düzeltildi ve
> regresyon testleri eklendi (bkz. sondaki "Düzeltmeler" bölümü). **Bulgu 3'teki şüphe doğrulanmadı:** e-Devlet teşhis
> çıktısına göre Zeytinburnu'nun 3 hizmeti gerçekten "Kimlik Doğrulama Hizmetleri" başlığı altında, mevcut
> sınıflandırma doğru. Kural yine de başlık öncelikli olacak şekilde sağlamlaştırıldı.

| # | Bulgu | Önem |
|---|-------|------|
| 1 | Ayrıştırıcı sürümü değişince toplu erişim hatası kontrolü devre dışı kalıyor | 7/10 |
| 2 | Elle `null` verilen ya da iki belediyede çıkan portalın eski verisi silinmiyor | 6/10 |
| 3 | "Kimlik Doğrulama" grubu başlıktan değil adres sonundaki sayıdan tahmin ediliyor (şüphe doğrulanmadı) | 5/10 → 2/10 |
| 4 | İki tarama iş akışının aynı `concurrency` grubunda olması bekleyen işleri iptal ettirebilir | 4/10 |
| 5 | Excel: kuruma ait hizmetin rengi hizmet kalkınca silinmiyor | 4/10 |
| 6 | crt.sh sorguları sonuç vermiyor ama tarama süresini 120 dk sınırına yaklaştırabilir | 3/10 |
| 7 | Küçük tutarsızlıklar (özel fonksiyon kullanımı, commit mesajı / sürüm) | 2/10 |

---

## 1. Ayrıştırıcı sürümü değişince toplu erişim hatası kontrolü devre dışı kalıyor — 7/10

**Tespit:** `tarayici/ebelediye.py:509-516` sürüm farklıysa `durum = {}` yapıyor ve `durum.json` ile `olaylar.json`
dosyalarını taramadan **önce** siliyor. Güvenlik kontrolü `ebelediye.py:529-531` ise önceki okunan sayısını aynı
`durum` değişkeninden alıyor (`onceki_okunan = len(durum.get("belediyeler", {}))`). Bu durumda değer 0 oluyor ve
`onceki_okunan >= 20` koşulu hiç sağlanmıyor. Test ortamında denedim: 27 okunmuş belediye varken sürümü
değiştirdim ve erişim sorunu benzettim. Tarama `rc=0` ile bitti ve veri 27'den **2 belediyeye** düştü. Sürüm
aynıyken aynı senaryo doğru şekilde `rc=1` ("Veri değiştirilmedi") veriyor.

**Önem gerekçesi (7/10):** Sitedeki tüm e-Belediye verisini etkiliyor. Sürüm artırmak bu projede sık yapılan bir
şey (bu hafta 1→2 oldu, 3 de denendi). Yanlış veri commit'lenip yayınlandığı için geri almak elle `git revert`
gerektiriyor.

**Neden müdahale edilmeli:** Kontrolün amacı, yurt dışı IP engeli ya da ağ kesintisi gibi toplu hatalarda verinin
bozulmasını önlemek. Sürüm değişikliği verinin baştan kurulduğu andır, yani yanlış sonucun en kolay kalıcı
olabileceği an. Kontrol tam da bu anda kapanıyor. Ayrıca dosyalar tarama başlamadan siliniyor. Yerel çalıştırmada
(`make ebelediye`) tarama yarıda kalırsa veri dizini boş kalıyor. CI'da adım hata verdiği için commit yapılmıyor, bu
yüzden orada sorun çıkmıyor.

**Müdahale edilmezse risk:** Bir sonraki sürüm artışından sonraki ilk zamanlanmış taramada GitHub runner'ı belediye
sitelerine kısmen ulaşamazsa (bu yüzden hatalar zaten ~%70 civarında: 1050 belediyeden 723'ü okunamadı) yüzlerce
belediyenin portalı sessizce siliniyor. Site "Portalı okunan belediye" sayısını düşük gösteriyor. Sonraki taramada
bu belediyeler tekrar bulunursa toplu "Yeni belediye" olayları oluşuyor ve e-posta bildirimleri de bunu yansıtıyor.

**Yapılırsa ne kazanç olacak:** `onceki_okunan` değeri sıfırlamadan önce alınır ve dosyalar yalnız `kaydet()`
aşamasında değiştirilirse, sürüm artışından sonraki ilk tarama da toplu hata kontrolünden geçer. Bozuk sonuçlar
yayına çıkmaz ve yerel denemelerde veri dizini kaybolmaz. Yukarıdaki senaryo bir regresyon testi olarak
eklenebilir.

## 2. Elle `null` verilen ya da iki belediyede çıkan portalın eski verisi silinmiyor — 6/10

**Tespit:** `ebelediye_adresleri.json` açıklamasına göre "null verilirse belediye atlanır". `portal_bul`
(`ebelediye.py:219`) bu durumda hizmetsiz bir `PortalSonucu` döndürüyor. `fark.uygula` (`fark.py:81-85`) ise
hizmeti `None` olan belediyenin **önceki kaydını koruyor** ve yalnız `son_hata` ekliyor. Test ortamında denedim:
Yıldırım önce otomatik bulunuyor, sonra `null` veriliyor. Kayıt durum dosyasında
`url=https://ebelediye.yildirim.bel.tr/` ve `son_hata` ile kalmaya devam ediyor. Aynı durum "aynı portal başka
belediyede de bulundu" kuralı için de geçerli (`ebelediye.py:417-425`). Daha önce bir belediyeye yazılmış portal
hiçbirinde olmamalıyken önceki belediyede kalıyor. Mevcut test (`test_elle_adres_ve_devre_disi`) yalnız ilk taramayı
kapsıyor, sonradan `null` verme durumunu sınamıyor.

**Önem gerekçesi (6/10):** Elle düzeltme mekanizmasının asıl kullanım amacı (yanlış bulunan portalı kapatmak)
çalışmıyor. Etki tek tek belediyelerle sınırlı ama sitede doğrudan yanlış bilgi olarak görünüyor.

**Neden müdahale edilmeli:** "Okunamadı, önceki durumu koru" kuralı geçici erişim hataları için doğru. Ancak `null`
ya da çakışma "bu veri yanlış" anlamına geliyor ve aynı kurala bağlanmamalı. Şu an iki durum birbirinden ayrılmıyor.

**Müdahale edilmezse risk:** Doğrulama kuralları sıkılaştırılmadan önce yanlış bulunmuş bir portal (ör. aynı adlı
başka ildeki Kepez ya da Hacılar portalı) `null` ile kapatılsa bile sitede o belediyenin hizmeti olarak gösterilmeye
devam ediyor. Sayfada yalnız "son taramada okunamadı; önceki liste gösteriliyor" rozeti çıkıyor. Bu, kullanıcının
düzeltmeyi yaptığı halde sonucu görmemesi demek. Karşılaştırma ve Excel'e aktarımlar da yanlış veriyle yapılıyor.

**Yapılırsa ne kazanç olacak:** "Kasıtlı olarak kaldır" bilgisi `BelediyeSonucu` ile `fark.uygula`'ya taşınabilir
(ör. `kaldir=True`; olay üretmeden ya da tek bir `BELEDIYE_CIKARILDI` olayıyla kaydı silmek). Böylece elle düzeltme
bir sonraki taramada sitede görünür, çakışan portallar iki belediyeden de temizlenir ve "önceki liste gösteriliyor"
rozeti yalnız gerçek erişim hatalarında çıkar.

## 3. "Kimlik Doğrulama" grubu başlıktan değil adres sonundaki sayıdan tahmin ediliyor — 5/10

**Tespit:** `ayristir.py:42` → `_KIMLIK_YOLU = re.compile(r"-\d{4,}$")`. Adresi 4 ya da daha fazla rakamla biten her
e-Devlet hizmeti `kimlik` grubuna giriyor ve `hizmet_sayisi` bu grubu toplamda 1 sayıyor. Mevcut veride 411 kimlik
kaydının çoğu beklenen hizmetler (e-Belediye 226, e-İmar 146). Ancak bazıları şüpheli. Zeytinburnu'nun
`isyeri-ruhsati-basvuru-sorgulama-gercek-kisi-5409`, `...-tuzel-kisi-5410` ve
`online-bilirkisi-dosya-inceleme-basvurusu-5323` hizmetleri belediye önekini taşımıyor ve e-Devlet'e entegre
hizmetlere benziyor. Gebze'nin iki uygulaması (`-8770`, `-8760`) da şüpheli. Test örnekleri
(`tests/ornekler/*.html`) gerçek başlık yapısını içermiyor. `teshis.py`'ye başlık yapısını yazdıran kod yeni
eklenmiş, yani yapı henüz doğrulanmamış görünüyor.

**Önem gerekçesi (5/10):** Etkisi birkaç belediyeyle sınırlı ve ±1–2 hizmet seviyesinde. Ancak hizmet sayısı
sitede, Excel'de ve bildirimlerde ana gösterge olarak kullanılıyor ve sistematik bir sapma fark edilmeden birikebilir.

**Neden müdahale edilmeli:** Gruplama e-Devlet'in "N e-hizmet" sayısıyla birebir eşleşmek için yapıldı. Sayıyı
belirleyen şey sayfadaki başlık, adres sonu değil. e-Devlet yeni bir kendi hizmetine sayısal kimlik verirse (bu adres
biçimi zaten var) o hizmet sessizce gruba katılıyor ve belediyenin sayısı eksik çıkıyor.

**Müdahale edilmezse risk:** Zeytinburnu gibi belediyelerde site ve Excel'deki sayı e-Devlet'tekinden 2 eksik
görünüyor. Excel'deki bölge ve il toplamları da yanlış kaynaktan güncelleniyor (`_sayilari_guncelle` artık tüm
belediyeleri eşitliyor). Hata ilk olarak dışarıdan biri e-Devlet ile karşılaştırdığında fark ediliyor.

**Yapılırsa ne kazanç olacak:** `teshis` iş akışının çıktısıyla gerçek sayfa yapısı doğrulanır, grup başlık
öğesinden okunur ve başlık bulunamazsa adres sonu yedek kural olarak kullanılır. Böylece sayı e-Devlet ile tam
eşleşir. Gerçek yapıdan alınmış bir test örneği (ör. Zeytinburnu) eklenirse kural e-Devlet şablonu değiştiğinde de
korunur. Hemen yapılabilecek şey: yukarıdaki 12 kaydı e-Devlet sayfasından gözle kontrol etmek.

## 4. İki tarama iş akışının aynı `concurrency` grubunda olması bekleyen işleri iptal ettirebilir — 4/10

**Tespit:** `.github/workflows/ebelediye.yml:21` ve `tarama.yml:29` aynı grubu kullanıyor: `group: tarama`,
`cancel-in-progress: false`. GitHub bir concurrency grubunda en fazla 1 çalışan ve 1 bekleyen iş tutar. Yeni bir iş
kuyruğa girdiğinde **önceki bekleyen iş iptal edilir**. e-Belediye taraması son çalışmada 43 dakika sürdü
(10:56→11:39). e-Devlet'in ana ve yedek cron'ları ile sitedeki "Şimdi tara" butonu (Cloudflare Worker →
`workflow_dispatch`) aynı zaman aralığına denk gelebiliyor.

**Önem gerekçesi (4/10):** e-Devlet taramasının yedek cron'ları olduğu için bir taramanın tamamen kaybolması
düşük olasılıklı. Ancak iptal edilen iş e-Belediye taramasıysa günde tek çalıştığı için o günün verisi tamamen
kayboluyor.

**Neden müdahale edilmeli:** Grubun amacı iki işin aynı anda push yapmasını engellemek. Push adımında zaten
`git pull --rebase` ile tekrar deneme döngüsü var ve iki iş farklı dizinlere yazıyor (`docs/veri/` ile
`docs/veri/ebelediye/`). Yani grup, çözdüğü sorundan daha geniş bir yan etki getiriyor.

**Müdahale edilmezse risk:** e-Belediye uzun sürerken önce e-Devlet ana taraması, sonra yedeği kuyruğa girerse ana
tarama iptal oluyor. Kullanıcı butona basarsa bekleyen e-Belediye işi iptal oluyor ve o gün e-Belediye verisi
güncellenmiyor (site tazelik uyarısı 30 saatte çıkıyor). Actions geçmişinde bu işler "cancelled" olarak görünüyor
ve neden iptal edildikleri anlaşılmıyor.

**Yapılırsa ne kazanç olacak:** Gruplar ayrılırsa (`tarama` / `ebelediye`) iki tarama birbirini iptal edemez.
Push çakışmasını mevcut tekrar deneme döngüsü zaten çözüyor. Yalnız Excel ve `docs/veri` aynı işte yazıldığı için
e-Devlet'in kendi grubu korunmalı.

## 5. Excel: kuruma ait hizmetin rengi hizmet kalkınca silinmiyor — 4/10

**Tespit:** Kuruma ait hizmetlerde X konmuyor, hücre yalnız `KURUM_RENGI` ile boyanıyor (`excel.py:_renklendir`).
Hizmet kaldırıldığında `_kaldir` (`excel.py:357-365`) yalnız X değerine bakıyor. Kurum hücresinde X olmadığı için
hiçbir şey yapmıyor ve renk kalıyor. Kod açıklaması da bunu doğruluyor: "renk sonraki güncellemelerde silinmez".
Ayrıca eşitleme döngüsünde (`excel.py:468-471`) bir hizmet normal gruptan kurum grubuna geçerse X silinmiyor
(`continue`). Hücre hem X hem kurum rengi taşıyor.

**Önem gerekçesi (4/10):** Yalnız Excel çalışmasını ve şimdilik 43 kurum kaydını etkiliyor. Ancak Excel karar
vericilere giden belge olduğu için yanlış bilgi doğrudan raporlara yansıyabilir.

**Neden müdahale edilmeli:** Renk, X ile aynı anlamı taşıyor ("bu belediye bu hizmeti kuruma ait sitede sunuyor").
Eklenme yönü otomatik ama kaldırılma yönü otomatik değil. Bu yüzden Excel zamanla gerçek durumdan uzaklaşıyor.

**Müdahale edilmezse risk:** Ör. bir belediye CİMER "Bilgi Edinme" linkini e-Devlet'ten kaldırırsa site ve
bildirim "kaldırıldı" diyor, Excel ise hücreyi yeşil göstermeye devam ediyor. Excel'e bakan kişi hizmet var sanıyor.
"Otomatik Güncellemeler" sayfasında da kayıt olmadığı için farkı izlemek mümkün olmuyor.

**Yapılırsa ne kazanç olacak:** `_kaldir` ve eşitleme döngüsü kurum rengini de kaldırırsa (ve isteğe bağlı olarak
kayıt düşerse) Excel ile sitedeki veri her iki yönde de eşleşir. Excel'in güvenilir rapor kaynağı olma niteliği
korunur.

## 6. crt.sh sorguları sonuç vermiyor ama tarama süresini 120 dk sınırına yaklaştırabilir — 3/10

**Tespit:** `AltAlanBulucu` (`ebelediye.py:104-135`) bir taramada en fazla 150 sorgu yapıyor (60 sn zaman aşımı,
aynı anda 2). Önbellekte 71 alan var, bunların 49'unda alt alan adı bulunmuş. Ancak okunan 327 portalın **hiçbiri**
`sertifika` kaynağından gelmiyor (297 web-sitesi, 27 tahmin, 3 elle). Başarısız sorgular da sınıra sayılıyor
(`sorgu_sayisi` kilitten önce artırılıyor, satır 126) ama önbelleğe yazılmıyor.

**Önem gerekçesi (3/10):** Doğruluk sorunu değil, verimlilik ve süre riski. Kötü senaryoda (crt.sh askıda kalırsa)
150 × 60 sn ÷ 2 ≈ 75 dk ek süre oluyor. Son tarama 43 dk sürdüğü için toplam 120 dk iş sınırına yaklaşıyor.

**Neden müdahale edilmeli:** Bu adım şu ana kadar hiç portal bulmadı ama her taramada en yavaş dış servise yük
bindiriyor. Belediye listesi büyüdükçe (beldeler eklenince) temel süre de artıyor.

**Müdahale edilmezse risk:** crt.sh'nin yavaş olduğu bir günde e-Belediye işi `timeout-minutes: 120` sınırında
öldürülüyor. Bu durumda o günün tüm tarama sonucu kayboluyor (commit adımına gelinmiyor). Bu risk bulgu 4'teki
kuyruk etkisini de büyütüyor.

**Yapılırsa ne kazanç olacak:** Bir süre "sertifika ile kaç portal bulundu" ölçülür. Sonuç düşük kalırsa varsayılan
sınır düşürülür (ör. 30) ya da crt.sh için taramanın geri kalanından bağımsız toplam bir süre bütçesi konur. Böylece
günlük taramanın süresi öngörülebilir olur ve zaman aşımı riski ortadan kalkar.

## 7. Küçük tutarsızlıklar — 2/10

**Tespit:**
- `ebelediye.py:36` başka modülün özel fonksiyonunu (`calistir._ozet_yazdir`) içe aktarıyor. Ayrıca birçok yerde
  `ea._host` kullanılıyor.
- f26b199 commit mesajı "Ayrıştırıcı sürümü 3" diyor, ancak 48fffec bunu bilerek 2'ye geri aldı. CHANGELOG'da sürüm
  geçmişi açıkça yazmıyor.

**Önem gerekçesi (2/10):** Çalışmayı etkilemiyor. Yalnız bakım kolaylığı ve geçmişi anlamakla ilgili.

**Neden müdahale edilmeli:** `_` önekli fonksiyonlar "değişebilir" anlamına geliyor. `calistir.py`'deki bir
yeniden düzenleme e-Belediye taramasını beklenmedik şekilde kırabilir. Sürüm numarası bu projede verinin baştan
kurulup kurulmayacağını belirlediği için geçmişinin net olması önemli.

**Müdahale edilmezse risk:** İleride `_ozet_yazdir` imzası değişirse e-Belediye iş akışı yalnız gece çalışırken
hata veriyor (testler `main` çıktısını kontrol etmiyorsa). Commit geçmişine bakan biri sürümün 3 olduğunu sanıp
yanlış karar verebilir.

**Yapılırsa ne kazanç olacak:** Ortak yardımcılar herkese açık adlarla (`ozet_yazdir`, `host`) sunulursa modüller
arası bağımlılık açık hale gelir. CHANGELOG'a "e-Devlet ayrıştırıcı sürümü 2'de kaldı; kuruma ait hizmetler eklendi
olarak bildirildi" notu eklenirse 14.12'deki 42 "kurum eklendi" olayının nedeni sonradan da anlaşılır.

---

### Doğrulama yöntemi
- `python -m pytest -q` → 126 geçti. `ruff check .` → temiz.
- Bulgu 1 ve 2, mevcut test yardımcıları (`tests/test_ebelediye.py`) kullanılarak geçici bir testle yeniden
  üretildi. Geçici test silindi, depoda değişiklik bırakılmadı.
- Bulgu 3, 5 ve 6 `docs/veri/` altındaki güncel veri üzerinde sayım yapılarak, bulgu 4 ise iş akışı dosyaları ve
  Actions çalışma geçmişi (`gh api .../actions/runs`) ile kontrol edildi.

---

## Düzeltmeler (15.12.2026)

| # | Ne yapıldı | Test |
|---|------------|------|
| 1 | `onceki_okunan` sürüm sıfırlamasından önce alınıyor. Eski dosyalar yalnız `kaydet(bastan=True)` içinde değiştiriliyor. Sürüm değişmişken `--il` / `--belediye` reddediliyor. | `test_toplu_erisim_sorununda_veri_degismez_surum_degisse_de`, `test_surum_degisince_kismi_tarama_yapilmaz` |
| 2 | `BelediyeSonucu.kaldir` eklendi. `null` verilen ve iki belediyede çıkan portalların önceki kaydı olay üretmeden siliniyor. | `test_sonradan_elle_devre_disi_birakilan_portal_silinir`, `test_fark_kaldir_onceki_kaydi_olaysiz_siler` |
| 3 | Teşhis iş akışıyla gerçek yapı alındı (`li.agencyServiceBlock > h4.contentHeader`). Grup önce başlıktan okunuyor, başlık yoksa adres kuralı kullanılıyor. Zeytinburnu örneklerinin doğru gruplandığı doğrulandı. | `test_grup_hizmet_blogunun_basligindan_okunur` |
| 4 | `ebelediye.yml` artık ayrı `concurrency: ebelediye` grubunda. | (iş akışı ayarı) |
| 5 | Otomatik boyanan kurum hücreleri gizli `_Kurum Hücreleri` sayfasında tutuluyor. Hizmet kalkınca renk kaldırılıyor (not ve kayıt düşülüyor). Elle boyanmış hücrelere dokunulmuyor. Kuruma taşınan hizmetin X'i siliniyor. Mevcut 14 boyalı hücre ilk açılışta kayda alınıyor. | `test_kuruma_ait_hizmet_kaldirilinca_rengi_de_kaldirilir`, `test_elle_ayni_renkle_boyanan_hucreye_dokunulmaz`, `test_kuruma_ait_siteye_tasinan_hizmetin_x_i_kaldirilir` |
| 6 | `--sertifika-sinir` 150 → 40 oldu. `--sertifika-sure` (15 dk toplam bütçe) eklendi. Özette `bulunma_yollari` var. | `test_sertifika_kayitlarindan_alt_alan_adi_bulunur` (bütçe durumu eklendi) |
| 7 | `_ozet_yazdir` → `ozet_yazdir`, `ea._host` → `ea.sunucu_adi` yapıldı. CHANGELOG'a sürüm notu eklendi. | `ruff`, tüm testler |

Tüm test takımı geçiyor. Yeni testlerden 1. ve 2. bulgununkiler eski kodda başarısız oluyordu.
