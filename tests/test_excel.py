"""Excel güncelleyicinin gerçek çalışma dosyası üzerindeki testleri."""

import copy
import json
import shutil
from pathlib import Path

import openpyxl
import pytest

from tarayici import excel

KOK = Path(__file__).resolve().parent.parent
DOSYA = KOK / "excel" / "e-devlet-calismasi.xlsm"
pytestmark = pytest.mark.skipif(not DOSYA.exists(), reason="Excel çalışma dosyası yok")

ANA, IKI, BS = "e-devlet hizmetleri", "e-devlet hizmetleri (2)", "BŞ E DEVLET"


def _olay(tur, belediye, anahtar, baslik, **ek):
    return {"tur": tur, "tespit": "2026-10-14T03:17:00+00:00", "onceki": "2026-10-13T03:17:00+00:00",
            "belediye": belediye, "belediye_adi": belediye, "il": "", "anahtar": anahtar, "baslik": baslik, "url": "#", **ek}


def _hucreler(wb):
    """{(sayfa, hücre): (değer, biçim)} — biçim karşılaştırması için."""
    sonuc = {}
    for ws in wb.worksheets:
        for satir in ws.iter_rows():
            for c in satir:
                sonuc[(ws.title, c.coordinate)] = (c.value, repr(c.font), repr(c.fill), repr(c.border),
                                                   repr(c.alignment), c.number_format)
    return sonuc


@pytest.fixture
def ortam(tmp_path):
    dosya = tmp_path / "calisma.xlsm"
    shutil.copy(DOSYA, dosya)
    durum = json.loads((KOK / "docs" / "veri" / "durum.json").read_text("utf-8"))["belediyeler"]
    esleme = json.loads((KOK / "excel" / "eslesme.json").read_text("utf-8"))
    _baslangic_durumu(dosya, durum, esleme)
    return dosya, copy.deepcopy(durum), esleme


def _baslangic_durumu(dosya, durum, esleme):
    """Testlerin dayandığı hücreleri bilinen bir başlangıca getirir.

    Çalışma dosyası ve durum.json her taramada değişir (örn. Yıldırım gerçekten "Nikah Salonu" ekleyebilir).
    Testlerin canlı veriye bağlı kalmaması için kopya üzerinde: önceki güncellemenin vurguları kaldırılır,
    Yıldırım'da "Nikah Salonu Durum Sorgulama" yok, İnegöl'de "Vefat Bilgisi Sorgulama" var kabul edilir.
    """
    wb = openpyxl.load_workbook(dosya, keep_vba=True)
    excel.Guncelleyici(wb, durum, esleme).eski_vurgulari_temizle()
    ana = wb[ANA]
    ana[f"J{_satir(ana, 'Nikah Salonu Durum Sorgulama')}"].value = None
    ana[f"K{_satir(ana, 'Vefat Bilgisi Sorgulama')}"].value = "X"
    durum["yildirim-belediyesi"]["hizmetler"].pop("nikah-salonu-durum-sorgulama", None)
    durum["inegol-belediyesi"]["hizmetler"].setdefault(
        "vefat-bilgisi-sorgulama", {"baslik": "Vefat Bilgisi Sorgulama", "url": "#", "ilk_goruldu": "t"})
    # 4. satırdaki hizmet sayıları da bu başlangıçla uyumlu olsun
    ana["J4"].value = len(durum["yildirim-belediyesi"]["hizmetler"])
    ana["K4"].value = len(durum["inegol-belediyesi"]["hizmetler"])
    wb.save(dosya)


def _satir(ws, ad):
    return next(r for r in range(1, ws.max_row + 1) if str(ws.cell(r, 1).value or "").strip() == ad)


def test_tum_belediye_sutunlari_eslesir(ortam):
    dosya, durum, esleme = ortam
    g = excel.Guncelleyici(openpyxl.load_workbook(dosya), durum, esleme)
    assert [len(s.sutunlar) for s in g.sayfalar] == [30, 30, 30]
    assert g.uyarilar == []


