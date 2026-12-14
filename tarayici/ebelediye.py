"""Belediyelerin e-Belediye portallarını tarar: portalı bul -> hizmetleri oku -> karşılaştır -> kaydet.

Belediye listesi: e-Devlet'teki belediyeler (aynı kısa ad / slug ile; sitede iki kaynak arasında geçiş yapılabilir)
+ e-Devlet'te olmayan il ve ilçe belediyeleri (tarayici/ilceler.json) + ebelediye_adresleri.json'a elle eklenenler.

Portal adresi şu sırayla aranır (ilk hizmet okunabilen kullanılır):
  1. tarayici/ebelediye_adresleri.json  (elle girilen adres; null verilirse belediye atlanır)
  2. önceki taramada bulunan adres
  3. e-Devlet'teki "e-Belediye" hizmet sayfasının yönlendirdiği adres
  4. belediyenin sitesindeki "e-Belediye" linki (site: elle girilen > e-Devlet'te yazan > <ad>.bel.tr tahmini)
  5. alt alan adı adayları: sitedeki alt alan adı linkleri ve yaygın önekler (ebelediye., e-islem., online. ...)
  6. sertifika kayıtlarındaki (crt.sh) tüm alt alan adları
  5 ve 6'da adres biçimine değil sayfanın içeriğine bakılır (ea.portal_puani): başlıkta "e-Belediye" ya da
  "Online İşlemler", borç/beyan/tahakkuk gibi temel hizmetler, portal yazılımı izi, T.C. kimlik no ile giriş.

Elle girilmeyen her adres doğrulanır: portala benzemeli, alan adı belediyenin olmalı, aynı adlı başka ilde belediye
varsa il adı geçmeli. Aynı portal iki belediyede bulunursa hiçbirine yazılmaz.

Çalıştırma:  python -m tarayici.ebelediye [--il bursa]
"""

import argparse
import asyncio
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

import httpx

from . import ebelediye_ayristir as ea
from . import fark, turler
from .calistir import KULLANICI_AJANI, _ozet_yazdir
from .metin import sadelestir

ELLE_ADRESLER = Path(__file__).parent / "ebelediye_adresleri.json"
SITELER = Path(__file__).parent / "belediye_siteleri.json"   # e-Devlet'te sitesi yazmayanlar (Wikidata)


def _ek_siteler() -> dict[str, str]:
    return {s: u for s, u in _oku(SITELER, {}).items() if not s.startswith("_") and u}
SAKLANACAK_TARAMA = 365
EBELEDIYE_HIZMETLERI = ("e-belediye", "e-belediye-hizmetleri", "e-belediye-islemleri")


@dataclass
class PortalSonucu:
    portal: str | None = None          # hizmetleri okunan (ya da okunamayan) portal adresi
    kaynak: str | None = None          # adresin nasıl bulunduğu: elle, onceki, e-devlet, web-sitesi, tahmin,
                                       # sertifika, e-devlet-hizmeti (yalnız e-Devlet üzerinden)
    hizmetler: list = field(default_factory=list)
    saglayici: str | None = None
    neden: str | None = None           # hizmet okunamadıysa nedeni


class Getirici:
    """Farklı sunuculardaki sayfaları indirir. Belediye siteleri yavaş/kararsız olabildiği için kısa zaman aşımı,
    az tekrar; https başarısız olursa http denenir (bazı belediye sitelerinin sertifikası eksik/hatalıdır)."""

    def __init__(self, es_zamanli: int, transport: httpx.AsyncBaseTransport | None = None):
        self.sinir = asyncio.Semaphore(es_zamanli)
        self.http = httpx.AsyncClient(
            timeout=httpx.Timeout(20, connect=8), follow_redirects=True, transport=transport,
            headers={"User-Agent": KULLANICI_AJANI, "Accept-Language": "tr-TR,tr;q=0.9",
                     "Accept": "text/html,application/xhtml+xml"},
        )

    async def getir(self, url: str) -> tuple[str, str]:
        """(son adres, html). Hata olursa istisna fırlatır."""
        denenecek = [url]
        if url.startswith("https://"):
            denenecek.append("http://" + url[len("https://"):])
        son_hata: Exception | None = None
        for u in denenecek:
            for deneme in range(2):
                async with self.sinir:
                    try:
                        y = await self.http.get(u)
                        y.raise_for_status()
                        tur = y.headers.get("content-type", "text/html")
                        if "html" not in tur and "text" not in tur:
                            raise ValueError(f"HTML değil ({tur.split(';')[0]})")
                        return str(y.url), y.text
                    except httpx.HTTPStatusError as e:
                        son_hata = e
                        if e.response.status_code < 500:
                            break
                    except (httpx.TransportError, ValueError) as e:
                        son_hata = e
                        if isinstance(e, (httpx.ConnectError, ValueError)):
                            break  # alan adı yok / bağlantı reddedildi: tekrar denemenin anlamı yok
                await asyncio.sleep(1 + deneme)
        raise RuntimeError(f"{url}: {son_hata.__class__.__name__}: {son_hata}")

    async def kapat(self):
        await self.http.aclose()


