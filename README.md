# Belediye Hizmetleri Tarama

[![Testler](../../actions/workflows/test.yml/badge.svg)](../../actions/workflows/test.yml)
[![Belediye taraması](../../actions/workflows/tarama.yml/badge.svg)](../../actions/workflows/tarama.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)

Türkiye'deki il ve ilçe belediyelerinin **e-Devlet hizmetlerini** günde iki kez, belediyelerin kendi
**e-Belediye portallarındaki hizmetleri** günde bir kez tarar, değişiklikleri kaydeder ve şu soruları cevaplar:

- Hangi belediye **yeni bir hizmet ekledi**, hangisi **kaldırdı**, bu **ne zaman** oldu?
- Bir belediyede olup bizde olmayan hizmetler neler?
- Hangi hizmetler yaygın, hangileri az belediyede bulunan **özgün** hizmetler?

Kaynak: <https://www.turkiye.gov.tr/belediyeler>

## İçindekiler

- [Özellikler](#özellikler)
- [Nasıl çalışır?](#nasıl-çalışır)
- [Hızlı başlangıç](#hızlı-başlangıç)
- [Proje yapısı](#proje-yapısı)
- [Belgeler](#belgeler)
- [Geliştirme](#geliştirme)

## Özellikler

| | |
|---|---|
| **Otomatik tarama** | GitHub Actions ile günde iki tarama (~08:00 ve ~16:30), her biri için bir yedek deneme |
| **Değişiklik takibi** | Hizmet eklendi / kaldırıldı / adı değişti, belediye eklendi / çıkarıldı |
| **e-Belediye** | Belediyelerin kendi e-Belediye portalları bulunur ve hizmetleri okunur; sitede **e-Devlet / e-Belediye** düğmesiyle kaynak değişir ([ayrıntılar](belgeler/ebelediye.md)) |
| **Web arayüzü** | GitHub Pages'te sunucusuz site: son değişiklikler, belediyeler, hizmetler, karşılaştırma, istatistik |
| **E-posta bildirimi** | Değişiklik olunca SMTP veya n8n üzerinden e-posta; il / belediye filtresi |
| **Excel entegrasyonu** | Çalışma dosyası (`.xlsm`) biçimi bozulmadan güncellenir ve e-postaya eklenir |
| **Elle tetikleme** | Sitedeki *Şimdi tara* butonu (n8n veya Cloudflare Worker aracılığıyla) |
| **Güvenlik önlemleri** | Okunamayan sayfada eski durum korunur; toplu erişim hatasında veri hiç değiştirilmez |
| **Taşınabilirlik** | İstenirse GitHub olmadan, Docker ile kendi sunucunuzda çalışır |

## Nasıl çalışır?

```
GitHub Actions (günde 2 kez)           GitHub Pages (docs/)
┌───────────────────────────────┐      ┌──────────────────────────┐
│ python -m tarayici            │      │ index.html               │
│  1. /belediyeler → iller      │      │  Son değişiklikler       │
│  2. il → belediyeler          │ ───► │  Belediyeler / Detay     │
│  3. belediye → hizmetler      │ JSON │  Hizmetler               │
│  4. önceki durumla karşılaştır│      │  Karşılaştır (+ Excel)   │
│  5. docs/veri/*.json commit   │      │  Taramalar / İstatistik  │
└──────────────┬────────────────┘      └──────────────────────────┘
               │ değişiklik varsa
               ▼
   Excel güncellemesi + e-posta (SMTP / n8n)
```

- Sonuçlar `docs/veri/` altında JSON olarak tutulur; **git geçmişi aynı zamanda verinin yedeğidir.**
- Değişikliğin tam anı bilinemez; her değişiklik *önceki tarama – tespit tarihi* aralığıyla gösterilir.
  Günde iki taramada hata payı en fazla yarım gündür.
- İlk tarama başlangıç durumudur, değişiklik üretmez.
- Belde belediyeleri de taranır; tür (il / ilçe / belde) `tarayici/ilceler.json` (81 il, 973 ilçe) ile belirlenir.
  Beldeleri dışarıda bırakmak için `--belde-haric` kullanılır.

Ayrıntılar: [Mimari ve veri modeli](belgeler/veri.md)

## Hızlı başlangıç

### GitHub'da (önerilen)

1. **Settings → Pages:** *Deploy from a branch*, dal `main`, klasör `/docs`.
2. **Settings → Actions → General → Workflow permissions:** *Read and write permissions*.
3. **Settings → Secrets and variables → Actions:** e-posta için secret'ları girin
   ([liste](belgeler/kurulum.md#secret-ve-değişkenler)).
4. **Actions → Belediye taraması → Run workflow** ile ilk taramayı başlatın (denemek için *il*: `bursa`).

Ayrıntılı adımlar: [belgeler/kurulum.md](belgeler/kurulum.md)

### Yerelde

```bash
make kur                 # pip install -r requirements-dev.txt
make tara IL=bursa       # tek il deneme taraması (.yerel-veri/ altına yazar)
make site                # http://localhost:8000
```

## Proje yapısı

```
.
├── .github/
│   ├── workflows/
│   │   ├── tarama.yml        # zamanlanmış tarama, Excel güncellemesi, kayıt ve e-posta
│   │   ├── test.yml          # ruff + pytest
│   │   └── teshis.yml        # e-Devlet sayfa yapısı teşhisi ve kaydetmeyen deneme taraması
│   ├── ISSUE_TEMPLATE/       # hata ve öneri formları
│   └── dependabot.yml
├── tarayici/                 # Python paketi (python -m tarayici)
│   ├── calistir.py           # uçtan uca tarama: indir → ayrıştır → karşılaştır → kaydet
│   ├── ayristir.py           # e-Devlet HTML ayrıştırıcı
│   ├── fark.py               # önceki durumla fark hesabı
│   ├── bildirim.py           # e-posta (SMTP) ve webhook bildirimi
│   ├── excel.py              # .xlsm çalışma dosyası güncelleyici
│   ├── servis.py             # sunucu kurulumu için HTTP servisi
│   ├── teshis.py             # sayfa yapısı teşhis aracı
│   ├── js_tarayici.py        # JavaScript ile çizilen sayfaları Chromium'da açar (isteğe bağlı, --js)
│   ├── ebelediye_temizle.py  # e-Belediye hizmet adlarını düzeltir, hizmet olmayanları ayıklar
│   ├── robots.py             # robots.txt denetimi (RFC 9309) ve sunucu başına istek aralığı
│   └── ilceler.json          # belde ayıklama için il/ilçe listesi
├── docs/                     # GitHub Pages sitesi (derleme adımı yok)
│   └── veri/                 # tarama sonuçları (iş akışı yazar; elle düzenlemeyin)
├── onbellek/                 # tarayıcının iç önbelleği, ör. crt.sh alt alan adları (sitede yayınlanmaz)
├── excel/                    # Excel çalışma dosyası ve ad eşleştirme tablosu (sitede yayınlanmaz)
├── n8n/                      # n8n iş akışı: e-posta ve "Şimdi tara"
├── sunucu/                   # Docker ile kendi sunucunuzda çalıştırma
├── tetikleyici/              # "Şimdi tara" için Cloudflare Worker
├── tests/                    # pytest testleri ve örnek HTML sayfaları
├── belgeler/                 # ayrıntılı kullanım ve bakım belgeleri
├── Makefile
└── pyproject.toml
```

## Belgeler

| Belge | İçerik |
|---|---|
| [Kurulum](belgeler/kurulum.md) | GitHub ayarları, secret ve değişkenler, tarama saatleri |
| [E-posta bildirimi](belgeler/bildirim.md) | SMTP ve n8n ile bildirim, filtreleme |
| [Excel çalışması](belgeler/excel.md) | Otomatik güncellenen `.xlsm` dosyası ve elle düzenleme |
| ["Şimdi tara" butonu](belgeler/simdi-tara.md) | Siteden tarama başlatma |
| [Veri dosyaları](belgeler/veri.md) | `docs/veri/` biçimi ve hizmet eşleştirme |
| [e-Belediye taraması](belgeler/ebelediye.md) | Portal bulma, hizmet okuma, elle adres, sınırlar |
| [Organizasyona taşıma](belgeler/tasima.md) | Veri kaybı olmadan başka bir hesaba/organizasyona taşıma |
| [Kendi sunucunuz](sunucu/README.md) | Docker ile GitHub'sız kurulum |
| [n8n](n8n/README.md) | n8n iş akışı kurulumu |
| [Yol haritası](belgeler/yol-haritasi.md) | Kararlar ve sonraki adımlar |
| [Değişiklik günlüğü](CHANGELOG.md) | Sürümler |

## Geliştirme

```bash
make kur      # bağımlılıklar
make test     # pytest
make lint     # ruff
```

Katkı kuralları: [CONTRIBUTING.md](CONTRIBUTING.md) · Güvenlik: [SECURITY.md](SECURITY.md)
