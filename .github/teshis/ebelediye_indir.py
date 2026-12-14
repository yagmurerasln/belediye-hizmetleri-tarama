"""Geçici teşhis: e-Belediye portallarının sayfalarını indirip iş kaydına (log) yazar.

Ayrıştırıcıyı gerçek sayfalar üzerinde geliştirmek için. Her sayfa: 'P<TAB>slug<TAB>sıra<TAB>adres' satırı ve
ardından gzip+base64 HTML parçaları ('H<TAB>slug<TAB>sıra<TAB>parça').
"""
import asyncio
import base64
import gzip
import json
import sys
from pathlib import Path

from tarayici import ebelediye_ayristir as ea
from tarayici.ebelediye import Getirici

KOK = Path(__file__).resolve().parents[2]


async def main():
    durum = json.loads((KOK / "docs/veri/ebelediye/durum.json").read_text("utf-8"))["belediyeler"]
    okunamayan = json.loads((KOK / "docs/veri/ebelediye/okunamayanlar.json").read_text("utf-8"))
    hedef = {s: b["url"] for s, b in durum.items() if b.get("url")}
    hedef.update({o["belediye"]: o["portal"] for o in okunamayan if o.get("portal")})
    g = Getirici(24)

    def yaz(slug, i, url, html):
        veri = base64.b64encode(gzip.compress(html.encode("utf-8", "replace"), 9)).decode()
        satirlar = [f"P\t{slug}\t{i}\t{url}"] + [f"H\t{slug}\t{i}\t{veri[k:k + 6000]}" for k in range(0, len(veri), 6000)]
        sys.stdout.write("\n".join(satirlar) + "\n")

    async def bir(slug, url):
        try:
            son, html = await g.getir(url)
        except Exception as e:  # noqa: BLE001
            print(f"E\t{slug}\t{url}\t{e}"[:400])
            return
        yaz(slug, 0, son, html)
        for i, alt in enumerate(ea.alt_sayfalar(html, son, sinir=8), start=1):
            try:
                a_son, a_html = await g.getir(alt)
            except Exception:  # noqa: BLE001
                continue
            yaz(slug, i, a_son, a_html)

    await asyncio.gather(*(bir(s, u) for s, u in sorted(hedef.items())))
    await g.kapat()


asyncio.run(main())
