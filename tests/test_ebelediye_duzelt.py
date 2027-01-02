import asyncio
import json
from pathlib import Path

import httpx
import pytest

from tarayici import ebelediye
from tarayici import ebelediye_ayristir as ea
from tarayici import ebelediye_duzelt as ed
from tarayici.ayristir import Hizmet, hizmet_anahtari

PORTAL = "https://ebelediye.x.bel.tr/"
SITE = "https://www.x.bel.tr/e-belediye"


def _h(ad, url=PORTAL + "a"):
    return Hizmet(hizmet_anahtari(ad), ad, url)


@pytest.mark.parametrize("ad, url, beklenen", [
    ("credit_card Hızlı Ödeme chevron_right", "", "Hızlı Ödeme"),
    ("| Yapı Ruhsatı", "", "Yapı Ruhsatı"),
    ("Mevcut Borçlar (*)", "", "Mevcut Borçlar"),
    ("?deme Bilgileri", "", "Ödeme Bilgileri"),
    ("Randevu Birimlerimizden randevu alın.", "", "Randevu"),
    ("Odeme Ekranı", "", "Ödeme Ekranı"),
    ("Nikah Müraacat Rez.", "", "Nikah Müracaat Rez."),
    ("Arsa m² Fiyatları", "", "Arsa m2 Fiyatları"),
    ("Tarifeler - Emlak Tarifeleri", "", "Emlak Tarifeleri"),
    ("Sorgula", "https://ebelediye.x.bel.tr/FastPayment", "Hızlı Ödeme"),
    ("İstek - Şikayet Oluştur", "", "İstek - Şikayet Oluştur"),
])
def test_ad_duzelt(ad, url, beklenen):
    assert ed.ad_duzelt(ad, url) == beklenen
    assert ed.ad_duzelt(beklenen, url) == beklenen


@pytest.mark.parametrize("ad, url, portal, degil", [
    ("Doğrulama Kodu Gönder", PORTAL, PORTAL, True),
    ("E-Devlet Hizmetleri", "https://www.turkiye.gov.tr/arama?aranan=x", SITE, True),
    ("E-Belediye Rayiç ve Vergi", "https://x.bel.tr/tag/e-belediye/", SITE, True),
    ("Bugünün ilanlarını görüntüle", PORTAL, PORTAL, True),
    ("Sorgulama İşlemleri", PORTAL, PORTAL, True),
    ("Kullanıcı Yönetimi", PORTAL + "admin-islemleri/kullanici", PORTAL, True),
    ("Temizlik İşleri Müdürlüğü", "https://www.x.bel.tr/temizlik", SITE, True),
    ("Yeni Park", "https://www.x.bel.tr/haber/yeni-park", SITE, True),
    ("Zabıta Ekiplerimiz Denetimlerini Sürdürüyor", "https://www.x.bel.tr/zabita-denetim", SITE, True),
    ("İmar ve Şehircilik Müdürü", "https://www.x.bel.tr/mudurlukler/imar", SITE, True),
    ("Borç Sorgulama", "https://www.x.bel.tr/borc", SITE, False),
    ("Kentsel Dönüşüm Müdürlüğü Randevu Sistemi", "https://www.x.bel.tr/randevu", SITE, False),
    ("Nikah Başvurusu", PORTAL + "nikah", PORTAL, False),
    # Haber/birim kuralları yalnız belediye sitesinin sayfalarına uygulanır.
    ("Zabıta Müdürlüğü", PORTAL + "zabita", PORTAL, False),
])
def test_hizmet_olmayanlar(ad, url, portal, degil):
    assert ed.hizmet_degil_mi(ad, url, portal) is degil


def test_yalniz_eki_farkli_tekrar_birlesir():
    ayni = ea.tekrarlari_birlestir([_h("Borç Sorgula"), _h("Borç Sorgulama")])
    assert [h.baslik for h in ayni] == ["Borç Sorgulama"]
    assert len(ea.tekrarlari_birlestir([_h("Borç Sorgula"), _h("Borç Sorgulama", PORTAL + "b")])) == 2


def test_kayitlari_duzelt():
    def k(ad, z, url):
        return {"baslik": ad, "url": url, "ilk_goruldu": z}
    durum = {"belediyeler": {
        "a": {"url": PORTAL, "hizmetler": {
            "hizli-odeme": k("Hızlı Ödeme", "2026-12-02", PORTAL + "o"),
            "credit-card-hizli-odeme": k("credit_card Hızlı Ödeme", "2026-12-01", PORTAL + "o"),
            "dogrula": k("Doğrula", "2026-12-01", PORTAL)}},
        "b": {"url": SITE, "hizmetler": {"x": k("Yeni Park", "2026-12-01", "https://www.x.bel.tr/haber/yeni-park")}},
        "bos": {"url": PORTAL, "hizmetler": {}}}}
    y = ed.kayitlari_duzelt(durum)
    assert set(y["belediyeler"]) == {"a", "bos"}
    assert y["belediyeler"]["a"]["hizmetler"] == {"hizli-odeme": k("Hızlı Ödeme", "2026-12-01", PORTAL + "o")}
    assert ed.kayitlari_duzelt(y) == y
    assert ed.kayitlari_duzelt({}) == {}


