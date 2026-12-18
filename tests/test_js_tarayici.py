"""JsGetirici testleri. Gerçek Chromium ile yerel bir sunucuya karşı çalışır; Playwright ya da Chromium yoksa
atlanır (günlük testlerde kurulu değildir). Chromium başka yerdeyse: JS_TARAYICI_YOLU=/yol/chromium pytest"""

import asyncio
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest

from tarayici import ebelediye
from tarayici import js_tarayici as jst
from tarayici.robots import RobotsDenetcisi

ROBOTS = "User-agent: *\nDisallow: /gizli\nAllow: /gizli/serbest\n"

# Hizmet linklerini JavaScript ile, iki ayrı uç noktadan yükleyen sayfa: biri robots.txt ile yasak.
PORTAL = """<!doctype html><html><head><title>Örnek Belediyesi e-Belediye</title></head><body>
<div id="root"></div>
<script>
async function yukle(adres) {
  try { const y = await fetch(adres); return y.ok ? await y.json() : []; } catch (e) { return []; }
}
(async () => {
  const liste = [...await yukle('/api/menu.json'), ...await yukle('/gizli/menu.json')];
  document.getElementById('root').innerHTML =
    liste.map(h => `<a href="${h.adres}">${h.ad}</a>`).join('');
})();
</script></body></html>"""

MENU = '[{"ad": "Borç Sorgulama", "adres": "/borc"}, {"ad": "Emlak Beyan Bilgileri", "adres": "/emlak"}]'
GIZLI_MENU = '[{"ad": "İşyeri Ruhsatı Başvurusu", "adres": "/ruhsat"}]'


@pytest.fixture(scope="module")
def sunucu(tmp_path_factory):
    kok = tmp_path_factory.mktemp("site")
    (kok / "robots.txt").write_text(ROBOTS, "utf-8")
    (kok / "portal.html").write_text(PORTAL, "utf-8")
    (kok / "api").mkdir()
    (kok / "api" / "menu.json").write_text(MENU, "utf-8")
    (kok / "gizli").mkdir()
    (kok / "gizli" / "menu.json").write_text(GIZLI_MENU, "utf-8")
    (kok / "gizli" / "sayfa.html").write_text("<p>gizli</p>", "utf-8")

    class Isleyici(SimpleHTTPRequestHandler):
        istekler: list[str] = []

        def do_GET(self):
            Isleyici.istekler.append(self.path)
            super().do_GET()

        def log_message(self, *_):
            pass

    s = ThreadingHTTPServer(("127.0.0.1", 0), partial(Isleyici, directory=str(kok)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_address[1]}", Isleyici.istekler
    s.shutdown()


async def _calistir(is_):
    async with httpx.AsyncClient() as http:
        robots = RobotsDenetcisi(http, varsayilan_bekleme=0)
        try:
            async with jst.JsGetirici(robots, zaman_asimi=20, sakin_bekleme=5) as js:
                return await is_(js)
        except jst.JsTarayiciYok as e:
            pytest.skip(str(e))


def test_js_ile_cizilen_hizmetler_robots_yasagina_uyarak_okunur(sunucu):
    adres, istekler = sunucu

    async def is_(js):
        return *await js.getir(f"{adres}/portal.html"), list(js.engellenen)
    son_url, html, engellenen = asyncio.run(_calistir(is_))
    assert son_url == f"{adres}/portal.html"
    assert "Borç Sorgulama" in html and "Emlak Beyan Bilgileri" in html
    assert "İşyeri Ruhsatı" not in html                     # yasak uç noktadan gelen veri yok
    assert engellenen == [f"{adres}/gizli/menu.json"]
    assert "/gizli/menu.json" not in istekler               # istek sunucuya hiç ulaşmadı


def test_yasak_sayfa_hic_acilmaz(sunucu):
    adres, istekler = sunucu

    async def is_(js):
        with pytest.raises(jst.RobotsEngeli):
            await js.getir(f"{adres}/gizli/sayfa.html")
    asyncio.run(_calistir(is_))
    assert "/gizli/sayfa.html" not in istekler


def test_ebelediye_js_portalini_tarayicida_okur(sunucu):
    """httpx'in getirdiği boş SPA kabuğunda hizmet yok; --js ile Chromium'da çizilen sayfadan okunur."""
    adres, _ = sunucu

    async def is_(js):
        g = ebelediye.Getirici(2)
        g.js = js
        try:
            s, _ = await ebelediye._portali_oku(g, f"{adres}/portal.html")
        finally:
            await g.kapat()
        return s
    s = asyncio.run(_calistir(is_))
    assert s.js is True
    assert sorted(h.baslik for h in s.hizmetler) == ["Borç Sorgulama", "Emlak Beyan Bilgileri"]


def test_robots_yasakliysa_neden_yazilir():
    """Tarayıcı olmadan: robots.txt izin vermezse portal okunamayanlara nedeniyle yazılır."""
    kabuk = '<html><body><div id="root"></div><script type="module" src="/a.js"></script></body></html>'

    class YasakliJs:
        async def getir(self, url):
            raise jst.RobotsEngeli(f"{url}: robots.txt taramaya izin vermiyor")

    async def calis():
        g = ebelediye.Getirici(2, httpx.MockTransport(
            lambda r: httpx.Response(200, html=kabuk) if r.url.path == "/" else httpx.Response(404)))
        g.js = YasakliJs()
        try:
            return (await ebelediye._portali_oku(g, "https://ebelediye.ornek.bel.tr/"))[0]
        finally:
            await g.kapat()
    s = asyncio.run(calis())
    assert s.hizmetler == [] and not s.js
    assert "robots.txt" in s.neden
