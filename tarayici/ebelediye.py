"""Belediyelerin e-Belediye portallarını tarar: portalı bul -> hizmetleri oku -> karşılaştır -> kaydet.

Belediye listesi e-Devlet taramasının sonucundan (docs/veri/durum.json) alınır; böylece iki kaynakta da belediyeler
aynı kısa adla (slug) tutulur ve sitede e-Devlet ile e-Belediye arasında geçiş yapılabilir.

Portal adresi şu sırayla aranır (ilk hizmet okunabilen kullanılır):
  1. tarayici/ebelediye_adresleri.json  (elle girilen adres; null verilirse belediye atlanır)
  2. önceki taramada bulunan adres
  3. e-Devlet'teki "e-Belediye" hizmet sayfasının yönlendirdiği adres
  4. belediyenin sitesindeki (e-Devlet'te yazan ya da <ad>.bel.tr) "e-Belediye" linki
  5. ebelediye.<ad>.bel.tr / e-belediye.<ad>.bel.tr (sayfada belediyenin adı geçiyorsa)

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

import httpx

from . import ebelediye_ayristir as ea
from . import fark, turler
from .calistir import KULLANICI_AJANI, _ozet_yazdir
from .metin import sadelestir

ELLE_ADRESLER = Path(__file__).parent / "ebelediye_adresleri.json"
SAKLANACAK_TARAMA = 365
EN_AZ_HIZMET = 2  # tek bir "hizmet" bulunan sayfa büyük ihtimalle portal değildir (örn. giriş sayfası)
EBELEDIYE_HIZMETLERI = ("e-belediye", "e-belediye-hizmetleri", "e-belediye-islemleri")


@dataclass
class PortalSonucu:
    portal: str | None = None          # hizmetleri okunan (ya da okunamayan) portal adresi
    kaynak: str | None = None          # adresin nasıl bulunduğu: elle, onceki, e-devlet, web-sitesi, tahmin
    hizmetler: list = field(default_factory=list)
    saglayici: str | None = None
    neden: str | None = None           # hizmet okunamadıysa nedeni
    portal_linki: str | None = None    # kurumsal site sayfasıysa, sayfadaki ayrı portal sunucusunun adresi
    denemeler: list = field(default_factory=list)  # okunamadıysa: denenen adresler ve sonuçları (hata ayıklama)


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


async def _portali_oku(g: Getirici, url: str) -> PortalSonucu:
    son_url, html = await g.getir(url)
    bulunan = {h.anahtar: h for h in ea.hizmetler(html, son_url)}
    for alt in ea.alt_sayfalar(html, son_url):
        try:
            alt_url, alt_html = await g.getir(alt)
        except Exception:  # noqa: BLE001 - alt sayfa okunamazsa ana sayfadakilerle yetinilir
            continue
        for h in ea.hizmetler(alt_html, alt_url):
            bulunan.setdefault(h.anahtar, h)
    neden = None
    if len(bulunan) < EN_AZ_HIZMET:
        if ea.giris_sayfasi_mi(son_url, html):
            neden = "portal giriş sayfası açıyor; hizmetler girişten sonra görünüyor"
        elif ea.js_ile_mi(html):
            neden = "portal JavaScript ile çalışıyor; hizmet listesi sayfada yok"
        else:
            neden = "sayfada hizmet listesi bulunamadı"
        bulunan = {}
    # Kurumsal sitedeki bir tanıtım sayfası ayrı bir portal sunucusuna (ebelediye.x.bel.tr) link veriyorsa
    # asıl portal odur; önce o denenir.
    portal = None
    if not ea.portal_sunucusu_mu(son_url):
        aday = ea.portal_linki(html, son_url)
        if aday and ea.portal_sunucusu_mu(aday):
            portal = aday
    return PortalSonucu(son_url, None, sorted(bulunan.values(), key=lambda h: h.anahtar),
                        ea.saglayici(html, son_url), neden, portal)


@lru_cache
def _ilce_sayaci() -> dict[str, int]:
    """İlçe adı -> kaç ilde bu adda ilçe var ('yenisehir' -> 3)."""
    veri = json.loads((Path(turler.__file__).parent / "ilceler.json").read_text("utf-8"))
    sayac: dict[str, int] = {}
    for liste in veri["iller"].values():
        for ilce in {sadelestir(i) for i in liste}:
            sayac[ilce] = sayac.get(ilce, 0) + 1
    return sayac


def _ilce_adi_birden_cok_ilde(slug: str) -> bool:
    return _ilce_sayaci().get(sadelestir(slug.removesuffix("-belediyesi").replace("-", " ")), 0) > 1


async def portal_bul(g: Getirici, slug: str, kayit: dict, elle: dict, onceki: str | None) -> PortalSonucu:
    """Belediyenin portalını bulur ve hizmetlerini okur. Bulunamazsa denenen adresler sonuca yazılır."""
    hatalar: list[str] = []
    s = await _portal_ara(g, slug, kayit, elle, onceki, hatalar)
    if not s.hizmetler:
        s.denemeler = hatalar[-8:]
    return s


async def _portal_ara(g: Getirici, slug: str, kayit: dict, elle: dict, onceki: str | None,
                      hatalar: list[str]) -> PortalSonucu:
    denenen: set[str] = set()
    ilk_okunamayan: PortalSonucu | None = None

    async def dene(url: str | None, kaynak: str) -> PortalSonucu | None:
        nonlocal ilk_okunamayan
        if not url or url.rstrip("/") in denenen:
            return None
        denenen.add(url.rstrip("/"))
        try:
            s = await _portali_oku(g, url)
        except Exception as e:  # noqa: BLE001
            hatalar.append(str(e)[:160])
            return None
        s.kaynak = kaynak
        if s.portal_linki and (asil := await dene(s.portal_linki, kaynak)):
            return asil
        if s.hizmetler:
            return s
        hatalar.append(f"{s.portal}: {s.neden}")
        ilk_okunamayan = ilk_okunamayan or s
        return None

    async def sayfadaki_link(url: str, her_dis_link: bool) -> str | None:
        try:
            son_url, html = await g.getir(url)
        except Exception as e:  # noqa: BLE001
            hatalar.append(str(e)[:160])
            return None
        link = ea.portal_linki(html, son_url, her_dis_link=her_dis_link)
        if not link:
            hatalar.append(f"{son_url}: e-Belediye linki yok")
        return link

    if slug in elle:
        if not elle[slug]:
            return PortalSonucu(neden="elle devre dışı bırakıldı (ebelediye_adresleri.json)")
        return await dene(elle[slug], "elle") or ilk_okunamayan or PortalSonucu(
            elle[slug], "elle", neden=hatalar[-1] if hatalar else "okunamadı")

    if s := await dene(onceki, "onceki"):
        return s

    # e-Devlet'teki "e-Belediye" hizmeti kurumun portalına yönlendirir.
    for anahtar in EBELEDIYE_HIZMETLERI:
        h = kayit.get("hizmetler", {}).get(anahtar)
        if h and (s := await dene(await sayfadaki_link(h["url"], True), "e-devlet")):
            return s

    tahminler = ea.alan_adi_tahminleri(slug, kayit["il"], kayit.get("tur", ""))
    siteler = [kayit["web"]] if kayit.get("web") else [f"https://www.{a}" for a in tahminler]
    for site in siteler:
        if s := await dene(await sayfadaki_link(site, False), "web-sitesi"):
            return s

    # Tahmin edilen alt alan adları başka bir belediyeye ait olabilir: sayfada belediyenin adı aranır.
    il_de = _ilce_adi_birden_cok_ilde(slug) or slug.startswith(sadelestir(kayit["il"]).replace(" ", "") + "-")
    for alan in tahminler:
        for onek in ("ebelediye", "e-belediye"):
            url = f"https://{onek}.{alan}"
            if url in denenen:
                continue
            denenen.add(url)
            try:
                son_url, html = await g.getir(url)
            except Exception:  # noqa: BLE001
                continue
            if ea.belediye_sayfasi_mi(html, kayit["ad"], kayit["il"], il_de) and (s := await dene(son_url, "tahmin")):
                return s

    if ilk_okunamayan:
        return ilk_okunamayan
    return PortalSonucu(neden="e-Belediye portalı bulunamadı")


async def tara(belediyeler: dict, elle: dict, onceki_durum: dict, es_zamanli: int,
               zaman: str, transport=None, il_tamami: bool = True) -> tuple[fark.TaramaSonucu, list[dict]]:
    g = Getirici(es_zamanli, transport)
    onceki = onceki_durum.get("belediyeler", {})
    try:
        async def bir(slug: str, kayit: dict):
            try:
                p = await portal_bul(g, slug, kayit, elle, onceki.get(slug, {}).get("url"))
            except Exception as e:  # noqa: BLE001 - beklenmedik hata tek belediyeyi etkilemeli
                p = PortalSonucu(neden=f"beklenmedik hata: {e}")
            return slug, kayit, p
        sonuclar = await asyncio.gather(*(bir(s, k) for s, k in belediyeler.items()))
    finally:
        await g.kapat()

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
                                  "portal": p.portal, "saglayici": p.saglayici, "neden": p.neden,
                                  "denemeler": p.denemeler})
    # Yalnız birkaç belediye tarandıysa listede olmayanlar "çıkarıldı" sayılmasın.
    iller = {k["il"] for k in belediyeler.values()} if il_tamami else set()
    return fark.TaramaSonucu(zaman, iller, bel_sonuclari), okunamayanlar


def _oku(yol: Path, varsayilan):
    return json.loads(yol.read_text("utf-8")) if yol.exists() else varsayilan


def _yaz(yol: Path, veri):
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", "utf-8")


def kaydet(veri_dizini: Path, sonuc: fark.TaramaSonucu, okunamayanlar: list[dict], baslangic: str) -> dict:
    veri_dizini.mkdir(parents=True, exist_ok=True)
    durum = _oku(veri_dizini / "durum.json", {})
    if durum.get("belediyeler") and durum.get("ayristirici_surumu") != ea.AYRISTIRICI_SURUMU:
        # Ayrıştırıcı değişti: eski okumalar (yanlış seçilmiş sayfalar dahil) korunmaz; bu tarama yeni başlangıçtır.
        print("Ayrıştırıcı sürümü değişti; e-Belediye durumu yeniden oluşturuluyor (olay üretilmez).", file=sys.stderr)
        durum = {}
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
    p.add_argument("--olay-dosyasi", type=Path, help="Bu taramada bulunan değişiklikleri bu dosyaya yaz")
    a = p.parse_args(argv)

    liste = _oku(a.belediye_listesi, {}).get("belediyeler", {})
    if not liste:
        print(f"Belediye listesi yok ({a.belediye_listesi}); önce e-Devlet taraması yapılmalı.", file=sys.stderr)
        return 1
    if a.il:
        istenen = {sadelestir(i).replace(" ", "-") for i in a.il}
        liste = {s: k for s, k in liste.items() if sadelestir(k["il"]).replace(" ", "-") in istenen}
    if a.belediye:
        liste = {s: k for s, k in liste.items() if s in set(a.belediye)}
    elle = {s: u for s, u in _oku(a.elle_adresler, {}).items() if not s.startswith("_")}
    durum = _oku(a.veri_dizini / "durum.json", {})
    # Ayrıştırıcı değiştiyse önceki adresler ve sayılar kullanılmaz (yanlış seçilmiş sayfalar yeniden denenmesin).
    ayni_surum = durum.get("ayristirici_surumu") == ea.AYRISTIRICI_SURUMU

    baslangic = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    print(f"{len(liste)} belediyenin e-Belediye portalı taranıyor…", file=sys.stderr)
    sonuc, okunamayanlar = asyncio.run(tara(liste, elle, durum if ayni_surum else {}, a.es_zamanli, baslangic,
                                             il_tamami=not a.belediye))

    # Toplu erişim sorununda (ör. yurt dışı IP engeli, ağ kesintisi) veri bozulmasın.
    onceki_okunan = len(durum.get("belediyeler", {})) if ayni_surum else 0
    okunan = sum(1 for b in sonuc.belediyeler if b.hizmetler)
    if not a.il and not a.belediye and onceki_okunan >= 20 and okunan < onceki_okunan / 2:
        print(f"Daha önce {onceki_okunan} portal okunurken bu kez {okunan} okunabildi; erişim sorunu olabilir. "
              "Veri değiştirilmedi.", file=sys.stderr)
        return 1

    ozet = kaydet(a.veri_dizini, sonuc, okunamayanlar, baslangic)
    _ozet_yazdir({**ozet, "haric_tutulan_belde_sayisi": 0})
    print(f"- Portalı bulunamayan: {ozet['portalsiz_sayisi']}, portalı olup hizmeti okunamayan: "
          f"{ozet['okunamayan_portal_sayisi']}")
    if a.olay_dosyasi:
        _yaz(a.olay_dosyasi, ozet["olaylar"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
