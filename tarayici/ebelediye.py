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
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

import httpx

from . import ebelediye_ayristir as ea
from . import ebelediye_okuyucular as okuyucular
from . import fark, turler
from . import js_tarayici as jst
from .calistir import KULLANICI_AJANI, ozet_yazdir
from .metin import sadelestir

ELLE_ADRESLER = Path(__file__).parent / "ebelediye_adresleri.json"
DETSIS_DOSYASI = Path(__file__).parent / "detsis_belediyeler.json"
SAKLANACAK_TARAMA = 365
EBELEDIYE_HIZMETLERI = ("e-belediye", "e-belediye-hizmetleri", "e-belediye-islemleri")


@dataclass
class PortalSonucu:
    portal: str | None = None          # hizmetleri okunan (ya da okunamayan) portal adresi
    kaynak: str | None = None          # adresin nasıl bulunduğu: elle, onceki, e-devlet, web-sitesi, tahmin
    hizmetler: list = field(default_factory=list)
    saglayici: str | None = None
    neden: str | None = None           # hizmet okunamadıysa nedeni
    kaldir: bool = False               # önceki kayıt da silinsin (elle devre dışı ya da iki belediyede bulundu)
    js: bool = False                   # hizmetler sayfa tarayıcıda (Chromium) çizilerek okundu


class Getirici:
    """Farklı sunuculardaki sayfaları indirir. Belediye siteleri yavaş/kararsız olabildiği için kısa zaman aşımı,
    az tekrar; https başarısız olursa http denenir (bazı belediye sitelerinin sertifikası eksik/hatalıdır)."""

    def __init__(self, es_zamanli: int, transport: httpx.AsyncBaseTransport | None = None):
        self.sinir = asyncio.Semaphore(es_zamanli)
        self.js: jst.JsGetirici | None = None  # --js ile açılır; JavaScript portalları tarayıcıda çizilir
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

    async def betik_getir(self, url: str) -> str:
        """JavaScript paketi. Bazı sunucular 'Accept: text/html' ile istenen betiğe 406 döndürür."""
        async with self.sinir:
            y = await self.http.get(url, headers={"Accept": "*/*"})
        y.raise_for_status()
        return y.text

    async def json_getir(self, url: str, govde: dict | None = None):
        """JSON yanıt veren portal API'leri için: govde verilirse POST (JSON gövdeli), yoksa GET. Yanıt JSON
        değilse ya da istek başarısızsa istisna fırlatır. Okuyucular yalnız tanıdıkları adreslere istek atar."""
        async with self.sinir:
            if govde is None:
                y = await self.http.get(url, headers={"Accept": "application/json"})
            else:
                y = await self.http.post(url, json=govde, headers={"Accept": "application/json"})
        y.raise_for_status()
        if "json" not in y.headers.get("content-type", ""):
            raise ValueError(f"{url}: JSON değil")
        return y.json()

    async def kapat(self):
        await self.http.aclose()


class AltAlanBulucu:
    """Bir alan adının alt alan adlarını sertifika kayıtlarından (crt.sh, herkese açık Certificate Transparency
    günlükleri) bulur. Portal adresi her belediyede farklı olduğu için ('e-islem.', 'vatandas.', 'ebelediyev2.')
    önek tahmini yetmez; sertifika alınmış her alt alan adı burada görünür.

    Yanıtlar önbellek dosyasında ÖNBELLEK_GUN gün tutulur; bir taramada en fazla `sinir` yeni sorgu yapılır
    (crt.sh yavaştır ve yükü azaltmak gerekir). Sorgulanamayan alan adı sonraki taramada denenir.
    crt.sh askıda kalırsa günlük tarama iş akışının süre sınırını aşmasın diye sorgular toplam `sure_butcesi`
    saniyeyle sınırlıdır; bütçe dolunca yeni sorgu yapılmaz."""

    ONBELLEK_GUN = 30
    SORGU_ZAMAN_ASIMI = 60

    def __init__(self, g: "Getirici", onbellek: dict, sinir: int, zaman: str, sure_butcesi: float = 15 * 60):
        self.g, self.onbellek, self.sinir, self.zaman = g, onbellek, sinir, zaman
        self.sorgu_sayisi = 0
        self.kilit = asyncio.Semaphore(2)
        self.bitis = time.monotonic() + sure_butcesi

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
        if self.sorgu_sayisi >= self.sinir or time.monotonic() >= self.bitis:
            return []
        self.sorgu_sayisi += 1
        async with self.kilit:
            kalan = self.bitis - time.monotonic()
            if kalan < 5:
                return []
            try:
                y = await self.g.http.get("https://crt.sh/", params={"q": f"%.{alan}", "output": "json"},
                                          timeout=httpx.Timeout(min(self.SORGU_ZAMAN_ASIMI, kalan), connect=10))
                y.raise_for_status()
                hostlar = ea.crt_alt_alanlari(y.json(), alan)
            except Exception:  # noqa: BLE001 - crt.sh sık sık yanıt vermez; bir sonraki taramada denenir
                return []
        self.onbellek[alan] = {"tarih": self.zaman, "alt_alanlar": hostlar}
        return hostlar


