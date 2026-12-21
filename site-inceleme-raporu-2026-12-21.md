# Site İncelemesi: son kullanıcıya gösterilmemesi gerekenler (21 Aralık 2026)

**Kapsam:** `docs/` altında yayınlanan site: `index.html`, `uygulama.js`, `stil.css`, `ayarlar.json` ve `docs/veri/`
altındaki veri dosyaları. Sitedeki bütün sayfalar e-Devlet ve e-Belediye kaynaklarıyla tarayıcıda (Playwright) açılıp
tek tek gezildi: Son değişiklikler, Belediyeler, Belediye, Hizmetler, Hizmet, Karşılaştır, Tüm belediyelerle,
Taramalar, Tarama ve İstatistik.

**Soru:** Sitede belediye çalışanına ya da vatandaşa (son kullanıcıya) yönelik olmayan neler var? Bunlar tarama
hataları, geliştirici talimatları, iç yöntem bilgisi ve sunucu ayrıntılarıdır.

**Genel durum:**
- Sitede gizli bilgi (token, şifre) ve kişisel veri yok. Veriler yalnız kurumların herkese açık adreslerinden oluşuyor.
  `excel/` klasörü sitede yayınlanmıyor.
- Dış kaynaktan gelen metinler `kacis()` ile kaçışlanıyor. Yeni bir XSS riski görülmedi.
- Bulgu 1–6 bu dalda düzeltildi (`claude/focused-galileo-47qjcv`). Bulgu 7–11 için karar gerekiyor; kod değiştirilmedi.
  Bulgu 1 kullanıcı onayıyla düzeltildi (21.12.2026).

| # | Bulgu | Önem | Durum |
|---|-------|------|-------|
| 1 | `docs/veri/ebelediye/alt_alanlar.json` belediyelerin iç alt alan adlarını herkese açık yayınlıyor | 7/10 | Düzeltildi (onayla) |
| 2 | e-Belediye Belediyeler sayfasında ham hata metinleriyle "okunamayan 918 belediye" tablosu | 5/10 | Düzeltildi |
| 3 | Taramalar sayfası, tarama şeridi ve tarama ayrıntısında "okunamayan sayfa" sayıları ve listeleri | 4/10 | Düzeltildi |
| 4 | Okunamayan belediye sayfasında geliştirici notu (`tarayici/ebelediye_adresleri.json`) ve ham hata metni | 4/10 | Düzeltildi |
| 5 | Portal bilgisinde "Bulunma yolu" (alan adı tahmini, sertifika kayıtları…) | 3/10 | Düzeltildi |
| 6 | Boş e-Belediye sayfasında ve "Şimdi tara" hata mesajında GitHub Actions talimatları | 3/10 | Düzeltildi |
| 7 | `okunamayanlar.json` ve `taramalar.json` (`hatalar`) ham hata metinlerini hâlâ herkese açık sunuyor | 4/10 | Karar bekliyor |
| 8 | Taramalar ve İstatistik sayfaları bütünüyle işletme/analiz amaçlı | 3/10 | Karar bekliyor |
| 9 | "Şimdi tara" düğmesi, ayarlandığında herkese açık sitede herkese görünür | 3/10 | Karar bekliyor |
| 10 | `durum.json` içinde iç alanlar (`kaynak`, `son_hata`, `hizmet_surumu`, `ayristirici_surumu`) | 2/10 | Karar bekliyor |
| 11 | `ayarlar.json` içindeki `_aciklama` iç altyapıyı (n8n, Cloudflare Worker) anlatıyor | 1/10 | Karar bekliyor |

Ayrıca istenen değişiklik de yapıldı: hizmet türü süzgeci (Normal / Kimlik Doğrulama / Kuruma Ait) yalnız
**Hizmetler** sayfasında kaldı. Belediye, Karşılaştır ve Tüm belediyelerle sayfalarından kaldırıldı.

---

## 1. `alt_alanlar.json` belediyelerin iç alt alan adlarını yayınlıyor (7/10, düzeltildi)

