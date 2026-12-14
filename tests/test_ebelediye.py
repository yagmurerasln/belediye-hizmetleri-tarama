import asyncio
import json

import httpx
import pytest

from tarayici import ayristir, ebelediye
from tarayici import ebelediye_ayristir as ea

PORTAL = """<html><head><title>Yıldırım Belediyesi e-Belediye</title></head><body>
<nav><a href="/">Ana Sayfa</a><a href="/giris">Giriş Yap</a><a href="/sifremi-unuttum">Şifremi Unuttum</a>
<a href="/kvkk">KVKK Aydınlatma Metni</a><a href="https://www.facebook.com/yildirim">Facebook</a></nav>
<div class="kartlar">
  <a href="/borc-sorgulama">Borç Sorgulama</a>
  <a href="/online-odeme">Online Ödeme</a>
  <a href="/emlak/beyan">Emlak Beyan Bilgileri</a>
  <a href="https://ebelediye.yildirim.bel.tr/imar-durumu">İmar Durumu</a>
  <button type="button" onclick="ac('nikah')">Nikah Başvurusu</button>
  <a href="javascript:void(0)">Su Faturası Sorgulama</a>
  <a href="https://www.turkiye.gov.tr/yildirim-belediyesi-borc-islemleri-v3">e-Devlet Borç İşlemleri</a>
  <a href="/haberler">Haberler</a>
  <a href="/online-islemler">Online İşlemler</a>
</div>
<footer>Ulakbel Bilişim © 2026</footer></body></html>"""

ALT_SAYFA = """<html><body><a href="/ruhsat">İşyeri Ruhsatı Başvurusu</a>
<a href="/borc-sorgulama">Borç Sorgulama</a></body></html>"""

SITE = """<html><body><a href="/haberler">Haberler</a>
<a href="https://ebelediye.yildirim.bel.tr/">e-Belediye</a></body></html>"""

EDEVLET_YONLENDIRME = """<html><body><a href="/belediyeler">Belediyeler</a>
<a href="https://www.facebook.com/turkiyegovtr">Facebook</a>
<a class="hizmete-git" href="https://online.nilufer.bel.tr/">Hizmete Git</a></body></html>"""


def test_hizmetler_gezinme_linklerini_atar():
    h = ea.hizmetler(PORTAL, "https://ebelediye.yildirim.bel.tr/")
    assert [x.baslik for x in h] == ["Borç Sorgulama", "Emlak Beyan Bilgileri", "İmar Durumu",
                                     "Nikah Başvurusu", "Online Ödeme", "Su Faturası Sorgulama"]
    adres = {x.anahtar: x.url for x in h}
    assert adres["borc-sorgulama"] == "https://ebelediye.yildirim.bel.tr/borc-sorgulama"
    # Adresi olmayan düğmeler portal adresini paylaşır; birbirine karışmasın diye anahtarla ayrılır.
    assert adres["nikah-basvurusu"] == "https://ebelediye.yildirim.bel.tr/#nikah-basvurusu"
    assert adres["su-faturasi-sorgulama"] == "https://ebelediye.yildirim.bel.tr/#su-faturasi-sorgulama"


@pytest.mark.parametrize("metin, beklenen", [
    ("Borç Sorgulama", True), ("Su Faturası", True), ("e-İmar", True), ("Online Ödeme", True),
    ("Haberler", False), ("Şifremi Unuttum", False), ("KVKK Başvuru Formu", False), ("Süreç", False),
    ("1234", False), ("Bu sayfada yer alan bilgiler borç sorgulama için kullanılır ve başka hiçbir amaçla", False),
])
def test_hizmet_metni_mi(metin, beklenen):
    assert ea.hizmet_metni_mi(metin) is beklenen


def test_alt_sayfalar_ve_saglayici():
    assert ea.alt_sayfalar(PORTAL, "https://ebelediye.yildirim.bel.tr/") == [
        "https://ebelediye.yildirim.bel.tr/online-islemler"]
    assert ea.saglayici(PORTAL) == "Ulakbel"
    assert ea.saglayici("<html>bilinmeyen</html>") is None


