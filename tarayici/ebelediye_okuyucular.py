"""Menüsü JavaScript ile çizilen e-Belediye portal yazılımları için okuyucular.

Bu portallarda hizmet linkleri ana sayfanın HTML'inde yoktur; genel ayrıştırıcı (ebelediye_ayristir.hizmetler)
hiçbir şey bulamaz. Her yazılım menüsünü bir yerden alır; okuyucu da aynı yerden okur ve portalın menüde gösterdiği
hizmetleri (alt menüsü olmayan, etkin öğeleri) çıkarır:

  OLGU         e-hizmet.<ad>.bel.tr. Menü HTML'de 'window.B2CMenuItems' dizisi olarak gelir; öğe adları
               (textKey: 'app.menu.borcSorgulama') /<sürüm>/b2c-app.js paketindeki Türkçe sözlükten çevrilir.
               'window.Links' dizisindeki etkin bağlantılar ('Paydaş Kurum Sistemi') da menüde görünür.
  Kent Yazılım Ana sayfada 'eb_kurum' izi. API adresi /config.json'daki ApiUrl; menü
               POST <ApiUrl>/EBelediyeController/EBelediyeSv.svc/MenuListe. Yalnız belediyenin tanımladığı menü
               (tarifeler, başvurular) okunur; borç ödeme gibi her kurulumda aynı olan sabit ekranlar okunmaz.
  Sampaş       Ana sayfa boş bir React uygulaması; menü GET /api/MenuListe (sqId / parentId ağacı).
  Belsoft      Next.js; menü POST /Service/api/RetrieveMenusByParentMenuCodeWithoutAuthorization
               {"parentMenuCode": "98"}. 4 haneli kodlar grup, 6 haneliler gruptaki hizmetlerdir.

  Gebze        Belediyenin kendi sayfası; kartlar /json/ebelediye.json dosyasından çizilir (kategori > hizmet >
               modal seçenekleri).

OLGU, Kent ve Gebze sayfadaki izden tanınır ve önce denenir. Sampaş ve Belsoft'un sayfasında yazılımı gösteren iz yoktur;
bunlar yalnız genel ayrıştırıcı hiçbir hizmet bulamadığında, API'leri denenerek tanınır ("yoklama").

Yanlış okumaya karşı: API yanıtının biçimi beklenenle birebir uymazsa okuyucu hiçbir hizmet yazmaz (yoklamada
'bu yazılım değil' sayılır, iz ile tanınanlarda okunamama nedeni yazılır). Adı çevrilemeyen bir OLGU öğesi
varsa menünün tamamı okunmamış sayılır; eksik liste, hizmet kaldırıldı olayı üretir.
"""

import html as html_kutuphanesi
import json
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from urllib.parse import urljoin, urlsplit

from .ayristir import Hizmet, hizmet_anahtari
from .ebelediye_ayristir import _dis_site_mi, js_ile_mi, sunucu_adi
from .metin import bosluk_temizle, kucult, sadelestir


@dataclass
class Okuma:
    hizmetler: list[Hizmet] = field(default_factory=list)
    saglayici: str | None = None
    neden: str | None = None           # hizmet okunamadıysa nedeni


class BicimHatasi(ValueError):
    """Menü verisi beklenen biçimde değil."""


# Menü verisinde de hizmet olmayan öğeler: hesap, gizlilik ve bilgilendirme sayfaları (sadeleştirilmiş metin).
MENU_DISI = (
    "kisisel veri", "kvkk", "aydinlatma metni", "gizlilik", "cerez", "guvenlik metni", "guvenlik uyari", "sifre",
    "uyelik", "uye ol", "kayit ol", "kullanici giris", "giris yap", "oturum", "cikis", "iletisim", "hakkimizda",
    "yardim", "sikca sorulan", "kullanim kosul",
)


def _kok(url: str) -> str:
    p = urlsplit(url)
    return f"{p.scheme}://{p.netloc}"


def _hizmet_mi(baslik: str) -> bool:
    s = sadelestir(baslik).replace("sosyal yardim", "sosyal")  # 'Yardım' gezinme, 'Sosyal Yardım' hizmettir
    return bool(s) and not any(d in s for d in MENU_DISI)