**Tespit:** e-Belediye tarayıcısı, crt.sh sertifika kayıtlarından öğrendiği alt alan adlarını önbellek olarak
`docs/veri/ebelediye/alt_alanlar.json` dosyasına yazıyor (`tarayici/ebelediye.py:702`). `docs/` klasörünün tamamı
GitHub Pages ile yayınlandığı için bu dosya site adresinden indirilebiliyor. Site bu dosyayı hiç kullanmıyor.
Dosyada 95 belediye alanına ait 249 alt alan adı var. Bunların 16'sı yönetim ya da iç servis adı taşıyor: `api` (6),
`panel` (3), `admin` (3), `dev` (2), `webmail` (1), `mail` (1). Örnek: `webmailadmin.<belediye>.bel.tr`.

**Önem: 7/10.** Etkisi sitenin dışına, 95 belediyenin altyapısına uzanıyor. Veri tek tek bakıldığında crt.sh'te
herkese açık. Ancak burada tek dosyada toplanmış ve hazır bir hedef listesi hâline gelmiş durumda. Dosya git
geçmişinde de kaldığı için yalnız silmek yetmiyor.

**Neden müdahale edilmeli:** Sitenin amacı hizmet listelerini göstermek; belediyelerin yönetim panellerinin
adreslerini toplamak bu amacın parçası değil. Önbellek, tarayıcının iç çalışma verisi. Yalnız `docs/` altında
durduğu için yayınlanıyor. Bir kurumun projesinin başka kurumların yönetim adreslerini toplu yayınlaması, olası bir
saldırıda "kaynak" olarak anılma riski doğurur.

**Müdahale edilmezse risk:** e-Belediye taraması her gün çalışıp dosyayı güncellediği için liste sürekli büyüyecek.
Sitenin adresini bilen herkes `veri/ebelediye/alt_alanlar.json` yolunu deneyerek güncel listeye ulaşabilir. Belediyelerden
birinin yönetim panelinde bir açık bulunursa, listenin bu siteden alındığı ortaya çıkabilir. Bu da projeyi yürüten
kurumu zor durumda bırakır.

**Yapılırsa ne kazanç olacak:** Önbellek yayınlanmayan bir klasöre (örneğin depo kökünde `onbellek/`) taşınırsa
dosya siteden kalkar. Tarayıcı bu önbelleği okumaya ve yazmaya devam eder; yalnız `tarayici/ebelediye.py:702`'deki
yol ve `.github/workflows/ebelediye.yml`'deki `git add` satırı değişir. Site, toplanmış hedef listesi yayınlayan bir
kaynak olmaktan çıkar.

**Yapılan:** Önbellek `onbellek/ebelediye/alt_alanlar.json`'a taşındı (`git mv`). Tarayıcıya `--onbellek-dizini`
seçeneği eklendi (varsayılan `onbellek/ebelediye`). `.github/workflows/ebelediye.yml` artık `docs/veri/ebelediye` ile
birlikte `onbellek` klasörünü de kaydediyor. Değişiklik ana dala alınmadan önce çalışan bir tarama dosyayı eski yere
yeniden yazarsa, sonraki tarama onu yeni yere taşıyıp eski yerdekini siler. Bu durum `test_alt_alan_onbellegi_sitede_yayinlanmaz`
testiyle doğrulandı. `make ebelediye` yerel denemesi önbelleği `.yerel-veri/ebelediye-onbellek/` altına yazıyor.
**Kalan:** Dosyanın eski sürümleri git geçmişinde duruyor. Depo gizli olduğu için bunlar siteden erişilemez; geçmişi
temizlemek (geçmişi yeniden yazmak) gerekmiyor.

## 2. e-Belediye Belediyeler sayfasında okunamayanlar tablosu (5/10, düzeltildi)

