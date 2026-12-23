"""JavaScript ile çizilen e-Belediye portallarının okuyucuları. Örnekler gerçek portallardan alınmıştır
(tests/ornekler_ebelediye/); beklenen listeler portalın tarayıcıda gösterdiği menüyle elle karşılaştırıldı."""

import asyncio
import copy
import json
from pathlib import Path

import httpx
import pytest

from tarayici import ebelediye
from tarayici import ebelediye_okuyucular as ok

ORNEK = Path(__file__).parent / "ornekler_ebelediye"


def _oku(ad: str) -> str:
    return (ORNEK / ad).read_text(encoding="utf-8")


def _json(ad: str):
    return json.loads(_oku(ad))


def _basliklar(hizmetler) -> list[str]:
    return sorted(h.baslik for h in hizmetler)


@pytest.fixture(autouse=True)
def _sozluk_onbellegi_temiz():
    ok._olgu_sozlukleri.clear()
    yield
    ok._olgu_sozlukleri.clear()


# --- OLGU ---

KORKUTELI = [
    "Arsa m2 Değeri Sorgulama", "Arsa m2 Değerleri", "Aşınma Payı İndirim Oranları", "Belge Doğrulama",
    "Bina Maliyetleri", "Borç Ödeme", "Kira Sözleşmelerim", "Ödemelerim", "Paydaş Kurum Sistemi",
    "Yapılandırma Başvurusu", "Çevre Temizlik Vergisi - Bildirimlerim", "Çevre Temizlik Vergisi - Tarife",
    "Emlak Vergisi - Bildirimlerim", "İlan Reklam Vergisi - Beyanlarım",
]


def test_olgu_menusu_etkin_ogeleri_ve_baglantilari_okur():
    sozluk = ok.olgu_sozlugu(_oku("olgu-b2c-app.js"))
    h = ok.olgu_hizmetleri(_oku("olgu-korkuteli.html"), sozluk, "https://e-hizmet.korkuteli.bel.tr/")
    assert _basliklar(h) == sorted(KORKUTELI)
    # 'active: "False" === "True"' (su kredisi yükleme, yeni emlak bildirimi) ve
    # '"False" === "True" && "CRM" === "EBYS"' (istek/şikayetlerim) gösterilmez
    assert not any("Su Kredisi" in x.baslik or "Yeni Emlak" in x.baslik or "İstek" in x.baslik for x in h)
    borc = next(x for x in h if x.baslik == "Borç Ödeme")
    assert borc.url == "https://e-hizmet.korkuteli.bel.tr/#/modules/ortak/borclar"
    assert len({x.url for x in h}) == len(h)


def test_olgu_sozlugu_html_etiketlerini_temizler():
    sozluk = ok.olgu_sozlugu(_oku("olgu-b2c-app.js"))
    assert sozluk["borcSorgulama"] == "Borç Ödeme"
    assert sozluk["arsaDegerleri"] == "Arsa m2 Değerleri"


def test_olgu_cevrilemeyen_oge_varsa_menu_okunmamis_sayilir():
    sozluk = ok.olgu_sozlugu(_oku("olgu-b2c-app.js"))
    del sozluk["borcSorgulama"]
    with pytest.raises(ok.BicimHatasi, match="borcSorgulama"):
        ok.olgu_hizmetleri(_oku("olgu-korkuteli.html"), sozluk, "https://e-hizmet.korkuteli.bel.tr/")


def test_js_mantik_ifadesi():
    assert ok._mantik("true && true") and not ok._mantik("false && true")
    assert ok._mantik("false || true") and ok._mantik("!false") and not ok._mantik("true && !true")


# --- Sampaş ---

CUBUK = [
    "Encümen Kararları", "Haciz Varakaları", "Meclis Kararları", "Online Başvurular - Başvurularım",
    "Sicil Arama Ekranı", "Çevre Temizlik Tarifeleri", "Eğlence Vergisi Tarifeleri", "Emlak Tarifeleri",
    "Emlak Vergisi Bildirim Başvuru", "Beyanlar/Bildirimler", "İlan Reklam Tarifeleri", "İstek Şikayet Başvuru",
    "Katı Atık Tarifeleri", "Ödeme Bilgileri", "Ödeme Ekranı",
]


