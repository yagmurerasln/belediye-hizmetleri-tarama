"""Taramayı uçtan uca çalıştırır: indir -> ayrıştır -> karşılaştır -> kaydet."""

import argparse
import asyncio
import json
import os
import random
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

from . import ayristir, fark, turler
from .metin import sadelestir

VARSAYILAN_TABAN = "https://www.turkiye.gov.tr"
# İletişim adresi, GitHub Actions'ta çalışılan repodan alınır; böylece repo taşınınca kendiliğinden güncellenir.
_REPO = os.environ.get("GITHUB_REPOSITORY", "").strip()
KULLANICI_AJANI = ("Mozilla/5.0 (compatible; BelediyeHizmetleriTarama/1.0"
                   + (f"; +https://github.com/{_REPO}" if _REPO else "") + ")")
SAKLANACAK_TARAMA = 365
ERISIM_YOK_KODU = 2  # e-Devlet'e hiç ulaşılamadı; iş akışı bir süre bekleyip yeniden dener


class ErisimYok(RuntimeError):
    """e-Devlet sitesine hiç ulaşılamıyor (bakım, kesinti veya engel)."""


class SayfaYok(RuntimeError):
    """Sayfa e-Devlet'te yok: HTTP 404 ya da e-Devlet'in '/404.html' sayfasına yönlendirme.

    e-Devlet kaldırılan adresleri 200 kodlu '/404.html' sayfasına yönlendirir; bu sayfa normal sayfa gibi
    okunursa belediye "hiç hizmeti yok" görünür. Bu yüzden yönlendirme de 'sayfa yok' sayılır.
    """


class Istemci:
    """Sunucuyu yormayan, hata durumunda tekrar deneyen HTTP istemcisi."""

    def __init__(self, taban: str, es_zamanli: int, bekleme: float, html_dizini: Path | None):
        self.taban = taban.rstrip("/")
        self.sinir = asyncio.Semaphore(es_zamanli)
        self.bekleme = bekleme
        self.html_dizini = html_dizini
        self.http = httpx.AsyncClient(
            timeout=30, follow_redirects=True,
            headers={"User-Agent": KULLANICI_AJANI, "Accept-Language": "tr-TR,tr;q=0.9"},
        )

    async def getir(self, yol: str) -> str:
        son_hata: Exception | None = None
        for deneme in range(4):
            async with self.sinir:
                try:
                    yanit = await self.http.get(self.taban + yol)
                    if yanit.status_code in (429, 500, 502, 503, 504):
                        raise httpx.HTTPStatusError(f"HTTP {yanit.status_code}", request=yanit.request,
                                                    response=yanit)
                    if yanit.status_code == 404 or yanit.url.path.rstrip("/").endswith("/404.html"):
                        raise SayfaYok(f"{yol}: sayfa bulunamadı (e-Devlet 404)")
                    yanit.raise_for_status()
                    if self.html_dizini:
                        dosya = self.html_dizini / (re.sub(r"[^\w.-]+", "_", yol.strip("/")) or "index")
                        dosya.with_suffix(".html").write_text(yanit.text, "utf-8")
                    return yanit.text
                except (httpx.TransportError, httpx.HTTPStatusError) as e:
                    son_hata = e
                    kod = getattr(getattr(e, "response", None), "status_code", None)
                    if kod is not None and kod < 500 and kod != 429:
                        break  # 404 gibi hatalarda tekrar denemenin anlamı yok
                finally:
                    await asyncio.sleep(self.bekleme)
            await asyncio.sleep(2 ** deneme + random.random())
        raise RuntimeError(f"{yol}: {son_hata}")

    async def kapat(self):
        await self.http.aclose()


async def _il_tara(ist: Istemci, il_slug: str, il_adi: str):
    html = await ist.getir(f"/{il_slug}-belediyeleri")
    return il_adi, ayristir.belediye_linkleri(html)


