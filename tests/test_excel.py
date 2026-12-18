"""Excel güncelleyicinin gerçek çalışma dosyası üzerindeki testleri."""

import copy
import json
import shutil
from pathlib import Path

import openpyxl
import pytest

from tarayici import ayristir, excel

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
    # Tüm sayfalardaki hizmet sayıları da bu başlangıçla uyumlu olsun (vurgu ve not eklemeden)
    excel.Guncelleyici(wb, durum, esleme)._sayilari_guncelle(set(durum))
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

    # Hizmet sayıları (e-Devlet'teki gibi: kimlik doğrulama tek tek, kuruma ait hiç sayılmaz)
    n = excel.Belediyeler(durum).hizmet_sayisi
    assert ana[f"{yildirim}4"].value == n("yildirim-belediyesi")
    assert ana[f"{inegol}4"].value == n("inegol-belediyesi") < len(durum["inegol-belediyesi"]["hizmetler"])
    yatay = wb["bölgeler yatay tablo"]
    satir = next(r for r in range(3, yatay.max_row + 1) if yatay.cell(r, 2).value == "Yıldırım")
    assert yatay.cell(satir, 3).value == n("yildirim-belediyesi")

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
                                                "il belediyeleri e devlet", excel.VURGU_SAYFASI,
                                                excel.KURUM_SAYFASI)
             and once[k] != sonra.get(k)}  # gizli vurgu sayfası her güncellemede yeniden yazılır
    assert diger == set()


def test_hizmet_sayisi_kuruma_ait_hizmetleri_saymaz(ortam):
    _, durum, _ = ortam
    durum["yildirim-belediyesi"]["hizmetler"] = {
        "borc": {"baslik": "Borç İşlemleri", "url": "#"},
        "e-belediye": {"baslik": "e-Belediye", "url": "#", "grup": "kimlik"},
        "e-imar": {"baslik": "e-İmar", "url": "#", "grup": "kimlik"},
        "bilgi-edinme": {"baslik": "Bilgi Edinme", "url": "#", "grup": "kurum"},
        "kurs": {"baslik": "Kurs", "url": "#", "grup": "kurum"},
    }
    assert excel.Belediyeler(durum).hizmet_sayisi("yildirim-belediyesi") == 3  # 1 + 2 kimlik, kurum sayılmaz


def test_kuruma_ait_hizmete_x_verilir_ve_renklendirilir(ortam):
    dosya, durum, esleme = ortam
    ana0 = openpyxl.load_workbook(dosya)[ANA]
    r = _satir(ana0, "Bilgi Edinme Başvurusu ve Sorgulaması")
    assert ana0[f"J{r}"].value is None
    durum["yildirim-belediyesi"]["hizmetler"]["bilgi-edinme-basvurusu-ve-sorgulamasi"] = {
        "baslik": "Bilgi Edinme Başvurusu ve Sorgulaması", "url": "https://www.cimer.gov.tr/", "grup": "kurum"}
    olaylar = [_olay("HIZMET_EKLENDI", "yildirim-belediyesi", "bilgi-edinme-basvurusu-ve-sorgulamasi",
                     "Bilgi Edinme Başvurusu ve Sorgulaması", grup="kurum")]
    sonuc = excel.guncelle(dosya, olaylar, durum, esleme)
    wb = openpyxl.load_workbook(dosya)
    assert wb[ANA][f"J{r}"].value == "X"
    assert _alttaki_dolgu(wb, ANA, f"J{r}").endswith(excel.KURUM_RENGI)
    assert [d["islem"] for d in sonuc["degisiklikler"] if d["hucre"] == f"J{r}"] == ["Eklendi (kuruma ait site)"]