def test_portal_linki():
    assert ea.portal_linki(SITE, "https://www.yildirim.bel.tr/") == "https://ebelediye.yildirim.bel.tr/"
    assert ea.portal_linki("<a href='/haberler'>Haberler</a>", "https://www.x.bel.tr/") is None
    # e-Devlet'in yönlendirme sayfasında metni "Hizmete Git" olan dış belediye linki de kabul edilir.
    assert ea.portal_linki(EDEVLET_YONLENDIRME, "https://www.turkiye.gov.tr/nilufer-belediyesi-ebelediye-1",
                           her_dis_link=True) == "https://online.nilufer.bel.tr/"


def test_alan_adi_tahminleri():
    assert ea.alan_adi_tahminleri("yildirim-belediyesi", "Bursa", "ilce") == ["yildirim.bel.tr"]
    assert ea.alan_adi_tahminleri("bursa-buyuksehir-belediyesi", "Bursa", "buyuksehir")[0] == "bursa.bel.tr"
    assert ea.alan_adi_tahminleri("bursa-yenisehir-belediyesi", "Bursa", "ilce") == [
        "bursayenisehir.bel.tr", "bursa-yenisehir.bel.tr", "yenisehir.bel.tr"]


def test_belediye_sayfasi_mi():
    assert ea.belediye_sayfasi_mi(PORTAL, "Yıldırım Belediyesi", "Bursa", False)
    assert not ea.belediye_sayfasi_mi(PORTAL, "Nilüfer Belediyesi", "Bursa", False)
    assert not ea.belediye_sayfasi_mi(PORTAL, "Yıldırım Belediyesi", "Bursa", True)


def test_js_ile_calisan_portal_taninir():
    assert ea.js_ile_mi('<html><body><div id="root"></div><script src="app.js"></script></body></html>')
    assert not ea.js_ile_mi(PORTAL)


def test_kayitli_alan():
    assert ea.kayitli_alan("ebelediye.yildirim.bel.tr") == "yildirim.bel.tr"
    assert ea.kayitli_alan("www.ornek.com") == "ornek.com"


def test_edevlet_sayfasindan_web_sitesi():
    sayfa = """<a href="https://www.facebook.com/x">Facebook</a><a href="/belediyeler">Belediyeler</a>
      <a href="http://www.yildirim.bel.tr">http://www.yildirim.bel.tr</a>
      <a href="https://www.yildirim.bel.tr/kurum-hizmeti">Kuruma ait sitede sunulan hizmet</a>"""
    assert ayristir.belediye_web_sitesi(sayfa) == "http://www.yildirim.bel.tr"
    assert ayristir.belediye_web_sitesi("<a href='/x'>x</a>") is None


# --- Uçtan uca (ağ yerine sahte sunucu) ---------------------------------------

def _transport(sayfalar: dict[str, str]):
    def yanit(istek: httpx.Request):
        url = str(istek.url)
        for aday in (url, url.rstrip("/"), url.rstrip("/") + "/"):
            if aday in sayfalar:
                return httpx.Response(200, text=sayfalar[aday], headers={"content-type": "text/html; charset=utf-8"})
        raise httpx.ConnectError("alan adı yok", request=istek)
    return httpx.MockTransport(yanit)


LISTE = {
    "belediyeler": {
        "yildirim-belediyesi": {"ad": "Yıldırım Belediyesi", "il": "Bursa", "tur": "ilce",
                                "url": "https://www.turkiye.gov.tr/yildirim-belediyesi", "hizmetler": {}},
        "nilufer-belediyesi": {"ad": "Nilüfer Belediyesi", "il": "Bursa", "tur": "ilce",
                               "url": "https://www.turkiye.gov.tr/nilufer-belediyesi",
                               "hizmetler": {"e-belediye": {"baslik": "e-Belediye",
                                                            "url": "https://www.turkiye.gov.tr/nilufer-belediyesi-ebelediye-1"}}},
        "orhaneli-belediyesi": {"ad": "Orhaneli Belediyesi", "il": "Bursa", "tur": "ilce",
                                "url": "https://www.turkiye.gov.tr/orhaneli-belediyesi", "hizmetler": {}},
        "kestel-belediyesi": {"ad": "Kestel Belediyesi", "il": "Bursa", "tur": "ilce", "web": "https://www.kestel.bel.tr",
                              "url": "https://www.turkiye.gov.tr/kestel-belediyesi", "hizmetler": {}},
    }
}