def test_sampas_menusu_yalniz_gorunen_yapraklari_okur():
    h = ok.sampas_hizmetleri(_json("sampas-cubuk.json"), "https://ebelediyem.cubuk.bel.tr/")
    assert _basliklar(h) == sorted(CUBUK)
    # Üst menüsü (31: e-Abonelik, 571: Kütüphane) listede olmayan öğeler portalda görünmez.
    assert not any("Abone" in x.baslik or "Kütüphane" in x.baslik for x in h)
    # 'Güvenlik Metni' hizmet değildir; 'Online Başvurular' gibi gruplar yaprak değildir.
    assert not any(x.baslik in ("Güvenlik Metni", "Online Başvurular", "Tarifeler") for x in h)


def test_sampas_pasif_ve_yayini_bitmis_ogeler_atilir():
    veri = copy.deepcopy(_json("sampas-cubuk.json"))
    for o in veri["data"]:
        if o["menuAdi"] == "Meclis Kararları":
            o["aktifPasif"] = "P"
        if o["menuAdi"] == "Encümen Kararları":
            o["yayinlanmaBitisTarihi"] = "2020-01-01T00:00:00"
    basliklar = _basliklar(ok.sampas_hizmetleri(veri, "https://ebelediyem.cubuk.bel.tr/"))
    assert "Meclis Kararları" not in basliklar and "Encümen Kararları" not in basliklar


@pytest.mark.parametrize("veri", [{"success": False, "data": []}, {"data": [{"ad": "x"}]}, [], "<html>"])
def test_sampas_bicim_uymazsa_okumaz(veri):
    with pytest.raises(ok.BicimHatasi):
        ok.sampas_hizmetleri(veri, "https://ebelediyem.cubuk.bel.tr/")


# --- Belsoft ---

def test_belsoft_menusu_portalin_kuraliyla_okunur():
    h = ok.belsoft_hizmetleri(_json("belsoft-turkoglu.json"), "https://ebelediye.turkoglu.bel.tr/")
    basliklar = _basliklar(h)
    assert "Hızlı Ödeme" in basliklar and "Arsa M2 Rayiç Değerleri" in basliklar
    assert "İlan Reklam Beyan Bildirim" in basliklar  # çift boşluk temizlenir, Türkçe büyük/küçük harf
    # Etkin olmayan (7256 sayılı yapılandırma) ve hesap işlemleri (üyelik, şifre) hizmet sayılmaz.
    assert not any("Yapılandırma" in b or "Şifre" in b or "Üyelik" in b for b in basliklar)
    assert len(h) == 16
    urller = {x.baslik: x.url for x in h}
    assert urller["Hızlı Ödeme"] == "https://ebelediye.turkoglu.bel.tr/fast-payment"
    assert urller["Meclis Kararları"] == "https://ebelediye.turkoglu.bel.tr/resolution-council-observation"


def test_belsoft_uygulamada_ekrani_olmayan_kod_gosterilmez():
    veri = _json("belsoft-turkoglu.json") + [{"MenuCode": "980299", "MenuName": "YENİ ÖDEME", "IsActive": True}]
    assert "Yeni Ödeme" not in _basliklar(ok.belsoft_hizmetleri(veri, "https://ebelediye.turkoglu.bel.tr/"))


def test_tr_baslik():
    assert ok.tr_baslik("BİNA İNŞAAT  M2 DEĞERLERİ") == "Bina İnşaat M2 Değerleri"
    assert ok.tr_baslik("IŞIKLI İLAN") == "Işıklı İlan"


# --- Kent ---

def test_kent_menusu():
    h = ok.kent_hizmetleri(_json("kent-aladag.json"), "https://ebelediye.aladag.bel.tr/")
    assert _basliklar(h) == sorted(["Bilgi Edinme Başvurusu", "Çtv Grup/Derece Fiyatları", "Emlak Arazi Fiyatları",
                                    "Emlak İnşaat Maliyet Fiyatları", "Emlak Mahalle Sokak Fiyatları"])
    urller = {x.baslik: x.url for x in h}
    assert urller["Emlak İnşaat Maliyet Fiyatları"] == "https://ebelediye.aladag.bel.tr/tarifeler-insaat"
    assert urller["Bilgi Edinme Başvurusu"] == "https://ebelediye.aladag.bel.tr/bilgi-edinme"


