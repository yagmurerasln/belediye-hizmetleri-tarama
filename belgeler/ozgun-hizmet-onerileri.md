# Yıldırım Belediyesi – Özgün e-Hizmet Önerileri

Tarih: 8 Aralık 2026 · Veri: 7 Aralık 2026 22:01 UTC taraması

## Kapsam ve yöntem

- **Yıldırım'ın e-Devlet'teki mevcut durumu:** 28 hizmet (borç, beyan, sicil, emlak, imar durumu, ruhsat,
  kütüphane, kurs, etkinlik, nikâh salonu, vefat, çöp toplama bilgisi, barınak, bilgilendirilme isteği vb.).
- **"Özgün" sayılma ölçütü.** Bir öneri şu üç kaynağın hiçbirinde yoksa listeye girdi:
  1. Taranan **561 belediyenin** e-Devlet'teki **80 farklı hizmeti** (`docs/veri/durum.json`).
  2. Excel çalışmasındaki "EKLENECEK HİZMETLER", "ÖRNEK E-BEL HİZMETLERİ", "e-belediye hizmetleri" ve
     "BŞ E BELEDİYE" sayfaları. Kazı ruhsatı, işgaliye, muhtar talepleri, tescilli yapılar, otopark, tabela,
     kurum randevusu ve spor tesisi rezervasyonu bu sayfalarda bulunduğu için listeye **alınmadı**.
  3. Zaten çıkarılmış olan eksik hizmetler listesi.
- **Önem puanı (10 üzerinden):** Kaç vatandaşı ve birimi etkilediği, Yıldırım'a ne kadar uyduğu ve hayata
  geçirmenin ne kadar kolay olduğu birlikte değerlendirildi. Puanlar birbiriyle karşılaştırılabilir.
- **Sınır:** Veri, hizmetin yalnızca e-Devlet'te **olmadığını** gösterir. Bir belediyenin kendi sitesinde
  benzer bir hizmet sunup sunmadığı taranmadı. Vatandaşın bu hizmete ne kadar ihtiyaç duyduğu da ölçülmedi.
  Karar vermeden önce Yıldırım'ın kendi Talep/Öneri ve Beyaz Masa kayıtlarıyla doğrulanmalıdır.

## Özet

| # | Hizmet | Puan | Sorumlu birim (öneri) | Altyapı |
|---|---|---|---|---|
| 1 | Binam – Bina Dijital Karnesi Sorgulama | 9 | İmar, Plan Proje, Kentsel Dönüşüm | MİS + Netcad (çoğu veri var) |
| 2 | Bu Adreste İşyeri Açılır mı? Ön Uygunluk Sorgulama | 8 | Zabıta (Ruhsat), Plan Proje | Ruhsat ve imar verisi var |
| 3 | Sokağım Temiz mi? Kanıtlı Temizlik Durumu Sorgulama | 8 | Temizlik İşleri, Bilgi İşlem | GoPro çöp algılama projesi |
| 4 | Mahalle Hizmet Karnesi | 7 | Strateji, Ar-Ge | Talep sistemi + iş emirleri |
| 5 | Yol ve Kaldırım Hasarı Onarım Takibi | 7 | Fen İşleri, Bilgi İşlem | GoPro projesinin sonraki modülü |
| 6 | Mahalle Bütçesi Oylaması (Katılımcı Bütçe) | 6 | Strateji, Muhtarlık İşleri | e-Devlet kimlik doğrulama |
| 7 | Kurban Satış ve Kesim Yeri Randevusu | 5 | Veteriner, Zabıta | Yeni, basit randevu modülü |
| 8 | Alet Ödünç Kütüphanesi Başvurusu | 4 | Kütüphane, Sosyal Hizmetler | Mevcut kütüphane üyeliği |

---

## 1. Binam – Bina Dijital Karnesi Sorgulama · 9/10