def test_degisiklik_olmazsa_dosya_degismez(ortam):
    dosya, durum, esleme = ortam
    once = dosya.read_bytes()
    sonuc = excel.guncelle(dosya, [], durum, esleme)
    assert sonuc["degisiklikler"] == [] and dosya.read_bytes() == once


def test_ekleme_kaldirma_yeni_satir_ve_sayilar(ortam):
    dosya, durum, esleme = ortam
    orijinal = openpyxl.load_workbook(dosya)
    ana0 = orijinal[ANA]
    nikah, vefat = _satir(ana0, "Nikah Salonu Durum Sorgulama"), _satir(ana0, "Vefat Bilgisi Sorgulama")
    sosyal_baslik = _satir(ana0, "SOSYAL YARDIM HİZMETLERİ")
    talep_baslik = _satir(ana0, "TALEP, ÖNERİ ve BİLGİ EDİNME HİZMETLERİ")
    yildirim, inegol, nilufer = "J", "K", "H"
    assert ana0[f"{yildirim}{nikah}"].value is None and ana0[f"{inegol}{vefat}"].value == "X"
    birlesik_once = len(ana0.merged_cells.ranges)
    filtre_once = orijinal[IKI].auto_filter.ref
    ikinci_son = orijinal[IKI].max_row
    kayit_once = orijinal[excel.KAYIT_SAYFASI].max_row if excel.KAYIT_SAYFASI in orijinal.sheetnames else 1

    # Tarama sonrası durum: Yıldırım nikah salonu ekledi, İnegöl vefat sorgulamayı kaldırdı,
    # Nilüfer dosyada olmayan yeni bir hizmet ekledi.
    durum["yildirim-belediyesi"]["hizmetler"]["nikah-salonu-durum-sorgulama"] = {"baslik": "Nikah Salonu Durum Sorgulama", "url": "#", "ilk_goruldu": "t"}
    durum["inegol-belediyesi"]["hizmetler"].pop("vefat-bilgisi-sorgulama")
    durum["nilufer-belediyesi"]["hizmetler"]["kres-on-basvurusu"] = {"baslik": "Kreş Ön Başvurusu", "url": "#", "ilk_goruldu": "t"}
    durum["osmangazi-belediyesi"]["hizmetler"]["kres-on-basvurusu"] = {"baslik": "Kreş Ön Başvurusu", "url": "#", "ilk_goruldu": "t"}
    olaylar = [
        _olay("HIZMET_EKLENDI", "yildirim-belediyesi", "nikah-salonu-durum-sorgulama", "Nikah Salonu Durum Sorgulama"),
        _olay("HIZMET_KALDIRILDI", "inegol-belediyesi", "vefat-bilgisi-sorgulama", "Vefat Bilgisi Sorgulama"),
        _olay("HIZMET_EKLENDI", "nilufer-belediyesi", "kres-on-basvurusu", "Kreş Ön Başvurusu"),
        _olay("HIZMET_EKLENDI", "osmangazi-belediyesi", "kres-on-basvurusu", "Kreş Ön Başvurusu"),
    ]
    kategoriler = []
    sonuc = excel.guncelle(dosya, olaylar, durum, esleme,
                           kategori_bul=lambda slug, baslik: kategoriler.append(slug) or "Sosyal Yardım")
    wb = openpyxl.load_workbook(dosya, keep_vba=True)
    ana = wb[ANA]

    # X işaretleri ve notlar
    assert ana[f"{yildirim}{nikah}"].value == "X" and "eklendi" in ana[f"{yildirim}{nikah}"].comment.text
    assert ana[f"{inegol}{vefat}"].value is None and "kaldırıldı" in ana[f"{inegol}{vefat}"].comment.text

    # Yeni hizmet 'Sosyal Yardım' bölümünün sonuna eklendi, aynı satırda iki belediyede X
    yeni = _satir(ana, "Kreş Ön Başvurusu")
    assert sosyal_baslik < yeni < talep_baslik + 1 and yeni == talep_baslik
    assert ana[f"{nilufer}{yeni}"].value == "X" and ana[f"I{yeni}"].value == "X"
    assert kategoriler == ["nilufer-belediyesi"]  # kategori bir kez sorulur
    assert _satir(ana, "TALEP, ÖNERİ ve BİLGİ EDİNME HİZMETLERİ") == talep_baslik + 1
    # Biçim şablon satırdan kopyalandı, alttaki birleştirilmiş başlıklar kaydı
    sablon = yeni - 1
    for sutun in ("A", "B", "H", "AF"):
        assert repr(ana[f"{sutun}{yeni}"].border) == repr(ana[f"{sutun}{sablon}"].border)
        assert repr(ana[f"{sutun}{yeni}"].font) == repr(ana[f"{sutun}{sablon}"].font)
    assert len(ana.merged_cells.ranges) == birlesik_once
    assert f"B{talep_baslik + 1}:AE{talep_baslik + 1}" in {str(m) for m in ana.merged_cells.ranges}

    # Düz listeli sayfa: sona eklendi, filtre genişledi
    iki = wb[IKI]
    assert _satir(iki, "Kreş Ön Başvurusu") == ikinci_son + 1
    assert iki.auto_filter.ref == filtre_once.replace(str(ikinci_son), str(ikinci_son + 1))

    # Hizmet sayıları
    assert ana[f"{yildirim}4"].value == len(durum["yildirim-belediyesi"]["hizmetler"])
    assert ana[f"{inegol}4"].value == len(durum["inegol-belediyesi"]["hizmetler"])
    yatay = wb["bölgeler yatay tablo"]
    satir = next(r for r in range(3, yatay.max_row + 1) if yatay.cell(r, 2).value == "Yıldırım")
    assert yatay.cell(satir, 3).value == len(durum["yildirim-belediyesi"]["hizmetler"])

    # Kayıt sayfası
    kayit = wb[excel.KAYIT_SAYFASI]
    assert kayit.max_row - kayit_once == len(sonuc["degisiklikler"])
    assert {k["islem"] for k in sonuc["degisiklikler"]} >= {"Eklendi", "Kaldırıldı", "Yeni hizmet satırı"}

    # Beklenen hücreler dışında hiçbir şey değişmedi (eklenen satırlardan önceki bölge).
    # Dosyada önceki gerçek güncellemeden kalan vurgular (gizli vurgu sayfasındaki hücreler) bu güncellemede
    # tasarım gereği eski dolgularına döner; bu hücrelerde yalnız değer karşılaştırılır.
    once, sonra = _hucreler(orijinal), _hucreler(wb)
    eski_vurgu = set()
    if excel.VURGU_SAYFASI in orijinal.sheetnames:
        eski_vurgu = {(r[0], r[1]) for r in orijinal[excel.VURGU_SAYFASI].iter_rows(min_row=2, values_only=True) if r[0]}
    fark_var = lambda k: (once[k][0] != sonra.get(k, (None,))[0]) if k in eski_vurgu else once[k] != sonra.get(k)
    degisen = {k for k in once if k[0] == ANA and int("".join(filter(str.isdigit, k[1]))) < sosyal_baslik
               and fark_var(k)}
    beklenen = {(ANA, f"{yildirim}4"), (ANA, f"{inegol}4"), (ANA, f"{nilufer}4"), (ANA, "I4"),
                (ANA, f"{inegol}{vefat}"), (ANA, f"{yildirim}{nikah}")}
    assert degisen <= beklenen
    diger = {k for k in once if k[0] not in (ANA, IKI, "bölgeler yatay tablo", "bölgeler dikey tablo",
                                                "il belediyeleri e devlet", excel.VURGU_SAYFASI)
             and once[k] != sonra.get(k)}  # gizli vurgu sayfası her güncellemede yeniden yazılır
    assert diger == set()