def _sayfalar():
    return {
        # Yıldırım: web sitesi adı tahminle bulunur, sitedeki e-Belediye linki izlenir.
        "https://www.yildirim.bel.tr/": SITE,
        "https://ebelediye.yildirim.bel.tr/": PORTAL,
        "https://ebelediye.yildirim.bel.tr/online-islemler": ALT_SAYFA,
        # Nilüfer: e-Devlet'teki e-Belediye hizmeti portala yönlendirir.
        "https://www.turkiye.gov.tr/nilufer-belediyesi-ebelediye-1": EDEVLET_YONLENDIRME,
        "https://online.nilufer.bel.tr/": "<html><body><a href='/borc'>Borç Ödeme</a><a href='/beyan'>Emlak Beyanı</a></body></html>",
        # Kestel: portal JavaScript ile çalışıyor.
        "https://www.kestel.bel.tr": "<a href='https://e-belediye.kestel.bel.tr/'>e-Belediye</a>",
        "https://e-belediye.kestel.bel.tr/": '<html><body><div id="app"></div></body></html>',
        # Orhaneli: hiçbir şey yok.
    }


_GERCEK_TARA = ebelediye.tara


def _calistir(tmp_path, sayfalar, monkeypatch, *ek):
    liste = tmp_path / "durum.json"
    liste.write_text(json.dumps(LISTE), "utf-8")
    elle = tmp_path / "elle.json"
    if not elle.exists():
        elle.write_text("{}", "utf-8")
    def sahte_tara(*a, **k):
        return _GERCEK_TARA(*a, **k, transport=_transport(sayfalar))
    monkeypatch.setattr(ebelediye, "tara", sahte_tara)
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    return ebelediye.main(["--veri-dizini", str(tmp_path / "veri"), "--belediye-listesi", str(liste),
                           "--elle-adresler", str(elle), *ek])


async def _hemen(*_):
    return None


def test_uctan_uca(tmp_path, monkeypatch):
    sayfalar = _sayfalar()
    assert _calistir(tmp_path, sayfalar, monkeypatch) == 0
    veri = tmp_path / "veri"
    durum = json.loads((veri / "durum.json").read_text("utf-8"))["belediyeler"]
    assert set(durum) == {"yildirim-belediyesi", "nilufer-belediyesi"}
    y = durum["yildirim-belediyesi"]
    assert y["url"] == "https://ebelediye.yildirim.bel.tr/"
    assert y["kaynak"] == "web-sitesi" and y["saglayici"] == "Ulakbel"
    assert y["edevlet"] == "https://www.turkiye.gov.tr/yildirim-belediyesi"
    # Alt sayfadaki ("Online İşlemler") hizmetler de alınır.
    assert "isyeri-ruhsati-basvurusu" in y["hizmetler"] and len(y["hizmetler"]) == 7
    assert durum["nilufer-belediyesi"]["kaynak"] == "e-devlet"

    okunamayan = {o["belediye"]: o for o in json.loads((veri / "okunamayanlar.json").read_text("utf-8"))}
    assert okunamayan["orhaneli-belediyesi"]["portal"] is None
    assert okunamayan["kestel-belediyesi"]["portal"] == "https://e-belediye.kestel.bel.tr/"
    assert "JavaScript" in okunamayan["kestel-belediyesi"]["neden"]
    tarama = json.loads((veri / "taramalar.json").read_text("utf-8"))[0]
    assert tarama["ilk_tarama"] and tarama["hata_sayisi"] == 0 and tarama["portalsiz_sayisi"] == 1

    # İkinci tarama: Yıldırım bir hizmet ekliyor; Nilüfer'in portalı geçici olarak açılmıyor (durumu korunur).
    sayfalar["https://ebelediye.yildirim.bel.tr/online-islemler"] += "<a href='/otopark'>Otopark Aboneliği</a>"
    del sayfalar["https://online.nilufer.bel.tr/"]
    assert _calistir(tmp_path, sayfalar, monkeypatch) == 0
    olaylar = json.loads((veri / "olaylar.json").read_text("utf-8"))
    assert [(o["tur"], o["anahtar"]) for o in olaylar] == [("HIZMET_EKLENDI", "otopark-aboneligi")]
    durum = json.loads((veri / "durum.json").read_text("utf-8"))["belediyeler"]
    assert "nilufer-belediyesi" in durum and durum["nilufer-belediyesi"]["son_hata"]
    tarama = json.loads((veri / "taramalar.json").read_text("utf-8"))[0]
    assert [h["belediye"] for h in tarama["hatalar"]] == ["nilufer-belediyesi"]