def _alternatif_adres(slug: str, il_slug: str | None) -> str | None:
    """İl sayfasındaki adres bulunamazsa denenecek adres: adın başına il eklenir ya da baştaki il atılır.

    'gonen-belediyesi' + 'balikesir' -> 'balikesir-gonen-belediyesi'
    'canakkale-ayvacik-belediyesi' + 'canakkale' -> 'ayvacik-belediyesi'
    """
    if not il_slug:
        return None
    onek = f"{il_slug}-"
    if not slug.startswith(onek):
        return onek + slug
    kalan = slug.removeprefix(onek)
    # 'bursa-buyuksehir-belediyesi', 'kirikkale-belediyesi' gibi adlarda il, adın kendisidir.
    return kalan if kalan.endswith("-belediyesi") and kalan != "belediyesi" and not kalan.startswith("buyuksehir-") else None


async def _belediye_tara(ist: Istemci, slug: str, ad: str, il: str, il_slug: str | None = None) -> fark.BelediyeSonucu:
    """Belediyenin 'Tüm Hizmetler' sayfasını okur.

    İl sayfasındaki bağlantı bazen yanlış adrese gider ve bu adres e-Devlet'te 404 verir. Balıkesir'deki
    '/gonen-belediyesi' bağlantısının sayfası '/balikesir-gonen-belediyesi' adresinde; Çanakkale'deki
    '/canakkale-ayvacik-belediyesi' bağlantısının sayfası ise '/ayvacik-belediyesi' adresinde. Böyle bir durumda
    adın başına il eklenmiş (ya da baştaki il atılmış) adres denenir. Kayıt eski anahtarla (slug) sürer, böylece belediye "kaldırıldı/eklendi"
    sayılmaz; yalnız 'url' alanı gerçek adresi gösterir.
    """
    sayfa = slug
    try:
        try:
            html = await ist.getir(f"/{slug}?belediye=TumHizmetler")
        except SayfaYok:
            sayfa = _alternatif_adres(slug, il_slug)
            if sayfa is None:
                raise
            try:
                html = await ist.getir(f"/{sayfa}?belediye=TumHizmetler")
            except SayfaYok as e:
                raise SayfaYok(f"/{slug} ve /{sayfa}: sayfa bulunamadı (e-Devlet 404)") from e
    except Exception as e:  # noqa: BLE001 - her türlü hata kaydedilip tarama sürmeli
        return fark.BelediyeSonucu(slug, ad or slug, il, turler.tur_belirle(il, ad or slug),
                                   f"{VARSAYILAN_TABAN}/{slug}", None, str(e))
    if sayfa != slug:
        print(f"{slug}: il sayfasındaki adres bulunamadı, /{sayfa} adresinden okundu", file=sys.stderr)
    ad = ad or ayristir.belediye_adi(html) or slug.replace("-", " ").title()
    web = ayristir.belediye_web_sitesi(html)
    return fark.BelediyeSonucu(slug, ad, il, turler.tur_belirle(il, ad), f"{VARSAYILAN_TABAN}/{sayfa}",
                               # web her taramada yazılır: bulunamazsa eski (yanlış olabilecek) değer kalmasın.
                               ayristir.hizmetler(html, sayfa), ek={"web": web})