def test_satiri_olmayan_kuruma_ait_hizmet_kendi_basligi_altina_eklenir(ortam):
    dosya, durum, esleme = ortam
    baslik = ayristir.GRUP_ADLARI["kurum"]
    for b in durum.values():  # başka kuruma ait hizmet olmasın: yalnız bu olayın etkisi ölçülsün
        b["hizmetler"] = {k: h for k, h in b["hizmetler"].items() if h.get("grup") != "kurum"}
    wb = openpyxl.load_workbook(dosya, keep_vba=True)
    for ws in (wb[ANA], wb[IKI]):  # sayfada önceden başlık varsa kaldır (başlığın oluşturulmasını da dene)
        for r in range(ws.max_row, 0, -1):
            if str(ws.cell(r, 1).value or "").strip() == baslik:
                ws.delete_rows(r)
    wb.save(dosya)
    durum["yildirim-belediyesi"]["hizmetler"]["kurum-hizmeti"] = {"baslik": "Kurum Hizmeti", "url": "#", "grup": "kurum"}
    durum["inegol-belediyesi"]["hizmetler"]["kurum-hizmeti"] = {"baslik": "Kurum Hizmeti", "url": "#", "grup": "kurum"}
    excel.guncelle(dosya, [_olay("HIZMET_EKLENDI", "yildirim-belediyesi", "kurum-hizmeti", "Kurum Hizmeti",
                                 grup="kurum")], durum, esleme)
    wb = openpyxl.load_workbook(dosya)
    ana = wb[ANA]
    b, r = _satir(ana, baslik), _satir(ana, "Kurum Hizmeti")
    assert r == b + 1 and _satir(ana, "Kimlik Doğrulama Hizmetleri") < b < _satir(ana, "EKLENECEK HİZMETLER")
    assert ana.cell(b, 1).font.b and not ana.cell(r, 1).font.b
    assert ana[f"J{r}"].value == "X" and ana[f"K{r}"].value == "X"  # Yıldırım, İnegöl
    assert _alttaki_dolgu(wb, ANA, f"K{r}").endswith(excel.KURUM_RENGI)
    assert _satir(wb[IKI], "Kurum Hizmeti") and _satir(wb[IKI], "Kurum Hizmeti") == wb[IKI].max_row
    # Aynı bölüme ikinci hizmet: başlığın altına, öncekinin ardına girer; başlık tekrar eklenmez
    durum["yildirim-belediyesi"]["hizmetler"]["kurum-iki"] = {"baslik": "Kurum İki", "url": "#", "grup": "kurum"}
    excel.guncelle(dosya, [_olay("HIZMET_EKLENDI", "yildirim-belediyesi", "kurum-iki", "Kurum İki", grup="kurum")],
                   durum, esleme)
    ana = openpyxl.load_workbook(dosya)[ANA]
    adlar = [str(ana.cell(i, 1).value or "").strip() for i in range(1, ana.max_row + 1)]
    assert adlar.count(baslik) == 1 and _satir(ana, "Kurum İki") == _satir(ana, "Kurum Hizmeti") + 1


def _alttaki_dolgu(wb, sayfa: str, adres: str) -> str:
    """Hücrenin vurgu altındaki rengi: vurgulanmışsa gizli vurgu sayfasında saklanan önceki dolgu."""
    if excel.VURGU_SAYFASI in wb.sheetnames:
        v = wb[excel.VURGU_SAYFASI]
        for i in range(2, v.max_row + 1):
            if (v.cell(i, 1).value, v.cell(i, 2).value) == (sayfa, adres):
                d = v.cell(i, 3).fill
                return str(d.fgColor.rgb) if d.fill_type == "solid" else ""
    d = wb[sayfa][adres].fill
    return str(d.fgColor.rgb) if d.fill_type == "solid" else ""


def _kurum_hizmeti_boya(dosya, durum, esleme):
    ana0 = openpyxl.load_workbook(dosya)[ANA]
    r = _satir(ana0, "Bilgi Edinme Başvurusu ve Sorgulaması")
    anahtar = "bilgi-edinme-basvurusu-ve-sorgulamasi"
    durum["yildirim-belediyesi"]["hizmetler"][anahtar] = {
        "baslik": "Bilgi Edinme Başvurusu ve Sorgulaması", "url": "https://www.cimer.gov.tr/", "grup": "kurum"}
    excel.guncelle(dosya, [_olay("HIZMET_EKLENDI", "yildirim-belediyesi", anahtar,
                                 "Bilgi Edinme Başvurusu ve Sorgulaması", grup="kurum")], durum, esleme)
    assert _alttaki_dolgu(openpyxl.load_workbook(dosya), ANA, f"J{r}").endswith(excel.KURUM_RENGI)
    return r, anahtar


def test_kuruma_ait_hizmet_kaldirilinca_rengi_de_kaldirilir(ortam):
    dosya, durum, esleme = ortam
    r, anahtar = _kurum_hizmeti_boya(dosya, durum, esleme)
    del durum["yildirim-belediyesi"]["hizmetler"][anahtar]
    sonuc = excel.guncelle(dosya, [_olay("HIZMET_KALDIRILDI", "yildirim-belediyesi", anahtar,
                                         "Bilgi Edinme Başvurusu ve Sorgulaması")], durum, esleme)
    wb = openpyxl.load_workbook(dosya)
    assert wb[ANA][f"J{r}"].value is None
    assert [d["islem"] for d in sonuc["degisiklikler"] if d["hucre"] == f"J{r}"] == ["Kaldırıldı"]
    # Hücre bu güncellemede kırmızıyla vurgulanır; vurgu kalkınca altında kurum rengi kalmamalı.
    assert wb[ANA][f"J{r}"].fill.fgColor.rgb.endswith(excel.VURGU_RENKLERI["kaldirildi"])
    assert not _alttaki_dolgu(wb, ANA, f"J{r}").endswith(excel.KURUM_RENGI)
    assert excel.KURUM_SAYFASI not in wb.sheetnames or not [
        x for x in wb[excel.KURUM_SAYFASI].iter_rows(min_row=2, values_only=True) if x[1] == "yildirim-belediyesi"]


def test_elle_ayni_renkle_boyanan_hucreye_dokunulmaz(ortam):
    dosya, durum, esleme = ortam
    wb = openpyxl.load_workbook(dosya)
    r = _satir(wb[ANA], "Bilgi Edinme Başvurusu ve Sorgulaması")
    wb[ANA][f"J{r}"].fill = openpyxl.styles.PatternFill("solid", fgColor=excel.KURUM_RENGI)
    wb.save(dosya)
    excel.guncelle(dosya, [], durum, esleme, esitle=True)
    assert openpyxl.load_workbook(dosya)[ANA][f"J{r}"].fill.fgColor.rgb.endswith(excel.KURUM_RENGI)


