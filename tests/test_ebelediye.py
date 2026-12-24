import asyncio
import json

import httpx
import pytest

from tarayici import ayristir, detsis, ebelediye, fark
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

SITE = """<html><body><h1>Yıldırım Belediyesi</h1><a href="/haberler">Haberler</a>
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
        "https://online.nilufer.bel.tr/": "<html><body><a href='/borc'>Borç Ödeme</a></body></html>",
        # Kestel: portal JavaScript ile çalışıyor.
        "https://www.kestel.bel.tr": "<a href='https://e-belediye.kestel.bel.tr/'>e-Belediye</a>",
        "https://e-belediye.kestel.bel.tr/": '<html><body><div id="app"></div></body></html>',
        # Orhaneli: hiçbir şey yok.
    }


_GERCEK_TARA = ebelediye.tara
_GERCEK_LISTE = ebelediye.belediye_listesi


def _calistir(tmp_path, sayfalar, monkeypatch, *ek):
    liste = tmp_path / "durum.json"
    liste.write_text(json.dumps(LISTE), "utf-8")
    elle = tmp_path / "elle.json"
    if not elle.exists():
        elle.write_text("{}", "utf-8")
    def sahte_tara(*a, **k):
        return _GERCEK_TARA(*a, **k, transport=_transport(sayfalar))
    monkeypatch.setattr(ebelediye, "tara", sahte_tara)
    # Test hızlı kalsın: ilceler.json'dan eklenen belediyelerden yalnız Bursa'dakiler.
    monkeypatch.setattr(ebelediye, "belediye_listesi",
                        lambda e, el: {s: k for s, k in _GERCEK_LISTE(e, el).items() if k["il"] == "Bursa"})
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    return ebelediye.main(["--veri-dizini", str(tmp_path / "veri"), "--onbellek-dizini", str(tmp_path / "onbellek"),
                           "--belediye-listesi", str(liste),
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
    assert tarama["ilk_tarama"] and tarama["hata_sayisi"] == 0
    # e-Devlet listesinde olmayan Bursa ilçeleri (ör. Osmangazi) de taranır; portalları bu testte yok.
    assert "osmangazi-belediyesi" in okunamayan and okunamayan["osmangazi-belediyesi"]["portal"] is None
    assert tarama["portalsiz_sayisi"] == len([o for o in okunamayan.values() if not o["portal"]])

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


def test_alt_alan_onbellegi_sitede_yayinlanmaz(tmp_path, monkeypatch):
    """crt.sh önbelleği docs/ (veri dizini) altına değil önbellek dizinine yazılır; eski yerdeki dosya taşınır."""
    veri = tmp_path / "veri"
    veri.mkdir()
    eski = {"ornek.bel.tr": {"tarih": "2026-12-20T00:00:00+00:00", "alt_alanlar": ["panel.ornek.bel.tr"]}}
    (veri / "alt_alanlar.json").write_text(json.dumps(eski), "utf-8")
    assert _calistir(tmp_path, _sayfalar(), monkeypatch, "--sertifika-sinir", "0") == 0
    assert not (veri / "alt_alanlar.json").exists()
    yeni = json.loads((tmp_path / "onbellek" / "alt_alanlar.json").read_text("utf-8"))
    assert yeni["ornek.bel.tr"] == eski["ornek.bel.tr"]


def test_elle_adres_ve_devre_disi(tmp_path, monkeypatch):
    sayfalar = _sayfalar()
    sayfalar["https://portal.ornek.com/"] = "<a href='/vergi'>Vergi Borcu Sorgulama</a>"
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


# --- Yanlış portal adreslerinin elenmesi --------------------------------------------------------------------------

@pytest.mark.parametrize("url, beklenen", [
    ("https://ebelediye.yildirim.bel.tr/", True),
    ("https://e-belediye.bursa-yenisehir.bel.tr", True),
    ("https://online.sungurlu.bel.tr/ebelediye/login.xhtml", True),
    ("https://www.cesme.bel.tr/e-belediye", True),
    ("https://www.agli.bel.tr/e-belediye.php", True),
    ("https://www.hacilar.bel.tr/hizmetler/online-islemler/29/", True),
    ("https://www.tekirdag.bel.tr", False),                                     # sitenin ana sayfası
    ("https://www.kizilkaya.bel.tr/evlendirme-hizmetleri/", False),             # 'e-hizmet' kelime içinde
    ("https://www.bala.bel.tr/taziye-hizmetleri", False),
    ("https://www.tekke.bel.tr/manset/arac-ve-makine-parkimizi-guclendirmeye-devam-ediyoruz/", False),
    ("https://www.bandirma.bel.tr/sayfalar/evlendirme-hizmeti-icin-gerekli-belgeler", False),
])
def test_portal_adresi_mi(url, beklenen):
    assert ea.portal_adresi_mi(url) is beklenen


def test_alan_adi_belediyenin_mi():
    assert ea.alan_adi_belediyenin_mi("https://e-belediye.kepez.bel.tr/", "Antalya Kepez Belediyesi", "Antalya")
    assert ea.alan_adi_belediyenin_mi("https://e-belediye.bursa-yenisehir.bel.tr", "Bursa Yenişehir Belediyesi", "Bursa")
    assert ea.alan_adi_belediyenin_mi("https://ebelediye.bursa.bel.tr", "Bursa Büyükşehir Belediyesi", "Bursa")
    assert ea.alan_adi_belediyenin_mi("https://www.bahcelievler.istanbul/e-belediye", "Bahçelievler Belediyesi", "İstanbul")
    assert ea.alan_adi_belediyenin_mi("https://ebelediyev2.muratpasa-bld.gov.tr", "Muratpaşa Belediyesi", "Antalya")
    # Başka kurumlar ve başka belediyeler
    assert not ea.alan_adi_belediyenin_mi("https://www.belediye.gov.tr/", "Hakkari Belediyesi", "Hakkari")
    assert not ea.alan_adi_belediyenin_mi("https://onlineislem.aski.gov.tr/", "Kızılcahamam Belediyesi", "Ankara")
    assert not ea.alan_adi_belediyenin_mi("https://ebelediye.yildirim.bel.tr/", "Nilüfer Belediyesi", "Bursa")
    # Site elle verildiyse alan adında belediyenin adı geçmese de aynı alan adı kabul edilir.
    assert ea.alan_adi_belediyenin_mi("https://portal.ornek.com/", "Orhaneli Belediyesi", "Bursa", "https://www.ornek.com")


@pytest.mark.parametrize("metin", [
    "01.06.2026 Tarihli Meclis Gündemi İlanı", "ÇEŞME BELEDİYE BAŞKANLIĞINDAN İLAN 03 Nisan 2026",
    "Alaçatı Ot Festivali’nde ‘Adalet için Açık Mikrofon Forumu’ yapılacak", "15 Eylül 2026 İhale Sonuç İlanı",
    "Başkan Denizli, CEMR Belgesini imzaladı", "İhale ve Doğrudan Teminler", "Evlendirme Hizmeti için Gerekli Belgeler",
])
def test_haber_ve_ilan_basliklari_hizmet_sayilmaz(metin):
    assert not ea.hizmet_metni_mi(metin, site_ici=True)


def test_ayri_portalda_ihale_ve_encumen_hizmettir():
    assert ea.hizmet_metni_mi("İhaleler") and ea.hizmet_metni_mi("Meclis/Encümen Kararları")
    assert not ea.hizmet_metni_mi("01.06.2026 Tarihli Meclis Gündemi İlanı")   # tarih her yerde elenir


def test_kart_linkinde_baslik_okunur():
    html = """<a href="/borc"><h4>Borç Ödeme</h4><p>Vergi borcu ve diğer borçlarınızı sorgulayıp ödeme
      yapabilirsiniz.</p></a><a href="/imar"><span class="card-title">İmar Durumu</span> İmar bilgisine ve harç
      hesabına erişebilirsiniz.</a>"""
    assert [h.baslik for h in ea.hizmetler(html, "https://ebelediye.x.bel.tr/")] == ["Borç Ödeme", "İmar Durumu"]


def test_site_icindeki_portal_sayfasinda_menu_ve_alt_bilgi_okunmaz():
    html = """<header><a href="/imar-durumu">İmar Durumu</a></header><nav><a href="/cenaze">Cenaze İşlemleri</a></nav>
      <main><a href="https://ebelediye.x.bel.tr/borc">Borç Sorgulama</a></main>
      <footer><a href="/nikah">Nikah Başvurusu</a></footer>"""
    assert [h.baslik for h in ea.hizmetler(html, "https://www.x.bel.tr/e-belediye")] == ["Borç Sorgulama"]
    # Ayrı portal alan adında menü de okunur (portalların hizmet menüsü çoğunlukla <nav> içindedir).
    assert len(ea.hizmetler(html, "https://ebelediye.x.bel.tr/")) == 4


def test_belediye_listesi_edevlette_olmayanlari_ekler():
    edevlet = {"bursa-yenisehir-belediyesi": {"ad": "Bursa Yenişehir Belediyesi", "il": "Bursa", "tur": "ilce",
                                              "hizmetler": {}},
               "kirikkale-belediyesi": {"ad": "Kırıkkale Belediyesi", "il": "Kırıkkale", "tur": "il", "hizmetler": {}},
               "karadeniz-eregli-belediyesi": {"ad": "Karadeniz Ereğli Belediyesi", "il": "Zonguldak", "tur": "ilce",
                                               "hizmetler": {}}}
    elle = {"ornek-belde-belediyesi": {"ad": "Örnek Belde Belediyesi", "il": "Bursa", "portal": "https://x.bel.tr"},
            "yildirim-belediyesi": "https://ebelediye.yildirim.bel.tr/"}
    liste = ebelediye.belediye_listesi(edevlet, elle, detsis=[])
    # Diyarbakır Yenişehir e-Devlet'te yok; aynı adlı ilçe başka illerde de olduğu için il önekiyle eklenir.
    assert liste["diyarbakir-yenisehir-belediyesi"]["ad"] == "Yenişehir Belediyesi"
    assert liste["diyarbakir-yenisehir-belediyesi"]["il"] == "Diyarbakır"
    # e-Devlet'teki kayıt iki kez eklenmez; büyükşehir olmayan ilin 'Merkez' ilçesi il belediyesidir.
    assert sum(1 for k in liste.values() if k["il"] == "Bursa" and "Yenişehir" in k["ad"]) == 1
    assert not any("merkez" in s for s in liste if s.startswith("kirikkale"))
    assert liste["bursa-buyuksehir-belediyesi"]["tur"] == "buyuksehir"
    assert liste["osmangazi-belediyesi"]["tur"] == "ilce"
    assert liste["ornek-belde-belediyesi"]["tur"] == "belde"
    assert not any(k["il"] == "Zonguldak" and k["ad"] == "Ereğli Belediyesi" for k in liste.values())
    assert 1000 <= len(liste) <= 1100
    # DETSİS listesiyle beldeler de eklenir (gerçek dosya).
    assert len(ebelediye.belediye_listesi(edevlet, elle)) >= 1400


def test_detsis_eslestirme_ve_beldeler():
    edevlet = {"karadeniz-eregli-belediyesi": {"ad": "Karadeniz Ereğli Belediyesi", "il": "Zonguldak", "tur": "ilce",
                                               "hizmetler": {}},
               "ondokuzmayis-belediyesi": {"ad": "Ondokuzmayıs Belediyesi", "il": "Samsun", "tur": "ilce",
                                           "hizmetler": {}, "web": "https://www.19mayis.bel.tr/"}}
    detsis = [
        {"detsis": "1", "ad": "Ereğli Belediyesi", "il": "Zonguldak", "ilce": "Ereğli", "web": "https://www.kdzeregli.bel.tr/"},
        {"detsis": "2", "ad": "Ereğli Belediyesi", "il": "Konya", "ilce": "Ereğli", "web": "https://www.eregli.bel.tr/"},
        {"detsis": "3", "ad": "19 Mayıs Belediyesi", "il": "Samsun", "ilce": "19 Mayıs", "web": "https://x.bel.tr/"},
        {"detsis": "4", "ad": "Akarçay Görümlü Belediyesi", "il": "Tokat", "ilce": "Almus", "web": None},
        {"detsis": "5", "ad": "Akören Belediyesi", "il": "Afyonkarahisar", "ilce": "Sinanpaşa", "web": "https://a.bel.tr/"},
        {"detsis": "6", "ad": "Akören Belediyesi", "il": "Konya", "ilce": "Akören", "web": "https://b.bel.tr/"},
    ]
    liste = ebelediye.belediye_listesi(edevlet, {}, detsis)
    # e-Devlet'te ön ekle yazılan ilçe ve farklı adla yazılan belediye eşleşir; yeni kayıt açılmaz.
    assert liste["karadeniz-eregli-belediyesi"]["detsis_web"] == "https://www.kdzeregli.bel.tr/"
    assert liste["ondokuzmayis-belediyesi"]["detsis"] == "3"
    assert not any(k.get("detsis") == "1" for s, k in liste.items() if s != "karadeniz-eregli-belediyesi")
    # Konya Ereğli ilceler.json'dan gelen kayıtla eşleşir.
    assert liste["konya-eregli-belediyesi"]["detsis_web"] == "https://www.eregli.bel.tr/"
    # Beldeler eklenir; sitesi olmayan da taranır (adres tahmini). Aynı adlı belde başka ilde varsa il öneki alır.
    assert liste["akarcay-gorumlu-belediyesi"]["tur"] == "belde"
    assert "detsis_web" not in liste["akarcay-gorumlu-belediyesi"]
    assert liste["afyonkarahisar-akoren-belediyesi"]["detsis_web"] == "https://a.bel.tr/"
    assert liste["akoren-belediyesi"]["tur"] == "ilce" and liste["akoren-belediyesi"]["detsis"] == "6"


def test_detsis_site_adresi():
    assert detsis.site_adresi("www.x.bel.tr") == "https://www.x.bel.tr/"
    assert detsis.site_adresi("http://x.bel.tr/a") == "https://x.bel.tr/a"
    assert detsis.site_adresi("www@mut.bel.tr") == "https://mut.bel.tr/"
    assert detsis.site_adresi("info@.erentepe.bel.tr") == "https://erentepe.bel.tr/"
    assert detsis.site_adresi("") is None and detsis.site_adresi("yok") is None
    assert detsis.belediye_adi("Adana Büyükşehir Belediye Başkanlığı") == "Adana Büyükşehir Belediyesi"


def test_detsis_sitesi_e_devlettekine_ek_olarak_denenir():
    sayfalar = {"https://www.yeni.bel.tr/": SITE.replace("yildirim", "yeni").replace("Yıldırım", "Yeni"),
                "https://ebelediye.yeni.bel.tr/": PORTAL.replace("yildirim", "yeni")}
    kayit = {"ad": "Yeni Belediyesi", "il": "Bursa", "tur": "belde", "hizmetler": {},
             "web": "https://eski-acilmayan.bel.tr/", "detsis_web": "https://www.yeni.bel.tr/"}
    p = asyncio.run(_bul("yeni-belediyesi", kayit, sayfalar))
    assert p.portal == "https://ebelediye.yeni.bel.tr/" and p.kaynak == "web-sitesi"


def _tek(slug, ad, il, **ek):
    return {slug: {"ad": ad, "il": il, "tur": "ilce", "hizmetler": {}, **ek}}


async def _bul(slug, kayit, sayfalar, elle=None, onceki=None):
    g = ebelediye.Getirici(4, _transport(sayfalar))
    try:
        return await ebelediye.portal_bul(g, slug, kayit, elle or {}, onceki)
    finally:
        await g.kapat()


def test_sitedeki_haber_linki_portal_sayilmaz(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    site = """<h1>Tekke Belediyesi</h1>
      <a href="/manset/e-hizmetler-icin-yeni-donem">e-Hizmetler için yeni dönem</a>"""
    sayfalar = {"https://www.tekke.bel.tr": site,
                "https://www.tekke.bel.tr/manset/e-hizmetler-icin-yeni-donem": PORTAL}
    kayit = _tek("tekke-belediyesi", "Tekke Belediyesi", "Tokat")["tekke-belediyesi"]
    p = asyncio.run(_bul("tekke-belediyesi", kayit, sayfalar))
    assert not p.hizmetler and "portal adresine benzemiyor" in p.neden


def test_ayni_adli_ilcede_il_adi_aranir(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    site = "<h1>Kepez Belediyesi</h1><p>Antalya</p><a href='https://e-belediye.kepez.bel.tr/'>e-Belediye</a>"
    portal = "<a href='/borc'>Borç Sorgulama</a><a href='/odeme'>Online Ödeme</a>"
    sayfalar = {"https://www.kepez.bel.tr": site, "https://e-belediye.kepez.bel.tr/": portal}
    antalya = {"ad": "Antalya Kepez Belediyesi", "il": "Antalya", "tur": "ilce", "hizmetler": {}}
    canakkale = {"ad": "Çanakkale Kepez Belediyesi", "il": "Çanakkale", "tur": "belde", "hizmetler": {}}
    assert asyncio.run(_bul("antalya-kepez-belediyesi", antalya, sayfalar)).hizmetler
    # Çanakkale'deki Kepez'e Antalya'nın sitesi/portalı yazılmaz (sitede 'Çanakkale' geçmiyor).
    p = asyncio.run(_bul("canakkale-kepez-belediyesi", canakkale, sayfalar))
    assert not p.hizmetler and p.portal is None


def test_ayni_portal_iki_belediyede_bulunursa_ikisine_de_yazilmaz(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    portal = ("<title>Hacılar Belediyesi e-Belediye</title><p>Kayseri Kırıkkale</p>"
              "<a href='/borc'>Borç Sorgulama</a>")
    belediyeler = {**_tek("kayseri-hacilar-belediyesi", "Kayseri Hacılar Belediyesi", "Kayseri"),
                   **_tek("kirikkale-hacilar-belediyesi", "Kırıkkale Hacılar Belediyesi", "Kırıkkale")}
    sayfalar = {"https://ebelediye.hacilar.bel.tr": portal}
    sonuc, okunamayan = asyncio.run(ebelediye.tara(belediyeler, {}, {}, 4, "2026-01-01T00:00:00+00:00",
                                                   transport=_transport(sayfalar)))
    assert all(b.hizmetler is None for b in sonuc.belediyeler)
    assert all("aynı portal" in o["neden"] for o in okunamayan)
    # Elle girilen adres çakışma denetiminden muaftır.
    sonuc, _ = asyncio.run(ebelediye.tara(belediyeler, {"kayseri-hacilar-belediyesi": "https://ebelediye.hacilar.bel.tr"},
                                          {}, 4, "2026-01-01T00:00:00+00:00", transport=_transport(sayfalar)))
    assert {b.slug for b in sonuc.belediyeler if b.hizmetler} == {"kayseri-hacilar-belediyesi"}


def test_ayristirici_surumu_degisince_veri_bastan_kurulur(tmp_path, monkeypatch):
    sayfalar = _sayfalar()
    veri = tmp_path / "veri"
    veri.mkdir()
    eski = {"son_tarama": "x", "ayristirici_surumu": 1, "belediyeler": {"orhaneli-belediyesi": {
        "ad": "Orhaneli Belediyesi", "il": "Bursa", "tur": "ilce", "url": "https://www.belediye.gov.tr/",
        "hizmetler": {"haber": {"baslik": "Haber", "url": "https://www.belediye.gov.tr/", "ilk_goruldu": "x"}}}}}
    (veri / "durum.json").write_text(json.dumps(eski), "utf-8")
    assert _calistir(tmp_path, sayfalar, monkeypatch) == 0
    durum = json.loads((veri / "durum.json").read_text("utf-8"))
    assert durum["ayristirici_surumu"] == ea.AYRISTIRICI_SURUMU
    assert "orhaneli-belediyesi" not in durum["belediyeler"]
    assert json.loads((veri / "olaylar.json").read_text("utf-8")) == []



def _sahte_okunmus(veri, surum, n=25):
    """Önceki taramada n belediyenin portalı okunmuş gibi bir durum dosyası yazar."""
    belediyeler = {f"sahte-{i}-belediyesi": {
        "ad": f"Sahte {i} Belediyesi", "il": "Bursa", "tur": "ilce", "url": f"https://e.sahte{i}.bel.tr/",
        "hizmetler": {"borc": {"baslik": "Borç", "url": "https://e.sahte.bel.tr/borc", "ilk_goruldu": "x"}}}
        for i in range(n)}
    veri.mkdir(exist_ok=True)
    eski = {"son_tarama": "x", "ayristirici_surumu": surum, "belediyeler": belediyeler}
    (veri / "durum.json").write_text(json.dumps(eski), "utf-8")
    (veri / "olaylar.json").write_text(json.dumps([{"tur": "HIZMET_EKLENDI", "eski": True}]), "utf-8")
    return eski


@pytest.mark.parametrize("surum_farki", [0, 1])
def test_toplu_erisim_sorununda_veri_degismez_surum_degisse_de(tmp_path, monkeypatch, surum_farki):
    """25 portal okunmuşken bu kez 2 okunabildi: sürüm aynı da olsa farklı da olsa veri değiştirilmez ve
    eski dosyalar silinmez (önceden sürüm değişince denetim atlanıyor, dosyalar taramadan önce siliniyordu)."""
    veri = tmp_path / "veri"
    eski = _sahte_okunmus(veri, ea.AYRISTIRICI_SURUMU - surum_farki)
    assert _calistir(tmp_path, _sayfalar(), monkeypatch) == 1
    assert json.loads((veri / "durum.json").read_text("utf-8")) == eski
    assert json.loads((veri / "olaylar.json").read_text("utf-8")) == [{"tur": "HIZMET_EKLENDI", "eski": True}]


def test_surum_degisince_kismi_tarama_yapilmaz(tmp_path, monkeypatch):
    veri = tmp_path / "veri"
    eski = _sahte_okunmus(veri, ea.AYRISTIRICI_SURUMU - 1, n=1)
    assert _calistir(tmp_path, _sayfalar(), monkeypatch, "--il", "bursa") == 1
    assert json.loads((veri / "durum.json").read_text("utf-8")) == eski


def test_sonradan_elle_devre_disi_birakilan_portal_silinir(tmp_path, monkeypatch):
    sayfalar = _sayfalar()
    assert _calistir(tmp_path, sayfalar, monkeypatch) == 0
    durum_yolu = tmp_path / "veri" / "durum.json"
    assert "yildirim-belediyesi" in json.loads(durum_yolu.read_text("utf-8"))["belediyeler"]
    (tmp_path / "elle.json").write_text(json.dumps({"yildirim-belediyesi": None}), "utf-8")
    assert _calistir(tmp_path, sayfalar, monkeypatch) == 0
    assert "yildirim-belediyesi" not in json.loads(durum_yolu.read_text("utf-8"))["belediyeler"]
    # Yanlış portalın kaldırılması "belediye çıkarıldı" bildirimi üretmez.
    assert json.loads((tmp_path / "veri" / "olaylar.json").read_text("utf-8")) == []


def test_fark_kaldir_onceki_kaydi_olaysiz_siler():
    durum = {"belediyeler": {"a-belediyesi": {"ad": "A", "il": "Bursa", "tur": "ilce", "url": "u",
                                              "hizmetler": {"x": {"baslik": "X", "url": "u"}}}}}
    sonuc = fark.TaramaSonucu("z", {"Bursa"}, [fark.BelediyeSonucu("a-belediyesi", "A", "Bursa", "ilce", "", None,
                                                                   "elle devre dışı", kaldir=True)])
    yeni, olaylar, hatalar = fark.uygula(durum, sonuc, 1)
    assert yeni["belediyeler"] == {} and olaylar == [] and hatalar == []

def test_edevlet_giris_isterse_portal_alt_alan_adindan_bulunur(monkeypatch):
    """e-Devlet'teki e-Belediye hizmeti kimlik doğrulama istiyor (giriş sayfasına düşüyor); portal adresi oradan
    okunamaz. Portal 'e-islem.<alan>' / 'e-belediye.<il-ilce>.bel.tr' tahminiyle bulunur."""
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    giris = ("<html><body><h1>Kimlik Doğrulama</h1><p>e-Devlet Şifresi</p>"
             "<a href='https://www.yildirim.bel.tr/'>Yıldırım Belediyesi</a></body></html>")
    portal = ("<title>{} Belediyesi e-Belediye</title><p>Bursa</p><a href='/borc'>Borç Sorgulama</a>"
              "<a href='/beyan'>Emlak Beyanları</a>")
    sayfalar = {
        "https://www.turkiye.gov.tr/nilufer-belediyesi-e-belediye": giris,
        "https://www.nilufer.bel.tr": "<h1>Nilüfer Belediyesi</h1><a href='/haberler'>Haberler</a>",
        "https://e-islem.nilufer.bel.tr": portal.format("Nilüfer"),
        "https://www.bursa-yenisehir.bel.tr": "<h1>Yenişehir Belediyesi</h1>",
        "https://e-belediye.bursa-yenisehir.bel.tr": portal.format("Yenişehir"),
        # Mersin Yenişehir'in portalı: Bursa Yenişehir'e yazılmamalı (il adı geçmiyor).
        "https://ebelediye.yenisehir.bel.tr": ("<title>Yenişehir Belediyesi e-Belediye</title><p>Mersin</p>"
                                               "<a href='/borc'>Borç Sorgulama</a>"),
    }
    nilufer = {"ad": "Nilüfer Belediyesi", "il": "Bursa", "tur": "ilce", "hizmetler": {"e-belediye": {
        "baslik": "e-Belediye", "url": "https://www.turkiye.gov.tr/nilufer-belediyesi-e-belediye"}}}
    p = asyncio.run(_bul("nilufer-belediyesi", nilufer, sayfalar))
    assert p.portal.rstrip("/") == "https://e-islem.nilufer.bel.tr" and p.kaynak == "tahmin" and len(p.hizmetler) == 2
    yenisehir = {"ad": "Bursa Yenişehir Belediyesi", "il": "Bursa", "tur": "ilce", "hizmetler": {}}
    p = asyncio.run(_bul("bursa-yenisehir-belediyesi", yenisehir, sayfalar))
    assert p.portal.rstrip("/") == "https://e-belediye.bursa-yenisehir.bel.tr" and p.hizmetler


def test_edevlet_girisi_mi():
    assert ebelediye.edevlet_girisi_mi("https://giris.turkiye.gov.tr/Giris/gir", "")
    assert not ebelediye.edevlet_girisi_mi("https://www.turkiye.gov.tr/x-belediyesi-e-belediye", "<a>Hizmete Git</a>")


def test_baslik_ekleri_temizlenir():
    html = """<a href="/odeme">Online Ödeme ↗ (yeni sekmede açılır)</a><a href="/nikah">Nikâh Hizmetleri 2</a>"""
    assert [h.baslik for h in ea.hizmetler(html, "https://ebelediye.x.bel.tr/")] == ["Nikâh Hizmetleri", "Online Ödeme"]


# --- Adres biçimine değil içeriğe göre portal bulma ----------------------------------------------------------

GENEL_SITE = """<title>Örnek Belediyesi</title><h1>Örnek Belediyesi</h1><a href="/haberler">Haberler</a>
  <a href="/online-odeme">Online Ödeme</a><a href="/duyurular">Duyurular</a>"""
ORNEK_PORTAL = """<title>Örnek Belediyesi Vatandaş Hizmetleri</title><form><label>T.C. Kimlik No</label></form>
  <a href="/borc">Borç Sorgulama</a><a href="/beyan">Emlak Beyanı</a><a href="/tahakkuk">Tahakkuk Bilgileri</a>
  <a href="/sicil">Sicil Sorgulama</a>"""


def test_portal_puani():
    assert ea.portal_puani(ORNEK_PORTAL) >= ea.PORTAL_ESIGI
    assert ea.portal_puani(PORTAL) >= ea.PORTAL_ESIGI
    # Belediyenin genel sitesinde de 'Online Ödeme' linki vardır; bu onu portal yapmaz.
    assert ea.portal_puani(GENEL_SITE) < ea.PORTAL_ESIGI


def test_crt_alt_alanlari():
    kayitlar = [{"name_value": "ebelediyev2.ornek.bel.tr\nmail.ornek.bel.tr"}, {"name_value": "*.ornek.bel.tr"},
                {"name_value": "kutuphane.ornek.bel.tr"}, {"name_value": "baska.bel.tr"}, {"name_value": "www.ornek.bel.tr"}]
    assert ea.crt_alt_alanlari(kayitlar, "ornek.bel.tr") == ["ebelediyev2.ornek.bel.tr", "kutuphane.ornek.bel.tr"]


def _crt_transport(sayfalar: dict[str, str], crt: dict[str, list]):
    html = _transport(sayfalar)

    def yanit(istek: httpx.Request):
        if istek.url.host == "crt.sh":
            alan = istek.url.params["q"].removeprefix("%.")
            if alan in crt:
                return httpx.Response(200, json=crt[alan])
            return httpx.Response(502)
        return html.handle_request(istek)
    return httpx.MockTransport(yanit)


def test_sitede_linki_olan_farkli_adli_portal_icerikten_taninir(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    # Sitede 'e-Belediye' yazan link yok; yalnız bir 'Vatandaş' düğmesi var ve adresi hiçbir önek kalıbına uymuyor.
    site = GENEL_SITE + "<a href='https://vatandas2.ornek.bel.tr/giris'>Vatandaş</a>"
    sayfalar = {"https://www.ornek.bel.tr": site, "https://vatandas2.ornek.bel.tr/": ORNEK_PORTAL}
    kayit = {"ad": "Örnek Belediyesi", "il": "Bursa", "tur": "belde", "hizmetler": {}}
    p = asyncio.run(_bul("ornek-belediyesi", kayit, sayfalar))
    assert p.portal == "https://vatandas2.ornek.bel.tr/" and p.kaynak == "web-sitesi" and len(p.hizmetler) == 4


def test_sertifika_kayitlarindan_alt_alan_adi_bulunur(tmp_path, monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    sayfalar = {"https://www.ornek.bel.tr": GENEL_SITE, "https://ebelediyev2.ornek.bel.tr/": ORNEK_PORTAL,
                "https://kutuphane.ornek.bel.tr/": "<title>Kütüphane</title><a href='/katalog'>Katalog</a>"}
    crt = {"ornek.bel.tr": [{"name_value": "ebelediyev2.ornek.bel.tr"}, {"name_value": "kutuphane.ornek.bel.tr"}]}
    belediyeler = {"ornek-belediyesi": {"ad": "Örnek Belediyesi", "il": "Bursa", "tur": "belde", "hizmetler": {}}}
    zaman = "2026-01-01T00:00:00+00:00"

    onbellek: dict = {}
    sonuc, _ = asyncio.run(ebelediye.tara(belediyeler, {}, {}, 4, zaman, transport=_crt_transport(sayfalar, crt),
                                          alt_alan_onbellegi=onbellek, sertifika_sinir=10))
    b = sonuc.belediyeler[0]
    assert b.url == "https://ebelediyev2.ornek.bel.tr/" and b.ek["kaynak"] == "sertifika"
    assert onbellek["ornek.bel.tr"]["alt_alanlar"] == ["ebelediyev2.ornek.bel.tr", "kutuphane.ornek.bel.tr"]

    # Önbellek tazeyken crt.sh'e gidilmez (crt.sh yanıt vermese de önbellekten bulunur).
    sonuc, _ = asyncio.run(ebelediye.tara(belediyeler, {}, {}, 4, zaman, transport=_crt_transport(sayfalar, {}),
                                          alt_alan_onbellegi=onbellek, sertifika_sinir=10))
    assert sonuc.belediyeler[0].hizmetler
    # Sınır 0 ve önbellek yoksa sorgu yapılmaz, portal bulunamaz.
    sonuc, okunamayan = asyncio.run(ebelediye.tara(belediyeler, {}, {}, 4, zaman,
                                                   transport=_crt_transport(sayfalar, crt), sertifika_sinir=0))
    assert sonuc.belediyeler[0].hizmetler is None and okunamayan[0]["portal"] is None
    # Süre bütçesi dolmuşsa (crt.sh askıda kalmış gibi) sorgu yapılmaz; tarama süre sınırını aşmaz.
    sonuc, _ = asyncio.run(ebelediye.tara(belediyeler, {}, {}, 4, zaman, transport=_crt_transport(sayfalar, crt),
                                          sertifika_sinir=10, sertifika_sure=0))
    assert sonuc.belediyeler[0].hizmetler is None


def test_site_ici_sayfa_yerine_ayri_portal_tercih_edilir():
    # Sitedeki e-Belediye sayfası yalnız tanıtım/link sayfası; ayrı portal (ebelediye.) varsa o alınır.
    site_ici = """<html><body><h1>Adıyaman Belediyesi e-Belediye</h1>
    <a href="https://www.adiyaman.bel.tr/imar">İmar Durum Sorgulama</a>
    <a href="https://www.adiyaman.bel.tr/su">Online Su Tahsilatı</a></body></html>"""
    sayfalar = {"https://www.adiyaman.bel.tr/": SITE.replace("https://ebelediye.yildirim.bel.tr/", "/EBELEDIYE")
                .replace("Yıldırım", "Adıyaman"),
                "https://www.adiyaman.bel.tr/EBELEDIYE": site_ici,
                "https://ebelediye.adiyaman.bel.tr/": PORTAL.replace("yildirim", "adiyaman").replace("Yıldırım", "Adıyaman")}
    kayit = {"ad": "Adıyaman Belediyesi", "il": "Adıyaman", "tur": "il", "hizmetler": {},
             "web": "https://www.adiyaman.bel.tr/"}
    p = asyncio.run(_bul("adiyaman-belediyesi", kayit, sayfalar))
    assert p.portal == "https://ebelediye.adiyaman.bel.tr/"
    # Ayrı portal yoksa site içi sayfa kullanılır.
    del sayfalar["https://ebelediye.adiyaman.bel.tr/"]
    p = asyncio.run(_bul("adiyaman-belediyesi", kayit, sayfalar))
    assert p.portal == "https://www.adiyaman.bel.tr/EBELEDIYE" and p.kaynak == "web-sitesi"
    # Önceki adres site içi sayfaysa ve ayrı portal yine yoksa önceki adres kullanılır.
    p = asyncio.run(_bul("adiyaman-belediyesi", kayit, sayfalar, onceki="https://www.adiyaman.bel.tr/EBELEDIYE"))
    assert p.portal == "https://www.adiyaman.bel.tr/EBELEDIYE" and p.kaynak == "onceki"
    # Önceki adres site içi sayfaysa ayrı portal yine aranır; bulunursa ona geçilir (portal o gün geçici olarak
    # açılmadığı için site sayfasına düşülmüştü).
    sayfalar["https://ebelediye.adiyaman.bel.tr/"] = PORTAL.replace("yildirim", "adiyaman").replace("Yıldırım", "Adıyaman")
    p = asyncio.run(_bul("adiyaman-belediyesi", kayit, sayfalar, onceki="https://www.adiyaman.bel.tr/EBELEDIYE"))
    assert p.portal == "https://ebelediye.adiyaman.bel.tr/"
    # Önceki adres ayrı portalsa yeniden araştırılmadan kullanılır.
    p = asyncio.run(_bul("adiyaman-belediyesi", kayit, sayfalar, onceki="https://ebelediye.adiyaman.bel.tr/"))
    assert p.portal == "https://ebelediye.adiyaman.bel.tr/" and p.kaynak == "onceki"


def test_ayri_portal_acilmazsa_site_ici_sayfaya_gecilmez():
    # Ilgaz (20.12.2026): ayrı portal bir gün açılmadı, site içi sayfaya geçildi; 12 hizmet sahte "kaldırıldı",
    # ertesi gün aynı 12 hizmet sahte "eklendi". Ayrı portal okunamazsa önceki liste korunmalı.
    site_ici = """<html><body><h1>Adıyaman Belediyesi e-Belediye</h1>
    <a href="https://www.adiyaman.bel.tr/nikah">Nikah İşlemleri</a>
    <a href="https://www.adiyaman.bel.tr/su">Online Su Tahsilatı</a></body></html>"""
    sayfalar = {"https://www.adiyaman.bel.tr/": SITE.replace("https://ebelediye.yildirim.bel.tr/", "/EBELEDIYE")
                .replace("Yıldırım", "Adıyaman"),
                "https://www.adiyaman.bel.tr/EBELEDIYE": site_ici}
    kayit = {"ad": "Adıyaman Belediyesi", "il": "Adıyaman", "tur": "il", "hizmetler": {},
             "web": "https://www.adiyaman.bel.tr/"}
    p = asyncio.run(_bul("adiyaman-belediyesi", kayit, sayfalar, onceki="https://ebelediye.adiyaman.bel.tr/"))
    assert not p.hizmetler and not p.kaldir
    assert p.portal == "https://ebelediye.adiyaman.bel.tr/" and "önceki portal okunamadı" in p.neden
    # Önceki kaydı olmayan belediyede site içi sayfa yine kullanılır.
    p = asyncio.run(_bul("adiyaman-belediyesi", kayit, sayfalar))
    assert p.portal == "https://www.adiyaman.bel.tr/EBELEDIYE" and p.hizmetler


def test_sitenin_ana_sayfasi_portal_sayilmaz():
    # ebelediye. alt alan adı sitenin ana sayfasına yönleniyor (Tekirdağ): ana sayfa portal değildir.
    ana = """<html><head><title>Tekirdağ Büyükşehir Belediyesi e-Belediye</title></head><body>
    <a href="/borc">Hızlı Borç Ödeme</a><a href="/beyan">Emlak Beyan</a><a href="/sicil">Sicil Sorgulama</a>
    <a href="/tahsilat">Tahsilat</a> T.C. Kimlik No</body></html>"""
    sayfalar = {"https://www.tekirdag.bel.tr/": ana}
    g_sayfalar = dict(sayfalar)

    def yanit(istek: httpx.Request):
        if istek.url.host == "ebelediye.tekirdag.bel.tr":
            return httpx.Response(302, headers={"location": "https://www.tekirdag.bel.tr/"})
        return _transport(g_sayfalar).handle_request(istek)
    kayit = {"ad": "Tekirdağ Büyükşehir Belediyesi", "il": "Tekirdağ", "tur": "buyuksehir", "hizmetler": {},
             "web": "https://www.tekirdag.bel.tr/"}

    async def bul():
        g = ebelediye.Getirici(4, httpx.MockTransport(yanit))
        try:
            return await ebelediye.portal_bul(g, "tekirdag-buyuksehir-belediyesi", kayit, {}, None)
        finally:
            await g.kapat()
    p = asyncio.run(bul())
    assert not p.hizmetler


def test_arastirma_adaylari():
    from tarayici import ebelediye_arastir
    html = """<a href="/haberler">Haberler</a><a href="https://tahsilat.x.bel.tr/">Hızlı Ödeme</a>
    <a href="https://kent.x.bel.tr/">Kent</a><a href="/online-islemler">Online İşlemler</a>
    <a href="https://www.facebook.com/x">Facebook</a>"""
    a = ebelediye_arastir.adaylar(html, "https://www.x.bel.tr/", "x.bel.tr")
    assert set(a) == {"https://tahsilat.x.bel.tr/", "https://kent.x.bel.tr/", "https://www.x.bel.tr/online-islemler"}


# Büyükçekmece portalının (Universal Yazılım) menü yapısı örnek alınarak sadeleştirilmiş sayfa.
MENULU_PORTAL = """<html><body>
<nav><ul class="navbar-nav">
 <li class="nav-item dropdown">
  <a href="#" class="nav-link dropdown-toggle" data-bs-toggle="dropdown" aria-haspopup="true">Başvurular</a>
  <ul class="dropdown-menu">
   <li><a class="dropdown-item" href="/Nikah/NikahBasvuru/">Nikah Başvuru</a></li>
   <li><a class="dropdown-item" href="https://ulakbel.x.bel.tr/WebBasvuru/bilirkisi#/">Bilirkişi Başvurusu</a></li>
  </ul></li>
 <li class="dropdown"><a href="#">E-Beyanname</a>
  <ul><li><a href="/Beyan/EmlakBeyanOlustur/">Emlak Beyanı Oluştur</a></li></ul></li>
 <li><a href="#">Hızlı Borç Sorgulama</a></li>
 <li><a href="/Borc/Index">Borç Sorgulama</a></li>
 <li><a href="/Borc/Index">Hızlı Ödeme</a></li>
