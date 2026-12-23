# e-Belediye Hizmetleri İncelemesi (23 Aralık 2026)

**Kapsam:** Sitedeki `?kaynak=ebelediye#/hizmetler` listesi ve kaynağı `docs/veri/ebelediye/durum.json` (22.12.2026 taraması).
Listedeki 1006 hizmet adının tamamı okundu; şüpheli adların adresleri ve hangi portal yazılımından geldiği incelendi.

**Sonuç:** Kurallar düzeltildi. Aşağıdaki sayılar yeni kurallar mevcut veriye uygulanarak hesaplandı. Sitedeki veri,
düzeltme `main` dalına alındıktan sonraki ilk e-Belediye taramasında güncellenir.

| | Önce | Sonra |
|---|---|---|
| Farklı hizmet adı | 1006 | 753 |
| Belediye–hizmet kaydı | 6055 | 5444 |
| Hizmeti görünen belediye | 549 | 540 |
| En fazla 5 belediyede olan ("özgün") hizmet | 842 | 602 |

| # | Bulgu | Önem | Durum |
|---|-------|------|-------|
| 1 | Giriş ekranları, menü sekmeleri ve form düğmeleri hizmet sayılıyor | 8/10 | Düzeltildi |
| 2 | Haberler, ilanlar ve müdürlük sayfaları hizmet sayılıyor | 7/10 | Düzeltildi |
| 3 | Aynı hizmet farklı yazımlarla ayrı satırlarda | 7/10 | Düzeltildi |
| 4 | Okunamayan portalın eski, hatalı kaydı listede kalıyor | 6/10 | Düzeltildi |
| 5 | Bozuk harfler ve simge adları hizmet adına karışmış | 4/10 | Düzeltildi |
| 6 | Hizmet bağlantılarında oturum kimliği (`jsessionid`) | 3/10 | Düzeltildi |
| 7 | Benzer adlı hizmetlerin hangilerinin aynı olduğu belirsiz | 5/10 | Karar bekliyor |

## 1. Giriş ekranları, menü sekmeleri ve form düğmeleri hizmet sayılıyor

- **Tespit:** 201 belediyede 394 kayıt. Örnekler: "Sorgulama İşlemleri" (93 belediye), "E-Posta Doğrulama Linki" (91),
  "Cep Telefonu Doğrulama" (58), "Paydaş Kurum Sistemi" (34), "Personel Portalı" (20), "Tapu Dairesi Girişi" (20),
  "OdemeNoktalari" (13), "Makbuz Test", "Kullanıcı Yönetimi". Ağın portalında doğrulandı: "Sorgulama İşlemleri"
  `href="#"` olan bir menü sekmesidir; altındaki ekranlar zaten ayrıca listeleniyor.
- **Önem: 8/10.** Listenin en üst sıralarını ve yüzlerce belediyenin hizmet sayısını etkiliyor.
- **Neden müdahale edilmeli:** Genel okuyucu, metninde "sorgu", "doğrula", "tapu" gibi kök geçen her bağlantıyı alıyor.
  Aynı yazılımı kullanan bütün belediyelerde aynı yanlış tekrarlandığı için hata, yaygın bir hizmet gibi görünüyor.
- **Müdahale edilmezse risk:** "Bizde olmayan hizmetler" karşılaştırması belediyeye personel girişini ya da bir menü
  sekmesini eksik hizmet olarak gösterir; karar veren kişi olmayan bir eksiği gidermeye çalışır.
- **Yapılınca kazanç:** Karşılaştırma ve yaygınlık sayıları yalnız vatandaşın kullanabildiği ekranlara dayanır.

## 2. Haberler, ilanlar ve müdürlük sayfaları hizmet sayılıyor

- **Tespit:** Portalı belediye sitesinin içinde olan 56 belediyede 182 kayıt. Örnekler: "Ada Hayat Kendini Göstermeye
  Başladı", "Karabiga'da Zincir Marketlere Zabıta Denetimi", "AZİZİYE MAHALLESİ 381 ADA İMAR UYGULAMASI", "Zabıta
  Amirliği", "Stratejik Plan".
- **Önem: 7/10.** Daha az belediyeyi etkiliyor ama yanlışlar çok görünür ve "özgün hizmet" süzgecini dolduruyor.
- **Neden müdahale edilmeli:** Site içi sayfada haber ve ilan bağlantıları da okunuyor; "ada", "imar", "temizlik"
  kelimeleri haber başlıklarında da geçiyor. Haberler sık değiştiği için her taramada yeni sahte kayıt oluşabilir.
- **Müdahale edilmezse risk:** Her yeni haber "yeni hizmet eklendi" olarak listeye ve bildirim e-postalarına girebilir;
  alıcılar gerçek değişiklikleri de okumamaya başlar.
- **Yapılınca kazanç:** Özgün hizmet süzgeci 842'den 602'ye iniyor. Mevcut 427 olaydan 40 sahte olay da çıkıyor.
  Yalnız haber ya da ilan bulunan 9 belediye (Akşehir, Boyabat, Eğirdir, Fatih, Gebze, Karabiga, Kazancı, Tillo, Ulus)
  listeden çıkıyordu. **Güncelleme:** Gebze (36 hizmet), Fatih (10) ve Akşehir (3) artık doğru okunuyor. Karabiga ve
  Kazancı'nın portal adresi eklendi, okunabildiği henüz doğrulanamadı. Boyabat, Tillo ve Ulus'un e-Belediye düğmesi
  yalnız e-Devlet'e gidiyor; hizmetleri e-Devlet kaynağında görünür. Eğirdir'in portalı bilinmiyor.

