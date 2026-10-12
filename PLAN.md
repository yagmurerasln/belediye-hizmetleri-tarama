# Belediye Hizmetleri Tarama — Proje Planı

Amaç: Türkiye'deki tüm belediyelerin e-Devlet (turkiye.gov.tr) ve kendi e-belediye
hizmetlerini düzenli tarayıp **hangi belediye, hangi hizmeti, ne zaman ekledi / kaldırdı**
sorusuna cevap veren, belediyeleri birbiriyle **karşılaştırabilen** genel bir araç.

---

## 1. Temel fikir: "Anlık görüntü + fark (snapshot + diff)"

Her taramada her belediyenin hizmet listesi çekilir ve veritabanındaki son durumla
karşılaştırılır:

| Durum                                 | Kaydedilen olay |
|---------------------------------------|-----------------|
| Listede yeni bir hizmet var           | `EKLENDI`       |
| Önceden olan hizmet artık yok         | `KALDIRILDI`    |
| Aynı hizmetin adı/linki değişmiş      | `DEGISTI`       |

**"Ne zaman oldu" konusunda dürüst olmak gerekiyor:** Değişikliğin tam anını bilemeyiz,
sadece iki tarama arasında olduğunu biliriz. Bu yüzden her olay
`önceki tarama tarihi … tespit tarihi` aralığıyla gösterilir. Günlük tarama yapılırsa
hata payı en fazla 1 gündür.

İlk tarama "başlangıç durumu" (baseline) olur; ondan önceki değişiklikler bilinemez.
(İsteğe bağlı: archive.org Wayback Machine kayıtlarından geçmiş tahmini çıkarılabilir.)

---

## 2. n8n gerekli mi?

**Kısa cevap: Çekirdek için hayır. Sadece bildirim katmanı olarak isteğe bağlı.**

| Konu                                         | Kod (Python)          | n8n                         |
|----------------------------------------------|-----------------------|-----------------------------|
| ~1.400 belediye sayfasını döngüyle taramak   | Kolay, hızlı          | Yavaş, hata ayıklaması zor  |
| Fark hesabı, geçmiş saklama                  | Doğal                 | Code node'ları ile yamalı   |
| Karşılaştırma ekranı (web arayüzü)           | Var                   | **Yok** — ayrı uygulama şart |
| Git ile sürüm takibi, test                   | Var                   | Workflow JSON'u, zahmetli   |
| E-posta / Teams / Telegram bildirimi         | Birkaç satır          | Çok kolay                   |

Zaten bir web arayüzü (karşılaştırma butonu, zaman çizelgesi) istediğimiz için
uygulamayı yazmamız gerekiyor; tarama ve fark da bu uygulamanın içinde olunca
n8n'e ihtiyaç kalmıyor. Kurumda n8n zaten kuruluysa, uygulama her taramadan sonra
bir **webhook** atar, bildirimleri (e-posta, Teams vb.) n8n dağıtır — teknik olmayan
arkadaşlar bildirim kurallarını kendileri değiştirebilir.

---

## 3. Teknoloji seçimi

| Katman            | Seçim                                            | Neden |
|-------------------|--------------------------------------------------|-------|
| Dil               | **Python 3.12**                                  | Scraping ekosistemi en güçlü dil; tek dil ile hem tarayıcı hem web |
| HTTP              | **httpx** (async, eşzamanlılık sınırı ile)        | turkiye.gov.tr sayfaları sunucu tarafında üretiliyor, tarayıcıya gerek yok |
| HTML ayrıştırma   | **selectolax** (hızlı) / BeautifulSoup           | |
| JS'li siteler     | **Playwright** (sadece gerekirse)                | Bazı belediyelerin kendi siteleri JS ile yükleniyor |
| Veritabanı        | **SQLite** → gerekirse **PostgreSQL**            | Başlangıçta kurulum yok; SQLAlchemy ile sonra geçiş tek satır |
| ORM / migration   | SQLAlchemy 2 + Alembic                           | |
| Zamanlayıcı       | **APScheduler** (uygulama içi) veya sunucu cron'u | Ayrı servis gerektirmez |
| Web backend       | **FastAPI**                                      | Hızlı, otomatik API dokümanı |
| Web arayüz        | **Jinja2 + HTMX + Alpine.js**                     | React kadar güçlü etkileşim, build adımı yok, bakımı kolay |
| Tablolar/Grafik   | Tabulator (tablo), Chart.js (grafik)             | |
| Dışa aktarma      | openpyxl (Excel)                                 | Mevcut araştırmalar büyük ihtimalle Excel'de |
| Dağıtım           | **Docker Compose** (belediye iç sunucusu)        | Tek komutla ayağa kalkar |

> Arayüz ileride çok büyürse (çok kullanıcı, yetkilendirme, karmaşık filtreler)
> React + Vite'a geçilebilir; FastAPI API'si aynen kalır.

---

## 4. Veri kaynakları

