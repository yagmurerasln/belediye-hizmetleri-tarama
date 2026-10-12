# Belediye Hizmetleri Tarama

Türkiye'deki il ve ilçe belediyelerinin **e-Devlet hizmetlerini** her gün tarar ve şu soruları cevaplar:

- Hangi belediye **yeni bir hizmet ekledi**, hangisi **kaldırdı**, bu **ne zaman** oldu?
- Bir belediyede olup bizde olmayan hizmetler neler? (**Karşılaştır** ekranı)
- Hangi hizmetler yaygın, hangileri az belediyede bulunan **özgün** hizmetler?

Kaynak: <https://www.turkiye.gov.tr/belediyeler>

## Nasıl çalışır?

```
GitHub Actions (her gün 06:17)        GitHub Pages
┌──────────────────────────────┐      ┌──────────────────────────┐
│ python -m tarayici           │      │ docs/index.html          │
│  1. /belediyeler → iller     │      │  Son değişiklikler       │
│  2. il → belediyeler         │ ───► │  Belediyeler / Detay     │
│  3. belediye → hizmetler     │ JSON │  Hizmetler               │
│  4. önceki durumla karşılaştır│      │  Karşılaştır (+ CSV)     │
│  5. docs/veri/*.json commit  │      │  Taramalar               │
└──────────────────────────────┘      └──────────────────────────┘
```

- **Değişiklik olunca e-posta gelir** (bkz. [E-posta bildirimi](#e-posta-bildirimi)).
- **Sunucu gerekmez.** Tarama GitHub Actions'ta çalışır. Sonuçlar `docs/veri/` klasörüne JSON olarak
  kaydedilir. Site bu dosyaları okur.
- **"Ne zaman?"** Değişikliğin tam anı bilinemez. Bu yüzden her değişiklik
  *önceki tarama – tespit tarihi* aralığıyla gösterilir. Günlük taramada hata payı en fazla 1 gündür.
- **İlk tarama** başlangıç durumudur. O taramada değişiklik üretilmez.
- **Güvenlik önlemleri:**
  - Bir belediyenin sayfası okunamazsa ya da birden boş gelirse önceki durumu korunur ve hata olarak kaydedilir.
  - Belediyelerin yarısından fazlası okunamazsa (örn. erişim engeli) hiçbir veri değiştirilmez.
- **Belde belediyeleri hariç tutulur.** Bunun için `tarayici/ilceler.json` içindeki 81 il ve 973 ilçe listesi kullanılır.
  Hariç tutulanlar `docs/veri/haric_tutulanlar.json` dosyasına yazılır. Yanlışlıkla belde sayılan bir ilçe olursa
  `ilceler.json` dosyasına eklemek yeterlidir.

## Kurulum (bir kerelik)

1. Bu dalı `main` dalına birleştirin. Zamanlanmış görevler sadece varsayılan dalda çalışır.
2. **Settings → Pages → Build and deployment:** *Deploy from a branch*, dal `main`, klasör `/docs`.
3. **Settings → Actions → General → Workflow permissions:** *Read and write permissions*.
4. **Actions → Belediye taraması → Run workflow** ile ilk taramayı başlatın.
   Denemek için *il* kutusuna `bursa` yazabilirsiniz.

Site adresi: `https://yagmurerasln.github.io/belediye-hizmetleri-tarama/`

## Kendi bilgisayarınızda çalıştırma

```bash
pip install -r requirements.txt
python -m tarayici --il bursa          # sadece Bursa (deneme)
python -m tarayici                     # tüm iller
python -m tarayici --html-kaydet html-kayit   # indirilen sayfaları da kaydet (hata ayıklama)

# Siteyi görmek için:
python -m http.server -d docs 8000     # http://localhost:8000
```

Testler: `pip install -r requirements-dev.txt && python -m pytest`


## Veri dosyaları (`docs/veri/`)

| Dosya | İçerik |
|---|---|
| `durum.json` | Her belediyenin güncel hizmet listesi ve her hizmetin ilk görülme zamanı |
| `olaylar.json` | Tüm değişiklikler (yeniden eskiye): `HIZMET_EKLENDI`, `HIZMET_KALDIRILDI`, `HIZMET_ADI_DEGISTI`, `BELEDIYE_EKLENDI`, `BELEDIYE_CIKARILDI` |
| `taramalar.json` | Tarama geçmişi, sayılar ve hatalar |
| `haric_tutulanlar.json` | Belde olduğu için taranmayan belediyeler |

Hizmetler belediyeler arasında URL'deki ortak kısım ile eşleştirilir. Örneğin
`/yildirim-belediyesi-borc-sorgulama` ve `/nilufer-belediyesi-borc-sorgulama` aynı hizmet sayılır (`borc-sorgulama`).