async def _portali_oku(g: Getirici, url: str, onceden: tuple[str, str] | None = None) -> tuple[PortalSonucu, str]:
    """Portalı ve alt sayfalarını okur. (sonuç, ana sayfanın html'i) döner. onceden: zaten indirilmiş ana sayfa."""
    son_url, html = onceden or await g.getir(url)
    # Yazılımı tanınan portallar (menüsü JavaScript ile çizilenler) kendi menü verisinden okunur.
    if (ozel := await okuyucular.isaretli_oku(g, son_url, html)) is not None:
        return PortalSonucu(son_url, None, ozel.hizmetler, ozel.saglayici, ozel.neden), html
    bulunan = {h.anahtar: h for h in ea.hizmetler(html, son_url)}
    kok = ea.giris_sayfasi_koku(son_url)
    for alt in ([kok] if kok else []) + ea.alt_sayfalar(html, son_url):
        try:
            alt_url, alt_html = await g.getir(alt)
        except Exception:  # noqa: BLE001 - alt sayfa okunamazsa ana sayfadakilerle yetinilir
            continue
        for h in ea.hizmetler(alt_html, alt_url):
            bulunan.setdefault(h.anahtar, h)
    neden = None
    if not bulunan and (ozel := await okuyucular.yoklayarak_oku(g, son_url, html)) is not None:
        return PortalSonucu(son_url, None, ozel.hizmetler, ozel.saglayici, ozel.neden), html
    if not bulunan and ea.js_ile_mi(html) and g.js is not None:
        # Son çare: sayfa Chromium'da çizilir (robots.txt'ye uyularak; bkz. tarayici/js_tarayici.py).
        try:
            js_url, js_html = await g.js.getir(son_url)
        except jst.RobotsEngeli as e:
            return PortalSonucu(son_url, None, [], ea.saglayici(html, son_url),
                                f"portal JavaScript ile çalışıyor; tarayıcıyla taranmadı: {e}"), html
        except Exception:  # noqa: BLE001 - çizilemezse aşağıdaki "JavaScript ile çalışıyor" nedeni yazılır
            pass
        else:
            if js_bulunan := ea.hizmetler(js_html, js_url):
                return PortalSonucu(js_url, None, sorted(ea.tekrarlari_birlestir(js_bulunan), key=lambda h: h.anahtar),
                                    ea.saglayici(js_html, js_url) or ea.saglayici(html, son_url), js=True), js_html
    if not bulunan:
        neden = ("portal JavaScript ile çalışıyor; hizmet listesi sayfada yok" if ea.js_ile_mi(html)
                 else "portalda hizmet listesi bulunamadı (giriş gerekiyor olabilir)")
    # Ana sayfadaki ve alt sayfadaki adları farklı tekrarlar ('Borç Sorgulama' / 'Borç Sorgulama ve Ödeme').
    return PortalSonucu(son_url, None, sorted(ea.tekrarlari_birlestir(list(bulunan.values())), key=lambda h: h.anahtar),
                        ea.saglayici(html, son_url), neden), html


# Menüsü yazılıma özel okuyucuyla okunan portallar: okuyucu portalın kendi menü verisini tanıdıysa sayfa portaldır.
_OKUYUCU_YAZILIMLARI = frozenset({"OLGU", "Kent Yazılım", "Sampaş", "Belsoft"})