def test_ad_degisikligi_ve_buyuksehir_basligi(ortam):
    dosya, durum, esleme = ortam
    bs0 = openpyxl.load_workbook(dosya)[BS]
    bursa_sutun = next(c for c in range(2, bs0.max_column + 1) if str(bs0.cell(1, c).value).startswith("Bursa"))
    evrak = _satir(bs0, "Evrak Takibi")
    eski_baslik = bs0.cell(1, bursa_sutun).value

    bbb = durum["bursa-buyuksehir-belediyesi"]["hizmetler"]
    bbb.pop("evrak-takibi", None)
    # e-İmar her belediyede yeni adı almış olsun: satır adı ancak o zaman değişir.
    for b in durum.values():
        if "e-imar" in b["hizmetler"]:
            b["hizmetler"]["e-imar-plus"] = {**b["hizmetler"].pop("e-imar"), "baslik": "e-İmar Plus"}
    baslik_sayisi = len(bbb)
    olaylar = [_olay("HIZMET_KALDIRILDI", "bursa-buyuksehir-belediyesi", "evrak-takibi", "Evrak Takibi"),
               _olay("HIZMET_ADI_DEGISTI", "bursa-buyuksehir-belediyesi", "e-imar-plus", "e-İmar Plus",
                     eski_anahtar="e-imar", eski="e-İmar", yeni="e-İmar Plus")]
    excel.guncelle(dosya, olaylar, durum, esleme)
    wb = openpyxl.load_workbook(dosya)
    bs = wb[BS]
    if bs0.cell(evrak, bursa_sutun).value == "X":
        assert bs.cell(evrak, bursa_sutun).value is None
    assert bs.cell(1, bursa_sutun).value == eski_baslik.rsplit(" ", 1)[0] + f" {baslik_sayisi}"
    # Ad değişikliği tüm matris sayfalarında satır adına yansır
    assert _satir(wb[ANA], "e-İmar Plus") and _satir(bs, "e-İmar Plus")