class AltAlanBulucu:
    """Bir alan adının alt alan adlarını sertifika kayıtlarından (crt.sh, herkese açık Certificate Transparency
    günlükleri) bulur. Portal adresi her belediyede farklı olduğu için ('e-islem.', 'vatandas.', 'ebelediyev2.')
    önek tahmini yetmez; sertifika alınmış her alt alan adı burada görünür.

    Yanıtlar önbellek dosyasında ÖNBELLEK_GUN gün tutulur; bir taramada en fazla `sinir` yeni sorgu yapılır
    (crt.sh yavaştır ve yükü azaltmak gerekir). Sorgulanamayan alan adı sonraki taramada denenir."""

    ONBELLEK_GUN = 30

    def __init__(self, g: "Getirici", onbellek: dict, sinir: int, zaman: str):
        self.g, self.onbellek, self.sinir, self.zaman = g, onbellek, sinir, zaman
        self.sorgu_sayisi = 0
        self.kilit = asyncio.Semaphore(2)

    def _taze(self, alan: str) -> bool:
        k = self.onbellek.get(alan)
        if not k:
            return False
        try:
            yas = datetime.fromisoformat(self.zaman) - datetime.fromisoformat(k["tarih"])
        except (KeyError, ValueError):
            return False
        return yas.days < self.ONBELLEK_GUN

    async def __call__(self, alan: str) -> list[str]:
        if self._taze(alan):
            return self.onbellek[alan]["alt_alanlar"]
        if self.sorgu_sayisi >= self.sinir:
            return []
        self.sorgu_sayisi += 1
        async with self.kilit:
            try:
                y = await self.g.http.get("https://crt.sh/", params={"q": f"%.{alan}", "output": "json"},
                                          timeout=httpx.Timeout(60, connect=10))
                y.raise_for_status()
                hostlar = ea.crt_alt_alanlari(y.json(), alan)
            except Exception:  # noqa: BLE001 - crt.sh sık sık yanıt vermez; bir sonraki taramada denenir
                return []
        self.onbellek[alan] = {"tarih": self.zaman, "alt_alanlar": hostlar}
        return hostlar


async def _portali_oku(g: Getirici, url: str, onceden: tuple[str, str] | None = None) -> tuple[PortalSonucu, str]:
    """Portalı ve alt sayfalarını okur. (sonuç, ana sayfanın html'i) döner. onceden: zaten indirilmiş ana sayfa."""
    son_url, html = onceden or await g.getir(url)
    bulunan = {h.anahtar: h for h in ea.hizmetler(html, son_url)}
    for alt in ea.alt_sayfalar(html, son_url):
        try:
            alt_url, alt_html = await g.getir(alt)
        except Exception:  # noqa: BLE001 - alt sayfa okunamazsa ana sayfadakilerle yetinilir
            continue
        for h in ea.hizmetler(alt_html, alt_url):
            bulunan.setdefault(h.anahtar, h)
    neden = None
    if not bulunan:
        neden = ("portal JavaScript ile çalışıyor; hizmet listesi sayfada yok" if ea.js_ile_mi(html)
                 else "portalda hizmet listesi bulunamadı (giriş gerekiyor olabilir)")
    return PortalSonucu(son_url, None, sorted(bulunan.values(), key=lambda h: h.anahtar),
                        ea.saglayici(html, son_url), neden), html


@lru_cache
def _ilce_illeri() -> dict[str, frozenset[str]]:
    """İlçe adı -> bu adda ilçesi olan iller ('yenisehir' -> {'bursa', 'mersin', 'diyarbakir'})."""
    veri = json.loads((Path(turler.__file__).parent / "ilceler.json").read_text("utf-8"))
    sonuc: dict[str, set[str]] = {}
    for il, liste in veri["iller"].items():
        for ilce in liste:
            sonuc.setdefault(sadelestir(ilce), set()).add(sadelestir(il))
    return {a: frozenset(i) for a, i in sonuc.items()}


def _ayni_adli_var_mi(ad: str, il: str) -> bool:
    """Bu adda başka ilde de belediye olabilir mi? Başka bir ilde aynı adlı ilçe ya da il varsa evet
    (Kepez: Antalya'da ilçe, Çanakkale'de belde; Hacılar, Yenişehir, Gölbaşı...)."""
    cekirdek, il_s = ea.ad_cekirdegi(ad, il), sadelestir(il)
    baska_ilde_ilce = bool(_ilce_illeri().get(cekirdek, frozenset()) - {il_s})
    baska_il = cekirdek != il_s and cekirdek in {sadelestir(i) for i in _il_adlari()}
    return baska_ilde_ilce or baska_il


