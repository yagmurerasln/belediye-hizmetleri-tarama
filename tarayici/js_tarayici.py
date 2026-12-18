"""JavaScript ile çizilen sayfaları başsız (headless) Chromium'da açıp çizilmiş HTML'i döndürür.

httpx ile indirilen HTML'de içerik olmayan siteler (React/Angular/Vue tek sayfa uygulamaları, menüsü sonradan
yüklenen portallar) için. Yazılımı tanınan portallarda tarayici/ebelediye_okuyucular.py daha hızlı ve daha
sağlamdır; bu modül onların tanımadığı portallar için son çaredir.

robots.txt kurallarına uyulur (tarayici/robots.py):
- robots.txt'nin yasakladığı sayfa hiç açılmaz; yönlendirme sonrası adres yasaksa sonuç kullanılmaz.
- Sayfanın kendi yaptığı istekler de (betik, stil, XHR/fetch, iframe) robots.txt'ye göre süzülür; yasak olanlar
  tarayıcıda engellenir. Resim, yazı tipi ve video hiç indirilmez (gerekmez, sunucuyu yormasın).
- Aynı sunucuda iki sayfa arasında Crawl-delay (yoksa varsayılan 1 sn) beklenir; aynı anda en fazla
  `es_zamanli` sayfa açılır.
- Tarayıcı kimliği gizlenmez: kullanıcı ajanı projenin adını ve adresini taşır; giriş, form doldurma,
  CAPTCHA geçme yapılmaz.

Kurulum (isteğe bağlı bağımlılık; günlük e-Devlet taramasında gerekmez):
    pip install -r requirements-js.txt
    python -m playwright install chromium
Chromium başka bir yerdeyse JS_TARAYICI_YOLU ortam değişkeniyle ya da --tarayici-yolu ile verilir.

Tek sayfa denemek için:
    python -m tarayici.js_tarayici https://ebelediye.ornek.bel.tr/
    python -m tarayici.js_tarayici https://ebelediye.ornek.bel.tr/ --html cizilmis.html
"""

import argparse
import asyncio
import os
import sys

import httpx

from .calistir import KULLANICI_AJANI
from .robots import RobotsDenetcisi

ATLANAN_TURLER = ("image", "media", "font")


class RobotsEngeli(Exception):
    """Adres robots.txt ile taranmaya kapalı."""


class JsTarayiciYok(RuntimeError):
    """Playwright ya da Chromium kurulu değil."""