def test_kuruma_ait_siteye_tasinan_hizmetin_x_i_kalir_hucre_boyanir(ortam):
    dosya, durum, esleme = ortam
    wb = openpyxl.load_workbook(dosya)
    r = _satir(wb[ANA], "Bilgi Edinme Başvurusu ve Sorgulaması")
    wb[ANA][f"J{r}"].value = "X"
    wb.save(dosya)
    durum["yildirim-belediyesi"]["hizmetler"]["bilgi-edinme-basvurusu-ve-sorgulamasi"] = {
        "baslik": "Bilgi Edinme Başvurusu ve Sorgulaması", "url": "https://www.cimer.gov.tr/", "grup": "kurum"}
    excel.guncelle(dosya, [], durum, esleme, esitle=True)
    wb = openpyxl.load_workbook(dosya)
    assert wb[ANA][f"J{r}"].value == "X"
    assert _alttaki_dolgu(wb, ANA, f"J{r}").endswith(excel.KURUM_RENGI)
    # Hizmet yeniden belediyenin kendi hizmeti olursa X kalır, otomatik renk kaldırılır
    durum["yildirim-belediyesi"]["hizmetler"]["bilgi-edinme-basvurusu-ve-sorgulamasi"].pop("grup")
    excel.guncelle(dosya, [], durum, esleme, esitle=True)
    wb = openpyxl.load_workbook(dosya)
    assert wb[ANA][f"J{r}"].value == "X"
    assert not _alttaki_dolgu(wb, ANA, f"J{r}").endswith(excel.KURUM_RENGI)

def test_ad_degisikligi_ve_buyuksehir_basligi(ortam):
    dosya, durum, esleme = ortam
    bs0 = openpyxl.load_workbook(dosya)[BS]
    bursa_sutun = next(c for c in range(2, bs0.max_column + 1) if str(bs0.cell(1, c).value).startswith("Bursa"))
    evrak = _satir(bs0, "Evrak Takibi")
    eski_baslik = bs0.cell(1, bursa_sutun).value

    # e-Devlet hizmetin adını bütün belediyelerde değiştirdi (yalnız birinde değişirse satır adı değişmez)
    for b in durum.values():
        if "e-imar" in b["hizmetler"]:
            b["hizmetler"]["e-imar-plus"] = {**b["hizmetler"].pop("e-imar"), "baslik": "e-İmar Plus"}
    bbb = durum["bursa-buyuksehir-belediyesi"]["hizmetler"]
    bbb.pop("evrak-takibi", None)
    baslik_sayisi = ayristir.hizmet_sayisi(h.get("grup") for h in bbb.values())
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


def test_tek_belediyede_ad_degisirse_ortak_satir_adi_degismez(ortam):
    """Konak'ta "Tahsilat Bilgileri Sorgulama" -> "Borç İşlemleri" (09.11.2026): satır diğer belediyelerin de
    satırıdır ve "Borç İşlemleri"nin kendi satırı vardır; yalnız Konak'ın X'i taşınır, satır adı aynı kalır."""
    dosya, durum, esleme = ortam
    ana0 = openpyxl.load_workbook(dosya)[ANA]
    tahsilat, borc = _satir(ana0, "Tahsilat Bilgileri Sorgulama"), _satir(ana0, "Borç İşlemleri")
    konak = durum["konak-belediyesi"]["hizmetler"]
    konak.pop("borc-islemleri", None)
    wb = openpyxl.load_workbook(dosya, keep_vba=True)
    wb[ANA][f"S{tahsilat}"].value, wb[ANA][f"S{borc}"].value = "X", None
    wb.save(dosya)
    konak["borc-islemleri"] = {"baslik": "Borç İşlemleri", "url": "#", "ilk_goruldu": "t"}
    assert any("tahsilat-bilgileri-sorgulama" in durum[s]["hizmetler"] for s in ("pursaklar-belediyesi",
                                                                                 "atakum-belediyesi"))
    excel.guncelle(dosya, [_olay("HIZMET_ADI_DEGISTI", "konak-belediyesi", "borc-islemleri", "Borç İşlemleri",
                                 eski_anahtar="tahsilat-bilgileri-sorgulama", eski="Tahsilat Bilgileri Sorgulama",
                                 yeni="Borç İşlemleri")], durum, esleme)
    wb = openpyxl.load_workbook(dosya)
    for ad in (ANA, IKI, BS):
        adlar = [str(wb[ad].cell(r, 1).value or "").strip() for r in range(1, wb[ad].max_row + 1)]
        assert adlar.count("Borç İşlemleri") == 1 and "Tahsilat Bilgileri Sorgulama" in adlar
    assert wb[ANA][f"S{tahsilat}"].value is None and wb[ANA][f"S{borc}"].value == "X"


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