@lru_cache
def _il_adlari() -> tuple[str, ...]:
    return tuple(json.loads((Path(turler.__file__).parent / "ilceler.json").read_text("utf-8"))["iller"])


def edevlet_girisi_mi(url: str, html: str) -> bool:
    """e-Devlet sayfası kimlik doğrulama (giriş) sayfasına mı yönlendi?"""
    yol = urlsplit(url).path.lower()
    return ("turkiye.gov.tr" in (urlsplit(url).hostname or "") and ("giris" in yol or "/login" in yol)) or (
        "turkiye.gov.tr" in (urlsplit(url).hostname or "") and "kimlik doğrulama" in html.lower()[:20000]
        and "e-devlet şifresi" in html.lower())


def _elle_kayit(deger) -> dict:
    """ebelediye_adresleri.json değeri: "https://..." | null | {"portal": ..., "site": ..., "ad": ..., "il": ...}."""
    if isinstance(deger, dict):
        return deger
    return {"portal": deger}


async def portal_bul(g: Getirici, slug: str, kayit: dict, elle: dict, onceki: str | None,
                     alt_alan_bul: AltAlanBulucu | None = None) -> PortalSonucu:
    """Belediyenin portalını bulur, gerçekten bu belediyeye ait olduğunu doğrular ve hizmetlerini okur.

    Elle girilmeyen her aday adres için:
      - adres bir portala benzemeli (ayrı alan adı ya da '/e-belediye' gibi bir yol; haber sayfası değil),
      - alan adı belediyenin olmalı (sitesiyle aynı alan adı ya da alan adında belediyenin adı),
      - aynı adda başka ilde de belediye varsa (Kepez, Hacılar) portalda ya da sitede il adı geçmeli.

    Portal adresi her belediyede farklı olabildiği için adres biçimine değil içeriğe de bakılır: sitedeki alt alan
    adı linkleri, yaygın önekler ve sertifika kayıtlarındaki alt alan adları içerik puanına (ea.portal_puani) göre
    sıralanıp denenir.
    """
    ad, il = kayit["ad"], kayit["il"]
    ayni_adli = _ayni_adli_var_mi(ad, il)
    ek = _elle_kayit(elle[slug]) if slug in elle else {}
    denenen: set[str] = set()
    ilk_okunamayan: PortalSonucu | None = None
    hatalar: list[str] = []
    reddedilen: list[str] = []

    if "portal" in ek and not ek["portal"]:
        return PortalSonucu(neden="elle devre dışı bırakıldı (ebelediye_adresleri.json)")

    async def sayfa(url: str) -> tuple[str, str] | None:
        try:
            return await g.getir(url)
        except Exception as e:  # noqa: BLE001
            hatalar.append(str(e))
            return None

    # Belediyenin resmi sitesi: elle girilen > e-Devlet'te yazan > alan adı tahmini (sayfada belediyenin adı ve
    # gerekiyorsa il adı geçmeli; yoksa 'kepez.bel.tr' Çanakkale'nin Kepez'i için de kabul edilirdi).
    site = ek.get("site") or kayit.get("web")
    site_guvenilir = bool(site)
    site_sayfa = await sayfa(site) if site else None
    if not site:
        for alan in ea.alan_adi_tahminleri(slug, il, kayit.get("tur", ""), genis=True):
            s = await sayfa(f"https://www.{alan}")
            if s and ea.belediye_sayfasi_mi(s[1], ad, il, ayni_adli, s[0]):
                site, site_sayfa, site_guvenilir = s[0], s, True
                break

    async def dene(url: str | None, kaynak: str, dogrula: bool = True, sekil: bool = True,
                   onceden: tuple[str, str] | None = None) -> PortalSonucu | None:
        """sekil=False: adres biçimi denetlenmez (içerik puanıyla portal olduğu zaten anlaşılmış adaylar)."""
        nonlocal ilk_okunamayan
        if not url or url.rstrip("/") in denenen:
            return None
        denenen.add(url.rstrip("/"))
        if dogrula and sekil and not ea.portal_adresi_mi(url):
            reddedilen.append(f"{url}: portal adresine benzemiyor")
            return None
        try:
            s, html = await _portali_oku(g, url, onceden)
        except Exception as e:  # noqa: BLE001
            hatalar.append(str(e))
            return None
        if dogrula:
            # Yönlendirmeden sonraki adres de denetlenir (ör. başka kurumun sitesine gidiyorsa).
            if not ea.alan_adi_belediyenin_mi(s.portal, ad, il, site if site_guvenilir else None):
                reddedilen.append(f"{s.portal}: alan adı bu belediyenin değil")
                return None
            ayni_alan = site_guvenilir and ea.kayitli_alan(ea._host(s.portal)) == ea.kayitli_alan(ea._host(site))
            if ayni_adli and not ayni_alan and not ea.il_adi_geciyor_mu(html, s.portal, il):
                reddedilen.append(f"{s.portal}: aynı adlı başka belediyenin portalı olabilir ({il} adı geçmiyor)")
                return None
        s.kaynak = kaynak
        if s.hizmetler:
            return s
        ilk_okunamayan = ilk_okunamayan or s
        return None

    if ek.get("portal"):
        return await dene(ek["portal"], "elle", dogrula=False) or ilk_okunamayan or PortalSonucu(
            ek["portal"], "elle", neden=hatalar[-1] if hatalar else "okunamadı")

    if s := await dene(onceki, "onceki"):
        return s

    # e-Devlet'teki "e-Belediye" hizmeti kurumun portalına yönlendirir. Çoğu kimlik doğrulama (e-Devlet girişi)
    # istediği için giriş sayfasına düşer; o zaman portal adresi buradan okunamaz, sonraki yollar denenir.
    for anahtar in EBELEDIYE_HIZMETLERI:
        h = kayit.get("hizmetler", {}).get(anahtar)
        if h and (yon := await sayfa(h["url"])) and not edevlet_girisi_mi(yon[0], yon[1]):
            if s := await dene(ea.portal_linki(yon[1], yon[0], her_dis_link=True), "e-devlet"):
                return s

    # Belediye sitesinin ana sayfası ve "Online İşlemler", "e-Hizmetler" gibi menü sayfaları.
    site_sayfalari = [site_sayfa] if site_sayfa else []
    if site_sayfa:
        for u in ea.alt_sayfalar(site_sayfa[1], site_sayfa[0]):
            if ea._host(u) == ea._host(site_sayfa[0]) and (p := await sayfa(u)):
                site_sayfalari.append(p)
    # Sitenin içindeki e-Belediye sayfası ('/sayfalar/e-belediye-islemleri') çoğu zaman yalnız bir bilgi sayfasıdır
    # ve asıl portala (ör. 'tahsilat.x.bel.tr') link verir: bu ara sayfalardaki linkler de bir adım izlenir.
    ara_sayfalar: list[tuple[str, str]] = []
    for son, html in site_sayfalari:
        for link in ea.portal_linkleri(html, son)[:3]:
            onceden = None
            if ea._host(link) == ea._host(son) and link.rstrip("/") not in denenen and ea.portal_adresi_mi(link):
                if onceden := await sayfa(link):
                    ara_sayfalar.append(onceden)
            if s := await dene(link, "web-sitesi", onceden=onceden):
                return s
    for son, html in ara_sayfalar:
        for link in ea.portal_linkleri(html, son, her_dis_link=True)[:4]:
            if ea._host(link) != ea._host(son) and (s := await dene(link, "web-sitesi")):
                return s
    site_sayfalari += ara_sayfalar

    site_alan = ea.kayitli_alan(ea._host(site)) if site and site_guvenilir else None

    async def adaylari_dene(adaylar: dict[str, str]) -> PortalSonucu | None:
        """Aday adresleri indirir, içerik puanına göre sıralar, en yüksek puanlılardan hizmetleri okur."""
        adaylar = {u: k for u, k in adaylar.items() if u.rstrip("/") not in denenen}

        async def indir(u: str):
            try:
                return await g.getir(u)
            except Exception:  # noqa: BLE001 - olmayan alt alan adları beklenir, hata sayılmaz
                return None
        indirilen = await asyncio.gather(*(indir(u) for u in adaylar))
        puanli = []
        for kaynak, r in zip(adaylar.values(), indirilen, strict=True):
            if not r:
                continue
            son, html = r
            # Sitenin (doğrulanmış) alan adı dışındaki adaylarda sayfada belediyenin adı geçmeli.
            kendi_alani = site_alan and ea.kayitli_alan(ea._host(son)) == site_alan
            if not kendi_alani and not ea.belediye_sayfasi_mi(html, ad, il, ayni_adli, son):
                continue
            puan = ea.portal_puani(html, son)
            if puan >= ea.PORTAL_ESIGI or (puan >= 3 and ea.js_ile_mi(html)):
                puanli.append((-puan, len(puanli), son, kaynak, html))
        for _, _, son, kaynak, html in sorted(puanli)[:4]:
            if s := await dene(son, kaynak, sekil=False, onceden=(son, html)):
                return s
        return None

    # Alt alan adı adayları: sitedeki linkler ve yaygın önekler (ebelediye., e-islem., online. ...).
    adaylar: dict[str, str] = {}
    if site_alan:
        for son, html in site_sayfalari:
            for u in ea.alt_alan_linkleri(html, son):
                adaylar.setdefault(u, "web-sitesi")
    alanlar = ([site_alan] if site_alan else []) + ea.alan_adi_tahminleri(slug, il, kayit.get("tur", ""))
    for alan in dict.fromkeys(alanlar):
        for onek in ea.PORTAL_ONEKLERI:
            adaylar.setdefault(f"https://{onek}.{alan}/", "tahmin")
    if s := await adaylari_dene(adaylar):
        return s

    # Son çare: sertifika kayıtlarındaki tüm alt alan adları (yalnız doğrulanmış site alan adı için).
    if site_alan and alt_alan_bul:
        if s := await adaylari_dene({f"https://{h}/": "sertifika" for h in await alt_alan_bul(site_alan)}):
            return s

    if ilk_okunamayan:
        return ilk_okunamayan
    # Ayrı portalı olmayan belediyelerin çoğu e-Belediye hizmetini yalnız e-Devlet üzerinden verir (giriş gerekir):
    # bu durumda e-Belediye sayfası olarak e-Devlet'teki hizmet sayfası yazılır.
    for anahtar in EBELEDIYE_HIZMETLERI:
        if h := kayit.get("hizmetler", {}).get(anahtar):
            return PortalSonucu(h["url"], "e-devlet-hizmeti", neden="ayrı portal bulunamadı; e-Belediye hizmeti "
                                "e-Devlet üzerinden veriliyor (giriş gerekir)")
    if reddedilen:
        return PortalSonucu(neden="bulunan adres(ler) bu belediyeye ait görünmüyor: " + "; ".join(reddedilen[:3]))
    return PortalSonucu(neden="e-Belediye portalı bulunamadı")