**Tespit:** 561 belediyenin hiçbirinde bir binanın tüm belediye kayıtlarını tek ekranda gösteren bir hizmet yok.
Yıldırım'ın e-Devlet'teki hizmetleri bu bilgileri ayrı ayrı veriyor: *İmar Durum Bilgisi*, *Ruhsat İşlemleri*,
*Emlak Vergisi Bildirimi*, *Arsa m² Birim Değeri*. Excel'de "Bina Aşınma Oranları" ve "İmar Başvuru ve Proje
İşlemleri" için MİS sütunu **"var"**, e-İmar için **"netcad"**. Yani verinin çoğu belediyede zaten mevcut.

Önerilen ekran: Vatandaş adresini veya ada/parsel numarasını girer ve şunları görür:
- yapı ruhsatı ve iskân (yapı kullanma izni) tarihleri,
- imar durumu, askıdaki plan değişikliği olup olmadığı,
- riskli yapı / kentsel dönüşüm süreci ve hangi aşamada olduğu,
- asansör muayene durumu,
- tescilli ya da koruma alanında olup olmadığı,
- emlak vergisi değeri.

**Puan gerekçesi:** Ev sahipleri, kiracılar, alıcılar, emlakçılar ve müteahhitler gibi çok geniş bir kesimi
ilgilendiriyor. Verinin çoğu hazır, ayrıca deprem riski nedeniyle gündemde olan bir konu.

**Neden yapılmalı:** Bugün bir vatandaş "Bu bina güvenli ve yasal mı?" sorusunun cevabını almak için İmar,
Plan Proje ve Kentsel Dönüşüm birimlerine ayrı ayrı başvuruyor. Kayıtlar dağınık olduğu için masaya dilekçe
ve telefon olarak geliyor. Yıldırım'da eski ve yoğun bir yapı stoku bulunuyor, kentsel dönüşüm de sürüyor.
Bu nedenle sorgu sayısı yüksek, sorulanlar da tekrar eden sorular.

**Yapılmazsa risk:** Kayıtların dağınık olması üç birimin iş yükünü artırmaya devam eder. Vatandaş, riskli
yapı bilgisini ancak satın alma ya da kiralamadan sonra öğrenebilir; bu da şikâyete ve itiraza dönüşür.
Bir deprem sonrasında bu bilgiye yönelik talep birden çok artar ve birimler sorulara yetişemez.

**Kazanç:** Tek sorgu ile üç birime gelen tekrar eden bilgi talepleri azalır. Satış ya da kiralama öncesinde
vatandaş binanın durumunu görebilir. Türkiye'de e-Devlet üzerinden bunu sunan **ilk belediye** olunur.
Veriler zaten MİS ve Netcad'de bulunduğu için işin büyük kısmı yeni bir sistem kurmak değil, mevcut verileri
tek ekranda birleştirmektir.

## 2. Bu Adreste İşyeri Açılır mı? Ön Uygunluk Sorgulama · 8/10

**Tespit:** Yıldırım'da *Ruhsat İşlemleri* hizmeti var. Ancak bu hizmet başvuru yapıldıktan sonra kullanılıyor.
Başvurudan **önce**, "bu adreste bu faaliyet yapılabilir mi?" sorusunu yanıtlayan bir hizmet 561 belediyenin
hiçbirinde yok. Excel'de "İşyeri Açma / İşletme Bilgileri" bir bilgilendirme sayfası; adres ve faaliyet koduna
göre bir sorgulama yapmıyor.

Önerilen hizmet: Vatandaş adres ve faaliyet türünü (NACE kodu) girer. Sistem şunları gösterir:
- imar kullanım kararı (konut alanı mı, ticaret alanı mı),
- mesafe kuralları (okul, ibadethane vb. yakınlığı),
- gereken belgelerin listesi,
- tahmini harç tutarı,
- sonuç: "uygun", "koşullu uygun" veya "uygun değil".

**Puan gerekçesi:** Yıldırım'da çok sayıda küçük esnaf ve atölye var. Sorgu basit ve tekrar eden türden.
Ruhsat ile imar verisi MİS'te bulunuyor.

**Neden yapılmalı:** Esnaf genellikle kira sözleşmesini imzaladıktan, tadilat yaptıktan sonra ruhsat
başvurusuna geliyor. İmar kullanım kararına uymayan başvurular reddediliyor ya da uzun yazışmalara dönüşüyor.

