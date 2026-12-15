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

from selectolax.lexbor import LexborHTMLParser as HTMLParser

from .metin import bosluk_temizle, sadelestir

ALAN_ADLARI = {"www.turkiye.gov.tr", "turkiye.gov.tr", ""}
# Hizmetlerin nasıl okunduğu değiştiğinde artırılır. Sürüm değişince ilk tarama, sahte "eklendi/kaldırıldı"
# bildirimleri üretmemek için yeni başlangıç durumu olarak kaydedilir.
# Kuruma ait sitelerdeki hizmetlerin okunmaya başlanması sürümü bilerek değiştirmez: ilk taramada bunlar
# "eklendi" olarak bildirilir (sitede ayrı renkte gösterilir).
AYRISTIRICI_SURUMU = 2  # 2: selectolax 1.0 ile Modest yerine Lexbor motoru
IL_YOLU = re.compile(r"^/([a-z0-9-]+)-belediyeleri$")
BELEDIYE_YOLU = re.compile(r"^/([a-z0-9-]+-belediyesi)$")


@dataclass(frozen=True)
class Link:
    yol: str
    metin: str


# e-Devlet'in belediye sayfasında ayrı başlık altında listelenen hizmet grupları. e-Devlet'in "N e-hizmet" sayısına
# Kimlik Doğrulama hizmetleri tek tek girer, Kuruma Ait İnternet Sitesi hizmetleri hiç girmez (bkz. hizmet_sayisi).
KIMLIK = "kimlik"  # 'Kimlik Doğrulama Hizmetleri' (e-Belediye, e-İmar gibi kurumun kendi sistemine yönlendirenler)
KURUM = "kurum"  # 'Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler' (örn. CİMER'e giden Bilgi Edinme)
GRUP_ADLARI = {KIMLIK: "Kimlik Doğrulama Hizmetleri", KURUM: "Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler"}
# e-Devlet hizmetleri başlık bloklarında listeler: <li class="agencyServiceBlock"><h4 class="contentHeader">
# Kimlik Doğrulama Hizmetleri</h4> ... <a class="integratedService"> (teşhis çıktısı, Zeytinburnu, 15.12.2026).
# Grup öncelikle bu başlıktan okunur.
_BASLIK_GRUPLARI = (("kimlik dogrulama", KIMLIK), ("kuruma ait", KURUM))
# Başlık bulunamazsa yedek kural: kimlik doğrulama hizmetlerinin adresi sayısal bir hizmet numarasıyla biter
# ('e-imar-6403', 'isyeri-ruhsati-basvuru-sorgulama-gercek-kisi-5409'). Belediyenin kendi hizmetleri ise '-v2',
# '-sorgulama' gibi biter.
_KIMLIK_YOLU = re.compile(r"-\d{4,}$")


def _baslik_grubu(a) -> str | None:
    """Linkin içinde bulunduğu hizmet bloğunun başlığı 'Kimlik Doğrulama' ya da 'Kuruma Ait' ise o grup."""
    d = a.parent
    for _ in range(8):
        if d is None or d.tag in ("body", "html"):
            return None
        if "agencyServiceBlock" in (d.attributes.get("class") or "").split():
            h = d.css_first("h4.contentHeader, .contentHeader, h4")
            metin = sadelestir(h.text(separator=" ")) if h else ""
            return next((g for anahtar, g in _BASLIK_GRUPLARI if anahtar in metin), None)
        d = d.parent
    return None


@dataclass(frozen=True)
class Hizmet:
    anahtar: str
    baslik: str
    url: str
    grup: str | None = None  # None: belediyenin e-Devlet'teki kendi hizmeti; KIMLIK veya KURUM


def hizmet_sayisi(gruplar) -> int:
    """e-Devlet'in "N e-hizmet" sayısı. gruplar: her hizmetin grubu (None, KIMLIK, KURUM).

    Kimlik Doğrulama hizmetleri tek tek sayılır, Kuruma Ait İnternet Sitesi hizmetleri sayılmaz:
    12 normal + 3 kimlik doğrulama + 1 kuruma ait hizmet = 15. e-Devlet il sayfalarındaki sayılarla doğrulandı
    (15.12.2026, İstanbul: 42 belediyenin 39'u birebir; Bağcılar 41 + 1 kimlik + 1 kurum = 42).
    """
    return sum(1 for g in gruplar if g != KURUM)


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


# Belediyenin kendi sitesi sayılmayacak dış adresler (sosyal medya, başka kurumlar).
# detsis.gov.tr: e-Devlet belediye sayfasındaki kurum künyesi linki (sitesi olmayan belediyelerde tek dış link odur).
_DIS_SITE_DEGIL = ("turkiye.gov.tr", "cimer.gov.tr", "detsis.gov.tr", "kep.tr", "facebook.com", "twitter.com", "x.com", "instagram.com",
                   "youtube.com", "linkedin.com", "google.com", "apple.com", "whatsapp.com")


def belediye_web_sitesi(html: str) -> str | None:
    """Belediye sayfasındaki resmi internet sitesi adresi ('http://www.yildirim.bel.tr').

    e-Devlet belediye sayfasının üst kısmında kurumun sitesine bir link verir; hizmet listesindeki
    ('Kuruma ait sitede sunulan hizmet' gibi) derin linkler değil, sitenin kök adresi döndürülür.
    Önce '.bel.tr' uzantılı adresler, sonra metni kendi adresi olan linkler tercih edilir.
    """
    adaylar: list[tuple[int, str]] = []
    for sira, a in enumerate(HTMLParser(html).css("a[href]")):
        href = (a.attributes.get("href") or "").strip()
        parca = urlsplit(href)
        host = (parca.hostname or "").lower()
        if parca.scheme not in ("http", "https") or not host:
            continue
        if any(host == d or host.endswith("." + d) for d in _DIS_SITE_DEGIL):
            continue
        metin = bosluk_temizle(a.text()).lower().rstrip("/")
        puan = (2 if host.endswith(".bel.tr") else 0) + (1 if host in metin else 0) + (1 if not parca.path.strip("/") else 0)
        if puan:
            adaylar.append((-puan * 1000 + sira, f"{parca.scheme}://{host}"))
    return min(adaylar)[1] if adaylar else None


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
    'Kimlik Doğrulama' ve 'Kuruma Ait İnternet Sitesi' başlıkları altındaki hizmetlerin grubu işaretlenir.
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
            # Başka siteye giden hizmet linkleri 'Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler' başlığı
            # altındadır (örn. CİMER'e giden Bilgi Edinme). Hizmet sınıfı taşımayan dış linkler (belediyenin sitesi,
            # sosyal medya) hizmet değildir.
            if not entegre or parca.scheme not in ("http", "https"):
                continue
            url, grup = href, _baslik_grubu(a) or KURUM
        else:
            if parca.query or not parca.path.strip("/"):
                continue
            yol = "/" + parca.path.strip("/")
            if not entegre and not yol.startswith(onek):
                continue
            url = f"https://www.turkiye.gov.tr{yol}"
            grup = _baslik_grubu(a) or (KIMLIK if _KIMLIK_YOLU.search(yol) else None)
        baslik = bosluk_temizle(a.text(separator=" ")) or bosluk_temizle(a.attributes.get("title") or "")
        if not baslik:
            continue
        anahtar = hizmet_anahtari(baslik)
        if anahtar not in bulunan:
            bulunan[anahtar] = Hizmet(anahtar, baslik, url, grup)
    return sorted(bulunan.values(), key=lambda h: h.anahtar)