async def tara(taban: str, il_filtresi: set[str] | None, es_zamanli: int, bekleme: float,
               html_dizini: Path | None, belde_dahil: bool, zaman: str) -> tuple[fark.TaramaSonucu, list[dict]]:
    ist = Istemci(taban, es_zamanli, bekleme, html_dizini)
    hatalar: list[dict] = []
    haric: list[dict] = []
    try:
        menu_okunamadi = False
        try:
            il_linkleri = ayristir.il_sayfalari(await ist.getir("/belediyeler"))
        except Exception as e:  # noqa: BLE001
            il_linkleri = {}
            menu_okunamadi = True
            hatalar.append({"belediye": "belediyeler", "hata": f"il menüsü okunamadı: {e}"})
        # Menü okunamasa ya da eksik gelse de 81 ilin tamamı, adlarından üretilen adreslerle taranır.
        for slug, il in turler.il_sayfalari().items():
            il_linkleri.setdefault(slug, il)
        iller: dict[str, str] = {}
        for slug, metin in il_linkleri.items():
            il = turler.il_adi_bul(slug) or turler.il_adi_bul(metin)
            if il is None:
                hatalar.append({"belediye": f"{slug}-belediyeleri", "hata": "il adı tanınmadı"})
                continue
            if il_filtresi and slug not in il_filtresi:
                continue
            iller[slug] = il

        # Menü okunamadıysa önce tek bir il sayfasıyla siteye ulaşılıp ulaşılamadığına bak. O da okunamazsa
        # 81 ilin her birini zaman aşımına kadar denemek (~45 dk) yerine hemen vazgeç; iş akışı bekleyip yeniden dener.
        if menu_okunamadi and iller:
            deneme_slug = next(iter(iller))
            try:
                ilk = await _il_tara(ist, deneme_slug, iller[deneme_slug])
            except Exception as e:  # noqa: BLE001
                raise ErisimYok(f"e-Devlet'e ulaşılamadı ({e})") from e
        else:
            ilk = None

        il_sonuclari = await asyncio.gather(
            *(_il_tara(ist, s, a) for s, a in iller.items() if ilk is None or s != deneme_slug),
            return_exceptions=True)
        if ilk is not None:
            il_sonuclari.insert(0, ilk)
        taranan_iller: set[str] = set()
        hedefler: list[tuple[str, str, str, str]] = []
        for (il_slug, il_adi), sonuc in zip(iller.items(), il_sonuclari, strict=False):
            if isinstance(sonuc, Exception):
                hatalar.append({"belediye": f"{il_slug}-belediyeleri", "hata": str(sonuc)})
                continue
            taranan_iller.add(il_adi)
            for b_slug, b_ad in sonuc[1].items():
                tur = turler.tur_belirle(il_adi, b_ad or b_slug)
                if tur == turler.BELDE and not belde_dahil:
                    haric.append({"belediye": b_slug, "ad": b_ad, "il": il_adi})
                    continue
                hedefler.append((b_slug, b_ad, il_adi, il_slug))

        if not il_filtresi and len(taranan_iller) < 70:
            raise RuntimeError(f"Sadece {len(taranan_iller)} ilin sayfası okunabildi; "
                               "sayfa yapısı değişmiş veya erişim engellenmiş olabilir.")
        print(f"{len(taranan_iller)} il, {len(hedefler)} belediye taranıyor…", file=sys.stderr)
        belediyeler = await asyncio.gather(*(_belediye_tara(ist, *h) for h in hedefler))
    finally:
        await ist.kapat()
    return fark.TaramaSonucu(zaman, taranan_iller, list(belediyeler), hatalar), haric


def _oku(yol: Path, varsayilan):
    return json.loads(yol.read_text("utf-8")) if yol.exists() else varsayilan


def _yaz(yol: Path, veri):
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", "utf-8")