def _portal_anahtari(url: str) -> str:
    p = urlsplit(url)
    return f"{(p.hostname or '').removeprefix('www.')}{p.path.rstrip('/')}".lower()


def belediye_listesi(edevlet: dict, elle: dict) -> dict:
    """Taranacak belediyeler: e-Devlet'teki belediyeler + e-Devlet'te olmayan il/ilçe belediyeleri + elle eklenenler.

    e-Devlet'te sayfası olmayan (ya da e-Belediye hizmeti olmayan) belediyelerin de kendi portalı olabilir
    (ör. Diyarbakır Yenişehir). İl ve ilçe listesi tarayici/ilceler.json'dan gelir; belde belediyelerinin resmi
    listesi olmadığı için e-Devlet'te olmayan bir belde ebelediye_adresleri.json'a ad ve il ile eklenebilir.
    """
    liste = {s: dict(k) for s, k in edevlet.items()}
    bilinen = {(sadelestir(k["il"]), ea.ad_cekirdegi(k["ad"], k["il"])) for k in liste.values()}
    veri = json.loads((Path(turler.__file__).parent / "ilceler.json").read_text("utf-8"))
    buyuksehirler = set(veri["buyuksehirler"])
    for il, ilceler in veri["iller"].items():
        il_s = sadelestir(il)
        if il in buyuksehirler:
            adaylar = [(f"{il} Büyükşehir Belediyesi", turler.BUYUKSEHIR, f"{il_s}-buyuksehir-belediyesi")]
        else:
            adaylar = [(f"{il} Belediyesi", turler.IL, f"{il_s}-belediyesi")]
        for ilce in ilceler:
            if sadelestir(ilce) == "merkez":
                continue  # büyükşehir olmayan ilde merkez ilçenin belediyesi il belediyesidir
            c = sadelestir(ilce)
            ayni = len(_ilce_illeri().get(c, ())) > 1 or (c in {sadelestir(i) for i in veri["iller"]} and c != il_s)
            slug = f"{il_s}-{c}-belediyesi" if ayni else f"{c}-belediyesi"
            adaylar.append((f"{ilce} Belediyesi", turler.ILCE, slug.replace(" ", "-")))
        for ad, tur, slug in adaylar:
            slug = slug.replace(" ", "-")
            c = ea.ad_cekirdegi(ad, il)
            # e-Devlet bazı ilçeleri ön ekle yazar: 'Karadeniz Ereğli' = Zonguldak'ın Ereğli ilçesi.
            if (il_s, c) in bilinen or slug in liste or any(i == il_s and b.endswith(" " + c) for i, b in bilinen):
                continue
            liste[slug] = {"ad": ad, "il": il, "tur": tur, "hizmetler": {}}
    for slug, site in _ek_siteler().items():
        if slug in liste and not liste[slug].get("web"):
            liste[slug]["web"] = site
    for slug, deger in elle.items():
        k = _elle_kayit(deger)
        if slug not in liste and k.get("ad") and k.get("il"):
            liste[slug] = {"ad": k["ad"], "il": k["il"], "tur": k.get("tur") or turler.tur_belirle(k["il"], k["ad"]),
                           "hizmetler": {}}
    return liste