**Tespit:** e-Belediye seçiliyken Belediyeler sayfasının altında "Hizmetleri okunamayan 918 belediye" başlıklı,
açılır bir tablo vardı (`okunamayanKarti`). Tabloda her belediyenin portal adresi ve tarayıcının ham hata metni
gösteriliyordu. Örnekler: `https://…/anasayfa: ConnectTimeout:`, "bulunan adres(ler) bu belediyeye ait görünmüyor"
(179 kayıt), "portal JavaScript ile çalışıyor; tarayıcıyla taranmalı" (21 kayıt).

**Önem: 5/10.** Tablo, e-Belediye sayfasına giren her kullanıcının önüne çıkıyordu ve 918 satırla belediye
listesinden daha uzundu. Ancak gizli bilgi içermiyordu.

**Neden müdahale edilmeli:** Bu tablo tarayıcının hata ayıklama çıktısı. Kullanıcı açısından "ConnectTimeout" ya da
"tarayıcıyla taranmalı" metinleri ne yapması gerektiğini söylemiyor. Belediyenin portalının bozuk olduğu gibi yanlış
bir izlenim de verebiliyor. Oysa sorun çoğu zaman tarayıcı tarafında.

**Müdahale edilmezse risk:** Belediye çalışanı kendi belediyesini bu tabloda "okunamadı" olarak görüp bunu
portalının çalışmadığı şeklinde yorumlayabilir. Ya da tarayıcının bir sınırını resmî bir tespit gibi aktarabilir.

**Yapılırsa ne kazanç olacak (yapıldı):** Tablo kaldırıldı. Belediyeler sayfası yalnız okunan belediyeleri gösteriyor.
Hata ayrıntıları `okunamayanlar.json` dosyasında, geliştiricinin bakacağı yerde duruyor. Kullanıcı yalnız
işine yarayan listeyi görüyor.

## 3. Taramalarda "okunamayan sayfa" bilgisi (4/10, düzeltildi)

**Tespit:** Bu bilgi üç yerde görünüyordu:
- Ana sayfadaki tarama şeridinde hata noktaları ve "Okunamayan sayfa var" açıklaması.
- Taramalar tablosunda "N okunamadı" rozetleri ve "Okunamayan sayfa olanlar" süzgeci.
- Tarama ayrıntısında "Okunamayan sayfalar" listesi.

Kaynağı `taramalar.json` içindeki `hata_sayisi` ve `hatalar` alanları. Örneğin son e-Belediye taramasında 28
"okunamadı" görünüyordu.

**Önem: 4/10.** Bilgi ana sayfada da görünüyordu. Ancak yalnız sayı ve belediye adıydı; ham hata metni yoktu.

**Neden müdahale edilmeli:** Bir sayfanın okunamaması tarayıcının işletme sorunudur. Tarayıcı böyle bir durumda
önceki hizmet listesini zaten koruyor (README, "Güvenlik önlemleri"). Yani kullanıcının gördüğü veri değişmiyor.
Hata sayısını göstermek, verinin güvenilmez olduğu izlenimi yaratıyordu.

**Müdahale edilmezse risk:** Ana sayfaya giren herkes her taramada "okunamadı" işaretleri görür ve sitenin
verisine güveni azalır. Raporlarda bu sayılar hizmet eksikliği gibi yanlış aktarılabilir.

**Yapılırsa ne kazanç olacak (yapıldı):** Şerit, tablo ve ayrıntı sayfası yalnız değişiklikleri gösteriyor.
Kullanılmayan stiller (`.serit a.hata`, `.k-hata`) silindi. Hata takibi GitHub Actions kayıtlarında ve
`taramalar.json` dosyasında sürüyor.

## 4. Okunamayan belediye sayfasında geliştirici notu (4/10, düzeltildi)

**Tespit:** e-Belediye verisinde olmayan bir belediyenin sayfası açılınca (`belediyeYok`) iki şey gösteriliyordu:
- Ham hata metni ("…: ConnectTimeout:").
- Geliştiriciye yönelik şu not: "Portal adresi biliniyorsa `tarayici/ebelediye_adresleri.json` dosyasına eklenebilir."

