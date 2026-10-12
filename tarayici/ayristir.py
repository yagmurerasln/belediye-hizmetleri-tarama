"""turkiye.gov.tr sayfalarından il, belediye ve hizmet listelerini çıkarır.

CSS sınıflarına değil, e-Devlet'in kararlı URL yapısına dayanır:
  /belediyeler                         -> il sayfalarına linkler (/bursa-belediyeleri)
  /bursa-belediyeleri                  -> belediye sayfalarına linkler (/yildirim-belediyesi)
  /yildirim-belediyesi                 -> hizmet linkleri (/yildirim-belediyesi-borc-sorgulama)
Böylece sayfa tasarımı değişse bile linkler aynı kaldığı sürece tarama çalışır.
"""

import re
from dataclasses import dataclass
from urllib.parse import urlsplit

from selectolax.parser import HTMLParser

from .metin import bosluk_temizle

ALAN_ADLARI = {"www.turkiye.gov.tr", "turkiye.gov.tr", ""}
IL_YOLU = re.compile(r"^/([a-z0-9-]+)-belediyeleri$")
BELEDIYE_YOLU = re.compile(r"^/([a-z0-9-]+-belediyesi)$")


@dataclass(frozen=True)
class Link:
    yol: str
    metin: str


@dataclass(frozen=True)
class Hizmet:
    anahtar: str
    baslik: str
    url: str


def _linkler(html: str) -> list[Link]:
    agac = HTMLParser(html)
    for gereksiz in agac.css("script, style, noscript"):
        gereksiz.decompose()
    sonuc = []
    for a in agac.css("a[href]"):
        href = (a.attributes.get("href") or "").strip()
        parca = urlsplit(href)
        if parca.scheme not in ("", "http", "https") or parca.netloc not in ALAN_ADLARI:
            continue
        yol = parca.path.rstrip("/") or "/"
        metin = bosluk_temizle(a.text(separator=" ")) or bosluk_temizle(a.attributes.get("title") or "")
        sonuc.append(Link(yol, metin))
    return sonuc


def _sayilari_at(metin: str) -> str:
    """'Yıldırım Belediyesi 25 Hizmet' gibi metinlerden sayıyı ve ekini atar."""
    metin = re.sub(r"\(?\d+\)?\s*(e-?)?(hizmet|uygulama)?\w*\s*$", "", metin, flags=re.I)
    return bosluk_temizle(metin)


def il_sayfalari(html: str) -> dict[str, str]:
    """/belediyeler sayfasından {il_slug: link_metni}."""
    iller: dict[str, str] = {}
    for link in _linkler(html):
        m = IL_YOLU.match(link.yol)
        if m and (m.group(1) not in iller or not iller[m.group(1)]):
            iller[m.group(1)] = _sayilari_at(link.metin)
    return iller


def belediye_linkleri(html: str) -> dict[str, str]:
    """Bir il sayfasından {belediye_slug: belediye_adi}."""
    belediyeler: dict[str, str] = {}
    for link in _linkler(html):
        m = BELEDIYE_YOLU.match(link.yol)
        if not m:
            continue
        slug = m.group(1)
        ad = _sayilari_at(link.metin)
        if slug not in belediyeler or (ad and not belediyeler[slug]):
            belediyeler[slug] = ad
    return belediyeler


def belediye_adi(html: str) -> str | None:
    agac = HTMLParser(html)
    for secici in ("h1", "title"):
        dugum = agac.css_first(secici)
        if dugum:
            metin = bosluk_temizle(dugum.text())
            metin = re.split(r"\s+[|\-–]\s+", metin)[0]
            if "belediye" in metin.lower():
                return metin
    return None


def hizmetler(html: str, belediye_slug: str) -> list[Hizmet]:
    """Belediye sayfasındaki hizmetler.

    Anahtar, URL'den belediye öneki atılarak bulunur: '/yildirim-belediyesi-borc-sorgulama'
    -> 'borc-sorgulama'. Bu anahtar tüm belediyelerde aynı olduğundan karşılaştırma bunun
    üzerinden yapılır.
    """
    onek = f"/{belediye_slug}-"
    bulunan: dict[str, Hizmet] = {}
    for link in _linkler(html):
        if not link.yol.startswith(onek):
            continue
        anahtar = link.yol[len(onek):].split("/")[0]
        if not anahtar:
            continue
        baslik = link.metin or anahtar.replace("-", " ").capitalize()
        onceki = bulunan.get(anahtar)
        # Aynı hizmete birden fazla link varsa en açıklayıcı (en uzun) başlığı al.
        if onceki is None or len(baslik) > len(onceki.baslik):
            bulunan[anahtar] = Hizmet(anahtar, baslik, f"https://www.turkiye.gov.tr{onek}{anahtar}")
    return sorted(bulunan.values(), key=lambda h: h.anahtar)