def test_tek_belediyede_ad_degisince_satir_adi_degismez_x_tasinir(ortam):
    # Konak'ta "Tahsilat Bilgileri Sorgulama" aynı adreste "Borç İşlemleri" olmuştu; diğer belediyelerde Tahsilat
    # sürdüğü halde satırın adı herkes için değişmişti. Artık yalnız o belediyenin X'i taşınmalı.
    dosya, durum, esleme = ortam
    ana0 = openpyxl.load_workbook(dosya)[ANA]
    ruhsat = _satir(ana0, "Ruhsat İşlemleri")
    ana0_borc = _satir(ana0, "Borç İşlemleri")
    durum["inegol-belediyesi"]["hizmetler"].setdefault("ruhsat-islemleri", {"baslik": "Ruhsat İşlemleri", "url": "#", "ilk_goruldu": "t"})
    yh = durum["yildirim-belediyesi"]["hizmetler"]
    yh.pop("ruhsat-islemleri", None)
    yh["borc-islemleri"] = {"baslik": "Borç İşlemleri", "url": "#", "ilk_goruldu": "t"}
    olay = _olay("HIZMET_ADI_DEGISTI", "yildirim-belediyesi", "borc-islemleri", "Borç İşlemleri",
                 eski_anahtar="ruhsat-islemleri", eski="Ruhsat İşlemleri", yeni="Borç İşlemleri")
    excel.guncelle(dosya, [olay], durum, esleme)
    ana = openpyxl.load_workbook(dosya)[ANA]
    assert str(ana.cell(ruhsat, 1).value).strip() == "Ruhsat İşlemleri"   # satır adı aynı
    assert ana[f"J{ruhsat}"].value is None                                 # Yıldırım'ın X'i eski satırdan silindi
    assert ana[f"J{ana0_borc}"].value == "X"                               # ve yeni adın satırına kondu
    assert [r for r in range(1, ana.max_row + 1) if str(ana.cell(r, 1).value or "").strip() == "Borç İşlemleri"] == [ana0_borc]