**Önem: 4/10.** Bu sayfa, belediye bağlantısına tıklayan her kullanıcının karşısına çıkabiliyor. Ancak tek bir
sayfayı etkiliyordu.

**Neden müdahale edilmeli:** Son kullanıcının depoya erişimi yok, dosya düzenleyemez. Not, kullanıcıya yapamayacağı
bir iş veriyor. Ayrıca deponun iç yapısını (dosya yolları) dışarıya açıyor.

**Müdahale edilmezse risk:** Kullanıcı notu bir talimat sanıp destek istemi açar ya da dosya yolunu sorar. Bu,
proje ekibine gereksiz iş getirir.

**Yapılırsa ne kazanç olacak (yapıldı):** Sayfa artık yalnız sade bir açıklama gösteriyor: "Bu belediyenin
e-Belediye portalı bulunamadı" ya da "…portalındaki hizmet listesi okunamadı. Portal: …". Portal bağlantısı ve
"e-Devlet hizmetlerini gör" düğmesi korundu. Kullanıcı ne olduğunu anlıyor ve diğer kaynağa geçebiliyor.

## 5. "Bulunma yolu" bilgisi (3/10, düzeltildi)

**Tespit:** e-Belediye seçiliyken belediye sayfasındaki portal bilgisinde "Bulunma yolu" alanı vardı (`KAYNAK_YOLU`).
Burada portalın nasıl bulunduğu yazıyordu: "alan adı tahmini", "sertifika kayıtlarındaki alt alan adı",
"elle girilen adres", "önceki taramada bulunan adres".

**Önem: 3/10.** Her belediye sayfasında görünüyordu ama yalnız tek satırlık bir bilgiydi.

**Neden müdahale edilmeli:** Bu, tarayıcının iç yöntemi. Kullanıcı için anlamı yok. "Alan adı tahmini" ifadesi
ise portal adresinin tahmin olduğu, yani güvenilmez olduğu izlenimini veriyordu.

**Müdahale edilmezse risk:** Kullanıcı "tahmin" ifadesini görüp adresin yanlış olabileceğinden kuşkulanır ya da
yöntemi sorar.

**Yapılırsa ne kazanç olacak (yapıldı):** Satır kaldırıldı. Portal adresi ve yazılım bilgisi kalıyor. Yöntem bilgisi
`durum.json` içindeki `kaynak` alanında, `belgeler/ebelediye.md`'de anlatıldığı gibi duruyor.

## 6. GitHub Actions talimatları (3/10, düzeltildi)

**Tespit:** Talimatlar iki yerde geçiyordu:
- Boş e-Belediye sayfası (`sayfaBos`): "GitHub'da **Actions → e-Belediye taraması → Run workflow** ile başlatılabilir."
- "Şimdi tara" zaman aşımı mesajı: "…GitHub Actions kayıtlarına bakın."

**Önem: 3/10.** Bu metinler yalnız veri yokken ya da tarama zaman aşımına uğradığında görünüyor; az kullanıcıya çıkar.

**Neden müdahale edilmeli:** Depo gizli (`belgeler/kurulum.md`). Son kullanıcı GitHub Actions'a erişemez. Bu
talimat yalnız yöneticiye yönelik.

**Müdahale edilmezse risk:** Kullanıcı erişemediği bir yere yönlendirilir ve "site bozuk" diye bildirimde bulunur.

**Yapılırsa ne kazanç olacak (yapıldı):** Talimat kaldırıldı. Zaman aşımı mesajı "Daha sonra tekrar deneyin."
oldu. Yönetici talimatları `belgeler/` altında duruyor.

## 7. Ham hata metinleri veri dosyalarında hâlâ yayınlanıyor (4/10, karar bekliyor)

