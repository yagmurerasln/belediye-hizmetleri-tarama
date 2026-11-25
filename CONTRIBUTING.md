# Katkı rehberi

## Geliştirme ortamı

```bash
python3 -m venv .venv && source .venv/bin/activate
make kur
make test
make lint
```

Python 3.12 kullanılır (GitHub Actions ile aynı sürüm).

## Çalışma akışı

1. `main` dalından yeni bir dal açın: `ozellik/kisa-aciklama`, `duzeltme/kisa-aciklama`.
2. Değişikliği yapın; davranış değişiyorsa test ekleyin.
3. `make test` ve `make lint` geçmeli.
4. Pull request açın ve şablondaki kontrol listesini doldurun. `Testler` iş akışı yeşil olmalı.
5. Ayrıştırıcı (`tarayici/ayristir.py`, `tarayici/calistir.py`) değiştiyse *Teşhis* iş akışı dalınızda kendiliğinden
   kaydetmeyen bir deneme taraması yapar; sonucunu (artifact) inceleyin.

## Kurallar

- **Veri dosyalarına elle dokunmayın.** `docs/veri/` ve `excel/` altındaki dosyaları tarama iş akışı yazar. Yerel
  denemeler için `make tara`, sonucu `.yerel-veri/` klasörüne yazar.
- **Gizli bilgi eklemeyin.** Token, şifre, e-posta adresi, sunucu adresi gibi değerler GitHub Secrets veya `.env`
  dosyasında durur; `.env` dosyaları commit edilmez.
- Kod içi adlar, açıklamalar, belgeler ve commit mesajları **Türkçe**dir.
- Commit mesajları kısa ve emir kipinde olsun: `Tarama: zaman aşımı süresini artır`, `Site: karşılaştırma tablosunu
  düzelt`. İlk kelime etkilenen bölümdür (Tarama, Site, Excel, Bildirim, Sunucu, Belgeler, Testler).
- Site (`docs/`) derleme adımı olmadan çalışır; harici kütüphane veya CDN eklemeyin.
- e-Devlet sunucularını yormamak için eş zamanlı istek sayısını ve bekleme süresini artırmayın.

## Testler

| Dosya | Kapsam |
|---|---|
| `tests/test_tarayici.py` | Ayrıştırma, fark hesabı, bildirim (örnek HTML sayfaları `tests/ornekler/`) |
| `tests/test_excel.py` | Excel güncelleyici; gerçek çalışma dosyasının geçici bir kopyası üzerinde çalışır |
| `tests/test_servis.py` | Sunucu kurulumundaki HTTP servisi |