def _icerikten_portal_mi(s: PortalSonucu, html: str) -> bool:
    """Adresi portala benzemeyen sayfa içeriğinden portal mı? Aday sıralamasındaki ölçüt (adaylari_dene) ya da
    yazılıma özel okuyucunun menüyü tanıması. Belediyenin haber/galeri sayfası bu ölçütten geçmez."""
    if s.saglayici in _OKUYUCU_YAZILIMLARI and s.hizmetler:
        return True
    puan = ea.portal_puani(html, s.portal)
    return puan >= ea.PORTAL_ESIGI or (puan >= 3 and ea.js_ile_mi(html))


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
    # Sitenin içindeki bir "e-Belediye" sayfası (ör. adiyaman.bel.tr/EBELEDIYE) yalnız ayrı bir portal
    # (ebelediye.adiyaman.bel.tr) bulunamazsa kullanılır: böyle sayfalar çoğu zaman portala link veren bir
    # tanıtım sayfasıdır; hizmet yerine haber ve müdürlük adları okunur.
    yedek: PortalSonucu | None = None
    hatalar: list[str] = []
    reddedilen: list[str] = []

    if "portal" in ek and not ek["portal"]:
        return PortalSonucu(neden="elle devre dışı bırakıldı (ebelediye_adresleri.json)", kaldir=True)

    async def sayfa(url: str) -> tuple[str, str] | None:
        try:
            return await g.getir(url)
        except Exception as e:  # noqa: BLE001
            hatalar.append(str(e))
            return None

    # Belediyenin resmi sitesi: elle girilen > e-Devlet'te yazan > alan adı tahmini (sayfada belediyenin adı ve
    # gerekiyorsa il adı geçmeli; yoksa 'kepez.bel.tr' Çanakkale'nin Kepez'i için de kabul edilirdi).
    # e-Devlet'teki ve DETSİS'teki adres farklıysa (ya da biri açılmıyorsa) ikisi de denenir; açılan ilk adres kullanılır.
    adaylar = list(dict.fromkeys(a for a in (ek.get("site"), kayit.get("web"), kayit.get("detsis_web")) if a))
    site = adaylar[0] if adaylar else None
    site_guvenilir = bool(site)
    site_sayfa = None
    for aday in adaylar:
        if site_sayfa := await sayfa(aday):
            site = aday
            break
    if not site:
        for alan in ea.alan_adi_tahminleri(slug, il, kayit.get("tur", "")):
            s = await sayfa(f"https://www.{alan}")
            if s and ea.belediye_sayfasi_mi(s[1], ad, il, ayni_adli, s[0]):
                site, site_sayfa, site_guvenilir = s[0], s, True
                break

    async def dene(url: str | None, kaynak: str, dogrula: bool = True, sekil: bool = True,
                   onceden: tuple[str, str] | None = None, icerikle: bool = False) -> PortalSonucu | None:
        """sekil=False: adres biçimi denetlenmez (içerik puanıyla portal olduğu zaten anlaşılmış adaylar).
        icerikle=True: adres biçimi tutmazsa sayfa içeriğinden portal olduğu doğrulanır (önceki taramada içerik
        puanıyla bulunmuş, adresi portala benzemeyen portallar: 'interaktif.atakum.bel.tr')."""
        nonlocal ilk_okunamayan
        if not url or url.rstrip("/") in denenen:
            return None
        denenen.add(url.rstrip("/"))
        bicim_tutmadi = dogrula and sekil and not ea.portal_adresi_mi(url)
        if bicim_tutmadi and not icerikle:
            reddedilen.append(f"{url}: portal adresine benzemiyor")
            return None
        try:
            s, html = await _portali_oku(g, url, onceden)
        except Exception as e:  # noqa: BLE001
            hatalar.append(str(e))
            return None
        if bicim_tutmadi and not _icerikten_portal_mi(s, html):
            reddedilen.append(f"{url}: portal adresine benzemiyor")
            return None
        if dogrula:
            # Yönlendirmeden sonraki adres de denetlenir (ör. başka kurumun sitesine gidiyorsa).
            if not ea.alan_adi_belediyenin_mi(s.portal, ad, il, site if site_guvenilir else None):
                reddedilen.append(f"{s.portal}: alan adı bu belediyenin değil")
                return None
            if site_sayfa and not ea.ayri_portal_mi(s.portal) and \
                    _portal_anahtari(s.portal) == _portal_anahtari(site_sayfa[0]):
                reddedilen.append(f"{s.portal}: sitenin ana sayfası")
                return None
            ayni_alan = site_guvenilir and ea.kayitli_alan(ea.sunucu_adi(s.portal)) == ea.kayitli_alan(ea.sunucu_adi(site))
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

    def kabul(s: PortalSonucu | None) -> PortalSonucu | None:
        """Ayrı portal hemen kabul edilir; site içi sayfa yedekte tutulur, arama sürer."""
        nonlocal yedek
        if not s or ea.ayri_portal_mi(s.portal):
            return s
        yedek = yedek or s
        return None

    # Önceki taramada bulunan ayrı portal yeniden araştırılmaz. Önceki adres site içi bir sayfaysa (yalnız ayrı
    # portal bulunamadığı için seçilmişti) yedekte tutulur ve ayrı portal yine aranır: portal o gün geçici olarak
    # açılmadığı için site sayfasına düşen belediye, portal yeniden açılınca ona döner.
    red_sayisi, hata_sayisi, okunamayan_onceden = len(reddedilen), len(hatalar), ilk_okunamayan
    # Önceki adres biçimce portala benzemiyorsa içerikten doğrulanır: içerik puanıyla bulunmuş portal her taramada
    # reddedilip baştan aranmasın (Atakum: adres her gün 'keos.' ile 'interaktif.' arasında gidip geliyordu).
    # Biçimce portala benzemeyen ama içerikten doğrulanan önceki adres de ayrı portaldır: site içi sayfalar her zaman
    # '/e-belediye' gibi bir yol taşır (ea.portal_adresi_mi), içerik puanıyla bulunanlar ayrı alt alan adlarıdır.
    onceki_ayri = bool(onceki) and (ea.ayri_portal_mi(onceki) or not ea.portal_adresi_mi(onceki))
    if s := await dene(onceki, "onceki", icerikle=True):
        if ea.ayri_portal_mi(s.portal) or onceki_ayri:
            return s
        yedek = s
    # Önceki adres artık doğrulamadan geçmiyorsa (kurallar düzeldi; ör. belediyenin genel sitesi portal sanılmıştı)
    # ve yeni portal bulunamazsa eski kayıt korunmaz, silinir: içindeki "hizmetler" haber ve ilan başlıklarıdır.
    # Adres yalnız açılmadıysa (ağ hatası) kayıt korunur.
    onceki_reddedildi = len(reddedilen) > red_sayisi
    # Önceki adres ayrı bir portalsa ve bu taramada okunamadıysa (ağ hatası, sunucu hatası, boş sayfa) site içi
    # sayfaya geçilmez: geçici bir hata yüzünden iyi liste daha kötüsüyle değiştirilir, ertesi gün tersine döner ve
    # her ikisinde de bütün hizmetler sahte "kaldırıldı/eklendi" olayı olur. Başka bir ayrı portal bulunursa ona geçilir.
    onceki_portal_okunamadi = None
    if onceki_ayri and not s and not onceki_reddedildi:
        if ilk_okunamayan is not okunamayan_onceden:
            onceki_portal_okunamadi = ilk_okunamayan
        else:
            neden = f"{onceki}: {hatalar[-1]}" if len(hatalar) > hata_sayisi else "okunamadı"
            onceki_portal_okunamadi = PortalSonucu(onceki, "onceki", neden=f"önceki portal okunamadı: {neden}")

    # e-Devlet'teki "e-Belediye" hizmeti kurumun portalına yönlendirir. Çoğu kimlik doğrulama (e-Devlet girişi)
    # istediği için giriş sayfasına düşer; o zaman portal adresi buradan okunamaz, sonraki yollar denenir.
    for anahtar in EBELEDIYE_HIZMETLERI:
        h = kayit.get("hizmetler", {}).get(anahtar)
        if h and (yon := await sayfa(h["url"])) and not edevlet_girisi_mi(yon[0], yon[1]):
            if s := kabul(await dene(ea.portal_linki(yon[1], yon[0], her_dis_link=True), "e-devlet")):
                return s

    # Belediye sitesinin ana sayfası ve "Online İşlemler", "e-Hizmetler" gibi menü sayfaları.
    site_sayfalari = [site_sayfa] if site_sayfa else []
    if site_sayfa:
        for u in ea.alt_sayfalar(site_sayfa[1], site_sayfa[0]):
            if ea.sunucu_adi(u) == ea.sunucu_adi(site_sayfa[0]) and (p := await sayfa(u)):
                site_sayfalari.append(p)
    for son, html in site_sayfalari:
        for link in ea.portal_linkleri(html, son)[:3]:
            if s := kabul(await dene(link, "web-sitesi")):
                return s

    site_alan = ea.kayitli_alan(ea.sunucu_adi(site)) if site and site_guvenilir else None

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
            kendi_alani = site_alan and ea.kayitli_alan(ea.sunucu_adi(son)) == site_alan
            if not kendi_alani and not ea.belediye_sayfasi_mi(html, ad, il, ayni_adli, son):
                continue
            puan = ea.portal_puani(html, son)
            if puan >= ea.PORTAL_ESIGI or (puan >= 3 and ea.js_ile_mi(html)):
                puanli.append((-puan, len(puanli), son, kaynak, html))
        for _, _, son, kaynak, html in sorted(puanli)[:4]:
            if s := kabul(await dene(son, kaynak, sekil=False, onceden=(son, html))):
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

    if onceki_portal_okunamadi:
        return onceki_portal_okunamadi
    if yedek:
        return yedek
    if ilk_okunamayan:
        ilk_okunamayan.kaldir = onceki_reddedildi
        return ilk_okunamayan
    if reddedilen:
        return PortalSonucu(neden="bulunan adres(ler) bu belediyeye ait görünmüyor: " + "; ".join(reddedilen[:3]),
                            kaldir=onceki_reddedildi)
    return PortalSonucu(neden="e-Belediye portalı bulunamadı", kaldir=onceki_reddedildi)