**Yapılmazsa risk:** Ret alan esnaf hem para kaybediyor hem de belediyeye kızgın kalıyor. Ruhsatsız
faaliyet ve zabıta denetim yükü artıyor. Zabıta ile Plan Proje, aynı soruyu telefonda cevaplamaya devam ediyor.

**Kazanç:** Uygun olmayan başvurular daha başvuru yapılmadan önlenir, ruhsat dosyalarının kapanma süresi
kısalır. Esnaf, sözleşme imzalamadan önce riskini görür. Ayrıca "yatırımcı dostu ilçe" diye somut bir
mesaj verilebilir.

## 3. Sokağım Temiz mi? Kanıtlı Temizlik Durumu Sorgulama · 8/10

**Tespit:** Yıldırım'da *Çöp Toplama Bilgisi Sorgulama* hizmeti var (Türkiye'de yalnız 20 belediyede bulunuyor).
Bu hizmet yalnızca **planlanan** toplama saatini gösteriyor. Sahada **gerçekte ne olduğunu** gösteren bir
hizmet hiçbir belediyede yok. Kurumun kendi `gopro-algilama` projesi bu boşluğu dolduracak altyapıyı
hazırlıyor: GoPro videolarından çöp torbalarını YOLO ve BoT-SORT ile tespit ediyor, sonucu CSV, kanıt fotoğrafı
ve harita olarak çıkarıyor.

Önerilen hizmet: Vatandaş sokağını seçer ve şunları görür:
- son tarama tarihi,
- tespit edilen birikme var mıydı,
- birikme ne zaman temizlendi.

Bir de "birikme bildir" düğmesi olur. Kullanıcıya **yalnızca özet bilgi** gösterilir; fotoğraf gösterilmez.

**Puan gerekçesi:** Temizlik, vatandaşın her gün doğrudan gördüğü bir hizmet ve şikâyetlerde başı çekiyor.
Teknik altyapı kurumun kendi elinde. Ancak model henüz geliştirme aşamasında olduğu için puan 8'de bırakıldı.

**Neden yapılmalı:** Temizlik şikâyetleri bugün "gelmediler" ve "geldik" çatışmasına dönüşüyor, iki tarafın
da kanıtı yok. GoPro taramaları hem vatandaşa hem Temizlik İşleri'ne nesnel bir kayıt sağlar. Ayrıca rota
planlamasında hangi sokakların sürekli sorun çıkardığı da görülebilir.

**Yapılmazsa risk:** GoPro projesi yalnızca iç raporlama aracı olarak kalır, yatırımın vatandaşa görünen bir
karşılığı olmaz. Şikâyetler kanıtsız tartışma olarak sürer.

**Kazanç:** Şikâyetlerin "ne zaman temizlendi" kısmı kanıtla kapanır. Tekrar eden sorunlu noktalar
haritada görünür, ekip ve konteyner yerleşimi veriye dayanarak planlanır. Bu hizmet Türkiye'de bir ilk olur.

**KVKK uyarısı:** Kare ve videolarda yüz, plaka ve konum bilgisi bulunur. Vatandaşa yalnızca sokak bazında
özet (tarih ve durum) gösterilmelidir. Fotoğraf yayımlanacaksa yüz ve plakalar bulanıklaştırılmalıdır.
Hizmet açılmadan önce KVKK aydınlatma metni hazırlanmalı ve kurum içi onay alınmalıdır.

## 4. Mahalle Hizmet Karnesi · 7/10

**Tespit:** Yıldırım'da *Günlük Faaliyet Planı* (yapılacak işler) ve *Bilgilendirilme İsteği* hizmetleri var.
**Yapılmış** işleri ve **talep çözüm sürelerini** mahalle bazında gösteren bir hizmet hiçbir belediyede yok.
Excel'deki "Muhtar talepleri" kayıtları ise muhtarın talep açmasına yönelik; vatandaşa sonuç göstermiyor.