class JsGetirici:
    """Kullanım:
        async with JsGetirici(robots) as js:
            son_url, html = await js.getir(url)
    """

    def __init__(self, robots: RobotsDenetcisi, es_zamanli: int = 2, zaman_asimi: float = 30,
                 sakin_bekleme: float = 8, tarayici_yolu: str | None = None):
        self.robots = robots
        self.sinir = asyncio.Semaphore(es_zamanli)
        self.zaman_asimi_ms = zaman_asimi * 1000
        self.sakin_bekleme_ms = sakin_bekleme * 1000
        self.tarayici_yolu = tarayici_yolu or os.environ.get("JS_TARAYICI_YOLU") or None
        self.engellenen: list[str] = []   # robots.txt yüzünden tarayıcıda engellenen alt istekler
        self._pw = self._tarayici = self._baglam = None

    async def __aenter__(self) -> "JsGetirici":
        try:
            from playwright.async_api import async_playwright
        except ImportError as e:
            raise JsTarayiciYok("Playwright kurulu değil: pip install -r requirements-js.txt") from e
        self._pw = await async_playwright().start()
        try:
            self._tarayici = await self._pw.chromium.launch(
                headless=True, **({"executable_path": self.tarayici_yolu} if self.tarayici_yolu else {}))
        except Exception as e:
            await self._pw.stop()
            raise JsTarayiciYok(f"Chromium açılamadı ({e.__class__.__name__}); "
                                "'python -m playwright install chromium' çalıştırın ya da "
                                "JS_TARAYICI_YOLU ile yolunu verin") from e
        self._baglam = await self._tarayici.new_context(
            user_agent=KULLANICI_AJANI, locale="tr-TR", service_workers="block",
            extra_http_headers={"Accept-Language": "tr-TR,tr;q=0.9"})
        await self._baglam.route("**/*", self._suz)
        return self

    async def __aexit__(self, *_):
        await self.kapat()

    async def kapat(self):
        for kapanacak in (self._baglam, self._tarayici):
            if kapanacak is not None:
                try:
                    await kapanacak.close()
                except Exception:  # noqa: BLE001 - kapanırken oluşan hata sonucu etkilemez
                    pass
        if self._pw is not None:
            await self._pw.stop()
        self._pw = self._tarayici = self._baglam = None

    async def _suz(self, route):
        """Sayfanın yaptığı her istek: gereksiz türler ve robots.txt'nin yasakladığı adresler engellenir."""
        istek = route.request
        if istek.resource_type in ATLANAN_TURLER:
            await route.abort("blockedbyclient")
            return
        try:
            izinli = await self.robots.izinli_mi(istek.url)
        except Exception:  # noqa: BLE001 - kural okunamadıysa istek yapılmaz
            izinli = False
        if not izinli:
            self.engellenen.append(istek.url)
            await route.abort("blockedbyclient")
            return
        await route.continue_()

    async def getir(self, url: str) -> tuple[str, str]:
        """(son adres, çizilmiş html). robots.txt izin vermezse RobotsEngeli, sayfa açılamazsa istisna fırlatır."""
        if self._baglam is None:
            raise RuntimeError("JsGetirici 'async with' ile açılmalı")
        if neden := await self.robots.yasak_nedeni(url):
            raise RobotsEngeli(f"{url}: {neden}")
        async with self.sinir:
            await self.robots.sira_bekle(url)
            sayfa = await self._baglam.new_page()
            try:
                yanit = await sayfa.goto(url, wait_until="domcontentloaded", timeout=self.zaman_asimi_ms)
                if yanit is not None and yanit.status >= 400:
                    raise RuntimeError(f"{url}: HTTP {yanit.status}")
                await self._cizilmesini_bekle(sayfa)
                son_url = sayfa.url
                if neden := await self.robots.yasak_nedeni(son_url):
                    raise RobotsEngeli(f"{son_url} (yönlendirilen adres): {neden}")
                return son_url, await sayfa.content()
            finally:
                await sayfa.close()

    async def _cizilmesini_bekle(self, sayfa):
        """Ağ sakinleşene kadar bekler. Sürekli açık bağlantısı olan (websocket, uzun sorgu) sitelerde ağ hiç
        sakinleşmez; o zaman link sayısının değişmeyi bırakması beklenir."""
        try:
            await sayfa.wait_for_load_state("networkidle", timeout=self.sakin_bekleme_ms)
            return
        except Exception:  # noqa: BLE001 - Playwright TimeoutError
            pass
        onceki = -1
        for _ in range(6):
            sayi = await sayfa.evaluate("document.querySelectorAll('a[href], button').length")
            if sayi == onceki and sayi > 0:
                return
            onceki = sayi
            await sayfa.wait_for_timeout(500)


async def _tek_sayfa(url: str, tarayici_yolu: str | None) -> tuple[str, str, list[str]]:
    async with httpx.AsyncClient(headers={"User-Agent": KULLANICI_AJANI}) as http:
        robots = RobotsDenetcisi(http)
        async with JsGetirici(robots, es_zamanli=1, tarayici_yolu=tarayici_yolu) as js:
            son_url, html = await js.getir(url)
            return son_url, html, js.engellenen


def main(argv: list[str] | None = None) -> int:
    from . import ebelediye_ayristir as ea

    p = argparse.ArgumentParser(prog="python -m tarayici.js_tarayici",
                                description="JavaScript ile çizilen bir sayfayı robots.txt'ye uyarak açar ve "
                                            "bulunan hizmet linklerini yazdırır.")
    p.add_argument("url")
    p.add_argument("--html", help="Çizilmiş HTML'i bu dosyaya yaz")
    p.add_argument("--tarayici-yolu", help="Chromium'un yolu (varsayılan: Playwright'ın kendi Chromium'u)")
    a = p.parse_args(argv)
    try:
        son_url, html, engellenen = asyncio.run(_tek_sayfa(a.url, a.tarayici_yolu))
    except RobotsEngeli as e:
        print(f"Taranmadı: {e}", file=sys.stderr)
        return 2
    except JsTarayiciYok as e:
        print(e, file=sys.stderr)
        return 1
    if a.html:
        with open(a.html, "w", encoding="utf-8") as f:
            f.write(html)
    hizmetler = ea.hizmetler(html, son_url)
    print(f"Adres: {son_url}")
    print(f"robots.txt yüzünden engellenen alt istek: {len(engellenen)}")
    print(f"Hizmet linki: {len(hizmetler)}")
    for h in hizmetler:
        print(f"  {h.baslik}  ->  {h.url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