</ul></nav>
<main>
 <a href="/Borc/Index/">Borç Sorgulama ve Ödeme</a>
 <a href="https://ulakbel.x.bel.tr/App/#/dilek">Şikayet Başvurusu</a>
 <a href="https://ulakbel.x.bel.tr/App/#/sikayet-sorgula">Şikayet Sorgula</a>
</main>
<footer><a href="/Home/OdemeNoktalari">Ödeme Noktaları</a>
 <a href="https://www.x.bel.tr/icerik/hizmet-noktalari">Hizmet Noktalarımız</a>
 <a href="https://www.x.bel.tr/dilekce-formlar">Dilekçe ve Formlar</a></footer>
</body></html>"""


def test_menu_grup_basliklari_ve_bilgi_sayfalari_hizmet_sayilmaz():
    h = {x.baslik: x.url for x in ea.hizmetler(MENULU_PORTAL, "https://ebelediye.x.bel.tr/")}
    # Alt menüyü açan başlıklar ('Başvurular', 'E-Beyanname') ve bilgi sayfaları atılır; adresi olmayan ama alt
    # menüsü de olmayan düğme ('Hızlı Borç Sorgulama') kalır.
    assert set(h) == {"Nikah Başvuru", "Bilirkişi Başvurusu", "Emlak Beyanı Oluştur", "Hızlı Borç Sorgulama",
                      "Hızlı Ödeme", "Borç Sorgulama ve Ödeme", "Şikayet Başvurusu", "Şikayet Sorgula"}
    # 'Borç Sorgulama' aynı ekrana giden 'Borç Sorgulama ve Ödeme'nin içinde kalır; adı farklı 'Hızlı Ödeme'
    # kalır. Tek sayfa uygulamasında '#/yol' farklı ekrandır: iki 'Şikayet Başvurusu' birleştirilmez.
    assert h["Şikayet Sorgula"] == "https://ulakbel.x.bel.tr/App/#/sikayet-sorgula"


@pytest.mark.parametrize("url, beklenen", [
    ("https://ebelediye.x.bel.tr/Giris/Index/?returnURL=/Borc", "https://ebelediye.x.bel.tr/"),
    ("https://online.x.bel.tr/ebelediye/login.xhtml", "https://online.x.bel.tr/ebelediye/"),
    ("https://tahsilat.x.bel.tr/login.aspx", "https://tahsilat.x.bel.tr/"),
    ("https://ebelediye.x.bel.tr/", None),
    ("https://ebelediye.x.bel.tr/GirisimciDestek", None),
])
def test_giris_sayfasi_koku(url, beklenen):
    assert ea.giris_sayfasi_koku(url) == beklenen


def test_hizmet_surumu_degisince_okuma_farki_bildirilmez():
    z = "2026-12-17T01:40:00+00:00"
    eski = {"belediyeler": {
        "a": {"hizmetler": {}},  # eski kurallarla okunmuş (sürüm yazılmamış)
        "b": {"hizmetler": {}, "hizmet_surumu": ea.HIZMET_SURUMU},
        "c": {"hizmetler": {}},  # bu taramada okunamadı
    }}
    yeni = {"belediyeler": {"a": {"son_basarili_tarama": z}, "b": {"son_basarili_tarama": z},
                            "c": {"son_basarili_tarama": "eski", "son_hata": z}}}
    olaylar = [{"tur": "HIZMET_KALDIRILDI", "belediye": "a"}, {"tur": "HIZMET_KALDIRILDI", "belediye": "b"},
               {"tur": "BELEDIYE_EKLENDI", "belediye": "a"}]
    kalan = ebelediye._hizmet_surumunu_isle(eski, yeni, olaylar, z)
    assert kalan == olaylar[1:]
    assert yeni["belediyeler"]["a"]["hizmet_surumu"] == ea.HIZMET_SURUMU
    # Okunamayan belediye eski sürümde kalır; okunduğu taramada farkı yine bildirilmez.
    assert "hizmet_surumu" not in yeni["belediyeler"]["c"]


def test_portal_adresi_degisince_hizmet_farki_bildirilmez():
    # Kilis (16.12.2026): site içi sayfadan ayrı portala geçildi; 20 hizmet "eklendi", 20 hizmet "kaldırıldı".
    h = {f"h{i}": {} for i in range(4)}
    eski = {"belediyeler": {
        "a": {"url": "https://www.a.bel.tr/e-belediye", "hizmetler": {"haber-1": {}, "haber-2": {}}},
        "b": {"url": "https://ebelediye.b.bel.tr/", "hizmetler": h},
        "c": {"url": "https://ebelediye.c.bel.tr/", "hizmetler": h},
        "e": {"url": "https://keos.e.bel.tr/", "hizmetler": h},
        "f": {"url": "https://www.f.bel.tr/e-belediye", "hizmetler": {**h, "eski": {}}},
    }}
    yeni = {"belediyeler": {"a": {"url": "https://ebelediye.a.bel.tr/", "hizmetler": h},
                            "b": {"url": "https://ebelediye.b.bel.tr", "hizmetler": h},  # yalnız '/' farklı
                            "c": {"url": "https://ebelediye.c.bel.tr/", "hizmetler": h},
                            "d": {"url": "https://ebelediye.d.bel.tr/", "hizmetler": h},
                            # Atakum: aynı portal başka alt alan adından açıldı, liste aynı; olaylar korunur.
                            "e": {"url": "https://interaktif.e.bel.tr/", "hizmetler": {**h, "yeni": {}}},
                            # Bayraklı: site sayfasından asıl portala geçildi; eskilerin çoğu kaldı ama yeni liste
                            # çok daha büyük: fark okuma farkıdır.
                            "f": {"url": "https://e-hizmet.f.bel.tr/",
                                  "hizmetler": {**h, **{f"y{i}": {} for i in range(10)}}}}}
    olaylar = [{"tur": "HIZMET_EKLENDI", "belediye": "a"}, {"tur": "HIZMET_KALDIRILDI", "belediye": "a"},
               {"tur": "HIZMET_EKLENDI", "belediye": "b"}, {"tur": "BELEDIYE_EKLENDI", "belediye": "d"},
               {"tur": "HIZMET_EKLENDI", "belediye": "e"}, {"tur": "HIZMET_EKLENDI", "belediye": "f"}]
    kalan, degisen = ebelediye._adres_degisimini_isle(eski, yeni, olaylar)
    assert kalan == olaylar[2:5] and degisen == ["a", "f"]


def test_alan_adinin_icindeki_ebelediye_ayri_portal_sayilmaz():
    # 'yenicebelediyesi' = 'yenic' + 'ebelediye' + 'si': belediyenin genel sitesidir (Çanakkale Yenice).
    assert not ea.ayri_portal_mi("http://yenicebelediyesi.bel.tr/galeri")
    assert not ea.portal_adresi_mi("http://yenicebelediyesi.bel.tr/galeri")
    assert not ea.ayri_portal_mi("https://yenice-belediyesi.bel.tr/")
    for u in ("https://ebelediye.x.bel.tr/", "https://e-belediye.x.bel.tr/", "https://ebelediyem.cubuk.bel.tr/",
              "https://x-ebelediye.gov.tr/"):
        assert ea.ayri_portal_mi(u), u


def test_dogrulamadan_gecmeyen_onceki_adresin_kaydi_silinir(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    haberler = """<html><head><title>Yenice Belediyesi</title></head><body><h1>Yenice Belediyesi</h1>
      <a href="/Detay/spor-tesisi-acilisi-yapildi.html">SPOR TESİSİ AÇILIŞI YAPILDI</a>
      <a href="/ihale-ilanlari.html">İhale İlanları</a></body></html>"""
    sayfalar = {"http://yenicebelediyesi.bel.tr/galeri": haberler}
    kayit = _tek("canakkale-yenice-belediyesi", "Yenice Belediyesi", "Çanakkale")["canakkale-yenice-belediyesi"]
    p = asyncio.run(_bul("canakkale-yenice-belediyesi", kayit, sayfalar, onceki="http://yenicebelediyesi.bel.tr/galeri"))
    assert not p.hizmetler and p.kaldir
    # Önceki adres yalnız açılmadıysa kayıt korunur (fark.uygula önceki listeyi tutar).
    p = asyncio.run(_bul("canakkale-yenice-belediyesi", kayit, {}, onceki="https://ebelediye.yenice.bel.tr/"))
    assert not p.hizmetler and not p.kaldir


def test_icerikle_bulunan_portal_sonraki_taramada_yeniden_aranmaz(monkeypatch):
    # Atakum: portal içerik puanıyla 'interaktif.' / 'keos.' alt alan adında bulunmuştu; adres biçimce portala
    # benzemediği için her taramada reddedilip baştan aranıyor, adres her gün değişiyordu.
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    onceki = "https://interaktif.yildirim.bel.tr/"
    assert not ea.portal_adresi_mi(onceki)
    sayfalar = {onceki: PORTAL, "https://keos.yildirim.bel.tr/": PORTAL}
    kayit = _tek("yildirim-belediyesi", "Yıldırım Belediyesi", "Bursa")["yildirim-belediyesi"]
    p = asyncio.run(_bul("yildirim-belediyesi", kayit, sayfalar, onceki=onceki))
    assert p.portal == onceki and p.kaynak == "onceki" and p.hizmetler
    # Ayrı portal sayılır: geçici olarak açılmazsa site içi sayfaya geçilmez, önceki liste korunur.
    site_ici = """<html><body><h1>Yıldırım Belediyesi e-Belediye</h1>
      <a href="/borc">Borç Sorgulama</a><a href="/odeme">Online Ödeme</a></body></html>"""
    sayfalar = {"https://www.yildirim.bel.tr/": SITE.replace("https://ebelediye.yildirim.bel.tr/", "/e-belediye"),
                "https://www.yildirim.bel.tr/e-belediye": site_ici}
    kayit_site = {**kayit, "web": "https://www.yildirim.bel.tr/"}
    p = asyncio.run(_bul("yildirim-belediyesi", kayit_site, sayfalar, onceki=onceki))
    assert not p.hizmetler and not p.kaldir and "önceki portal okunamadı" in p.neden
    # İçeriği portal olmayan (haber) sayfa önceki adres olsa da reddedilir.
    haber = "<html><head><title>Yıldırım Belediyesi</title></head><body><a href='/imar'>İmar Durumu</a></body></html>"
    p = asyncio.run(_bul("yildirim-belediyesi", kayit, {onceki: haber}, onceki=onceki))
    assert not p.hizmetler and p.kaldir