Önerilen hizmet: Vatandaş mahallesini seçer ve son 12 ay için şunları görür:
- asfalt ve kaldırım çalışmaları (metre olarak),
- park bakımları,
- temizlik sıklığı,
- açılan ve kapanan talep sayısı, ortalama çözüm süresi,
- ilçe ortalamasıyla karşılaştırma.

**Puan gerekçesi:** Etkisi geniş ve şeffaflık açısından güçlü. Ancak iş emri verisinin mahalle bazında
düzenli tutulması gerekiyor. Bu nedenle 1 ve 2 numaralı önerilerden zor.

**Neden yapılmalı:** "Bizim mahalleye hizmet gelmiyor" algısı veri olmadan cevaplanamıyor. Muhtarlar ve meclis
üyeleri de aynı soruyu soruyor.

**Yapılmazsa risk:** Hizmet dağılımına ilişkin tartışmalar algıya dayanarak sürer. Gerçekten geride kalan
mahalleler de veriyle tespit edilemez.

**Kazanç:** Şeffaflık sağlanır ve kaynaklar mahalleler arasında veriye dayanarak dağıtılır. Muhtarlara
somut bilgi verilebilir. Strateji birimi aynı veriyi faaliyet raporunda da kullanabilir.

## 5. Yol ve Kaldırım Hasarı Onarım Takibi · 7/10

**Tespit:** Excel'de yol bakımı yalnızca büyükşehirlerin **bilgi sayfaları** olarak yer alıyor. Hasarı
otomatik tespit edip vatandaşa onarım durumunu gösteren bir hizmet hiçbir belediyede yok. GoPro projesinin
README dosyasında "yol hasarı" modülü sonraki aşamalar arasında planlanmış.

Önerilen hizmet: Çukur ve kaldırım kırığı gibi hasarlar sahada tespit edilir ve haritaya işlenir. Vatandaş bir
sokağın onarım durumunu (tespit edildi, planlandı, onarıldı) sorgular ya da yeni hasar bildirir.

**Puan gerekçesi:** Faydası yüksek. Ancak modül henüz yazılmadığı ve BUSKİ ile Büyükşehir yollarında yetki
ayrımı gerektirdiği için 3 numaralı önerinin bir altında puanlandı.

**Neden yapılmalı:** Hasarlar bugün ancak şikâyet geldiğinde biliniyor. Hasarın ne zamandan beri var olduğu ve
ne zaman giderildiği kayıt altında değil. Kaldırım hasarı, yaya kazalarında belediyeye tazminat davası
açılmasına da yol açabilir.

**Yapılmazsa risk:** Kaza ve tazminat davalarında belediye "hasardan haberdardı, ne zaman onardı" sorusuna
kayıt gösteremez. Fen İşleri ekipleri öncelik sırasını veriye dayanmadan belirler.

**Kazanç:** Hasarın tespit tarihi ve onarım tarihi kayıt altına alınır; bu kayıt hukuki savunmada da
kullanılabilir. Onarımlar önceliğe göre planlanır. Kayıtta yetki alanı tutulduğu için başka kuruma ait yollar
doğrudan ilgili kuruma yönlendirilebilir.

## 6. Mahalle Bütçesi Oylaması (Katılımcı Bütçe) · 6/10

**Tespit:** 561 belediyenin e-Devlet hizmetleri arasında oylama ya da katılımcı bütçe hizmeti yok.
e-Devlet kimlik doğrulaması, "bir kişi bir oy" kuralını ve oy verenin ilçede ikamet ettiğini doğrulamayı
kendiliğinden sağlıyor.

Önerilen hizmet: Her yıl her mahalle için belirli bir tutar ayrılır. Muhtar ve vatandaş önerileri arasından
(park, aydınlatma, oturma grubu vb.) Yıldırım'da ikamet eden kişiler oy verir.

**Puan gerekçesi:** Etkisi orta düzeyde. Hukuki ve teknik açıdan e-Devlet altyapısıyla yapılabilir.
Bütçe ayrılması ise siyasi bir karar gerektiriyor.

**Neden yapılmalı:** Katılım bugün anket ve toplantılarla sınırlı. Kimlik doğrulaması olmadığı için sonuçlar
manipülasyona açık ve temsil gücü düşük.