def test_son_degisiklikler_boyanir_sonraki_guncellemede_silinir(ortam):
    dosya, durum, esleme = ortam
    ana0 = openpyxl.load_workbook(dosya)[ANA]
    nikah, vefat = _satir(ana0, "Nikah Salonu Durum Sorgulama"), _satir(ana0, "Vefat Bilgisi Sorgulama")
    yildirim, inegol = f"J{nikah}", f"K{vefat}"
    dolgu_once = {a: repr(ana0[a].fill) for a in (yildirim, inegol, "J4", "K4")}
    renk = lambda wb, a: wb[ANA][a].fill.fgColor.rgb[-6:]

    durum["yildirim-belediyesi"]["hizmetler"]["nikah-salonu-durum-sorgulama"] = {
        "baslik": "Nikah Salonu Durum Sorgulama", "url": "#", "ilk_goruldu": "t"}
    excel.guncelle(dosya, [_olay("HIZMET_EKLENDI", "yildirim-belediyesi", "nikah-salonu-durum-sorgulama",
                                 "Nikah Salonu Durum Sorgulama")], durum, esleme)
    wb = openpyxl.load_workbook(dosya)
    assert renk(wb, yildirim) == excel.VURGU_RENKLERI["eklendi"]
    assert renk(wb, "J4") == excel.VURGU_RENKLERI["degisti"]
    assert wb[excel.VURGU_SAYFASI].sheet_state == "hidden"

    # Değişiklik yoksa vurgu yerinde kalır
    excel.guncelle(dosya, [], durum, esleme)
    assert renk(openpyxl.load_workbook(dosya), yildirim) == excel.VURGU_RENKLERI["eklendi"]

    durum["inegol-belediyesi"]["hizmetler"].pop("vefat-bilgisi-sorgulama")
    excel.guncelle(dosya, [_olay("HIZMET_KALDIRILDI", "inegol-belediyesi", "vefat-bilgisi-sorgulama",
                                 "Vefat Bilgisi Sorgulama")], durum, esleme)
    wb = openpyxl.load_workbook(dosya)
    assert repr(wb[ANA][yildirim].fill) == dolgu_once[yildirim]
    assert repr(wb[ANA]["J4"].fill) == dolgu_once["J4"]
    assert renk(wb, inegol) == excel.VURGU_RENKLERI["kaldirildi"]


def test_esdeger_anahtar_ayni_satiri_bulur(ortam):
    dosya, durum, esleme = ortam
    g = excel.Guncelleyici(openpyxl.load_workbook(dosya), durum, esleme)
    s = g.sayfalar[0]
    assert s.satir("cevre-ve-temizlik-vergisi-bildirimi") == s.satir("cevre-temizlik-vergisi-bildirimi")


@pytest.mark.parametrize("kategori, baslik", [
    ("Sicil, Ruhsat, Vergi ve Ödeme", "SİCİL , RUHSAT, VERGİ ve ÖDEME"),
    ("Arsa ve İmar", "ARSA VE İMAR HİZMETLERİ"),
    ("Etkinlikler ve Faaliyetler", "ETKİNLİK ve FAALİYETLER"),
    ("Eğitim / Kurs ve Kütüphane", "EĞİTİM/KURS ve KÜTÜPHANE"),
    ("Kimlik Doğrulama Hizmetleri", "Kimlik Doğrulama Hizmetleri"),
])
def test_kategori_puani(kategori, baslik):
    basliklar = ["SİCİL , RUHSAT, VERGİ ve ÖDEME", "ARSA VE İMAR HİZMETLERİ", "ETKİNLİK ve FAALİYETLER",
                 "EBYS EVRAK İŞLEMLERİ", "EĞİTİM/KURS ve KÜTÜPHANE", "SOSYAL YARDIM HİZMETLERİ",
                 "Kimlik Doğrulama Hizmetleri"]
    assert max(basliklar, key=lambda b: excel.kategori_puani(kategori, b)) == baslik
