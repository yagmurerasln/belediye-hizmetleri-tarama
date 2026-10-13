"""turkiye.gov.tr sayfalarından il, belediye ve hizmet listelerini çıkarır.

CSS sınıflarına değil, e-Devlet'in kararlı URL yapısına dayanır:
  /belediyeler                          -> il seçim menüsü (<option value="/bursa-belediyeleri">)
  /bursa-belediyeleri                   -> belediye linkleri (/yildirim-belediyesi)
  /yildirim-belediyesi?belediye=TumHizmetler
                                        -> hizmet linkleri (a.integratedService)
Böylece sayfa tasarımı değişse bile linkler aynı kaldığı sürece tarama çalışır.
"""

import re
from dataclasses import dataclass
from urllib.parse import urlsplit

from selectolax.parser import HTMLParser

from .metin import bosluk_temizle, sadelestir

ALAN_ADLARI = {"www.turkiye.gov.tr", "turkiye.gov.tr", ""}
# Hizmetlerin nasıl okunduğu değiştiğinde artırılır. Sürüm değişince ilk tarama, sahte "eklendi/kaldırıldı"
# bildirimleri üretmemek için yeni başlangıç durumu olarak kaydedilir.
AYRISTIRICI_SURUMU = 2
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


def hizmet_anahtari(baslik: str) -> str:
    """'Borç İşlemleri (Tüzel Kişi)' -> 'borc-islemleri-tuzel-kisi'.

    Hizmetler belediyeler arasında URL'ye göre değil, e-Devlet'teki standart adına göre eşleştirilir:
    aynı 'Borç İşlemleri' hizmeti bir belediyede '...-borc-islemleri-v3', diğerinde
    '...-tahsilat-sorgulama-v2' adresinde olabiliyor.
    """
    return sadelestir(baslik).replace(" ", "-")


def hizmetler(html: str, belediye_slug: str) -> list[Hizmet]:
    """Belediyenin 'Tüm Hizmetler' sayfasındaki hizmetler.

    e-Devlet hizmet linkleri 'integratedService' sınıfını taşır. Linkler genellikle belediye adıyla
    başlar ('yildirim-belediyesi-borc-islemleri-v3') ama başlamayanlar da vardır ('e-imar-6403');
    sınıf bulunmayan eski sayfalar için belediye önekiyle başlayan linkler de kabul edilir.
    """
    onek = f"/{belediye_slug}-"
    agac = HTMLParser(html)
    bulunan: dict[str, Hizmet] = {}
    for a in agac.css("a[href]"):
        siniflar = (a.attributes.get("class") or "").split()
        href = (a.attributes.get("href") or "").strip()
        parca = urlsplit(href)
        entegre = "integratedService" in siniflar
        if parca.netloc not in ALAN_ADLARI:
            # e-Devlet'in saydığı bazı hizmetler başka siteye gider (örn. Bilgi Edinme -> cimer.gov.tr);
            # hizmet sınıfını taşıyorsa sayılır. Sınıfsız dış linkler (belediyenin kendi sitesi) sayılmaz.
            if not entegre or parca.scheme not in ("http", "https"):
                continue
            url = href
        else:
            if parca.query or not parca.path.strip("/"):
                continue
            yol = "/" + parca.path.strip("/")
            if not entegre and not yol.startswith(onek):
                continue
            url = f"https://www.turkiye.gov.tr{yol}"
        baslik = bosluk_temizle(a.text(separator=" ")) or bosluk_temizle(a.attributes.get("title") or "")
        if not baslik:
            continue
        anahtar = hizmet_anahtari(baslik)
        if anahtar not in bulunan:
            bulunan[anahtar] = Hizmet(anahtar, baslik, url)
    return sorted(bulunan.values(), key=lambda h: h.anahtar)