def _liste(yapraklar: list[tuple[str | None, str, str]]) -> list[Hizmet]:
    """yapraklar: (üst menü adı, ad, adres). Aynı ad iki menüde geçiyorsa ('Bildirimlerim' hem Emlak hem ÇTV
    altında) ya da ad tek kelimeyse ('Tarife', 'Beyanlarım') üst menünün adı eklenir. Aynı adrese giden
    hizmetlerin adresine '#anahtar' eklenir."""
    yapraklar = [(u, bosluk_temizle(a), adres) for u, a, adres in yapraklar if _hizmet_mi(a)]
    sayi = Counter(sadelestir(a) for _, a, _ in yapraklar)
    bulunan: dict[str, Hizmet] = {}
    for ust, ad, adres in yapraklar:
        belirsiz = sayi[sadelestir(ad)] > 1 or len(sadelestir(ad).split()) == 1
        baslik = f"{bosluk_temizle(ust)} - {ad}" if ust and belirsiz else ad
        anahtar = hizmet_anahtari(baslik)
        if anahtar and anahtar not in bulunan:
            bulunan[anahtar] = Hizmet(anahtar, baslik, adres)
    adres_sayisi = Counter(h.url for h in bulunan.values())
    return sorted((Hizmet(h.anahtar, h.baslik, f"{h.url.split('#')[0]}#{h.anahtar}") if adres_sayisi[h.url] > 1
                   else h for h in bulunan.values()), key=lambda h: h.anahtar)


def tr_baslik(metin: str) -> str:
    """'ARSA M2 RAYİÇ DEĞERLERİ' -> 'Arsa M2 Rayiç Değerleri' (Türkçe büyük/küçük harf kurallarıyla)."""
    def kelime(k: str) -> str:
        k = kucult(k)
        ilk = {"i": "İ", "ı": "I"}.get(k[:1], k[:1].upper())
        return ilk + k[1:]
    return " ".join(kelime(k) for k in bosluk_temizle(metin).split(" ") if k)


# --- OLGU -------------------------------------------------------------------------------------------------

_OLGU_IZI = "window.B2CMenuItems"
_OLGU_SURUM = re.compile(r"__BUILD__\s*=\s*\"([^\"]+)\"")
_JS_KARSILASTIRMA = re.compile(r"\"([^\"]*)\"\s*===\s*\"([^\"]*)\"")
_JS_MANTIK = re.compile(r"!?\s*\b(?:true|false)\b(?:\s*(?:&&|\|\|)\s*!?\s*\b(?:true|false)\b)+")
_SONDAKI_VIRGUL = re.compile(r",\s*([\]}])")
_OLGU_SOZLUK = re.compile(r"\bmenu:\{((?:[\w$]+:\"(?:[^\"\\]|\\.)*\",?)+)\}")
_SOZLUK_OGESI = re.compile(r"([\w$]+):\"((?:[^\"\\]|\\.)*)\"")
_ETIKET = re.compile(r"<[^>]+>")


def _mantik(ifade: str) -> bool:
    """'false && true || !false' (JavaScript önceliğiyle: ! > && > ||)."""
    def terim(t: str) -> bool:
        t = t.strip()
        return not terim(t[1:]) if t.startswith("!") else t == "true"
    return any(all(terim(t) for t in ve.split("&&")) for ve in ifade.split("||"))


