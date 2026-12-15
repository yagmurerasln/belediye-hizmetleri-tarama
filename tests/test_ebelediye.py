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
    # Önceki taramada bulunan adres yeniden araştırılmadan kullanılır.
    sayfalar["https://ebelediye.adiyaman.bel.tr/"] = PORTAL.replace("yildirim", "adiyaman")
    p = asyncio.run(_bul("adiyaman-belediyesi", kayit, sayfalar, onceki="https://www.adiyaman.bel.tr/EBELEDIYE"))
    assert p.portal == "https://www.adiyaman.bel.tr/EBELEDIYE" and p.kaynak == "onceki"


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


def test_javascriptli_portal_tarayici_ile_okunur():
    # Portal HTML'de hizmet vermiyor (JavaScript ile çiziliyor); tarayıcıda açılınca liste görünür.
    bos = '<html><head><title>Kozan Belediyesi - E-Belediye</title></head><body><div id="root"></div></body></html>'
    cizilmis = ('<html><head><title>Kozan Belediyesi - E-Belediye</title></head><body><div id="root">'
                '<button>Borç Sorgulama</button><button>Online Ödeme</button>'
                '<a href="/beyan">Emlak Beyan Bilgileri</a></div></body></html>')
    sayfalar = {"https://ebelediye.kozan.bel.tr/": bos}
    elle = {"kozan-belediyesi": "https://ebelediye.kozan.bel.tr/"}
    acilan = []

    async def js_ac(urller):
        acilan.extend(urller)
        return {"https://ebelediye.kozan.bel.tr/": ("https://ebelediye.kozan.bel.tr/page/AnaSayfa", cizilmis)}

    liste = {"kozan-belediyesi": {"ad": "Kozan Belediyesi", "il": "Adana", "tur": "ilce", "hizmetler": {}}}
    sonuc, okunamayan = asyncio.run(ebelediye.tara(liste, elle, {}, 4, "2026-12-15T00:00:00+00:00",
                                                   transport=_transport(sayfalar), js_ac=js_ac))
    assert acilan == ["https://ebelediye.kozan.bel.tr/"] and not okunamayan
    b = sonuc.belediyeler[0]
    assert sorted(h.baslik for h in b.hizmetler) == ["Borç Sorgulama", "Emlak Beyan Bilgileri", "Online Ödeme"]
    assert b.ek["tarayici"] is True

    # Tarayıcıda başka bir alan adına yönlenen sayfa kullanılmaz.
    async def baska(urller):
        return {u: ("https://www.belediye.gov.tr/", cizilmis) for u in urller}
    sonuc, okunamayan = asyncio.run(ebelediye.tara(liste, elle, {}, 4, "2026-12-15T00:00:00+00:00",
                                                   transport=_transport(sayfalar), js_ac=baska))
    assert not sonuc.belediyeler[0].hizmetler and len(okunamayan) == 1


def test_tarayici_yoksa_bos_doner(monkeypatch):
    from tarayici import ebelediye_js
    monkeypatch.setattr(ebelediye_js, "kullanilabilir_mi", lambda: False)
    assert asyncio.run(ebelediye_js.sayfalari_ac(["https://x.bel.tr/"])) == {}


def test_metrekare_isareti():
    h = ea.hizmetler('<a href="/a">Arsa m<sup>2</sup> Değeri Sorgulama</a>', "https://e-hizmet.x.bel.tr/")
    assert [x.baslik for x in h] == ["Arsa m² Değeri Sorgulama"]


