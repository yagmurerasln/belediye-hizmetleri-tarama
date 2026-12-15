"""Portalı bulunamayan belediyeler için ayrıntılı araştırma (veri değiştirmez).

    python -m tarayici.ebelediye_arastir                 # okunamayanlar.json'daki tüm belediyeler
    python -m tarayici.ebelediye_arastir --il bursa --sinir 50

Otomatik taramanın reddettiği ya da hiç bulamadığı adresleri elle değerlendirmek için her belediyenin sitesindeki
portal olabilecek bütün linkleri (e-Belediye, online işlemler, tahsilat, ödeme, borç...) ve sitenin alt alan
adlarına giden linkleri açar; her aday için son adres, sayfa başlığı, portal puanı, okunabilen hizmet sayısı ve
yazılım izi yazılır. Çıktı belediye başına bir JSON satırıdır (iş akışı kaydından okunabilsin diye 'ARASTIR\\t'
önekiyle). Sonuç incelenip doğru adresler tarayici/ebelediye_adresleri.json'a elle girilir.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from selectolax.lexbor import LexborHTMLParser as HTMLParser

from . import ebelediye as eb
from . import ebelediye_ayristir as ea
from .metin import sadelestir

ADAY_METNI = re.compile(r"e ?belediye|online|e ?hizmet|e ?islem|tahsilat|odeme|borc|vergi|emlak|kent rehberi|"
                        r"e ?imar|imar durumu|vatandas|bilgi sistemi|elektronik|sorgula|basvuru", re.I)
ADAY_ADRESI = re.compile(r"belediye|online|hizmet|islem|tahsilat|odeme|borc|vergi|ebys|vatandas|portal|"
                         r"keos|kbs|imar|sorgu", re.I)


def _baslik(html: str) -> str:
    s = HTMLParser(html[:200000])
    t, h = s.css_first("title"), s.css_first("h1")
    return " | ".join(x for x in (t.text(strip=True) if t else "", h.text(separator=" ", strip=True) if h else "")
                      if x)[:150]


def _yapi(html: str) -> dict:
    """Hizmetleri okunamayan portalın yapısı (neden okunamadığını anlamak için): link/düğme metinleri, betikler."""
    agac = HTMLParser(html)
    metinler = []
    for d in agac.css("a, button, [onclick], li, .card, [class*=hizmet], [class*=menu] span"):
        t = re.sub(r"\s+", " ", d.text(separator=" ", strip=True))[:50]
        if t and t not in metinler:
            metinler.append(t)
    return {"boyut": len(html), "a": len(agac.css("a")), "metinler": metinler[:40],
            "betikler": [x.attributes.get("src") for x in agac.css("script[src]")][:8],
            "iframe": [x.attributes.get("src") for x in agac.css("iframe[src]")][:3]}


def adaylar(html: str, sayfa_url: str, site_alan: str | None) -> dict[str, str]:
    """Portal olabilecek linkler: adres -> link metni."""
    sonuc: dict[str, str] = {}
    for a in HTMLParser(html).css("a[href]"):
        href = (a.attributes.get("href") or "").strip()
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        url = urljoin(sayfa_url, href).split("#")[0]
        host = ea.sunucu_adi(url)
        if not host or ea._dis_site_mi(host):  # noqa: SLF001
            continue
        metin = sadelestir(a.text(separator=" ", strip=True) or a.attributes.get("title") or "")
        yol = sadelestir(urlsplit(url).path + " " + host)
        alt_alan = site_alan and ea.kayitli_alan(host) == site_alan and host.removeprefix("www.") != site_alan
        if ADAY_METNI.search(metin) or ADAY_ADRESI.search(yol) or alt_alan:
            sonuc.setdefault(url, metin[:60])
    return sonuc


def _oncelik(url: str, metin: str) -> int:
    m = sadelestir(metin + " " + url)
    puan = 0
    if re.search(r"e ?belediye|online islem|e ?islem|e ?hizmet", m):
        puan += 3
    if urlsplit(url).hostname and not urlsplit(url).hostname.startswith("www."):
        puan += 1
    if re.search(r"tahsilat|odeme|borc|vergi", m):
        puan += 1
    return -puan


async def arastir(g: eb.Getirici, slug: str, kayit: dict, sinir: int) -> dict:
    sonuc: dict = {"belediye": slug, "ad": kayit["ad"], "il": kayit["il"], "tur": kayit.get("tur"),
                   "onceki_neden": kayit.get("neden")}
    siteler = list(dict.fromkeys(x for x in (kayit.get("web"), kayit.get("detsis_web")) if x))
    if not siteler:
        siteler = [f"https://www.{a}" for a in ea.alan_adi_tahminleri(slug, kayit["il"], kayit.get("tur", ""))[:2]]
    site = None
    for s in siteler:
        try:
            site = await g.getir(s)
            break
        except Exception as e:  # noqa: BLE001
            sonuc.setdefault("site_hatalari", []).append(str(e)[:150])
    if not site:
        sonuc["site"] = None
        return sonuc
    son, html = site
    site_alan = ea.kayitli_alan(ea.sunucu_adi(son))
    sonuc["site"] = son
    sonuc["site_basligi"] = _baslik(html)
    ad_adaylari = adaylar(html, son, site_alan)
    # Sitedeki "Online İşlemler" gibi menü sayfaları da taranır.
    for u in ea.alt_sayfalar(html, son)[:3]:
        try:
            s2, h2 = await g.getir(u)
            for k, v in adaylar(h2, s2, site_alan).items():
                ad_adaylari.setdefault(k, v)
        except Exception:  # noqa: BLE001, S112
            continue
    # Yaygın önekler (sitenin alan adında).
    for onek in ea.PORTAL_ONEKLERI + ("tahsilat", "eodeme", "odeme", "vatandas", "e-tahsilat"):
        ad_adaylari.setdefault(f"https://{onek}.{site_alan}/", "(önek tahmini)")
    sirali = sorted(ad_adaylari.items(), key=lambda x: _oncelik(*x))
    sonuc["aday_sayisi"] = len(sirali)
    incelenen = []

    async def incele(url: str, metin: str):
        try:
            s, h = await g.getir(url)
        except Exception:  # noqa: BLE001
            return None
        hiz = ea.hizmetler(h, s)
        yapi = _yapi(h) if not hiz and ea.portal_puani(h, s) >= 3 else None
        return {"yapi": yapi, "url": url, "son": s, "metin": metin, "baslik": _baslik(h), "puan": ea.portal_puani(h, s),
                "hizmet": len(hiz), "ornek": [x.baslik for x in hiz[:5]], "saglayici": ea.saglayici(h, s),
                "js": ea.js_ile_mi(h), "il_geciyor": ea.il_adi_geciyor_mu(h, s, kayit["il"])}

    for r in await asyncio.gather(*(incele(u, m) for u, m in sirali[:sinir])):
        if r and (r["puan"] >= 2 or r["hizmet"] or r["saglayici"]):
            incelenen.append(r)
    incelenen.sort(key=lambda r: (-r["puan"], -r["hizmet"]))
    sonuc["adaylar"] = incelenen[:6]
    return sonuc


async def calistir(liste: dict, es_zamanli: int, sinir: int):
    g = eb.Getirici(es_zamanli)
    try:
        sem = asyncio.Semaphore(es_zamanli)

        async def bir(slug, kayit):
            async with sem:
                try:
                    r = await arastir(g, slug, kayit, sinir)
                except Exception as e:  # noqa: BLE001
                    r = {"belediye": slug, "hata": str(e)[:200]}
                print("ARASTIR\t" + json.dumps(r, ensure_ascii=False), flush=True)
                return r
        return await asyncio.gather(*(bir(s, k) for s, k in liste.items()))
    finally:
        await g.kapat()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tarayici.ebelediye_arastir", description=__doc__.splitlines()[0])
    p.add_argument("--veri-dizini", type=Path, default=Path("docs/veri/ebelediye"))
    p.add_argument("--belediye-listesi", type=Path, default=Path("docs/veri/durum.json"))
    p.add_argument("--il", action="append")
    p.add_argument("--belediye", action="append")
    p.add_argument("--neden", help="Yalnız okunamama nedeninde bu metin geçenler (örn. 'bulunamadı')")
    p.add_argument("--sinir", type=int, default=12, help="Belediye başına açılacak en fazla aday adres")
    p.add_argument("--es-zamanli", type=int, default=12)
    p.add_argument("--cikti", type=Path, help="Sonuçları bu JSON dosyasına da yaz")
    a = p.parse_args(argv)

    edevlet = eb._oku(a.belediye_listesi, {}).get("belediyeler", {})  # noqa: SLF001
    elle = {s: u for s, u in eb._oku(eb.ELLE_ADRESLER, {}).items() if not s.startswith("_")}  # noqa: SLF001
    tum = eb.belediye_listesi(edevlet, elle)
    okunamayan = {o["belediye"]: o for o in eb._oku(a.veri_dizini / "okunamayanlar.json", [])}  # noqa: SLF001
    liste = {s: {**tum[s], "neden": o.get("neden")} for s, o in okunamayan.items() if s in tum}
    if a.neden:
        liste = {s: k for s, k in liste.items() if a.neden in (k.get("neden") or "")}
    if a.il:
        istenen = {sadelestir(i).replace(" ", "-") for i in a.il}
        liste = {s: k for s, k in liste.items() if sadelestir(k["il"]).replace(" ", "-") in istenen}
    if a.belediye:
        liste = {s: k for s, k in liste.items() if s in set(a.belediye)}
    print(f"{len(liste)} belediye araştırılıyor…", file=sys.stderr)
    sonuc = asyncio.run(calistir(liste, a.es_zamanli, a.sinir))
    if a.cikti:
        a.cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