def test_kent_hata_kodu_varsa_okumaz():
    veri = _json("kent-aladag.json")
    veri["HataCLib"] = {"HataKodu": 5, "HataAciklama": "bakım"}
    with pytest.raises(ok.BicimHatasi):
        ok.kent_hizmetleri(veri, "https://ebelediye.aladag.bel.tr/")


# --- Tarayıcıyla birlikte (ağ yerine sahte sunucu) ---

def _sunucu(sayfalar: dict[str, tuple[str, str]], post: dict[tuple[str, str], object] | None = None):
    """sayfalar: adres -> (içerik türü, gövde). post: (adres, gövde json) -> yanıt json."""
    def yanit(istek: httpx.Request):
        url = str(istek.url)
        if istek.method == "POST":
            anahtar = (url, istek.content.decode() or "{}")
            for (u, govde), veri in (post or {}).items():
                if u == url and json.loads(govde) == json.loads(anahtar[1]):
                    return httpx.Response(200, json=veri)
            return httpx.Response(404, text="yok")
        if url in sayfalar:
            tur, govde = sayfalar[url]
            return httpx.Response(200, text=govde, headers={"content-type": tur})
        return httpx.Response(404, text="yok", headers={"content-type": "text/html"})
    return httpx.MockTransport(yanit)


def _portali_oku(url: str, transport) -> ebelediye.PortalSonucu:
    async def calis():
        g = ebelediye.Getirici(4, transport)
        try:
            return (await ebelediye._portali_oku(g, url))[0]
        finally:
            await g.kapat()
    return asyncio.run(calis())


HTML = "text/html; charset=utf-8"
JSON = "application/json; charset=utf-8"


def test_tarayici_olgu_portalini_okur():
    t = _sunucu({"https://e-hizmet.korkuteli.bel.tr/": (HTML, _oku("olgu-korkuteli.html")),
                 "https://e-hizmet.korkuteli.bel.tr/2.0.972/b2c-app.js": ("text/javascript", _oku("olgu-b2c-app.js"))})
    p = _portali_oku("https://e-hizmet.korkuteli.bel.tr/", t)
    assert p.saglayici == "OLGU" and p.neden is None and _basliklar(p.hizmetler) == sorted(KORKUTELI)


def test_tarayici_olgu_sozlugu_alinamazsa_nedeni_yazar():
    t = _sunucu({"https://e-hizmet.korkuteli.bel.tr/": (HTML, _oku("olgu-korkuteli.html"))})
    p = _portali_oku("https://e-hizmet.korkuteli.bel.tr/", t)
    assert p.hizmetler == [] and p.saglayici == "OLGU" and p.neden.startswith("OLGU menüsü okunamadı")


def test_tarayici_sampas_portalini_api_ile_okur():
    t = _sunucu({"https://ebelediyem.cubuk.bel.tr/": (HTML, _oku("sampas-cubuk.html")),
                 "https://ebelediyem.cubuk.bel.tr/api/MenuListe": (JSON, _oku("sampas-cubuk.json"))})
    p = _portali_oku("https://ebelediyem.cubuk.bel.tr/", t)
    assert p.saglayici == "Sampaş" and _basliklar(p.hizmetler) == sorted(CUBUK)


def test_tarayici_api_yoksa_eski_nedeni_yazar():
    t = _sunucu({"https://ebelediyem.cubuk.bel.tr/": (HTML, _oku("sampas-cubuk.html"))})
    p = _portali_oku("https://ebelediyem.cubuk.bel.tr/", t)
    assert p.hizmetler == [] and p.neden == "portal JavaScript ile çalışıyor; hizmet listesi sayfada yok"


def test_tarayici_html_donen_api_sampas_sayilmaz():
    # Bazı tek sayfa uygulamaları bilinmeyen her adrese ana sayfayı döndürür.
    t = _sunucu({"https://ebelediyem.cubuk.bel.tr/": (HTML, _oku("sampas-cubuk.html")),
                 "https://ebelediyem.cubuk.bel.tr/api/MenuListe": (HTML, _oku("sampas-cubuk.html"))})
    p = _portali_oku("https://ebelediyem.cubuk.bel.tr/", t)
    assert p.hizmetler == [] and p.saglayici is None