def _dizi(html: str, degisken: str) -> list | None:
    """'window.X = [ ... ];' dizisini JSON olarak okur. OLGU sayfası etkinlik bayraklarını
    '"True" === "True"' biçiminde yazar; bunlar true/false'a çevrilir."""
    i = html.find(degisken)
    if i < 0:
        return None
    bas = html.find("[", i)
    if bas < 0:
        raise BicimHatasi(f"{degisken} dizisi bulunamadı")
    derinlik, dizgide, kacis = 0, False, False
    for j in range(bas, len(html)):
        c = html[j]
        if dizgide:
            kacis = not kacis and c == "\\"
            if c == '"' and not kacis:
                dizgide = False
            continue
        if c == '"':
            dizgide = True
        elif c in "[{":
            derinlik += 1
        elif c in "]}":
            derinlik -= 1
            if derinlik == 0:
                metin = _JS_KARSILASTIRMA.sub(lambda m: "true" if m[1] == m[2] else "false", html[bas:j + 1])
                # '"False" === "True" && "CRM" === "EBYS"' gibi birleşik koşullar
                metin = _JS_MANTIK.sub(lambda m: "true" if _mantik(m[0]) else "false", metin)
                try:
                    veri = json.loads(_SONDAKI_VIRGUL.sub(r"\1", metin))
                except json.JSONDecodeError as e:
                    raise BicimHatasi(f"{degisken} okunamadı: {e}") from e
                if not isinstance(veri, list):
                    raise BicimHatasi(f"{degisken} dizi değil")
                return veri
    raise BicimHatasi(f"{degisken} dizisi kapanmıyor")


def olgu_sozlugu(paket: str) -> dict[str, str]:
    """b2c-app.js'teki Türkçe menü sözlüğü: {'borcSorgulama': 'Borç Ödeme', ...}."""
    m = _OLGU_SOZLUK.search(paket)
    if not m:
        raise BicimHatasi("OLGU menü sözlüğü bulunamadı")
    sozluk = {}
    for anahtar, deger in _SOZLUK_OGESI.findall(m[1]):
        try:
            deger = json.loads(f'"{deger}"')
        except json.JSONDecodeError:
            pass
        sozluk[anahtar] = bosluk_temizle(html_kutuphanesi.unescape(_ETIKET.sub("", deger)))
    return sozluk


def olgu_hizmetleri(html: str, sozluk: dict[str, str], portal_url: str) -> list[Hizmet]:
    """OLGU portalının menüde gösterdiği hizmetler (menu-helper.js'teki kurallarla: 'active' olmayan öğe
    gösterilmez, etkin alt öğesi olmayan grup gösterilmez)."""
    menu = _dizi(html, _OLGU_IZI)
    if menu is None:
        raise BicimHatasi("OLGU menüsü yok")
    kok = _kok(portal_url)

    def ad(oge: dict) -> str:
        if isinstance(oge.get("text"), str) and oge["text"].strip():
            return oge["text"]
        anahtar = oge.get("textKey")
        if not isinstance(anahtar, str) or not anahtar.startswith("app.menu.") or \
                anahtar.removeprefix("app.menu.") not in sozluk:
            raise BicimHatasi(f"OLGU menü öğesinin adı çevrilemedi: {anahtar}")
        return sozluk[anahtar.removeprefix("app.menu.")]

    yapraklar: list[tuple[str | None, str, str]] = []

    def gez(ogeler, ust: str | None):
        if not isinstance(ogeler, list):
            raise BicimHatasi("OLGU menüsü dizi değil")
        for oge in ogeler:
            if not isinstance(oge, dict) or oge.get("active") is not True:
                continue
            if oge.get("items"):
                gez(oge["items"], ad(oge))
            elif isinstance(oge.get("url"), str) and oge["url"]:
                yapraklar.append((ust, ad(oge), kok + "/" + oge["url"].lstrip("/")))

    gez(menu, None)
    for bag in _dizi(html, "window.Links") or []:
        if isinstance(bag, dict) and bag.get("active") is True and bag.get("url"):
            yapraklar.append((None, ad(bag), urljoin(kok + "/", bag["url"])))
    return _liste(yapraklar)


_olgu_sozlukleri: dict[str, dict[str, str]] = {}


async def _olgu_oku(g, url: str, html: str) -> Okuma:
    surum = _OLGU_SURUM.search(html)
    if not surum:
        raise BicimHatasi("OLGU sürümü (__BUILD__) bulunamadı")
    if (sozluk := _olgu_sozlukleri.get(surum[1])) is None:
        # Aynı sürümün paketi her belediyede aynıdır; her portal için yeniden indirilmez.
        paket = await g.betik_getir(f"{_kok(url)}/{surum[1]}/b2c-app.js")
        sozluk = _olgu_sozlukleri[surum[1]] = olgu_sozlugu(paket)
    return Okuma(olgu_hizmetleri(html, sozluk, url), "OLGU")