**Yapılmazsa risk:** Küçük ölçekli mahalle yatırımları, ihtiyaçla değil talebin kimden ve ne kadar yüksek sesle
geldiğine göre belirlenmeye devam eder.

**Kazanç:** Doğrulanmış katılım verisi elde edilir. Talebin sahiplenilmesi, yatırımın da sahiplenilmesini
sağlar. Türkiye'de e-Devlet üzerinden bunu yapan ilk belediye olunur.

## 7. Kurban Satış ve Kesim Yeri Randevusu · 5/10

**Tespit:** Bu hizmet e-Devlet'te de Excel'deki listelerde de yok. Excel'deki "Hayvan Bakım Randevusu" ve
"Haybulans" kayıtları evcil hayvanlara yönelik.

Önerilen hizmet: Satış alanında yer tahsisi başvurusu yapılabilir, kesim yeri için saat dilimine göre randevu
alınabilir ve kesim yerinin doluluk durumu görülebilir.

**Puan gerekçesi:** Yılda yalnızca birkaç gün kullanılıyor. Ancak o günlerde talep çok yoğun ve hizmeti
kurmak kolay. Bu nedenle orta düzeyde puanlandı.

**Neden yapılmalı:** Kesim alanlarındaki yoğunluk ve kontrolsüz kesimler hem hijyen hem güvenlik sorunu
yaratıyor. Bayram öncesi telefon trafiği Veteriner ve Zabıta'yı tıkıyor.

**Yapılmazsa risk:** Her bayram aynı yoğunluk, şikâyet ve sokakta kesim sorunu yaşanır.

**Kazanç:** Kesim alanlarına geliş zamana yayılır, kontrolsüz kesim azalır. Ekipler önceden kaç kişinin
geleceğini bilerek planlama yapar.

## 8. Alet Ödünç Kütüphanesi Başvurusu · 4/10

**Tespit:** Yıldırım'da kütüphane üyeliği ve katalog tarama hizmetleri e-Devlet'te bulunuyor. Excel'deki
"Oyuncak Kütüphanesi" (Çankaya) ve "Hasta Yatağı" (büyükşehir) örnekleri var. Matkap, merdiven, bahçe aleti
ve dikiş makinesi gibi **aletleri** ödünç veren bir belediye hizmeti hiçbir listede yok.

Önerilen hizmet: Mevcut kütüphane üyeliğine bağlı olarak alet katalogu, rezervasyon ve iade takibi.

**Puan gerekçesi:** Etkisi dar ve sosyal nitelikte. Mevcut kütüphane altyapısı kullanılabileceği için
maliyeti düşük.

**Neden yapılmalı:** Dar gelirli hanelerin ara sıra ihtiyaç duyduğu aletleri satın alması zor. Bu hizmet
sıfır atık ve paylaşım hedefleriyle de uyumlu.

**Yapılmazsa risk:** Ciddi bir risk oluşmaz. Yalnızca ucuz ve görünürlüğü yüksek bir fırsat kaçırılmış olur.

**Kazanç:** Kütüphane kullanımı artar. Sosyal destek, nakit yardıma gerek kalmadan sağlanır. Hizmet basında
kolayca yer bulur.

---

## Önerilen sıra

1. **Hemen başlanabilecekler (veri hazır):** 1 (Binam) ve 2 (İşyeri ön uygunluk). İkisi de MİS'te bulunan
   verileri birleştirerek yapılabiliyor ve en geniş kesimi etkiliyor.
2. **GoPro projesiyle birlikte ilerleyecekler:** 3 (Sokağım temiz mi) ve ardından 5 (Yol hasarı). Model,
   val kümesinde yeterli başarıyı gösterdikten sonra pilot olarak tek bir mahallede başlanabilir.
3. **Yönetim kararı gerekenler:** 4 (Mahalle karnesi) ve 6 (Katılımcı bütçe).
4. **Kolay ve hızlı sonuç verenler:** 7 (Kurban, bayramdan 2 ay önce hazır olmalı) ve 8 (Alet ödünç).
