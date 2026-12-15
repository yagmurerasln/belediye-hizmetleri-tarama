"""JavaScript ile çalışan e-Belediye portallarını gerçek bir tarayıcıda (Playwright, Chromium) açar.

Bazı portallar (ör. e-hizmet.<ad>.bel.tr, ebelediye.<ad>.bel.tr/page/AnaSayfa) hizmet listesini HTML'de vermez;
liste sayfa açıldıktan sonra JavaScript ile çizilir. Bu modül yalnız ilk okumada hizmeti bulunamayan portalları
açar ve JavaScript çalıştıktan sonraki HTML'i döndürür; hizmetler yine ebelediye_ayristir ile okunur.

Playwright isteğe bağlıdır (requirements-js.txt). Kurulu değilse ya da tarayıcı açılamazsa boş sonuç döner ve
tarama tarayıcısız devam eder.
"""

from __future__ import annotations

import asyncio
import os
import sys

from .calistir import KULLANICI_AJANI

SAYFA_SURESI = 45_000      # ms: sayfanın açılması için en uzun süre
BEKLEME = 4_000            # ms: açıldıktan sonra JavaScript'in listeyi çizmesi için en uzun bekleme


def kullanilabilir_mi() -> bool:
    try:
        import playwright.async_api  # noqa: F401
    except ImportError:
        return False
    return True


async def _ac(baglam, url: str) -> tuple[str, str] | None:
    sayfa = await baglam.new_page()
    try:
        await sayfa.goto(url, wait_until="domcontentloaded", timeout=SAYFA_SURESI)
        try:
            await sayfa.wait_for_load_state("networkidle", timeout=BEKLEME * 2)
        except Exception:  # noqa: BLE001 - sürekli istek atan sayfalarda ağ hiç durmaz; yine de içerik alınır
            pass
        # Liste çizilene kadar kısa bir süre daha bekle (bağlantı sayısı artmayı bırakınca dur).
        onceki = -1
        for _ in range(BEKLEME // 500):
            sayi = await sayfa.locator("a, button").count()
            if sayi == onceki and sayi > 0:
                break
            onceki = sayi
            await sayfa.wait_for_timeout(500)
        return sayfa.url, await _cerceveli_icerik(sayfa)
    except Exception as e:  # noqa: BLE001
        print(f"Tarayıcı ile açılamadı: {url}: {str(e).splitlines()[0][:150]}", file=sys.stderr)
        return None
    finally:
        await sayfa.close()


# Çerçevenin gövdesi; göreli bağlantılar çerçevenin kendi adresine göre mutlak yapılır (ana sayfaya eklenince
# ana sayfanın adresine göre çözülmesinler diye).
_GOVDE_JS = """() => {
  if (!document.body) return '';
  const k = document.body.cloneNode(true);
  const asil = document.body.querySelectorAll('a[href]');
  k.querySelectorAll('a[href]').forEach((a, i) => { if (asil[i]) a.setAttribute('href', asil[i].href); });
  return k.innerHTML;
}"""


async def _cerceveli_icerik(sayfa) -> str:
    """Sayfanın HTML'i; iç çerçevelerin (iframe) gövdesi </body> öncesine eklenir.

    Bazı portallar (ör. CityPlus: /ebelediye sayfası listeyi epa.process.doms?_ekey=... adresli bir iframe'de
    gösterir) hizmetleri iç çerçevede çizer; sayfa.content() yalnız ana çerçeveyi verdiği için bunlar eklenir.
    """
    html = await sayfa.content()
    parcalar = []
    for cerceve in sayfa.frames[1:]:
        try:
            govde = await cerceve.evaluate(_GOVDE_JS)
        except Exception:  # noqa: BLE001 - kapanmış ya da erişilemeyen çerçeve atlanır
            continue
        if govde and govde.strip():
            parcalar.append(f"<div>{govde}</div>")
    if not parcalar:
        return html
    i = html.lower().rfind("</body>")
    return html[:i] + "".join(parcalar) + html[i:] if i >= 0 else html + "".join(parcalar)


async def sayfalari_ac(urller: list[str], es_zamanli: int = 4) -> dict[str, tuple[str, str]]:
    """url -> (son adres, JavaScript çalıştıktan sonraki HTML). Açılamayanlar sonuçta yer almaz."""
    if not urller or not kullanilabilir_mi():
        return {}
    from playwright.async_api import async_playwright

    sonuc: dict[str, tuple[str, str]] = {}
    try:
        async with async_playwright() as pw:
            # CHROMIUM_YOLU: Playwright'ın kendi indirdiği yerine kullanılacak Chromium (ör. yerel deneme).
            tarayici = await pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_YOLU") or None)
            try:
                # Sertifikası eksik/hatalı belediye siteleri de açılsın (httpx tarafındaki http denemesine benzer).
                baglam = await tarayici.new_context(user_agent=KULLANICI_AJANI, locale="tr-TR",
                                                    ignore_https_errors=True)
                sinir = asyncio.Semaphore(es_zamanli)

                async def bir(u: str):
                    async with sinir:
                        if r := await _ac(baglam, u):
                            sonuc[u] = r
                await asyncio.gather(*(bir(u) for u in dict.fromkeys(urller)))
            finally:
                await tarayici.close()
    except Exception as e:  # noqa: BLE001 - tarayıcı açılamazsa tarama tarayıcısız sürer
        print(f"Tarayıcı başlatılamadı, JavaScript'li portallar okunmadı: {e}", file=sys.stderr)
    return sonuc


def _yapi(html: str) -> dict:
    """Tarayıcıda da hizmeti okunamayan sayfanın tıklanabilir öğeleri (neden okunamadığını görmek için)."""
    import re

    from selectolax.lexbor import LexborHTMLParser as HTMLParser
    agac = HTMLParser(html)
    secici = ("a, button, [onclick], [role=button], [routerlink], [ng-click], [class*=card], [class*=item], "
              "[class*=menu] li, [class*=hizmet], [class*=service], [class*=tile], [class*=box]")
    ogeler = []
    for d in agac.css(secici):
        t = re.sub(r"\s+", " ", d.text(separator=" ", strip=True))[:60]
        if t and (d.tag, t) not in ogeler:
            ogeler.append((d.tag, t))
    return {"boyut": len(html), "baslik": (agac.css_first("title").text(strip=True) if agac.css_first("title") else ""),
            "ogeler": [f"{e}:{t}" for e, t in ogeler[:150]],
            "govde": re.sub(r"\s+", " ", agac.body.text(separator=" ", strip=True) if agac.body else "")[:6000]}


def main(argv: list[str] | None = None) -> int:
    """python -m tarayici.ebelediye_js URL... : sayfaları tarayıcıda açar, okunan hizmetleri ve yapıyı yazar."""
    import json

    from . import ebelediye_ayristir as ea
    urller = argv if argv is not None else sys.argv[1:]
    for u, (son, html) in asyncio.run(sayfalari_ac(urller)).items():
        print("JS\t" + json.dumps({"url": u, "son": son, "hizmetler": [h.baslik for h in ea.hizmetler(html, son)],
                                   **_yapi(html)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
