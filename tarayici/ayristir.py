"""turkiye.gov.tr sayfalarından il, belediye ve hizmet listelerini çıkarır.

CSS sınıflarına değil, e-Devlet'in kararlı URL yapısına dayanır:
  /belediyeler                          -> il seçim menüsü (<option value="/bursa-belediyeleri">)
  /bursa-belediyeleri                   -> belediye linkleri (/yildirim-belediyesi)
  /yildirim-belediyesi?belediye=TumHizmetler
                                        -> hizmet linkleri (yildirim-belediyesi-borc-islemleri-v3)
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
        if not yol.startswith("/"):
            yol = "/" + yol  # e-Devlet hizmet linkleri göreli yazılıyor: 'yildirim-belediyesi-borc-islemleri-v3'
        metin = bosluk_temizle(a.text(separator=" ")) or bosluk_temizle(a.attributes.get("title") or "")
        sonuc.append(Link(yol, metin))
    return sonuc


def _sayilari_at(metin: str) -> str:
    """'Yıldırım Belediyesi 25 Hizmet' gibi metinlerden sayıyı ve ekini atar."""
    metin = re.sub(r"\(?\d+\)?\s*(e-?)?(hizmet|uygulama)?\w*\s*$", "", metin, flags=re.I)
    return bosluk_temizle(metin)


def il_sayfalari(html: str) -> dict[str, str]:
    """/belediyeler sayfasından {il_slug: il_adi}. İller bir seçim menüsünde (ve olası linklerde) bulunur."""
    adaylar = [Link(o.attributes.get("value") or "", bosluk_temizle(o.text()))
               for o in HTMLParser(html).css("option[value]")] + _linkler(html)
    iller: dict[str, str] = {}
    for aday in adaylar:
        m = IL_YOLU.match(urlsplit(aday.yol).path.rstrip("/"))
        if m and not iller.get(m.group(1)):
            iller[m.group(1)] = _sayilari_at(aday.metin)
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


def hizmet_anahtari(son_ek: str) -> str:
    """'borc-islemleri-v3' -> 'borc-islemleri', 'e-belediye-8748' -> 'e-belediye'.

    Sürüm ve kurum numarası ekleri atılır; böylece aynı hizmet tüm belediyelerde aynı anahtarı
    alır ve e-Devlet hizmetin sürümünü yükselttiğinde 'kaldırıldı + eklendi' görünmez.
    """
    return re.sub(r"(-v\d+|-\d+)+$", "", son_ek) or son_ek


def hizmetler(html: str, belediye_slug: str) -> list[Hizmet]:
    """Belediyenin 'Tüm Hizmetler' sayfasındaki hizmetler.

    Anahtar, URL'den belediye öneki atılarak bulunur: 'yildirim-belediyesi-borc-islemleri-v3'
    -> 'borc-islemleri'. Bu anahtar tüm belediyelerde aynı olduğundan karşılaştırma bunun
    üzerinden yapılır.
    """
    onek = f"/{belediye_slug}-"
    bulunan: dict[str, Hizmet] = {}
    for link in _linkler(html):
        if not link.yol.startswith(onek):
            continue
        son_ek = link.yol[len(onek):].split("/")[0]
        if not son_ek:
            continue
        anahtar = hizmet_anahtari(son_ek)
        baslik = link.metin or anahtar.replace("-", " ").capitalize()
        onceki = bulunan.get(anahtar)
        # Aynı hizmete birden fazla link varsa en açıklayıcı (en uzun) başlığı al.
        if onceki is None or len(baslik) > len(onceki.baslik):
            bulunan[anahtar] = Hizmet(anahtar, baslik, f"https://www.turkiye.gov.tr{onek}{son_ek}")
    return sorted(bulunan.values(), key=lambda h: h.anahtar)