def kaydet(veri_dizini: Path, sonuc: fark.TaramaSonucu, haric: list[dict], baslangic: str) -> dict:
    veri_dizini.mkdir(parents=True, exist_ok=True)
    durum = _oku(veri_dizini / "durum.json", {})
    ilk = not durum.get("belediyeler")
    yeni_durum, olaylar, hatalar = fark.uygula(durum, sonuc)
    # Önceki taramada belde sanılıp hariç tutulan belediye e-Devlet'e yeni eklenmiş sayılmaz.
    eski_haric = {h["belediye"] for h in _oku(veri_dizini / "haric_tutulanlar.json", [])}
    olaylar = [o for o in olaylar if not (o["tur"] == fark.BELEDIYE_EKLENDI and o["belediye"] in eski_haric)]

    # Eski sürümün kaydettiği yazım farkı kayıtlarını temizle.
    tum_olaylar = olaylar + [o for o in _oku(veri_dizini / "olaylar.json", []) if not fark.yazim_farki_mi(o)]
    ozet = {
        "baslangic": baslangic,
        "bitis": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "ilk_tarama": ilk,
        "il_sayisi": len(sonuc.taranan_iller),
        "belediye_sayisi": len(yeni_durum["belediyeler"]),
        "hizmet_sayisi": sum(ayristir.hizmet_sayisi(h.get("grup") for h in b["hizmetler"].values())
                             for b in yeni_durum["belediyeler"].values()),
        "olay_sayisi": len(olaylar),
        "hata_sayisi": len(hatalar),
        "hatalar": hatalar[:200],
        "haric_tutulan_belde_sayisi": len(haric),
    }
    taramalar = [ozet] + _oku(veri_dizini / "taramalar.json", [])

    _yaz(veri_dizini / "durum.json", yeni_durum)
    _yaz(veri_dizini / "olaylar.json", tum_olaylar)
    _yaz(veri_dizini / "taramalar.json", taramalar[:SAKLANACAK_TARAMA])
    _yaz(veri_dizini / "haric_tutulanlar.json", haric)
    _yaz(veri_dizini / "adresler.json", adres_sozlugu(yeni_durum))
    return {**ozet, "olaylar": olaylar}


def adres_sozlugu(durum: dict) -> dict:
    """{il: {"il_belediyesi": {...}, "ilce_belediyeleri": {...}, "belde_belediyeleri": {...}}}, her biri {ad: adres}.

    Adresler 'Tüm Hizmetler' sayfasıdır. Belde grubu yalnız o ilde belde varsa yazılır.
    """
    sozluk: dict[str, dict] = {}
    for slug, b in sorted(durum.get("belediyeler", {}).items(), key=lambda x: (x[1]["il"], x[1]["ad"])):
        il = sozluk.setdefault(b["il"], {"il_belediyesi": {}, "ilce_belediyeleri": {}})
        grup = {turler.ILCE: "ilce_belediyeleri", turler.BELDE: "belde_belediyeleri"}.get(b.get("tur"), "il_belediyesi")
        il.setdefault(grup, {})
        il[grup][b["ad"]] = f"https://www.turkiye.gov.tr/{slug}?belediye=TumHizmetler"
    return dict(sorted(sozluk.items(), key=lambda x: sadelestir(x[0])))


def ozet_yazdir(ozet: dict):
    satirlar = [
        "## Tarama özeti", "",
        f"- İl: **{ozet['il_sayisi']}**, belediye: **{ozet['belediye_sayisi']}**, "
        f"hizmet: **{ozet['hizmet_sayisi']}**",
        f"- Yeni olay: **{ozet['olay_sayisi']}**" + (" (ilk tarama: başlangıç durumu kaydedildi)"
                                                     if ozet["ilk_tarama"] else ""),
        f"- Hata: **{ozet['hata_sayisi']}**, hariç tutulan belde: {ozet['haric_tutulan_belde_sayisi']}",
    ]
    for o in ozet["olaylar"][:50]:
        satirlar.append(f"  - `{o['tur']}` {o['belediye_adi']} — {o.get('baslik', '')}")
    metin = "\n".join(satirlar)
    print(metin)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(metin + "\n")


TR_SAATI = timezone(timedelta(hours=3))


def _bugun_tarandi(veri_dizini: Path) -> bool:
    taramalar = _oku(veri_dizini / "taramalar.json", [])
    if not taramalar:
        return False
    son = datetime.fromisoformat(taramalar[0]["bitis"]).astimezone(TR_SAATI).date()
    return son == datetime.now(TR_SAATI).date()