async def tara(belediyeler: dict, elle: dict, onceki_durum: dict, es_zamanli: int,
               zaman: str, transport=None, il_tamami: bool = True, alt_alan_onbellegi: dict | None = None,
               sertifika_sinir: int = 0) -> tuple[fark.TaramaSonucu, list[dict]]:
    """alt_alan_onbellegi: crt.sh yanıtları (yerinde güncellenir); sertifika_sinir: bu taramadaki yeni sorgu sınırı."""
    g = Getirici(es_zamanli, transport)
    bulucu = AltAlanBulucu(g, alt_alan_onbellegi if alt_alan_onbellegi is not None else {}, sertifika_sinir, zaman)
    onceki = onceki_durum.get("belediyeler", {})
    try:
        async def bir(slug: str, kayit: dict):
            try:
                p = await portal_bul(g, slug, kayit, elle, onceki.get(slug, {}).get("url"), bulucu)
            except Exception as e:  # noqa: BLE001 - beklenmedik hata tek belediyeyi etkilemeli
                p = PortalSonucu(neden=f"beklenmedik hata: {e}")
            return slug, kayit, p
        sonuclar = await asyncio.gather(*(bir(s, k) for s, k in belediyeler.items()))
    finally:
        await g.kapat()

    # Aynı portal birden çok belediyede bulunduysa (ör. iki ildeki Kepez ya da Hacılar) hangisinin olduğu
    # bilinemez: otomatik bulunanların hiçbirine yazılmaz, elle doğrulanması için okunamayanlara yazılır.
    # Portal elle bir belediyeye verildiyse, onu otomatik bulan diğer belediyelere yazılmaz.
    sahipler: dict[str, list[str]] = {}
    for slug, _k, p in sonuclar:
        if p.hizmetler:
            sahipler.setdefault(_portal_anahtari(p.portal), []).append(slug)
    for slug, _k, p in sonuclar:
        diger = [x for x in sahipler.get(_portal_anahtari(p.portal or ""), []) if x != slug] if p.hizmetler else []
        if diger and p.kaynak != "elle":
            p.hizmetler = []
            p.neden = (f"aynı portal başka belediyede de bulundu ({', '.join(diger)}); hangisinin olduğu "
                       "ebelediye_adresleri.json'a elle yazılmalı")

    bel_sonuclari, okunamayanlar = [], []
    for slug, k, p in sonuclar:
        tur = k.get("tur") or turler.tur_belirle(k["il"], k["ad"])
        if p.hizmetler:
            ek = {"kaynak": p.kaynak, "saglayici": p.saglayici, "edevlet": k.get("url")}
            bel_sonuclari.append(fark.BelediyeSonucu(slug, k["ad"], k["il"], tur, p.portal, p.hizmetler,
                                                     ek={a: d for a, d in ek.items() if d}))
        else:
            # Okunamayan belediye: daha önce okunduysa fark.uygula önceki durumu korur ve hata yazar.
            bel_sonuclari.append(fark.BelediyeSonucu(slug, k["ad"], k["il"], tur, p.portal or "", None, p.neden))
            okunamayanlar.append({"belediye": slug, "ad": k["ad"], "il": k["il"], "tur": tur,
                                  "portal": p.portal, "kaynak": p.kaynak if p.portal else None,
                                  "saglayici": p.saglayici, "neden": p.neden})
    # Yalnız birkaç belediye tarandıysa listede olmayanlar "çıkarıldı" sayılmasın.
    iller = {k["il"] for k in belediyeler.values()} if il_tamami else set()
    return fark.TaramaSonucu(zaman, iller, bel_sonuclari), okunamayanlar