def test_elle_adres_ve_devre_disi(tmp_path, monkeypatch):
    sayfalar = _sayfalar()
    sayfalar["https://portal.ornek.com/"] = "<a href='/vergi'>Vergi Borcu Sorgulama</a><a href='/ruhsat'>Ruhsat Başvurusu</a>"
    (tmp_path / "elle.json").write_text(json.dumps({
        "_aciklama": "x", "orhaneli-belediyesi": "https://portal.ornek.com/", "yildirim-belediyesi": None}), "utf-8")
    assert _calistir(tmp_path, sayfalar, monkeypatch) == 0
    durum = json.loads((tmp_path / "veri" / "durum.json").read_text("utf-8"))["belediyeler"]
    assert durum["orhaneli-belediyesi"]["kaynak"] == "elle"
    assert "yildirim-belediyesi" not in durum


def test_tek_belediye_taramasi_digerlerini_silmez(tmp_path, monkeypatch):
    sayfalar = _sayfalar()
    assert _calistir(tmp_path, sayfalar, monkeypatch) == 0
    assert _calistir(tmp_path, sayfalar, monkeypatch, "--belediye", "yildirim-belediyesi") == 0
    durum = json.loads((tmp_path / "veri" / "durum.json").read_text("utf-8"))["belediyeler"]
    assert set(durum) == {"yildirim-belediyesi", "nilufer-belediyesi"}
    assert json.loads((tmp_path / "veri" / "olaylar.json").read_text("utf-8")) == []


# --- Gerçek taramada görülen hatalar -----------------------------------------

def test_kelime_icindeki_e_hizmet_portal_sayilmaz():
    # Yıldırım'da 'kultur-ve-hizmet-guvence-komisyonu' adresi 'e-hizmet' sanılıp portal seçilmişti.
    site = """<a href="/kurumsal-yapi/egitim-kultur-ve-hizmet-guvence-komisyonu.html">Hizmet Güvence Komisyonu</a>
      <a href="/hizmetrehberi/strateji-gelistirme-hizmetleri">Strateji</a>"""
    assert ea.portal_linki(site, "https://www.yildirim.bel.tr/") is None
    assert ea.portal_linki('<a href="/e-hizmetler">Hizmetler</a>', "https://www.x.bel.tr/") == "https://www.x.bel.tr/e-hizmetler"


@pytest.mark.parametrize("metin", [
    "06.04.2026 Tarihli Meclis Gündem İlanı", "Zabıta Müdürlüğü", "Stratejik Plan", "Kira İhale İlanı",
    "Dijital Temizlik 2 yıl önce", "Encümen Üyeleri", "E-Posta Doğrulama Linki", "Zabıta Hizmetleri", "Askı İlanları",
    "Alaçatı Kentsel Tasarım Rehberi esnafla paylaşıldı: “Alaçatı kimliğine sahip çıkıyor”", "Plan ve Bütçe Komisyonu",
    "20 Aralık Pazar", "VATANDAŞLARIMIZA ONLİNE ÖDEME...",
])
def test_haber_ilan_ve_birim_adlari_hizmet_sayilmaz(metin):
    assert not ea.hizmet_metni_mi(metin)


def test_kart_basligi_ikon_ve_aciklama_ayiklanir():
    html = """<a href="/a"><span class="material-icons">verified</span> Evrak Doğrula <span class="material-icons">open_in_new</span></a>
      <a href="/b"><h3>Belge Doğrulama</h3><p>Resmi belgelerinizi güvenle kontrol edin.</p></a>
      <a href="/c">Online Ödeme ↗ (yeni sekmede açılır)</a>
      <a href="/d">- ENCÜMEN KARARLARI - ENCÜMEN KARARLARI</a>
      <a href="/e"><span>Doğrulama</span><span>Evrak Sorgulama</span><span>Belediye evrakını doğrulayın</span></a>"""
    assert [h.baslik for h in ea.hizmetler(html, "https://ebelediye.x.bel.tr/")] == [
        "Belge Doğrulama", "Doğrulama", "Evrak Doğrula", "Online Ödeme"]


