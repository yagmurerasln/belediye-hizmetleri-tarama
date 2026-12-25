# Devir teslim: Belediye Hizmetleri Tarama

Bu belge projenin son durumunu ve Claude'a (Claude Code / claude.ai) verilecek hazır promptları içerir.
Promptları olduğu gibi kopyalayıp `[köşeli parantez]` içindeki yerleri doldurmanız yeterli.

Durum tarihi: **25 Aralık 2026**

---

## 1. Proje ne yapıyor?

Türkiye'deki belediyelerin sunduğu dijital hizmetleri otomatik toplar ve değişiklikleri izler.

| Kaynak | Nereden | Ne sıklıkla |
|---|---|---|
| **e-Devlet** | `turkiye.gov.tr/belediyeler` sayfasındaki belediye hizmetleri | Günde 2 kez (~08:00, ~16:30) + yedek denemeler |
| **e-Belediye** | Belediyelerin kendi e-Belediye portalları | Günde 1 kez (sabah) |

Cevapladığı sorular:

- Hangi belediye hangi hizmeti **ne zaman ekledi / kaldırdı**?
- Bir belediyede olup bizde olmayan hizmetler neler?
- Hangi hizmetler yaygın, hangileri az belediyede bulunan **özgün** hizmetler?

Sonuçlar GitHub Pages sitesinde görülür (Settings → Pages'te adres yazar), Excel çalışma dosyasına işlenir ve
değişiklik olunca e-posta gelir.

## 2. Son durum (sayılar)

### e-Devlet taraması
- Son tarama: **25.12.2026 03:28 UTC**, toplam **212 tarama** yapıldı (ilki 12.10.2026).
- **81 il, 564 belediye, 4.813 hizmet** (il, ilçe ve belde belediyeleri dahil).
- Kayıtlı değişiklik olayı: **309**
  - 222 hizmet eklendi, 68 hizmet kaldırıldı, 1 hizmet adı değişti
  - 15 belediye eklendi, 3 belediye çıkarıldı

### e-Belediye taraması
- Son tarama: **24.12.2026 07:52 UTC**, toplam 17 tarama.
- Taranan belediye: **1.408** (DETSİS listesiyle beldeler dahil).
- Hizmetleri okunan: **549 belediye, 6.056 hizmet** (4'ü JavaScript ile çizilerek okundu).
- Portalı bulunamayan: **707**, portalı bulunup okunamayan: **169**.
- Kayıtlı olay: 441 (çoğu ilk görülme; 107 hizmet eklendi, 118 kaldırıldı).
- Elle girilmiş portal adresi: **255** (`tarayici/ebelediye_adresleri.json`, bunların 17'si `null` = portalı yok).

### Yarım kalan iş: elle portal adresi girme
`elle_girilecek_ebelediyeler.md` dosyasında liste var. Üç bölüm:

1. **Portal hiç bulunamadı (635):** asıl iş burası. Son durum: 87 adres girildi, 8 `null`, **540 bekliyor**.
2. **Aday bulundu ama reddedildi (181):** adres doğrulamadan geçmemiş, elle kontrol gerekir.
3. **Elle adres girmek çözmez (102):** portal var ama okunamıyor (JavaScript, giriş zorunlu vb.).

Adres girme biçimi (`tarayici/ebelediye_adresleri.json`):
```json
"kisa-ad-belediyesi": "https://ebelediye.ornek.bel.tr/",
"portali-olmayan-belediyesi": null
```

### Sonraki adımlar (yol haritasından)
- Elle adres listesini bitirmek (yukarıda).
- Hizmetleri kategorilere ayırmak (vergi, imar, sosyal…).
- Zaman içinde hizmet sayısı grafiği.

## 3. Nerede ne var?

| Yer | İçerik |
|---|---|
| `tarayici/` | Python tarayıcı (`calistir.py` e-Devlet, `ebelediye.py` e-Belediye) |
| `docs/` | Site; `docs/veri/` tarama sonuçları (elle düzenlenmez) |
| `docs/veri/ebelediye/` | e-Belediye sonuçları, `okunamayanlar.json` |
| `excel/e-devlet-calismasi.xlsm` | Otomatik güncellenen Excel çalışma dosyası |
| `.github/workflows/` | Zamanlanmış taramalar (`tarama.yml`, `ebelediye.yml`), testler |
| `belgeler/` | Ayrıntılı belgeler (kurulum, e-posta, Excel, e-Belediye, taşıma) |
| `elle_girilecek_ebelediyeler.md` | Elle portal adresi girilecek belediyeler listesi |

Sık komutlar:
```bash
make tara IL=bursa        # tek il e-Devlet deneme taraması
make ebelediye IL=bursa   # tek il e-Belediye deneme taraması
make site                 # siteyi yerelde aç: http://localhost:8000
make test                 # testler
```

Elle tarama: GitHub → **Actions → Belediye taraması** (veya **e-Belediye taraması**) → **Run workflow**.

**Önemli:** Depoyu başka bir hesaba/organizasyona taşımak gerekirse önce `belgeler/tasima.md`'yi okuyun
(e-posta secret'ları ve Pages ayarı yeniden girilmeli).

---

## 4. Hazır promptlar

Claude Code'da bu depo açıkken kullanın. Claude depodaki dosyaları kendisi okur; ayrıca açıklama gerekmez.

### 4.1 Durum özeti almak
```
Bu depodaki belediye hizmet taramasının son durumunu özetle: son e-Devlet ve e-Belediye
taramalarının tarihi, belediye ve hizmet sayıları, son [7] günde eklenen/kaldırılan hizmetler
(belediye adı, il, hizmet adı, tespit tarihi). Kaynak: docs/veri/ ve docs/veri/ebelediye/ altındaki
JSON dosyaları. Sonucu Türkçe, tablo halinde ver.
```

### 4.2 Belirli belediyelerin hizmetlerini çıkarmak
```
[Ankara, Antalya, Aydın] illerindeki belediyelerin e-Devlet ve e-Belediye hizmetlerini çıkar.
Her belediye için: belediye adı, il, tür (büyükşehir/il/ilçe/belde), hizmet adı, kaynak
(e-Devlet / e-Belediye). docs/veri/durum.json ve docs/veri/ebelediye/durum.json dosyalarını kullan.
Sonucu bir Excel dosyası (.xlsx) olarak ver; her il ayrı sayfada olsun.
```

### 4.3 Karşılaştırma ("bizde olmayan hizmetler")
```
[Bursa Büyükşehir Belediyesi]'ni ana belediye kabul et. Diğer [büyükşehir] belediyelerinde olup
bizde olmayan e-Devlet hizmetlerini, kaç belediyede bulunduğu ve oranıyla listele. Ayrıca yalnız
bizde olan hizmetleri ayrı tabloda göster. Veri: docs/veri/durum.json.
```

### 4.4 Yeni / kaldırılan hizmet raporu
```
[01.12.2026] ile [bugün] arasında e-Devlet'te ve e-Belediye'de eklenen, kaldırılan ve adı değişen
hizmetleri listele (docs/veri/olaylar.json ve docs/veri/ebelediye/olaylar.json). Belediye, il,
hizmet, olay türü ve tespit aralığını ("önceki tarama – tespit") yaz. En çok değişiklik olan
5 belediyeyi ayrıca belirt.
```

### 4.5 Yaygın ve özgün hizmetler
```
e-Devlet verisinde (docs/veri/durum.json) en yaygın 20 hizmeti ve en az belediyede bulunan
(özgün) 20 hizmeti, sunan belediye sayısı ve yüzdesiyle listele. Özgün hizmetlerde hangi
belediyelerin sunduğunu da yaz.
```

### 4.6 Elle e-Belediye adresi girmeye devam
```
elle_girilecek_ebelediyeler.md dosyasındaki "Portal hiç bulunamadı" bölümünde adresi boş olan
ilk [30] belediye için resmi internet sitelerinde e-Belediye / online işlemler portalını ara.
Bulduklarını tarayici/ebelediye_adresleri.json'a ekle, portalı yoksa null gir, emin olmadıklarını
ayrı listede bana sor. Ardından elle_girilecek_ebelediyeler.md'deki "Durum:" satırını güncelle.
Değişiklikleri commit edip push et.
```

### 4.7 Excel çalışma dosyasını kontrol / güncelleme
```
excel/e-devlet-calismasi.xlsm dosyasını docs/veri/durum.json ile karşılaştır. Excel'de X'i olmayıp
e-Devlet'te bulunan veya tersi olan hizmetleri listele. Dosyanın biçimini bozmadan düzelt
(tarayici/excel.py'deki mantığı kullan) ve yaptığın değişiklikleri özetle.
```

### 4.8 Tarama hata verdiyse
```
GitHub Actions'taki son "[Belediye taraması / e-Belediye taraması]" çalışması başarısız oldu
(veya hata_sayisi arttı). Son çalışmanın günlüğünü ve docs/veri/taramalar.json'daki hataları incele,
sebebini bul. e-Devlet sayfa yapısı değiştiyse tarayici/ayristir.py'yi düzelt, testleri çalıştır
(make test) ve düzeltmeyi ayrı bir dalda push et.
```

---

### 4.9 Sunum hazırlamak

claude.ai'de (veya Claude Code'da) kullanın. Önce 4.1 veya 4.4 ile veriyi aldırıp aynı sohbette devam etmek
en iyi sonucu verir.

**Genel durum sunumu**
```
Belediye hizmetleri tarama projesinin sonuçlarıyla [8–10] slaytlık bir sunum hazırla (Slides).
Hedef kitle: [belediye yöneticileri / ekip toplantısı]. Dil: Türkçe.

Slaytlar:
1. Başlık: "e-Devlet ve e-Belediye Hizmetleri – Güncel Durum", tarih
2. Proje ne yapıyor (2 kaynak, günlük otomatik tarama, değişiklik takibi)
3. Genel sayılar: il, belediye, hizmet sayısı (e-Devlet ve e-Belediye ayrı)
4. Son [ay]da eklenen hizmetler (en dikkat çekici 10 tanesi)
5. Kaldırılan hizmetler
6. En yaygın hizmetler (grafik)
7. Özgün hizmetler (az belediyede olan, örnek belediyelerle)
8. [Belediyemiz]de olmayıp diğerlerinde yaygın olan hizmetler (öneriler)
9. Sınırlar ve yarım kalan işler (portalı bulunamayan belediyeler)
10. Sonraki adımlar

Veriyi depodaki docs/veri/ JSON dosyalarından al, sayıları uydurma. Her slaytta az metin, büyük
sayı veya grafik olsun. Kaynak notu ekle: "Kaynak: turkiye.gov.tr, belediye e-Belediye portalları".
```

**Tek belediyeye özel sunum**
```
[Bursa Büyükşehir Belediyesi] için 5 slaytlık kısa bir sunum hazırla: mevcut e-Devlet ve
e-Belediye hizmet sayısı, son eklenen/kaldırılan hizmetler, benzer [büyükşehirlerle] karşılaştırma,
bizde olmayan yaygın hizmetler (öneri listesi), sonuç. Veri: docs/veri/. Türkçe, sade tasarım.
```

**Mevcut sunumu güncellemek**
```
"[e-Devlet Hizmetlerimiz – Mevcut, Yeni ve Bekleyen]" sunumumu en güncel tarama verisiyle güncelle.
Yapıyı ve tasarımı koru, yalnız sayıları, tarihleri ve eklenen/kaldırılan hizmet listelerini değiştir.
Neyin değiştiğini bana madde madde yaz.
```

Mevcut sunumlar (claude.ai artifact olarak, ilk sahibin hesabında):
- e-Devlet Hizmetlerimiz – Mevcut, Yeni ve Bekleyen (8 Aralık 2026)
- e-Devlet Hizmetleri – Güncel Durum (9 Kasım 2026)

> Bu artifact'lar ilk sahibin hesabındadır. Devralan kişinin görebilmesi için paylaşılmaları ya da
> yukarıdaki promptla yeniden oluşturulmaları gerekir.

---

## 5. Prompt yazarken ipuçları

- **Kaynağı söyleyin:** "docs/veri/durum.json'dan al" demek, Claude'un sayıları uydurmasını önler.
- **Biçimi söyleyin:** tablo, Excel, Slides, Markdown, e-posta metni…
- **Kapsamı daraltın:** il, belediye, tarih aralığı verin.
- **Değişiklik isterken:** "commit edip push et" demezseniz Claude yalnız yerelde değiştirir.
- **Kontrol edin:** Önemli sayıları sitedeki ilgili sayfayla karşılaştırın.