# --- Kent Yazılım -----------------------------------------------------------------------------------------

def _kent_izi(html: str) -> bool:
    return "eb_kurum" in html and 'id="root"' in html


def _agac_yapraklari(ogeler: list[dict], kimlik: str, ust: str, ad: str) -> list[tuple[str | None, dict]]:
    """Kök (üst = 0) altında kesintisiz bir zincirle bağlı, alt öğesi olmayan öğeler: (üst menü adı, öğe).
    Üst öğesi listede olmayan öğeler menüde gösterilmez."""
    tum = {o[kimlik]: o for o in ogeler}
    cocuklu = {o[ust] for o in ogeler}

    def bagli(o: dict, adim: int = 0) -> bool:
        if o[ust] in (0, None):
            return True
        return adim < 20 and o[ust] in tum and bagli(tum[o[ust]], adim + 1)

    return [(tum[o[ust]][ad] if o[ust] in tum else None, o) for o in ogeler
            if o[kimlik] not in cocuklu and bagli(o)]


# Kent uygulaması menü öğelerini NesneId ile kendi ekranlarına bağlar; listede olmayan öğeyi göstermez.
# Kaynak: uygulama paketi (assets/index-*.js, Aralık 2026).
KENT_EKRANLARI = {
    1731757140: "beyanlar", 1731757202: "hizmet-masasi", 1731757210: "bilgi-edinme", 1731757222: "gecmis-odemeler",
    1731757226: "istek-sikayet-sorgula", 1731757241: "bordro", 1731757247: "mezarlik", 1731757252: "ebys",
    1733228612: "tarifeler-insaat", 1733228620: "tarifeler-asinma", 1733228625: "tarifeler",
    1733232630: "tarifeler-ctv", 1733234032: "tarifeler-arazi", 2033233794: "yapilandirma",
}


def kent_hizmetleri(veri, portal_url: str) -> list[Hizmet]:
    if not isinstance(veri, dict) or not isinstance(veri.get("MenuList"), list):
        raise BicimHatasi("Kent menü yanıtında MenuList yok")
    hata = veri.get("HataCLib") or {}
    if int(hata.get("HataKodu") or 0) != 0:
        raise BicimHatasi(f"Kent menü hatası: {hata.get('HataAciklama')}")
    ogeler = veri["MenuList"]
    if not all(isinstance(o, dict) and isinstance(o.get("Id"), int) and isinstance(o.get("Adi"), str)
               for o in ogeler):
        raise BicimHatasi("Kent menü öğeleri beklenen biçimde değil")
    kok = _kok(portal_url)
    yapraklar = _agac_yapraklari(ogeler, "Id", "ParentId", "Adi")
    return _liste([(ust, o["Adi"], f"{kok}/{KENT_EKRANLARI[o.get('NesneId')]}") for ust, o in yapraklar
                   if o.get("NesneId") in KENT_EKRANLARI])


async def _kent_oku(g, url: str, html: str) -> Okuma:
    api = _kok(url)
    try:
        ayar = await g.json_getir(f"{_kok(url)}/config.json")
        if isinstance(ayar, dict) and isinstance(ayar.get("ApiUrl"), str) and ayar["ApiUrl"].startswith("http"):
            api = ayar["ApiUrl"].rstrip("/")
    except Exception:  # noqa: BLE001 - config.json yoksa API portalın kendi adresindedir
        pass
    veri = await g.json_getir(f"{api}/EBelediyeController/EBelediyeSv.svc/MenuListe", {})
    return Okuma(kent_hizmetleri(veri, url), "Kent Yazılım")


# --- Sampaş -----------------------------------------------------------------------------------------------

def _tarih(deger) -> datetime | None:
    if not isinstance(deger, str) or not deger:
        return None
    try:
        return datetime.fromisoformat(deger[:19])
    except ValueError:
        return None