def test_kurallar_tekrar_uygulaninca_gercek_veri_degismez():
    yol = Path(__file__).parent.parent / "docs/veri/ebelediye/durum.json"
    durum = ed.kayitlari_duzelt(json.loads(yol.read_text("utf-8")))
    assert ed.kayitlari_duzelt(durum) == durum


def test_kodlamasi_bildirilmemis_turkce_sayfa():
    def yanit(metin, kod):
        return httpx.Response(200, content=metin.encode(kod), headers={"content-type": "text/html"})
    assert ebelediye._html_metni(yanit("<a>İmar İşlemleri</a>", "cp1254")) == "<a>İmar İşlemleri</a>"
    assert ebelediye._html_metni(yanit("<a>İmar İşlemleri</a>", "utf-8")) == "<a>İmar İşlemleri</a>"


async def _hemen(*_):
    return None


def test_okunamayan_portalin_yerine_site_sayfasi_gecmez(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    sayfalar = {
        "https://www.karabiga.bel.tr": '<h1>Karabiga Belediyesi</h1><a href="/e-belediye">e-Belediye</a>',
        "https://www.karabiga.bel.tr/e-belediye": """<title>Karabiga Belediyesi e-Belediye</title>
          <h1>Karabiga Belediyesi</h1><a href="/borc">Borç Sorgulama</a><a href="/odeme">Online Ödeme</a>
          <a href="/imar">İmar Durumu Sorgulama</a><a href="/nikah">Nikah Başvurusu</a>"""}

    def cevap(istek):
        html = sayfalar.get(str(istek.url).rstrip("/"))
        return httpx.Response(200, html=html) if html else httpx.Response(404)
    kayit = {"ad": "Karabiga Belediyesi", "il": "Çanakkale", "tur": "belde", "hizmetler": {},
             "web": "https://www.karabiga.bel.tr"}

    async def bul(onceki):
        g = ebelediye.Getirici(4, httpx.MockTransport(cevap))
        try:
            return await ebelediye.portal_bul(g, "karabiga-belediyesi", kayit, {}, onceki)
        finally:
            await g.kapat()
    assert asyncio.run(bul(None)).hizmetler  # önceki portal yoksa site sayfası kullanılır
    s = asyncio.run(bul("https://e-belediye.karabiga.bel.tr"))
    assert not s.hizmetler and not s.kaldir and s.portal == "https://e-belediye.karabiga.bel.tr"


def test_bakimdaki_portalin_eksik_menusu_okunmaz(monkeypatch):
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    portal = "https://ebelediye.bakirkoy.bel.tr/"

    def cevap(istek):
        if istek.url.host != "ebelediye.bakirkoy.bel.tr":
            return httpx.Response(404)
        if istek.url.path == "/":
            return httpx.Response(302, headers={"location": "/Home/Bakimdayiz"})
        return httpx.Response(200, html="""<title>Bakırköy Belediyesi e-Belediye</title>
          <a href="/Rayic/Index/">Rayiç Sorgulama</a><a href="/Tahsilat/Index/">Tahsilat Bilgileri</a>""")
    kayit = {"ad": "Bakırköy Belediyesi", "il": "İstanbul", "tur": "ilce", "hizmetler": {}}

    async def bul():
        g = ebelediye.Getirici(4, httpx.MockTransport(cevap))
        try:
            return await ebelediye.portal_bul(g, "bakirkoy-belediyesi", kayit, {}, portal)
        finally:
            await g.kapat()
    s = asyncio.run(bul())
    assert not s.hizmetler and not s.kaldir and s.neden == "portal bakımda"


def test_site_bakim_sayfasina_yonlendirirse_onceki_kayit_silinmez(monkeypatch):
    # Atakum: portal adresi biçimce portala benzemiyor, sitedeki e-Belediye linki de /bakimdayiz sayfasına gidiyor.
    monkeypatch.setattr(asyncio, "sleep", _hemen)
    site = "<title>Atakum Belediyesi</title><h1>Atakum Belediyesi</h1><p>Samsun</p><a href='{}'>e-Belediye</a>"
    kayit = {"ad": "Atakum Belediyesi", "il": "Samsun", "tur": "ilce", "hizmetler": {}, "web": "https://www.atakum.bel.tr"}

    async def bul(link):
        g = ebelediye.Getirici(4, httpx.MockTransport(
            lambda i: httpx.Response(200, html=site.format(link)) if i.url.host == "www.atakum.bel.tr"
            else httpx.Response(404)))
        try:
            return await ebelediye.portal_bul(g, "atakum-belediyesi", kayit, {}, "https://keos.atakum.bel.tr/")
        finally:
            await g.kapat()
    s = asyncio.run(bul("/bakimdayiz?hizmet=e-belediye"))
    assert not s.hizmetler and not s.kaldir and s.portal == "https://keos.atakum.bel.tr/"
    assert asyncio.run(bul("/haberler")).kaldir  # bakım sayfası yoksa reddedilen adresin kaydı silinir