def _son_taramadan_beri(veri_dizini: Path) -> int | None:
    taramalar = _oku(veri_dizini / "taramalar.json", [])
    if not taramalar:
        return None
    bitis = datetime.fromisoformat(taramalar[0]["bitis"])
    return int((datetime.now(timezone.utc) - bitis).total_seconds() // 60)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tarayici",
                                description="e-Devlet belediye hizmetlerini tarar ve değişiklikleri kaydeder.")
    p.add_argument("--veri-dizini", type=Path, default=Path("docs/veri"))
    p.add_argument("--il", action="append",
                   help="Sadece bu il(ler)i tara, örn. --il bursa (deneme için)")
    p.add_argument("--es-zamanli", type=int, default=4, help="Aynı anda yapılacak istek sayısı")
    p.add_argument("--bekleme", type=float, default=0.5, help="İstekler arası bekleme (sn)")
    p.add_argument("--belde-haric", action="store_true",
                   help="Belde belediyelerini tarama (varsayılan: beldeler de taranır)")
    p.add_argument("--belde-dahil", action="store_true", help=argparse.SUPPRESS)  # eski sürümlerle uyum
    p.add_argument("--html-kaydet", type=Path, help="İndirilen sayfaları bu dizine kaydet (hata ayıklama)")
    p.add_argument("--olay-dosyasi", type=Path,
                   help="Bu taramada bulunan değişiklikleri bu dosyaya yaz (bildirim adımı için)")
    p.add_argument("--en-az-aralik", type=int, default=0, metavar="DAKIKA",
                   help="Son tarama bu kadar dakika içinde bittiyse yeniden tarama (siteden tetiklemede kullanılır)")
    p.add_argument("--gunde-bir", action="store_true",
                   help="Bugün (Türkiye saatiyle) zaten tarama yapıldıysa yeniden tarama (zamanlanmış çalıştırmalar için)")
    p.add_argument("--taban-url", default=VARSAYILAN_TABAN, help=argparse.SUPPRESS)
    a = p.parse_args(argv)

    if a.html_kaydet:
        a.html_kaydet.mkdir(parents=True, exist_ok=True)
    if a.gunde_bir and _bugun_tarandi(a.veri_dizini):
        print("Bugün zaten tarama yapıldı; tarama atlandı.")
        return 0
    if a.en_az_aralik and (gecen := _son_taramadan_beri(a.veri_dizini)) is not None and gecen < a.en_az_aralik:
        print(f"Son tarama {gecen} dakika önce yapıldı (en az {a.en_az_aralik} dk beklenmeli); tarama atlandı.")
        return 0
    baslangic = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    il_filtresi = {i.strip().lower() for i in a.il} if a.il else None
    try:
        sonuc, haric = asyncio.run(tara(a.taban_url, il_filtresi, a.es_zamanli, a.bekleme,
                                        a.html_kaydet, not a.belde_haric, baslangic))
    except ErisimYok as e:
        print(f"Tarama yapılamadı, veri değiştirilmedi: {e}", file=sys.stderr)
        return ERISIM_YOK_KODU
    except Exception as e:  # noqa: BLE001
        print(f"Tarama başarısız, veri değiştirilmedi: {e}", file=sys.stderr)
        return 1

    basarili = sum(1 for b in sonuc.belediyeler if b.hizmetler is not None)
    if sonuc.belediyeler and basarili / len(sonuc.belediyeler) < 0.5:
        print(f"Belediyelerin yarısından fazlası okunamadı ({basarili}/{len(sonuc.belediyeler)}); "
              "erişim engellenmiş olabilir. Veri değiştirilmedi.", file=sys.stderr)
        return 1

    ozet = kaydet(a.veri_dizini, sonuc, haric, baslangic)
    ozet_yazdir(ozet)
    if a.olay_dosyasi:
        _yaz(a.olay_dosyasi, ozet["olaylar"])
    return 0
