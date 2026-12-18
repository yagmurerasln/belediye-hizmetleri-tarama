import asyncio
import time

import httpx
import pytest

from tarayici import robots
from tarayici.robots import Kurallar, RobotsDenetcisi

ORNEK = """
# yorum
User-agent: *
Disallow: /admin
Disallow: /*.pdf$
Allow: /admin/herkese-acik
Crawl-delay: 3

User-agent: BelediyeHizmetleriTarama/1.0
User-agent: baskabot
Disallow: /api/
Allow: /api/menu
"""


def test_genel_grup_ve_en_uzun_kural():
    k = Kurallar.metinden(ORNEK, "digerbot")
    assert not k.izinli_mi("https://x.bel.tr/admin/panel")
    assert k.izinli_mi("https://x.bel.tr/admin/herkese-acik/sayfa")   # daha uzun Allow kazanır
    assert k.izinli_mi("https://x.bel.tr/hizmetler")
    assert k.bekleme == 3


def test_joker_ve_satir_sonu():
    k = Kurallar.metinden(ORNEK, "digerbot")
    assert not k.izinli_mi("https://x.bel.tr/belgeler/rapor.pdf")
    assert k.izinli_mi("https://x.bel.tr/belgeler/rapor.pdf?indir=1")  # '$' adresin sonuna uyar


def test_urun_adina_uyan_grup_genel_grubu_gecersiz_kilar():
    k = Kurallar.metinden(ORNEK)  # BelediyeHizmetleriTarama; sürüm eki ('/1.0') yok sayılır
    assert k.izinli_mi("https://x.bel.tr/admin/panel")   # '*' grubu uygulanmaz
    assert not k.izinli_mi("https://x.bel.tr/api/borc")
    assert k.izinli_mi("https://x.bel.tr/api/menu.json")
    assert k.bekleme is None


def test_esit_uzunlukta_allow_kazanir_ve_bos_disallow_engellemez():
    k = Kurallar.metinden("User-agent: *\nDisallow: /sayfa\nAllow: /sayfa\n")
    assert k.izinli_mi("https://x.bel.tr/sayfa")
    assert Kurallar.metinden("User-agent: *\nDisallow:\n").izinli_mi("https://x.bel.tr/her-yer")


def test_hepsi_yasak_ve_robots_txt_her_zaman_okunur():
    k = Kurallar.metinden("User-agent: *\nDisallow: /\n")
    assert not k.izinli_mi("https://x.bel.tr/")
    assert k.izinli_mi("https://x.bel.tr/robots.txt")


def test_yuzde_kodlamasi_karsilastirilir():
    k = Kurallar.metinden("User-agent: *\nDisallow: /ödeme\n")
    assert not k.izinli_mi("https://x.bel.tr/%C3%B6deme/borc")


def test_ajansiz_kurallar_ve_birlesen_gruplar():
    metin = "Disallow: /once\nUser-agent: *\nDisallow: /a\nUser-agent: *\nDisallow: /b\n"
    k = Kurallar.metinden(metin)
    assert k.izinli_mi("https://x.bel.tr/once")  # User-agent'tan önceki kural hiçbir gruba ait değil
    assert not k.izinli_mi("https://x.bel.tr/a") and not k.izinli_mi("https://x.bel.tr/b")


def _denetci(yanitlar: dict[str, httpx.Response | Exception], sayac: list | None = None, **kw) -> RobotsDenetcisi:
    def isle(istek: httpx.Request) -> httpx.Response:
        if sayac is not None:
            sayac.append(str(istek.url))
        y = yanitlar[istek.url.host]
        if isinstance(y, Exception):
            raise y
        return y
    return RobotsDenetcisi(httpx.AsyncClient(transport=httpx.MockTransport(isle)), **kw)


@pytest.mark.parametrize(("yanit", "izinli"), [
    (httpx.Response(404), True),
    (httpx.Response(410), True),
    (httpx.Response(403), False),
    (httpx.Response(401), False),
    (httpx.Response(503), False),
    (httpx.ConnectTimeout("zaman aşımı"), False),
])
def test_robots_okunamazsa(yanit, izinli):
    d = _denetci({"x.bel.tr": yanit})
    assert asyncio.run(d.izinli_mi("https://x.bel.tr/hizmetler")) is izinli
    neden = asyncio.run(d.yasak_nedeni("https://x.bel.tr/hizmetler"))
    assert (neden is None) is izinli and (izinli or "sunucu taranmadı" in neden)


def test_yasak_nedeni_kurala_gore():
    d = _denetci({"x.bel.tr": httpx.Response(200, text="User-agent: *\nDisallow: /gizli\n")})
    assert asyncio.run(d.yasak_nedeni("https://x.bel.tr/gizli")) == "robots.txt taramaya izin vermiyor"


def test_robots_bir_kez_indirilir_ve_sunucu_basina_ayridir():
    sayac: list[str] = []
    d = _denetci({"a.bel.tr": httpx.Response(200, text="User-agent: *\nDisallow: /gizli\n"),
                  "b.bel.tr": httpx.Response(404)}, sayac)

    async def calis():
        return await asyncio.gather(d.izinli_mi("https://a.bel.tr/gizli/1"), d.izinli_mi("https://a.bel.tr/acik"),
                                    d.izinli_mi("https://a.bel.tr/gizli/2"), d.izinli_mi("https://b.bel.tr/gizli/1"))
    assert asyncio.run(calis()) == [False, True, False, True]
    assert sorted(sayac) == ["https://a.bel.tr/robots.txt", "https://b.bel.tr/robots.txt"]


def test_sira_bekle_crawl_delay_uygular(monkeypatch):
    monkeypatch.setattr(robots, "EN_UZUN_BEKLEME", 0.3)  # Crawl-delay: 10 -> 0,3 sn ile sınırlanır
    d = _denetci({"x.bel.tr": httpx.Response(200, text="User-agent: *\nCrawl-delay: 10\n")})

    async def calis():
        await d.sira_bekle("https://x.bel.tr/1")
        bas = time.monotonic()
        await d.sira_bekle("https://x.bel.tr/2")
        return time.monotonic() - bas
    assert asyncio.run(calis()) >= 0.25