**Tespit:** Bulgu 2 ve 3'te bu bilgiler arayüzden kaldırıldı. Ama `docs/veri/ebelediye/okunamayanlar.json`
(918 kayıt, `neden` alanında ham hata metinleri) ve `docs/veri/*/taramalar.json` (`hatalar`) site adresinden hâlâ
indirilebiliyor. Site `okunamayanlar.json`'u yalnız "bu belediye neden yok" sayfası için okuyor; `hatalar` alanını
artık hiç kullanmıyor.

**Önem: 4/10.** Gizli bilgi yok. Ancak dosyayı kendisi indiren biri, arayüzden kaldırılan ayrıntıları görebiliyor.

**Neden müdahale edilmeli:** Arayüzde gizlenen bilgi dosyada durmaya devam ediyor. Ayrıca site, kullanılmayan
`hatalar` alanını her açılışta indiriyor: `taramalar.json` 60 KB, e-Belediye'de 25 KB.

**Müdahale edilmezse risk:** Etkisi düşük. Ham hatalar teknik bilgisi olan biri tarafından görülebilir. Liste
büyüdükçe dosya boyutu da artar.

**Yapılırsa ne kazanç olacak:** Tarayıcı ayrıntılı hataları yayınlanmayan bir klasöre yazabilir. Sitedeki
dosyada yalnız belediye ve "portal yok / okunamadı" durumu kalır. Bu da tarama kodunda ve iş akışında değişiklik
gerektirdiği için yapılmadı. İsterseniz Bulgu 1 ile aynı değişiklikte yapılabilir.

## 8. Taramalar ve İstatistik sayfaları işletme/analiz amaçlı (3/10, karar bekliyor)

**Tespit:**
- **Taramalar** sayfası her taramanın zamanını, belediye ve hizmet sayısını ve değişikliklerini listeliyor.
- **İstatistik** sayfası belediyelerin değişiklikleri haftanın hangi günü ve saatinde yaptığını gösteriyor. Örneğin
  "hafta içi mesai saatinde %…". Ayrıca e-Devlet'in "toplu değişiklikler"ini listeliyor.

**Önem: 3/10.** İçerikte hata ya da gizli bilgi yok. Soru, bu sayfaların hedef kitleye uyup uymadığı.

**Neden müdahale edilmeli:** Son kullanıcı (belediye çalışanı) için asıl sayfalar Son değişiklikler, Belediyeler,
Hizmetler ve Karşılaştır. Taramalar, sistemin düzenli çalışıp çalışmadığını izlemek için. İstatistik ise belediyelerin
çalışma alışkanlıkları hakkında yorum içeriyor ("mesai saatinde"). Bu yorum dışarıdan bakan biri tarafından
değerlendirme gibi okunabilir.

**Müdahale edilmezse risk:** Menüde altı sayfa olunca kullanıcı aradığını daha zor bulur. İstatistik sayfası bir
belediyeyle paylaşıldığında "mesai dışında değişiklik yapıyorsunuz" gibi istenmeyen bir yoruma yol açabilir.

**Yapılırsa ne kazanç olacak:** İki sayfa menüden kaldırılabilir ya da yalnız `#/taramalar` adresiyle açılır
bırakılabilir. Menü dört sayfaya iner. Ancak bu sayfalar sizin ve ekibin işine yarıyor olabilir. Kaldırma kararı
size ait olduğu için değiştirilmedi.

## 9. "Şimdi tara" düğmesi (3/10, karar bekliyor)

**Tespit:** `ayarlar.json` içinde `tetikleme_url` doldurulursa, sitedeki herkes "Şimdi tara" düğmesini görür ve
basabilir (`taramaButonunuKur`). Şu an bu alan boş; düğme görünmüyor. Kötüye kullanıma karşı sunucu tarafında
30 dakika sınırı var (`.github/workflows/tarama.yml:54`, `--en-az-aralik 30`). Adres de `ayarlar.json` içinde açıkça
duruyor.

**Önem: 3/10.** Şu an etkisiz. Sunucu tarafındaki sınır kötüye kullanımı büyük ölçüde önlüyor.