def _oku(yol: Path, varsayilan):
    return json.loads(yol.read_text("utf-8")) if yol.exists() else varsayilan


def _yaz(yol: Path, veri):
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", "utf-8")


def portal_listesi(durum: dict, okunamayanlar: list[dict], siteler: dict | None = None) -> list[dict]:
    """Taranan bütün belediyeler ve e-Belediye sayfaları (bulunamayanlar dahil), il ve ada göre sıralı.

    durum: 'hizmetler okundu' (hizmet listesi okunan portal), 'portal okunamadı' (portal bulundu, hizmetleri
    okunamadı: JavaScript, giriş gerekli...), 'e-Devlet üzerinden' (ayrı portal yok, e-Devlet'teki e-Belediye
    hizmeti), 'bulunamadı'. siteler: belediye -> resmi internet sitesi (e-Devlet'te yazan adres)."""
    siteler = siteler or {}
    liste = []
    for slug, b in durum.get("belediyeler", {}).items():
        liste.append({"belediye": slug, "ad": b["ad"], "il": b["il"], "tur": b.get("tur"), "e_belediye": b.get("url"),
                      "kaynak": b.get("kaynak"), "durum": "hizmetler okundu", "hizmet_sayisi": len(b["hizmetler"]),
                      "saglayici": b.get("saglayici"), "not": None})
    okunan = {x["belediye"] for x in liste}
    for o in okunamayanlar:
        if o["belediye"] in okunan:
            continue
        if not o["portal"]:
            d = "bulunamadı"
        elif o.get("kaynak") == "e-devlet-hizmeti":
            d = "e-Devlet üzerinden"
        else:
            d = "portal okunamadı"
        liste.append({"belediye": o["belediye"], "ad": o["ad"], "il": o["il"], "tur": o.get("tur"),
                      "e_belediye": o["portal"], "kaynak": o.get("kaynak"), "durum": d, "hizmet_sayisi": 0,
                      "saglayici": o.get("saglayici"), "not": o.get("neden")})
    for x in liste:
        x["site"] = siteler.get(x["belediye"])
    return sorted(liste, key=lambda x: (sadelestir(x["il"]), x["tur"] not in (turler.BUYUKSEHIR, turler.IL),
                                        sadelestir(x["ad"])))


