# e-Belediye taraması

e-Devlet taramasına ek olarak, belediyelerin **kendi e-Belediye portallarındaki** hizmetler de taranır.
Sitede üstteki **e-Devlet / e-Belediye** düğmesiyle kaynak değiştirilir; Son değişiklikler, Belediyeler,
Hizmetler, Karşılaştır, Taramalar ve İstatistik sayfalarının hepsi seçili kaynağın verisiyle çalışır.
Seçim tarayıcıda hatırlanır; `?kaynak=ebelediye` ile açılan bağlantı doğrudan e-Belediye verisini gösterir.

## Nasıl çalışır?

```
python -m tarayici.ebelediye           # tüm belediyeler
python -m tarayici.ebelediye --il bursa
python -m tarayici.ebelediye --belediye yildirim-belediyesi
make ebelediye IL=bursa                # deneme; .yerel-veri/ebelediye/ altına yazar
```

1. Belediye listesi e-Devlet taramasının sonucundan (`docs/veri/durum.json`) alınır. Bu yüzden iki kaynakta
   belediyeler aynı kısa adla tutulur ve belediye sayfasından diğer kaynağa geçilebilir.
2. Her belediyenin portal adresi şu sırayla aranır; hizmetleri okunabilen ilk adres kullanılır:
   1. `tarayici/ebelediye_adresleri.json` (elle girilen adres)
   2. önceki taramada bulunan adres
   3. e-Devlet'teki **e-Belediye** hizmetinin yönlendirdiği adres
   4. belediyenin internet sitesindeki "e-Belediye" / "Online İşlemler" linki (site adresi e-Devlet'teki belediye
      sayfasından alınır; yoksa `<ad>.bel.tr` denenir)
   5. `ebelediye.<ad>.bel.tr` ve `e-belediye.<ad>.bel.tr` — yalnız sayfada belediyenin adı geçiyorsa
      (aynı adlı ilçesi birden çok ilde olanlarda il adı da aranır)
3. Portalın ana sayfasındaki ve en fazla 3 alt sayfasındaki ("Online İşlemler", "Tüm Hizmetler"...) linkler ve
   düğmeler okunur. Metni bir belediye hizmetine benzeyenler (borç, ödeme, sorgulama, beyan, ruhsat, imar, nikah,
   su, fatura...) alınır; "Giriş", "İletişim", "KVKK", sosyal medya gibi gezinme linkleri ve e-Devlet'e giden
   linkler atılır. Kelime listeleri `tarayici/ebelediye_ayristir.py` başındadır.
   Belediyenin kurumsal sitesindeki bir sayfada (`www.<ad>.bel.tr/...`) üst menü, alt bilgi, haber ve duyuru
   bölümleri okunmaz. Sayfa ayrı bir portal sunucusuna (`ebelediye.`, `online.` ile başlayan) link veriyorsa
   asıl portal o sayılır. Tarih içeren başlıklar, ilanlar, "… Müdürlüğü", "Meclis", "Komisyon" gibi birim adları,
   kart açıklamaları ve ikon adları hizmet sayılmaz. En az 2 hizmet bulunamayan sayfa portal sayılmaz
   (giriş sayfaları "giriş gerekiyor" nedeniyle listelenir). Başka kurumların sitelerine (örn. su idaresi)
   giden linkler portal kabul edilmez.
4. Değişiklikler e-Devlet taramasıyla aynı şekilde (`fark.py`) bulunur: hizmet eklendi / kaldırıldı / adı değişti.
   "Belediye eklendi" olayı burada **portal eklendi** (ilk kez okundu) anlamındadır.

Portal yazılımı (Ulakbel, Sampaş, Univera, Netcad, İnnova) sayfada firma adı geçiyorsa **tahmini** olarak yazılır;
yeni bir firma `SAGLAYICILAR` sözlüğüne eklenebilir.

## Veri dosyaları (`docs/veri/ebelediye/`)

| Dosya | İçerik |
|---|---|
| `durum.json` | Portalı okunan belediyeler: portal adresi (`url`), bulunma yolu (`kaynak`), yazılım (`saglayici`), e-Devlet sayfası (`edevlet`), hizmetler |
| `olaylar.json` | Değişiklikler (e-Devlet'tekiyle aynı biçim) |
| `taramalar.json` | Tarama geçmişi; ek olarak `portalsiz_sayisi`, `okunamayan_portal_sayisi` |
| `okunamayanlar.json` | Portalı bulunamayan ya da hizmet listesi okunamayan belediyeler, nedeni ve denenen adresler (`denemeler`; sitede nedenin üzerine gelince görünür) |

## Elle adres girme

Otomatik bulunamayan ya da yanlış bulunan portal için `tarayici/ebelediye_adresleri.json`:

```json
{
 "yildirim-belediyesi": "https://ebelediye.yildirim.bel.tr/",
 "ornek-belediyesi": null
}
```

`null` verilen belediye taranmaz. Anahtar, e-Devlet'teki kısa addır (sitede belediye sayfasının adresinde görünür).

## Sınırlar

- **JavaScript ile çalışan portallar** (tek sayfa uygulamaları) hizmet listesini HTML'de vermez; bunlar
  "portal JavaScript ile çalışıyor" nedeniyle `okunamayanlar.json`'a yazılır. Bunlar için tarayıcı
  (Playwright) desteği ileride eklenebilir.
- Hizmetleri yalnız **giriş yaptıktan sonra** gösteren portallar okunamaz.
- Hizmet adları portal yazılımına göre değişir ("Borç Sorgulama" / "Borç Ödeme"); belediyeler arası
  karşılaştırma e-Devlet'teki kadar düzgün değildir.
- Bazı belediye siteleri **yurt dışı IP adreslerini engeller**. GitHub Actions sunucuları yurt dışında olduğundan
  bu belediyeler okunamayabilir; gerekirse tarama [kendi sunucunuzda](kurulum.md) çalıştırılabilir.

## Güvenlik önlemleri

- Ayrıştırıcı sürümü (`AYRISTIRICI_SURUMU`) değişince e-Belediye durumu sıfırdan kurulur: eski (hatalı olabilecek)
  okumalar ve adresler kullanılmaz, o tarama olay üretmez.

- Daha önce okunan bir portal açılmazsa ya da birden boş gelirse önceki hizmet listesi korunur ve hata yazılır.
- Daha önce okunan portalların yarısından azı okunabilirse (toplu erişim sorunu) hiçbir veri değiştirilmez.
- `--belediye` ile yapılan kısmi taramada listede olmayan belediyeler silinmez.

## Zamanlama

`.github/workflows/ebelediye.yml` günde bir kez (Türkiye saatiyle sabah) çalışır; elle de başlatılabilir
(**Actions → e-Belediye taraması → Run workflow**). e-Devlet taramasıyla aynı eşzamanlılık grubundadır, aynı anda
çalışmazlar. Sitedeki **Şimdi tara** düğmesi yalnız e-Devlet taramasını başlatır.