def _portal_anahtari(url: str) -> str:
    p = urlsplit(url)
    return f"{(p.hostname or '').removeprefix('www.')}{p.path.rstrip('/')}".lower()


def belediye_listesi(edevlet: dict, elle: dict, detsis: list[dict] | None = None) -> dict:
    """Taranacak belediyeler: e-Devlet'teki belediyeler + e-Devlet'te olmayan il/ilçe belediyeleri + elle eklenenler
    + DETSİS'teki belediyeler (tarayici/detsis_belediyeler.json).

    e-Devlet'te sayfası olmayan (ya da e-Belediye hizmeti olmayan) belediyelerin de kendi portalı olabilir
    (ör. Diyarbakır Yenişehir). İl ve ilçe listesi tarayici/ilceler.json'dan, belde belediyeleri ve belediyelerin
    resmi internet siteleri DETSİS listesinden gelir. Listede olmayan bir belde ebelediye_adresleri.json'a ad ve il
    ile eklenebilir.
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
    for slug, deger in elle.items():
        k = _elle_kayit(deger)
        if slug not in liste and k.get("ad") and k.get("il"):
            liste[slug] = {"ad": k["ad"], "il": k["il"], "tur": k.get("tur") or turler.tur_belirle(k["il"], k["ad"]),
                           "hizmetler": {}}
    _detsis_ekle(liste, detsis_listesi() if detsis is None else detsis)
    return liste


# DETSİS ile e-Devlet'in aynı belediyeye verdiği farklı adlar (sadeleştirilmiş ad çekirdeği).
_AD_ESLERI = {"19 mayis": "ondokuzmayis"}


def detsis_listesi() -> list[dict]:
    return _oku(DETSIS_DOSYASI, {}).get("belediyeler", [])


def _detsis_ekle(liste: dict, detsis: list[dict]) -> None:
    """DETSİS kayıtlarını listedeki belediyelerle eşleştirir: eşleşenlere resmi site (detsis_web) yazılır,
    eşleşmeyenler (çoğu belde belediyesi) listeye eklenir. Eşleştirme il + ad çekirdeğiyle yapılır; boşluklar
    yok sayılır ('Akarçay Görümlü' = 'Akarçaygörümlü'). İlçe belediyesi e-Devlet'te ön ekle yazılmış olabilir
    ('Karadeniz Ereğli' = Zonguldak'ın Ereğli ilçesi)."""
    def anahtar(ad: str, il: str) -> tuple[str, str]:
        c = ea.ad_cekirdegi(ad, il)
        return sadelestir(il), _AD_ESLERI.get(c, c).replace(" ", "")

    dizin = {anahtar(k["ad"], k["il"]): s for s, k in liste.items()}
    cekirdek_illeri: dict[str, set[str]] = {}
    for d in detsis:
        cekirdek_illeri.setdefault(anahtar(d["ad"], d["il"])[1], set()).add(sadelestir(d["il"]))
    for d in detsis:
        il_s, c = anahtar(d["ad"], d["il"])
        slug = dizin.get((il_s, c))
        if not slug and c == sadelestir(d.get("ilce", "")).replace(" ", ""):
            # İlçe belediyesi: aynı ildeki '<ön ek> <ilçe>' adlı kayıt.
            uyan = [s for (i, a), s in dizin.items() if i == il_s and a.endswith(c) and liste[s].get("tur") == "ilce"]
            slug = uyan[0] if len(uyan) == 1 else None
        if slug:
            k = liste[slug]
            k.setdefault("detsis", d["detsis"])
            if d.get("web"):
                k.setdefault("detsis_web", d["web"])
            continue
        cekirdek = ea.ad_cekirdegi(d["ad"], d["il"]).replace(" ", "-")
        slug = f"{cekirdek}-belediyesi"
        if slug in liste or len(cekirdek_illeri[c]) > 1 or _ayni_adli_var_mi(d["ad"], d["il"]):
            slug = f"{il_s.replace(' ', '-')}-{slug}"
        if slug in liste:
            continue
        liste[slug] = {"ad": d["ad"], "il": d["il"], "tur": turler.tur_belirle(d["il"], d["ad"]), "hizmetler": {},
                       "detsis": d["detsis"], **({"detsis_web": d["web"]} if d.get("web") else {})}
        dizin[(il_s, c)] = slug


async def tara(belediyeler: dict, elle: dict, onceki_durum: dict, es_zamanli: int,
               zaman: str, transport=None, il_tamami: bool = True, alt_alan_onbellegi: dict | None = None,
               sertifika_sinir: int = 0, sertifika_sure: float = 15 * 60,
               js_es_zamanli: int = 0) -> tuple[fark.TaramaSonucu, list[dict]]:
    """alt_alan_onbellegi: crt.sh yanıtları (yerinde güncellenir); sertifika_sinir: bu taramadaki yeni sorgu sınırı;
    sertifika_sure: crt.sh sorgularının toplam süre bütçesi (saniye); js_es_zamanli: 0'dan büyükse JavaScript ile
    çalışan ve başka yolla okunamayan portallar Chromium'da bu kadar sayfa aynı anda açılarak çizilir."""
    g = Getirici(es_zamanli, transport)
    if js_es_zamanli > 0:
        try:
            g.js = await jst.JsGetirici(jst.RobotsDenetcisi(g.http), es_zamanli=js_es_zamanli).__aenter__()
        except BaseException:
            await g.kapat()
            raise
    bulucu = AltAlanBulucu(g, alt_alan_onbellegi if alt_alan_onbellegi is not None else {}, sertifika_sinir, zaman,
                           sertifika_sure)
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
        if g.js is not None:
            await g.js.kapat()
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
            p.kaldir = True
            p.neden = (f"aynı portal başka belediyede de bulundu ({', '.join(diger)}); hangisinin olduğu "
                       "ebelediye_adresleri.json'a elle yazılmalı")

    bel_sonuclari, okunamayanlar = [], []
    for slug, k, p in sonuclar:
        tur = k.get("tur") or turler.tur_belirle(k["il"], k["ad"])
        if p.hizmetler:
            ek = {"kaynak": p.kaynak, "saglayici": p.saglayici, "edevlet": k.get("url"), "okuma": "js" if p.js else None}
            bel_sonuclari.append(fark.BelediyeSonucu(slug, k["ad"], k["il"], tur, p.portal, p.hizmetler,
                                                     ek={a: d for a, d in ek.items() if d}))
        else:
            # Okunamayan belediye: daha önce okunduysa fark.uygula önceki durumu korur ve hata yazar.
            # Elle devre dışı bırakılan ya da iki belediyede bulunan portalın önceki kaydı da silinir.
            bel_sonuclari.append(fark.BelediyeSonucu(slug, k["ad"], k["il"], tur, p.portal or "", None, p.neden,
                                                     kaldir=p.kaldir))
            okunamayanlar.append({"belediye": slug, "ad": k["ad"], "il": k["il"], "tur": tur,
                                  "portal": p.portal, "saglayici": p.saglayici, "neden": p.neden})
    # Yalnız birkaç belediye tarandıysa listede olmayanlar "çıkarıldı" sayılmasın.
    iller = {k["il"] for k in belediyeler.values()} if il_tamami else set()
    return fark.TaramaSonucu(zaman, iller, bel_sonuclari), okunamayanlar


def _oku(yol: Path, varsayilan):
    return json.loads(yol.read_text("utf-8")) if yol.exists() else varsayilan


def _yaz(yol: Path, veri):
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", "utf-8")


def _hizmet_surumunu_isle(durum: dict, yeni_durum: dict, olaylar: list[dict], zaman: str) -> list[dict]:
    """Hizmet okuma kuralları değiştiyse (ea.HIZMET_SURUMU) belediyenin yeni kurallarla ilk okunduğu taramadaki
    hizmet farkları okuma farkıdır: olay sayılmaz. Sürüm belediye başına tutulur; bu taramada okunamayan
    belediye eski sürümde kalır ve okunduğu taramada sessizce güncellenir."""
    eski = durum.get("belediyeler", {})
    eski_kurallarla = {s for s, k in eski.items() if k.get("hizmet_surumu", 1) != ea.HIZMET_SURUMU}
    for kayit in yeni_durum["belediyeler"].values():
        if kayit.get("son_basarili_tarama") == zaman:
            kayit["hizmet_surumu"] = ea.HIZMET_SURUMU
    return [o for o in olaylar if not (o["tur"].startswith("HIZMET_") and o["belediye"] in eski_kurallarla)]


def _adres_degisimini_isle(durum: dict, yeni_durum: dict, olaylar: list[dict]) -> tuple[list[dict], list[str]]:
    """Portal adresi değişen ve iki listenin büyük ölçüde farklı olduğu belediyede (ör. site içi
    sayfadan ayrı portala geçildi, elle adres girildi) iki liste farklı sayfalardan okunmuştur; aradaki fark
    belediyenin hizmet değişikliği değil, okuma farkıdır: olay sayılmaz. Bu belediyeler tarama özetinde listelenir.

    Adres değişip liste büyük ölçüde aynı kalıyorsa (ör. Atakum: aynı portal her gün başka alt alan adından açılıyor)
    olaylar korunur; yoksa o belediyenin gerçek değişiklikleri hiç bildirilmezdi."""
    eski = durum.get("belediyeler", {})

    def baska_sayfa(e: dict, k: dict) -> bool:
        if not (e.get("url") and k.get("url")) or _portal_anahtari(e["url"]) == _portal_anahtari(k["url"]):
            return False
        eski_h, yeni_h = set(e.get("hizmetler", {})), set(k.get("hizmetler", {}))
        # Ortak hizmetler eski ya da yeni listenin yarısından azsa liste başka sayfadan okunmuştur (Bayraklı: site
        # sayfasındaki 8 hizmetten asıl portaldaki 19 hizmete geçildi; eskilerin 5'i yeni listede de vardı).
        ortak = len(eski_h & yeni_h)
        return ortak * 2 < len(eski_h) or ortak * 2 < len(yeni_h)

    degisen = sorted(s for s, k in yeni_durum["belediyeler"].items() if (e := eski.get(s)) and baska_sayfa(e, k))
    return [o for o in olaylar if not (o["tur"].startswith("HIZMET_") and o["belediye"] in degisen)], degisen


def kaydet(veri_dizini: Path, sonuc: fark.TaramaSonucu, okunamayanlar: list[dict], baslangic: str,
           bastan: bool = False) -> dict:
    """bastan: ayrıştırıcı sürümü değişti; önceki durum ve olaylar taşınmaz, veri ilk tarama gibi baştan kurulur.
    Eski dosyalar ancak burada, tarama başarıyla bitip güvenlik denetiminden geçtikten sonra değiştirilir."""
    veri_dizini.mkdir(parents=True, exist_ok=True)
    durum = {} if bastan else _oku(veri_dizini / "durum.json", {})
    ilk = not durum.get("belediyeler")
    yeni_durum, olaylar, hatalar = fark.uygula(durum, sonuc, ea.AYRISTIRICI_SURUMU)
    olaylar = _hizmet_surumunu_isle(durum, yeni_durum, olaylar, sonuc.zaman)
    olaylar, adresi_degisen = _adres_degisimini_isle(durum, yeni_durum, olaylar)
    # Portalı hiç bulunamayan belediye her taramada "okunamadı" sayılmasın: hata yalnız daha önce okunmuş
    # (durumu korunan) belediyeler içindir. Diğerleri okunamayanlar.json'da listelenir.
    hatalar = [h for h in hatalar if h["belediye"] in yeni_durum["belediyeler"]]
    tum_olaylar = olaylar + ([] if bastan else _oku(veri_dizini / "olaylar.json", []))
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
        # Bu taramada portalların nasıl bulunduğu (ör. sertifika kayıtları işe yarıyor mu?)
        "bulunma_yollari": dict(Counter(b.ek.get("kaynak") for b in sonuc.belediyeler if b.hizmetler)),
        "js_ile_okunan": sum(1 for b in sonuc.belediyeler if b.hizmetler and b.ek.get("okuma") == "js"),
        # Portal adresi değişen belediyeler: bu taramadaki hizmet farkları olay sayılmadı.
        "adresi_degisen": adresi_degisen,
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
    # Önbellek sitede yayınlanmaz: crt.sh'ten öğrenilen alt alan adları belediyelerin yönetim adreslerini de içerir.
    p.add_argument("--onbellek-dizini", type=Path, default=Path("onbellek/ebelediye"),
                   help="Tarayıcının iç önbelleği (alt_alanlar.json); docs/ altında olmamalı, sitede yayınlanmaz")
    p.add_argument("--belediye-listesi", type=Path, default=Path("docs/veri/durum.json"),
                   help="Belediye listesinin alınacağı e-Devlet tarama durumu")
    p.add_argument("--elle-adresler", type=Path, default=ELLE_ADRESLER)
    p.add_argument("--il", action="append", help="Sadece bu il(ler)i tara, örn. --il bursa")
    p.add_argument("--belediye", action="append", help="Sadece bu belediyeyi tara, örn. --belediye yildirim-belediyesi")
    p.add_argument("--es-zamanli", type=int, default=12, help="Aynı anda taranan belediye sayısı")
    # crt.sh şimdiye kadar hiç portal bulmadı (bkz. taramalar.json "bulunma_yollari"); sınır düşük tutulur.
    p.add_argument("--sertifika-sinir", type=int, default=40,
                   help="Bu taramada crt.sh'ten sorgulanacak en fazla alan adı (0: sorgulama). Yanıtlar "
                        "alt_alanlar.json'da 30 gün saklanır.")
    p.add_argument("--sertifika-sure", type=int, default=15,
                   help="crt.sh sorgularının bu taramadaki toplam süre bütçesi (dakika)")
    p.add_argument("--js", type=int, nargs="?", const=2, default=0, metavar="N",
                   help="JavaScript ile çalışan ve başka yolla okunamayan portalları Chromium'da çizerek oku "
                        "(robots.txt'ye uyulur; aynı anda N sayfa, varsayılan 2). Playwright gerekir: "
                        "pip install -r requirements-js.txt && python -m playwright install chromium")
    p.add_argument("--olay-dosyasi", type=Path, help="Bu taramada bulunan değişiklikleri bu dosyaya yaz")
    a = p.parse_args(argv)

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
    # Toplu erişim denetimi için önceki okunan sayısı, sürüm değişse de eski durumdan alınır.
    onceki_okunan = len(durum.get("belediyeler", {}))
    bastan = bool(durum.get("belediyeler")) and durum.get("ayristirici_surumu") != ea.AYRISTIRICI_SURUMU
    if bastan and (a.il or a.belediye):
        print("Ayrıştırıcı sürümü değişti; veri baştan kurulacağı için önce tüm belediyeler taranmalı "
              "(--il / --belediye olmadan).", file=sys.stderr)
        return 1
    if bastan:
        # Portal bulma/okuma kuralları değişti: önceki sürümün (yanlış olabilecek) portal adresleri ve hizmet
        # listeleri taşınmaz; veri yeni kurallarla baştan kurulur (ilk tarama gibi, olay üretilmez). Eski dosyalar
        # tarama bitip güvenlik denetiminden geçince kaydet() içinde değiştirilir.
        print("Ayrıştırıcı sürümü değişti; e-Belediye verisi yeni kurallarla baştan kuruluyor.", file=sys.stderr)
        durum = {}

    baslangic = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    print(f"{len(liste)} belediyenin e-Belediye portalı taranıyor…", file=sys.stderr)
    onbellek_yolu = a.onbellek_dizini / "alt_alanlar.json"
    eski_yol = a.veri_dizini / "alt_alanlar.json"  # eski yer: sitede yayınlanıyordu; varsa bir kez taşınır
    alt_alanlar = _oku(onbellek_yolu, None)
    if alt_alanlar is None:
        alt_alanlar = _oku(eski_yol, {})
    try:
        sonuc, okunamayanlar = asyncio.run(tara(liste, elle, durum, a.es_zamanli, baslangic,
                                                 il_tamami=not a.belediye, alt_alan_onbellegi=alt_alanlar,
                                                 sertifika_sinir=a.sertifika_sinir,
                                                 sertifika_sure=a.sertifika_sure * 60,
                                                 js_es_zamanli=a.js))
    except jst.JsTarayiciYok as e:
        print(f"--js kullanılamıyor: {e}", file=sys.stderr)
        return 1
    a.veri_dizini.mkdir(parents=True, exist_ok=True)
    a.onbellek_dizini.mkdir(parents=True, exist_ok=True)
    _yaz(onbellek_yolu, dict(sorted(alt_alanlar.items())))
    eski_yol.unlink(missing_ok=True)

    # Toplu erişim sorununda (ör. yurt dışı IP engeli, ağ kesintisi) veri bozulmasın.
    okunan = sum(1 for b in sonuc.belediyeler if b.hizmetler)
    if not a.il and not a.belediye and onceki_okunan >= 20 and okunan < onceki_okunan / 2:
        print(f"Daha önce {onceki_okunan} portal okunurken bu kez {okunan} okunabildi; erişim sorunu olabilir. "
              "Veri değiştirilmedi.", file=sys.stderr)
        return 1

    ozet = kaydet(a.veri_dizini, sonuc, okunamayanlar, baslangic, bastan=bastan)
    ozet_yazdir({**ozet, "haric_tutulan_belde_sayisi": 0})
    print(f"- Portalı bulunamayan: {ozet['portalsiz_sayisi']}, portalı olup hizmeti okunamayan: "
          f"{ozet['okunamayan_portal_sayisi']}")
    if a.js:
        print(f"- Tarayıcıda (JavaScript) çizilerek okunan: {ozet['js_ile_okunan']}")
    print("- Bulunma yolları: " + ", ".join(f"{k}: {v}" for k, v in sorted(ozet["bulunma_yollari"].items())))
    if ozet["adresi_degisen"]:
        print("- Portal adresi değişen (hizmet farkı olay sayılmadı): " + ", ".join(ozet["adresi_degisen"]))
    if a.olay_dosyasi:
        _yaz(a.olay_dosyasi, ozet["olaylar"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