def test_sampas_menu_servisinden_okunur():
    # Sampaş "Online Belediyem": sayfa JavaScript ile çizilir, menü /api/MenuListe servisinden gelir.
    sayfa = ('<html><head><title>Selçuk Belediyesi - E-Belediye</title></head><body>'
             '<noscript>You need to enable JavaScript to run this app.</noscript><div id="root"></div>'
             '<script type="module" src="/assets/index.js"></script></body></html>')
    menu = json.dumps({"data": [
        {"sqId": 42, "parentId": 0, "menuAdi": "Tarifeler", "uyeTipi": 2, "aktifPasif": "A", "sayfaLink": "/tarifeler"},
        {"sqId": 46, "parentId": 42, "menuAdi": "Eğlence Vergisi Tarifeleri", "uyeTipi": 2, "aktifPasif": "A",
         "sayfaLink": "/tarifeler/eglence-vergisi-tarifeleri"},
        {"sqId": 48, "parentId": 690, "menuAdi": "E Bordro İşlemleri", "uyeTipi": 3, "aktifPasif": "A",
         "sayfaLink": "/personel-islemleri/ebordro"},
        {"sqId": 790, "parentId": 451, "menuAdi": "Reklam/Afiş Kontrol", "uyeTipi": 1, "aktifPasif": "A",
         "sayfaLink": "/admin-islemleri/afis-reklam"},
        {"sqId": 510, "parentId": 0, "menuAdi": "Güvenlik Metni", "uyeTipi": 2, "aktifPasif": "A",
         "sayfaLink": "/guvenlik-metni"},
        {"sqId": 550, "parentId": 0, "menuAdi": "Sicil Arama Ekranı", "uyeTipi": 2, "aktifPasif": "A",
         "sayfaLink": "/sicil-arama"},
        {"sqId": 571, "parentId": 0, "menuAdi": "Eski Hizmet", "uyeTipi": 2, "aktifPasif": "P", "sayfaLink": "/x"},
        # Üst menüsü (31: E-Abonelik İşlemleri) listede yok: bu belediyede açık değil, sayfada görünmez.
        {"sqId": 39, "parentId": 31, "menuAdi": "Kaçak Su İhbar", "uyeTipi": 2, "aktifPasif": "A",
         "sayfaLink": "/e-abonelik-islemleri/kacak-su-ihbar"},
    ]})
    sayfalar = {"https://ebelediye.selcuk.bel.tr/": sayfa, "https://ebelediye.selcuk.bel.tr/api/MenuListe": menu}
    kayit = {"ad": "Selçuk Belediyesi", "il": "İzmir", "tur": "ilce", "hizmetler": {}}
    p = asyncio.run(_bul("selcuk-belediyesi", kayit, sayfalar, elle={"selcuk-belediyesi": "https://ebelediye.selcuk.bel.tr/"}))
    assert [(h.baslik, h.url) for h in p.hizmetler] == [
        ("Eğlence Vergisi Tarifeleri", "https://ebelediye.selcuk.bel.tr/tarifeler/eglence-vergisi-tarifeleri"),
        ("Sicil Arama Ekranı", "https://ebelediye.selcuk.bel.tr/sicil-arama")]
    # Servis yoksa (başka yazılım) portal JavaScript'li olarak okunamayanlara düşer.
    del sayfalar["https://ebelediye.selcuk.bel.tr/api/MenuListe"]
    p = asyncio.run(_bul("selcuk-belediyesi", kayit, sayfalar, elle={"selcuk-belediyesi": "https://ebelediye.selcuk.bel.tr/"}))
    assert not p.hizmetler and "JavaScript" in p.neden


def test_ic_cerceve_icerigi_eklenir():
    """CityPlus gibi listeyi iframe'de gösteren portallarda çerçeve gövdesi ana sayfaya eklenir."""
    from tarayici import ebelediye_js

    class Cerceve:
        def __init__(self, govde=None, hata=False):
            self.govde, self.hata = govde, hata

        async def evaluate(self, _js):
            if self.hata:
                raise RuntimeError("çerçeve kapandı")
            return self.govde

    class Sayfa:
        frames = [Cerceve(), Cerceve('<a href="https://p.bel.tr/epa/emlak">Emlak Borcu</a>'), Cerceve(hata=True),
                  Cerceve("  ")]

        async def content(self):
            return "<html><body><h1>Ana</h1><iframe></iframe></body></html>"

    html = asyncio.run(ebelediye_js._cerceveli_icerik(Sayfa()))
    assert html == ('<html><body><h1>Ana</h1><iframe></iframe><div><a href="https://p.bel.tr/epa/emlak">'
                    "Emlak Borcu</a></div></body></html>")