**Neden müdahale edilmeli:** Tarama başlatmak bir yönetim işlemi. Her ziyaretçinin bunu yapabilmesi, tarama
kotalarının (GitHub Actions dakikaları) ziyaretçilere bağlı tükenmesi demek.

**Müdahale edilmezse risk:** Adres doldurulduğunda, her 30 dakikada bir tarama tetiklenebilir. Her tarama 15–25
dakika sürdüğü için GitHub Actions dakikaları beklenenden hızlı harcanır.

**Yapılırsa ne kazanç olacak:** Düğme kaldırılır ya da yalnız `?yonetici` gibi bir adresle görünür hâle getirilir.
Tarama yalnız yöneticinin elinde kalır. Şu an kapalı olduğu için değiştirilmedi.

## 10. `durum.json` içindeki iç alanlar (2/10, karar bekliyor)

**Tespit:** Herkese açık `durum.json` dosyalarında arayüzün göstermediği alanlar da var: `kaynak` (bulunma yolu),
`son_hata`, `hizmet_surumu`, `ayristirici_surumu`.

**Önem: 2/10.** Bu alanlar gizli değil ve arayüzde görünmüyor. Ayrıca tarayıcı bunları bir sonraki taramada
okuyor; ayırmak tarama kodunu değiştirmeyi gerektirir.

**Neden müdahale edilmeli:** Bulgu 7'deki gibi, yayınlanan dosyada iç bilgiler kalıyor.

**Müdahale edilmezse risk:** Pratik bir etkisi beklenmiyor.

**Yapılırsa ne kazanç olacak:** Yayınlanan veri yalnız sitenin kullandığı alanlarla sınırlanır. Maliyeti kazancından
yüksek göründüğü için öncelik verilmedi.

## 11. `ayarlar.json` açıklaması (1/10, karar bekliyor)

**Tespit:** `docs/ayarlar.json` içinde `_aciklama` alanı var: "…adres (n8n webhook veya Cloudflare Worker)…
Ayrıntılar: belgeler/simdi-tara.md".

**Önem: 1/10.** Yalnız dosyayı doğrudan açan biri görebilir.

**Neden müdahale edilmeli:** Kullanılan altyapıyı ve depodaki belge yolunu dışarıya anlatıyor.

**Müdahale edilmezse risk:** Pratik bir risk yok.

**Yapılırsa ne kazanç olacak:** Açıklama `belgeler/simdi-tara.md`'ye taşınabilir; dosyada yalnız `tetikleme_url`
kalır. Etkisi çok küçük olduğu için yapılmadı.

---

## Yapılan değişiklikler (bu dal)

- `docs/uygulama.js`:
  - Hizmet türü süzgeci yalnız Hizmetler sayfasında bırakıldı.
  - Okunamayanlar tablosu (`okunamayanKarti`, `okunamayanlariKur`) kaldırıldı.
  - "Bulunma yolu" (`KAYNAK_YOLU`) kaldırıldı.
  - Taramalar, tarama şeridi ve tarama ayrıntısından okunamayan sayfa bilgisi kaldırıldı.
  - Geliştirici notu ve GitHub Actions talimatları kaldırıldı.
- `docs/stil.css`: kullanılmayan `.serit a.hata` ve `.serit-anahtar .k-hata` stilleri silindi.
- `docs/index.html`: önbellek sürümleri artırıldı (`stil.css?v=18`, `uygulama.js?v=19`).
- `belgeler/ebelediye.md`: hata ayrıntılarının sitede gösterilmediği ve nerede bulunacağı yazıldı.

**Doğrulama:** Tüm sayfalar e-Devlet ve e-Belediye kaynaklarıyla tarayıcıda açıldı. Sayfa metinlerinde
"okunamadı", "GitHub", "Actions", "Bulunma yolu", "tarayici/" ve "Timeout" ifadeleri aranıp hiçbirinin
kalmadığı görüldü. Konsolda hata yok. Hizmetler sayfasındaki süzgeç çalışıyor (Kuruma Ait: 8 hizmet).
Diğer sayfalarda süzgeç yok.