def _csv_yaz(yol: Path, liste: list[dict]):
    """Excel'de doğrudan açılabilsin diye UTF-8 BOM ve ';' ayırıcıyla."""
    import csv
    import io
    alanlar = ["il", "ad", "tur", "site", "e_belediye", "durum", "kaynak", "hizmet_sayisi", "saglayici", "not", "belediye"]
    tampon = io.StringIO()
    w = csv.DictWriter(tampon, fieldnames=alanlar, delimiter=";", extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(liste)
    yol.write_text("\ufeff" + tampon.getvalue(), "utf-8")


def listeyi_yaz(veri_dizini: Path, edevlet_durumu: Path | None = None) -> list[dict]:
    """portallar.json / portallar.csv: durum.json ve okunamayanlar.json'dan bütün belediyelerin e-Belediye sayfaları.
    edevlet_durumu: belediyelerin internet sitesi adresleri (`web`) buradan alınır."""
    edevlet = _oku(edevlet_durumu, {}).get("belediyeler", {}) if edevlet_durumu else {}
    siteler = _ek_siteler() | {s: b["web"] for s, b in edevlet.items() if b.get("web")}
    elle = _oku(ELLE_ADRESLER, {})
    siteler |= {s: d["site"] for s, d in elle.items() if isinstance(d, dict) and d.get("site")}
    liste = portal_listesi(_oku(veri_dizini / "durum.json", {}), _oku(veri_dizini / "okunamayanlar.json", []), siteler)
    _yaz(veri_dizini / "portallar.json", liste)
    _csv_yaz(veri_dizini / "portallar.csv", liste)
    return liste


def kaydet(veri_dizini: Path, sonuc: fark.TaramaSonucu, okunamayanlar: list[dict], baslangic: str) -> dict:
    veri_dizini.mkdir(parents=True, exist_ok=True)
    durum = _oku(veri_dizini / "durum.json", {})
    ilk = not durum.get("belediyeler")
    yeni_durum, olaylar, hatalar = fark.uygula(durum, sonuc, ea.AYRISTIRICI_SURUMU)
    # Portalı hiç bulunamayan belediye her taramada "okunamadı" sayılmasın: hata yalnız daha önce okunmuş
    # (durumu korunan) belediyeler içindir. Diğerleri okunamayanlar.json'da listelenir.
    hatalar = [h for h in hatalar if h["belediye"] in yeni_durum["belediyeler"]]
    tum_olaylar = olaylar + _oku(veri_dizini / "olaylar.json", [])
    ozet = {
        "baslangic": baslangic,
        "bitis": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "ilk_tarama": ilk,
        "il_sayisi": len(sonuc.taranan_iller),
        "belediye_sayisi": len(yeni_durum["belediyeler"]),
        "hizmet_sayisi": sum(len(b["hizmetler"]) for b in yeni_durum["belediyeler"].values()),
        "olay_sayisi": len(olaylar),
        "hata_sayisi": len(hatalar),
        "hatalar": hatalar[:200],
        "taranan_belediye_sayisi": len(sonuc.belediyeler),
        "portalsiz_sayisi": sum(1 for o in okunamayanlar if not o["portal"]),
        "okunamayan_portal_sayisi": sum(1 for o in okunamayanlar if o["portal"]),
    }
    _yaz(veri_dizini / "durum.json", yeni_durum)
    _yaz(veri_dizini / "olaylar.json", tum_olaylar)
    _yaz(veri_dizini / "taramalar.json", ([ozet] + _oku(veri_dizini / "taramalar.json", []))[:SAKLANACAK_TARAMA])
    _yaz(veri_dizini / "okunamayanlar.json", sorted(okunamayanlar, key=lambda o: (sadelestir(o["il"]), sadelestir(o["ad"]))))
    return {**ozet, "olaylar": olaylar}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tarayici.ebelediye",
                                description="Belediyelerin e-Belediye portallarındaki hizmetleri tarar.")
    p.add_argument("--veri-dizini", type=Path, default=Path("docs/veri/ebelediye"))
    p.add_argument("--belediye-listesi", type=Path, default=Path("docs/veri/durum.json"),
                   help="Belediye listesinin alınacağı e-Devlet tarama durumu")
    p.add_argument("--elle-adresler", type=Path, default=ELLE_ADRESLER)
    p.add_argument("--il", action="append", help="Sadece bu il(ler)i tara, örn. --il bursa")
    p.add_argument("--belediye", action="append", help="Sadece bu belediyeyi tara, örn. --belediye yildirim-belediyesi")
    p.add_argument("--es-zamanli", type=int, default=12, help="Aynı anda taranan belediye sayısı")
    p.add_argument("--sertifika-sinir", type=int, default=150,
                   help="Bu taramada crt.sh'ten sorgulanacak en fazla alan adı (0: sorgulama). Yanıtlar "
                        "alt_alanlar.json'da 30 gün saklanır.")
    p.add_argument("--olay-dosyasi", type=Path, help="Bu taramada bulunan değişiklikleri bu dosyaya yaz")
    p.add_argument("--sadece-liste", action="store_true",
                   help="Tarama yapma; mevcut veriden portallar.json / portallar.csv listesini yeniden üret")
    a = p.parse_args(argv)
    if a.sadece_liste:
        liste = listeyi_yaz(a.veri_dizini, a.belediye_listesi)
        print(f"{len(liste)} belediye listelendi; e-Belediye sayfası olan: {sum(1 for x in liste if x['e_belediye'])}")
        return 0

    edevlet = _oku(a.belediye_listesi, {}).get("belediyeler", {})
    if not edevlet:
        print(f"Belediye listesi yok ({a.belediye_listesi}); önce e-Devlet taraması yapılmalı.", file=sys.stderr)
        return 1
    elle = {s: u for s, u in _oku(a.elle_adresler, {}).items() if not s.startswith("_")}
    liste = belediye_listesi(edevlet, elle)
    if a.il:
        istenen = {sadelestir(i).replace(" ", "-") for i in a.il}
        liste = {s: k for s, k in liste.items() if sadelestir(k["il"]).replace(" ", "-") in istenen}
    if a.belediye:
        liste = {s: k for s, k in liste.items() if s in set(a.belediye)}
    durum = _oku(a.veri_dizini / "durum.json", {})
    if durum.get("belediyeler") and durum.get("ayristirici_surumu") != ea.AYRISTIRICI_SURUMU:
        # Portal bulma/okuma kuralları değişti: önceki sürümün (yanlış olabilecek) portal adresleri ve hizmet
        # listeleri taşınmaz; veri yeni kurallarla baştan kurulur (ilk tarama gibi, olay üretilmez).
        print("Ayrıştırıcı sürümü değişti; e-Belediye verisi yeni kurallarla baştan kuruluyor.", file=sys.stderr)
        durum = {}
        for dosya in ("durum.json", "olaylar.json"):
            (a.veri_dizini / dosya).unlink(missing_ok=True)

    baslangic = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    print(f"{len(liste)} belediyenin e-Belediye portalı taranıyor…", file=sys.stderr)
    onbellek_yolu = a.veri_dizini / "alt_alanlar.json"
    alt_alanlar = _oku(onbellek_yolu, {})
    sonuc, okunamayanlar = asyncio.run(tara(liste, elle, durum, a.es_zamanli, baslangic,
                                             il_tamami=not a.belediye, alt_alan_onbellegi=alt_alanlar,
                                             sertifika_sinir=a.sertifika_sinir))
    a.veri_dizini.mkdir(parents=True, exist_ok=True)
    _yaz(onbellek_yolu, dict(sorted(alt_alanlar.items())))

    # Toplu erişim sorununda (ör. yurt dışı IP engeli, ağ kesintisi) veri bozulmasın.
    onceki_okunan = len(durum.get("belediyeler", {}))
    okunan = sum(1 for b in sonuc.belediyeler if b.hizmetler)
    if not a.il and not a.belediye and onceki_okunan >= 20 and okunan < onceki_okunan / 2:
        print(f"Daha önce {onceki_okunan} portal okunurken bu kez {okunan} okunabildi; erişim sorunu olabilir. "
              "Veri değiştirilmedi.", file=sys.stderr)
        return 1

    ozet = kaydet(a.veri_dizini, sonuc, okunamayanlar, baslangic)
    if not a.il and not a.belediye:  # kısmi taramada okunamayanlar listesi eksik olur; tam liste yazılmaz
        listeyi_yaz(a.veri_dizini, a.belediye_listesi)
    _ozet_yazdir({**ozet, "haric_tutulan_belde_sayisi": 0})
    print(f"- Portalı bulunamayan: {ozet['portalsiz_sayisi']}, portalı olup hizmeti okunamayan: "
          f"{ozet['okunamayan_portal_sayisi']}")
    if a.olay_dosyasi:
        _yaz(a.olay_dosyasi, ozet["olaylar"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