## 3. Aynı hizmet farklı yazımlarla ayrı satırlarda

- **Tespit:** Hizmetler ada göre eşleştiği için "Borç Sorgula & Öde", "Borç Sorgulama / Ödeme" ve "Borç Sorgulama ve
  Ödeme Sistemi" ayrı satırlardı. "Borç Sorgulama ve Ödeme" 15 belediye görünüyordu, gerçekte 63. "İşyeri Ruhsat
  Başvurusu" 1 değil 9 belediyede.
- **Önem: 7/10.** "Kaç belediyede" sayısı sitenin temel cevabı ve yaygın hizmetlerde birkaç kat eksik çıkıyordu.
- **Neden müdahale edilmeli:** Eşleşme anahtarı adın kendisi; tek harflik fark ayrı hizmet üretiyor.
- **Müdahale edilmezse risk:** Hizmeti başka adla sunan belediye "bu hizmet yok" diye görünür; yaygın hizmet nadir sanılır.
- **Yapılınca kazanç:** Sayılar gerçeğe yaklaşır. Birleştirme listesi tek yerde (`ebelediye_temizle.py`, `ES_ADLAR`)
  ve elle denetlenebilir.

## 4. Okunamayan portalın eski, hatalı kaydı listede kalıyor

- **Tespit:** Portal o gün açılmazsa önceki kaydı korunuyor (`fark.py`); yeni süzme kuralları yalnız yeni okunan
  sayfalara uygulanıyordu.
- **Önem: 6/10.** Kendi başına yanlış üretmiyor ama düzeltilen yanlışların kalıcı olmasına yol açıyor.
- **Neden müdahale edilmeli:** Yurt dışı erişimini engelleyen portallar haftalarca okunamayabilir.
- **Müdahale edilmezse risk:** Kural düzeltilse de o belediyelerin yanlış hizmetleri sitede kalır.
- **Yapılınca kazanç:** Aynı kurallar her kayıtta saklanan veriye ve olaylara da uygulanır; elle veri düzeltmek gerekmez.

## 5. Bozuk harfler ve simge adları hizmet adına karışmış

- **Tespit:** "credit_card Hızlı Ödeme chevron_right" (Muratpaşa), "?deme Bilgileri" (Karaman), "Cenaze ��lemleri"
  (Evren), "İmar Durumu Hizmete Git" (Burdur Kemer), "e-Ödeme (*)". Karaman'da bozukluk portalın kendi verisinde.
- **Önem: 4/10.** Az sayıda belediye; anlam çoğunlukla tahmin edilebiliyor.
- **Neden müdahale edilmeli:** Bozuk ad diğer belediyelerdeki doğru adla eşleşmiyor ve sayıyı bölüyor.
- **Müdahale edilmezse risk:** Muratpaşa'nın bütün hizmetleri yalnız Muratpaşa'da varmış gibi görünür.
- **Yapılınca kazanç:** Bu hizmetler ortak satırlarına bağlanır. Evren'in karakter kodlaması bu ortamdan siteye
  erişilemediği için canlı denenmedi; sahte bir windows-1254 sayfasıyla test edildi.

## 6. Hizmet bağlantılarında oturum kimliği

- **Tespit:** 313 bağlantıda taramanın oturum kimliği (`;jsessionid=...`) kayıtlıydı.
- **Önem: 3/10.** Çoğu portal eski oturumu yok sayar; bazılarında bağlantı açılmayabilir.
- **Neden müdahale edilmeli:** Kimlik her taramada değişir; adresler de gereksiz yere her gün değişmiş olur.
- **Müdahale edilmezse risk:** Siteden portala giden kullanıcı "oturumunuz sona erdi" sayfasıyla karşılaşabilir.
- **Yapılınca kazanç:** Bağlantılar kalıcı olur, günlük veri farkı küçülür.

## 7. Benzer adlı hizmetlerin hangilerinin aynı olduğu belirsiz

- **Tespit:** "Arsa m2 Değerleri" (92), "Arsa Birim Değerleri" (75), "Arsa (m2) Rayiç Değerleri" (31); "Bina Maliyetleri"
  (90), "Bina İnşaat Maliyet Bedeli" (90), "İnşaat Maliyet Bedelleri" (50) büyük olasılıkla aynı bilgidir, ama yalnız
  addan kesin söylenemez. Bu yüzden birleştirilmedi.
- **Önem: 5/10.** Yaygın hizmetlerde yanıltıcı; ama yanlış birleştirme de aynı ölçüde zararlı.
- **Neden müdahale edilmeli:** Her yazılım firması aynı ekrana kendi adını veriyor; ayrım belediyeden değil firmadan geliyor.
- **Müdahale edilmezse risk:** Karşılaştırmada farklı firmayla çalışan iki belediye, aynı hizmeti sunduğu halde farklı görünür.
- **Yapılınca kazanç:** Karşılaştırma firmadan bağımsız olur. Hangi adların aynı olduğunu bilen biri onaylarsa `ES_ADLAR`'a
  satır eklemek yeterlidir.