def sampas_hizmetleri(veri, portal_url: str, simdi: datetime | None = None) -> list[Hizmet]:
    if not isinstance(veri, dict) or veri.get("success") is not True or not isinstance(veri.get("data"), list):
        raise BicimHatasi("Sampaş menü yanıtı beklenen biçimde değil")
    ogeler = veri["data"]
    if not ogeler or not all(isinstance(o, dict) and isinstance(o.get("sqId"), int) and
                             isinstance(o.get("parentId"), int) and isinstance(o.get("menuAdi"), str)
                             for o in ogeler):
        raise BicimHatasi("Sampaş menü öğeleri beklenen biçimde değil")
    simdi = simdi or datetime.now()

    def yayinda(o: dict) -> bool:
        bas, bit = _tarih(o.get("yayinlanmaTarihi")), _tarih(o.get("yayinlanmaBitisTarihi"))
        return o.get("aktifPasif", "A") == "A" and (bas is None or bas <= simdi) and (bit is None or bit >= simdi)

    gorunen = [o for o in ogeler if yayinda(o)]
    kok = _kok(portal_url)
    yapraklar = _agac_yapraklari(gorunen, "sqId", "parentId", "menuAdi")
    return _liste([(ust, o["menuAdi"], urljoin(kok + "/", o.get("sayfaLink") or "")) for ust, o in yapraklar])


async def _sampas_oku(g, url: str) -> Okuma:
    veri = await g.json_getir(f"{_kok(url)}/api/MenuListe")
    return Okuma(sampas_hizmetleri(veri, url), "Sampaş")


# --- Belsoft ----------------------------------------------------------------------------------------------

# Belsoft uygulaması API'den gelen menüyü bu listeyle süzer (listede olmayan kod gösterilmez) ve her kodu bu
# ekrana bağlar. Kaynak: uygulama paketi (_next/static/chunks, Aralık 2026).
BELSOFT_EKRANLARI = {
    "980101": "account/user-update", "980102": "register", "980103": "forgot-password",
    "980104": "registry-observation", "980201": "debt-questioning", "980202": "fast-payment",
    "980203": "matrimony-payment", "980301": "estate-declaration-land", "980302": "estate-declaration-plot",
    "980303": "estate-declaration-building", "980304": "ect-declaration", "980305": "ad-declaration",
    "980306": "entertainment-declaration", "980402": "debt-restructuring", "980501": "resolution-council-observation",
    "980502": "resolution-comittee-observation", "980601": "estate-street-valuation",
    "980602": "estate-construction-cost", "980603": "estate-abrasion-share", "980604": "ect-annual-price",
    "980605": "advertising-tax-annual-group-tariff", "980701": "contract-cancellation",
}
BELSOFT_MENU = ("/Service/api/RetrieveMenusByParentMenuCodeWithoutAuthorization",
                "/service/api/RetrieveMenusByParentMenuCodeWithoutAuthorization")


def belsoft_hizmetleri(veri, portal_url: str) -> list[Hizmet]:
    """Portalın kendi kuralıyla: '98' ile başlayan 4 haneli kodlar grup, grubun kodunu sürdüren 6 haneli etkin
    kodlar gruptaki hizmetlerdir; etkin hizmeti olmayan grup ve uygulamada ekranı olmayan kod gösterilmez."""
    if isinstance(veri, dict):
        veri = veri.get("Data") or veri.get("data")
    if isinstance(veri, list) and veri and isinstance(veri[0], list):
        veri = veri[0]
    if not isinstance(veri, list) or not veri or not all(
            isinstance(o, dict) and isinstance(o.get("MenuCode"), str) and isinstance(o.get("MenuName"), str)
            for o in veri):
        raise BicimHatasi("Belsoft menü yanıtı beklenen biçimde değil")
    gruplar = [o for o in veri if len(o["MenuCode"]) == 4 and o["MenuCode"].startswith("98")]
    kok = _kok(portal_url)
    yapraklar = []
    for grup in gruplar:
        for o in veri:
            if len(o["MenuCode"]) == 6 and o["MenuCode"].startswith(grup["MenuCode"]) and o.get("IsActive") is True \
                    and o["MenuCode"] in BELSOFT_EKRANLARI:
                yapraklar.append((tr_baslik(grup["MenuName"]), tr_baslik(o["MenuName"]),
                                  f"{kok}/{BELSOFT_EKRANLARI[o['MenuCode']]}"))
    return _liste(yapraklar)


