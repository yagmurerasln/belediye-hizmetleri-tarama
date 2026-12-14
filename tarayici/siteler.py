"""e-Devlet'te internet sitesi yazmayan belediyelerin resmi sitelerini Wikidata'dan bulur.

Wikidata'daki yerlerin 'resmi internet sitesi' (P856) kayıtları alınır, belediye ve il adıyla eşleştirilir.
Yalnız alan adında belediyenin adı geçen ve kaymakamlık/valilik sitesi olmayan (`<ad>.gov.tr`) adresler kabul edilir.
Sonuç tarayici/belediye_siteleri.json dosyasına yazılır; e-Belediye taraması bu siteleri kullanır.

Çalıştırma:  python -m tarayici.siteler
"""

import collections
import json
import re
import sys
import time
from pathlib import Path

import httpx

from . import ebelediye as eb
from . import ebelediye_ayristir as ea
from .calistir import KULLANICI_AJANI
from .metin import sadelestir

WIKIDATA = "https://query.wikidata.org/sparql"
# Türkiye'deki, adresi belediyeye benzeyen resmi siteler ve bağlı oldukları yer (il bir ya da iki üst düzeyde).
SORGU_BELEDIYE = r"""
SELECT ?itemLabel ?site ?ustLabel ?ust2Label WHERE {
  ?item wdt:P17 wd:Q43; wdt:P856 ?site .
  FILTER(REGEX(STR(?site), "bel\\.tr|bld\\.gov\\.tr|belediye", "i"))
  OPTIONAL { ?item wdt:P131 ?ust . OPTIONAL { ?ust wdt:P131 ?ust2 } }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "tr,en". }
}"""
# Bir ile (Türkiye'nin illeri, Q48336) bağlı bütün yerlerin resmi siteleri.
SORGU_ILCE = """
SELECT ?itemLabel ?site ?ustLabel WHERE {
  ?ust wdt:P31 wd:Q48336 .
  ?item wdt:P131 ?ust; wdt:P856 ?site .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "tr,en". }
}"""


def _sorgula(http: httpx.Client, sorgu: str, deneme: int = 4) -> list[dict]:
    """Wikidata yoğunken dakikada bir sorguya izin verir (429): bir dakika beklenip yeniden denenir."""
    for i in range(deneme):
        y = http.get(WIKIDATA, params={"query": sorgu}, headers={"Accept": "application/sparql-results+json"})
        if y.status_code != 429 or i == deneme - 1:
            break
        time.sleep(65)
    y.raise_for_status()
    return [{k: v["value"] for k, v in r.items()} for r in y.json()["results"]["bindings"]]


def _ad(etiket: str) -> str:
    e = re.sub(r"\s*\(.*\)", "", sadelestir(etiket))
    return re.sub(r"\b(belediyesi|ilcesi|buyuksehir)\b", "", e).strip()


def belediye_sitesi_mi(url: str) -> bool:
    """Kaymakamlık ('patnos.gov.tr') ve valilik siteleri belediyenin sitesi değildir."""
    host = ea._host(url)
    if host.endswith(".gov.tr") and "bld" not in host and "bel" not in host.split(".")[0]:
        return False
    return not any(x in host for x in ("wikipedia", "kaymakamlik", "valilik"))


def eslestir(kayitlar: list[dict], liste: dict, iller: set[str]) -> dict[str, str]:
    """kayitlar: Wikidata satırları (itemLabel, site, ustLabel, ust2Label). Sitesi bilinmeyen belediyelere site."""
    dizin: dict[tuple[str, str], set[str]] = collections.defaultdict(set)
    for r in kayitlar:
        for alan in ("ustLabel", "ust2Label"):
            il = sadelestir(r.get(alan, ""))
            if il in iller:
                dizin[(_ad(r["itemLabel"]), il)].add(r["site"])
    sonuc = {}
    for slug, k in liste.items():
        if k.get("web"):
            continue
        il = sadelestir(k["il"])
        adaylar = set(dizin.get((ea.ad_cekirdegi(k["ad"], k["il"]), il), ()))
        if k.get("tur") in ("il", "buyuksehir"):
            adaylar |= dizin.get((il, il), set())
        adaylar = [u for u in adaylar if belediye_sitesi_mi(u) and ea.alan_adi_belediyenin_mi(u, k["ad"], k["il"])]
        if adaylar:
            sonuc[slug] = sorted(adaylar, key=lambda u: (u.startswith("http:"), len(u)))[0]
    return sonuc


def main() -> int:
    edevlet = json.loads(Path("docs/veri/durum.json").read_text("utf-8"))["belediyeler"]
    elle = {s: u for s, u in json.loads(eb.ELLE_ADRESLER.read_text("utf-8")).items() if not s.startswith("_")}
    liste = eb.belediye_listesi({s: {k: v for k, v in b.items()} for s, b in edevlet.items()}, elle)
    # belediye_listesi daha önce bulunan siteleri de 'web' olarak ekler; yeniden bulunabilsinler diye çıkarılır.
    for s in eb._ek_siteler():
        if s in liste and not edevlet.get(s, {}).get("web"):
            liste[s].pop("web", None)
    iller = {sadelestir(i) for i in eb._il_adlari()}
    with httpx.Client(timeout=120, headers={"User-Agent": KULLANICI_AJANI}) as http:
        kayitlar = _sorgula(http, SORGU_BELEDIYE)
        time.sleep(65)
        kayitlar += _sorgula(http, SORGU_ILCE)
    siteler = eslestir(kayitlar, liste, iller)
    eski = json.loads(eb.SITELER.read_text("utf-8")) if eb.SITELER.exists() else {}
    veri = {"_aciklama": eski.get("_aciklama", ""), **dict(sorted(siteler.items()))}
    eb.SITELER.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", "utf-8")
    sitesiz = sum(1 for k in liste.values() if not k.get("web"))
    print(f"Sitesi bilinmeyen {sitesiz} belediyeden {len(siteler)} tanesinin sitesi Wikidata'da bulundu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