def test_kurumsal_sitede_menu_ve_haberler_okunmaz():
    html = """<header><a href="/odeme">Online Ödeme</a></header><nav><a href="/abone">Abone ol</a></nav>
      <div class="haberler"><a href="/h">Nikah Salonu Açıldı</a></div>
      <main><a href="/borc">Borç Sorgulama</a><a href="/beyan">Emlak Beyanı</a></main><footer><a href="/k">KVKK</a></footer>"""
    assert [h.baslik for h in ea.hizmetler(html, "https://www.x.bel.tr/e-belediye")] == ["Borç Sorgulama", "Emlak Beyanı"]
    # Ayrı portal sunucusunda menü de hizmet listesidir.
    assert [h.baslik for h in ea.hizmetler(html, "https://ebelediye.x.bel.tr/")] == [
        "Borç Sorgulama", "Emlak Beyanı", "Online Ödeme"]


def test_baska_kurumun_sitesi_portal_sayilmaz():
    site = '<a href="https://onlineislem.aski.gov.tr/">Online İşlemler</a>'
    assert ea.portal_linki(site, "https://www.kizilcahamam.bel.tr/") is None
    assert ea.portal_linki('<a href="https://e.bahcelievler.istanbul/">e-Belediye</a>',
                           "https://www.bahcelievler.istanbul/") == "https://e.bahcelievler.istanbul/"


def test_giris_sayfasi_taninir():
    assert ea.giris_sayfasi_mi("https://online.torul.bel.tr/ebelediye/login.xhtml", "")
    assert ea.giris_sayfasi_mi("https://e.x.bel.tr/", "<form><input type=password></form>")
    assert not ea.giris_sayfasi_mi("https://e.x.bel.tr/", "<a href='/borc'>Borç</a>")


def test_kurumsal_sayfadan_ayri_portala_gecilir(tmp_path, monkeypatch):
    sayfalar = _sayfalar()
    # Sitenin e-Belediye sayfası yalnız tanıtım; asıl portal ayrı sunucuda.
    sayfalar["https://www.yildirim.bel.tr/"] = '<a href="/e-belediye">e-Belediye</a>'
    sayfalar["https://www.yildirim.bel.tr/e-belediye"] = (
        '<main><a href="https://ebelediye.yildirim.bel.tr/">Online Ödeme</a><a href="/beyan">Emlak Beyanı</a></main>')
    assert _calistir(tmp_path, sayfalar, monkeypatch) == 0
    durum = json.loads((tmp_path / "veri" / "durum.json").read_text("utf-8"))["belediyeler"]
    assert durum["yildirim-belediyesi"]["url"] == "https://ebelediye.yildirim.bel.tr/"
    okunamayan = {o["belediye"]: o for o in json.loads((tmp_path / "veri" / "okunamayanlar.json").read_text("utf-8"))}
    assert okunamayan["orhaneli-belediyesi"]["denemeler"]  # neyin denendiği kayda geçer


def test_ayristirici_surumu_degisince_durum_yeniden_kurulur(tmp_path, monkeypatch):
    veri = tmp_path / "veri"
    veri.mkdir()
    eski = {"son_tarama": "2026-01-01T00:00:00+00:00", "ayristirici_surumu": 1, "belediyeler": {
        "yildirim-belediyesi": {"ad": "Yıldırım Belediyesi", "il": "Bursa", "tur": "ilce",
                                "url": "https://www.yildirim.bel.tr/kurumsal-yapi/komisyon.html",
                                "hizmetler": {"askı-ilanlari": {"baslik": "Askı İlanları", "url": "x", "ilk_goruldu": "x"}}},
        "kestel-belediyesi": {"ad": "Kestel Belediyesi", "il": "Bursa", "tur": "ilce", "url": "x", "hizmetler": {"a": {}}}}}
    (veri / "durum.json").write_text(json.dumps(eski), "utf-8")
    assert _calistir(tmp_path, _sayfalar(), monkeypatch) == 0
    durum = json.loads((veri / "durum.json").read_text("utf-8"))
    assert durum["ayristirici_surumu"] == ea.AYRISTIRICI_SURUMU
    assert durum["belediyeler"]["yildirim-belediyesi"]["url"] == "https://ebelediye.yildirim.bel.tr/"
    assert "kestel-belediyesi" not in durum["belediyeler"]  # eski hatalı okuma korunmaz
    assert json.loads((veri / "olaylar.json").read_text("utf-8")) == []