def test_tarayici_belsoft_portalini_okur():
    menu = "https://ebelediye.turkoglu.bel.tr/Service/api/RetrieveMenusByParentMenuCodeWithoutAuthorization"
    t = _sunucu({"https://ebelediye.turkoglu.bel.tr/": (HTML, _oku("belsoft-turkoglu.html"))},
                {(menu, '{"parentMenuCode": "98"}'): _json("belsoft-turkoglu.json")})
    p = _portali_oku("https://ebelediye.turkoglu.bel.tr/", t)
    assert p.saglayici == "Belsoft" and len(p.hizmetler) == 16


def test_tarayici_kent_portalini_config_adresinden_okur():
    t = _sunucu({"https://ebelediye.aladag.bel.tr/": (HTML, _oku("kent-aladag.html")),
                 "https://ebelediye.aladag.bel.tr/config.json": (JSON, '{"ApiUrl": "https://edevlet.aladag.bel.tr"}')},
                {("https://edevlet.aladag.bel.tr/EBelediyeController/EBelediyeSv.svc/MenuListe", "{}"):
                 _json("kent-aladag.json")})
    p = _portali_oku("https://ebelediye.aladag.bel.tr/", t)
    assert p.saglayici == "Kent Yazılım" and len(p.hizmetler) == 5


def test_tarayici_olgu_paketini_html_istemeden_indirir():
    # Gerçek OLGU sunucuları 'Accept: text/html' ile istenen betiğe 406 döndürür.
    ic = _sunucu({"https://e-hizmet.korkuteli.bel.tr/": (HTML, _oku("olgu-korkuteli.html")),
                  "https://e-hizmet.korkuteli.bel.tr/2.0.972/b2c-app.js": ("text/javascript", _oku("olgu-b2c-app.js"))})

    def yanit(istek: httpx.Request):
        if istek.url.path.endswith(".js") and "text/html" in istek.headers.get("accept", ""):
            return httpx.Response(406, text="Not Acceptable", headers={"content-type": "text/html"})
        return ic.handle_request(istek)
    p = _portali_oku("https://e-hizmet.korkuteli.bel.tr/", httpx.MockTransport(yanit))
    assert p.saglayici == "OLGU" and len(p.hizmetler) == len(KORKUTELI)


def test_gebze_hizmetleri_sayfanin_json_dosyasindan_okunur():
    kok = "https://www.gebze.bel.tr/"
    sayfa = f"<html><body><script>$.ajax({{ url: '{kok}json/ebelediye.json' }})</script></body></html>"
    veri = {"categories": [{"name": "Vergi", "services": [
        {"name": "Vergi / Borç Ödeme", "url": "https://portal.gebze.bel.tr/ui/user/login"},
        {"name": "e-Beyan", "modalSteps": [{"options": [{"text": "Gerçek Kişi", "nextStep": "2"}]},
                                           {"options": [{"text": "Arsa", "url": "https://ulakbel.gebze.bel.tr/arsa"}]}]},
        {"name": "e-Rayiç", "modalSteps": [{"options": [{"text": "x", "url": "https://www.turkiye.gov.tr/gebze"}]}]},
        {"name": "Sosyal Yardım Başvurusu ", "url": "https://ulakbel.gebze.bel.tr/sosyal"}]}]}

    def yanit(istek):
        return httpx.Response(200, json=veri) if istek.url.path.endswith(".json") else httpx.Response(200, html=sayfa)
    p = _portali_oku(kok + "ebelediye.html", httpx.MockTransport(yanit))
    assert p.saglayici == "Gebze Belediyesi"
    assert {h.baslik: h.url for h in p.hizmetler} == {
        "Vergi / Borç Ödeme": "https://portal.gebze.bel.tr/ui/user/login", "e-Beyan": "https://ulakbel.gebze.bel.tr/arsa",
        "Sosyal Yardım Başvurusu": "https://ulakbel.gebze.bel.tr/sosyal"}
    with pytest.raises(ok.BicimHatasi):
        ok.gebze_hizmetleri([])