### 4.1 e-Devlet (öncelik 1)
- `https://www.turkiye.gov.tr/belediyeler` → tüm belediyelerin listesi (il, ilçe, belde).
- Her belediyenin sayfası (örn. `/yildirim-belediyesi`) → o belediyenin e-Devlet hizmetleri.
- Hizmet linkleri standart: `/yildirim-belediyesi-borc-sorgulama`.
  Belediye önekini atınca kalan **`borc-sorgulama`** kısmı, hizmetin belediyeler arası
  **ortak anahtarı** olur → karşılaştırma bunun üzerine kurulur.

### 4.2 Belediyelerin kendi siteleri (öncelik 2)
- Her site farklı; bu yüzden **sadece seçilen belediyeler** için, belediye başına küçük bir
  ayar (URL + CSS seçici) ile taranır. Yıldırım ile başlanır.

### 4.3 Nazik tarama kuralları
- Saniyede en fazla 1–2 istek, tanımlı User-Agent, hata durumunda geri çekilme (backoff).
- ~1.400 sayfa ≈ günde bir kez 15–25 dakika. Sunucuya yük oluşturmaz.
- Sayfa yapısı değişip 0 hizmet dönerse bu "hepsi kaldırıldı" sayılmaz, **tarama hatası** sayılır.

---

## 5. Veri modeli

```
belediye   (id, ad, il, ilce, tur[il/büyükşehir/ilçe/belde], slug, edevlet_url, web_url)
hizmet     (id, belediye_id, kaynak[edevlet/web], anahtar, baslik, url, kategori,
            ilk_goruldu, son_goruldu, aktif)
tarama     (id, baslangic, bitis, durum, belediye_sayisi, hata_sayisi)
olay       (id, hizmet_id, tarama_id, tur[EKLENDI/KALDIRILDI/DEGISTI],
            eski_deger, yeni_deger, onceki_tarama_tarihi, tespit_tarihi)
katalog    (anahtar, standart_ad, kategori)   -- belediyeler arası ortak hizmet adı
```

---

## 6. Ekranlar

1. **Ana sayfa / Son değişiklikler** — tüm belediyelerde son eklenen/kaldırılan hizmetler,
   il/tür/tarih filtresi.
2. **Belediye detay** — hizmet listesi + zaman çizelgesi (ne zaman ne eklendi/çıktı).
3. **Karşılaştırma** *(istenen özellik — unutulmasın)*
   - Bir ana belediye seç (örn. Yıldırım), "+ Belediye ekle" ile birkaç belediye daha ekle.
   - Matris: satırlar hizmetler, sütunlar belediyeler, ✓ / ✗.
   - Filtreler: "Sadece bizde olmayanlar", "Sadece bizde olanlar", "Çoğu belediyede olmayan
     (özgün) hizmetler".
   - Özet: hizmet sayıları, kapsama oranı, grafik.
   - Excel'e aktar.
4. **Hizmet detay** — bu hizmet hangi belediyelerde var, ne zamandan beri (yaygınlaşma grafiği).
5. **Tarama durumu** — son tarama, hatalar, "Şimdi tara" butonu.

---

## 7. Tasarım

turkiye.gov.tr görünümü örnek alınacak: koyu lacivert üst bar, beyaz zemin, kırmızı vurgu,
sade kart yapısı, sol menü, açık gri arka plan bölümleri. Renkler CSS değişkenleri
(`--renk-ana`, `--renk-vurgu` …) olarak tek yerde tanımlanacak; kesin renk kodları
siteden alınıp doğrulanacak.

> Not: Resmî logo ve "e-Devlet Kapısı" markası **kullanılmayacak**; sadece renk/düzen
> esinlenmesi — uygulamanın resmî e-Devlet sayfası sanılmaması için.

---

## 8. Yol haritası

| Aşama | İçerik | Çıktı |
|-------|--------|-------|
| 1 | e-Devlet tarayıcı + veritabanı + fark hesabı (komut satırı) | `python -m tarama calistir` |
| 2 | Zamanlayıcı + bildirim (e-posta / webhook → n8n isteğe bağlı) | Günlük otomatik tarama |
| 3 | Web arayüzü: son değişiklikler, belediye detay | |
| 4 | **Karşılaştırma ekranı** + Excel dışa aktarma | |
| 5 | Seçili belediyelerin kendi siteleri | |
| 6 | Docker Compose ile kurum sunucusuna kurulum | |

---

## 9. Açık sorular
- Uygulama nerede çalışacak? (Belediye iç sunucusu / bulut / kişisel bilgisayar)
- Kurumda n8n zaten kurulu mu?
- Belde belediyeleri de dahil mi, yoksa il + ilçe yeterli mi?
- Bildirimler kime, hangi kanaldan gitsin? (e-posta, Teams, Telegram)
- Daha önce yapılan araştırmanın Excel'i ilk veri / katalog olarak içeri alınsın mı?