async def _belsoft_oku(g, url: str) -> Okuma | None:
    for yol in BELSOFT_MENU:
        try:
            veri = await g.json_getir(_kok(url) + yol, {"parentMenuCode": "98"})
        except Exception:  # noqa: BLE001 - bu yol yoksa diğeri denenir
            continue
        return Okuma(belsoft_hizmetleri(veri, url), "Belsoft")
    return None


# --- Gebze ------------------------------------------------------------------------------------------------

_GEBZE_JSON = re.compile(r"""url:\s*['"](https?://[^'"]+/json/ebelediye\.json)['"]""")


def gebze_hizmetleri(veri) -> list[Hizmet]:
    """Kategorilerdeki hizmetler. Seçenek penceresi açan hizmette ('e-Beyan' -> Gerçek/Tüzel Kişi) ad hizmetin,
    adres ilk seçeneğindir. Yalnız e-Devlet'e ya da CİMER'e giden hizmetler alınmaz."""
    if not isinstance(veri, dict) or not isinstance(veri.get("categories"), list):
        raise BicimHatasi("hizmet dosyasında 'categories' yok")
    yapraklar = []
    for kategori in veri["categories"]:
        for h in kategori.get("services") or []:
            adresler = [h.get("url")] + [s.get("url") for adim in h.get("modalSteps") or []
                                         for s in adim.get("options") or []]
            uygun = [a for a in adresler if isinstance(a, str) and a.startswith("http")
                     and not _dis_site_mi(sunucu_adi(a))]
            if uygun and isinstance(h.get("name"), str):
                yapraklar.append((None, h["name"], uygun[0]))
    return _liste(yapraklar)


# --- Giriş noktaları --------------------------------------------------------------------------------------

def _okunamadi(saglayici: str, hata: Exception) -> Okuma:
    return Okuma([], saglayici, f"{saglayici} menüsü okunamadı: {hata}")


def _bos_ise(o: Okuma | None) -> Okuma | None:
    if o is not None and not o.hizmetler and not o.neden:
        o.neden = f"{o.saglayici} menüsünde hizmet yok"
    return o


async def isaretli_oku(g, url: str, html: str) -> Okuma | None:
    """Sayfadaki izden tanınan yazılımlar. Tanınmazsa None (genel ayrıştırıcı kullanılır)."""
    if _OLGU_IZI in html:
        try:
            return _bos_ise(await _olgu_oku(g, url, html))
        except Exception as e:  # noqa: BLE001 - nedeni okunamayanlar listesine yazılır
            return _okunamadi("OLGU", e)
    if _kent_izi(html):
        try:
            return _bos_ise(await _kent_oku(g, url, html))
        except Exception as e:  # noqa: BLE001
            return _okunamadi("Kent Yazılım", e)
    if (m := _GEBZE_JSON.search(html)) and sunucu_adi(m[1]) == sunucu_adi(url):
        try:
            return _bos_ise(Okuma(gebze_hizmetleri(await g.json_getir(m[1])), "Gebze Belediyesi"))
        except Exception as e:  # noqa: BLE001
            return _okunamadi("Gebze Belediyesi", e)
    return None


async def yoklayarak_oku(g, url: str, html: str) -> Okuma | None:
    """Genel ayrıştırıcı hiçbir hizmet bulamadığında: sayfası boş tek sayfa uygulaması olan portallarda
    Sampaş ve Belsoft menü API'leri denenir. API yoksa ya da yanıt o yazılımınki değilse None."""
    if "/_next/static/" in html:
        try:
            return _bos_ise(await _belsoft_oku(g, url))
        except BicimHatasi:
            return None
    if js_ile_mi(html):
        try:
            return _bos_ise(await _sampas_oku(g, url))
        except Exception:  # noqa: BLE001 - Sampaş değil
            return None
    return None
