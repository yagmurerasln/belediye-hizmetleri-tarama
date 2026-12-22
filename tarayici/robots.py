"""robots.txt denetimi (RFC 9309) ve sunucu başına istek aralığı.

Python'un urllib.robotparser modülü '*' ve '$' joker karakterlerini tanımaz ve ilk uyan kuralı uygular; RFC 9309
ise en uzun (en özel) kuralın geçerli olmasını ister. Bu yüzden kurallar burada okunur:

- Tarayıcının ürün adına ('BelediyeHizmetleriTarama') uyan gruplar, yoksa '*' grupları uygulanır; aynı ada uyan
  birden çok grup birleştirilir.
- Bir adrese uyan kurallardan en uzunu geçerlidir; Allow ile Disallow aynı uzunluktaysa Allow kazanır.
- '*' her karakter dizisine, sondaki '$' adresin sonuna uyar. Boş 'Disallow:' hiçbir şeyi engellemez.
- 'Crawl-delay' uyulur (en fazla EN_UZUN_BEKLEME saniye); yoksa aynı sunucuya iki sayfa arasında
  varsayılan bekleme uygulanır.

robots.txt okunamazsa:
- 4xx (401 ve 403 dahil): dosya yok sayılır, her yere izin var (RFC 9309, 2.3.1.3: 400-499 "erişilemez" demektir
  ve tarayıcı her kaynağa erişebilir; Google da böyle davranır). Bazı portal yazılımları oturum açılmamış her isteğe,
  robots.txt dahil, 401 döndürür; bu bir tarama yasağı değildir. Sayfanın kendisi açılmıyorsa zaten okunamaz.
- 5xx, zaman aşımı, bağlantı hatası: sunucu geçici olarak hiç taranmaz (RFC 9309: "tamamen yasak" sayılır).
Kurallar bir çalıştırma boyunca önbellekte tutulur (RFC 9309 en fazla 24 saat önerir; taramalar daha kısadır).
"""

import asyncio
import re
import time
from dataclasses import dataclass, field
from urllib.parse import unquote, urlsplit

import httpx

URUN_ADI = "BelediyeHizmetleriTarama"
EN_BUYUK_BOYUT = 500 * 1024   # RFC 9309: en az 500 KiB okunmalı; fazlası yok sayılır
EN_UZUN_BEKLEME = 60.0        # Crawl-delay bundan büyükse bu kadar beklenir


@dataclass
class Kural:
    izin: bool
    desen: str
    _regex: re.Pattern = field(init=False, repr=False)

    def __post_init__(self):
        desen = _normallestir(self.desen)
        sonda = desen.endswith("$")
        govde = desen[:-1] if sonda else desen
        self._regex = re.compile(".*".join(re.escape(p) for p in govde.split("*")) + ("$" if sonda else ""))

    @property
    def uzunluk(self) -> int:
        return len(self.desen)

    def uyar_mi(self, yol: str) -> bool:
        return bool(self._regex.match(yol))


@dataclass
class Grup:
    ajanlar: list[str] = field(default_factory=list)
    kurallar: list[Kural] = field(default_factory=list)
    bekleme: float | None = None


def _normallestir(yol: str) -> str:
    """Yüzde kodlamasını karşılaştırma için aç: '/%C3%B6deme' ile '/ödeme' aynı yoldur ('%2F' ayrıca korunur)."""
    return unquote(yol.replace("%2F", "%252F").replace("%2f", "%252F"))


def ayristir(metin: str) -> list[Grup]:
    """robots.txt metnini gruplara ayırır."""
    gruplar: list[Grup] = []
    grup: Grup | None = None
    kural_geldi = False
    for satir in metin.splitlines():
        satir = satir.split("#", 1)[0].strip()
        if ":" not in satir:
            continue
        anahtar, deger = (s.strip() for s in satir.split(":", 1))
        anahtar = anahtar.lower()
        if anahtar == "user-agent":
            # Kurallardan sonra gelen User-agent yeni grup başlatır; art arda gelenler aynı gruptadır.
            if grup is None or kural_geldi:
                grup = Grup()
                gruplar.append(grup)
                kural_geldi = False
            grup.ajanlar.append(deger.split("/")[0].strip().lower())
        elif grup is None:
            continue  # User-agent'tan önceki kurallar hiçbir gruba ait değildir
        elif anahtar in ("allow", "disallow"):
            kural_geldi = True
            if deger:
                grup.kurallar.append(Kural(anahtar == "allow", deger))
        elif anahtar == "crawl-delay":
            kural_geldi = True
            try:
                grup.bekleme = max(0.0, float(deger))
            except ValueError:
                pass
    return gruplar


@dataclass
class Kurallar:
    kurallar: list[Kural] = field(default_factory=list)
    bekleme: float | None = None
    hepsi_yasak: bool = False
    neden: str | None = None   # hepsi_yasak ise nedeni (robots.txt okunamadı / erişim reddedildi)

    @classmethod
    def metinden(cls, metin: str, ajan: str = URUN_ADI) -> "Kurallar":
        gruplar = ayristir(metin)
        ajan = ajan.lower()
        uyan = [g for g in gruplar if ajan in g.ajanlar] or [g for g in gruplar if "*" in g.ajanlar]
        beklemeler = [g.bekleme for g in uyan if g.bekleme is not None]
        return cls([k for g in uyan for k in g.kurallar], max(beklemeler) if beklemeler else None)

    def izinli_mi(self, url: str) -> bool:
        if self.hepsi_yasak:
            return False
        p = urlsplit(url)
        yol = (p.path or "/") + (f"?{p.query}" if p.query else "")
        if yol == "/robots.txt":
            return True
        yol = _normallestir(yol)
        uyan = [k for k in self.kurallar if k.uyar_mi(yol)]
        if not uyan:
            return True
        # En uzun desen kazanır; eşitlikte Allow (True > False).
        return max(uyan, key=lambda k: (k.uzunluk, k.izin)).izin


def kok(url: str) -> str:
    """'https://ebelediye.x.bel.tr:8443/a/b' -> 'https://ebelediye.x.bel.tr:8443' (robots.txt kökü ayrıdır)."""
    p = urlsplit(url)
    return f"{p.scheme}://{p.netloc}".lower()


class RobotsDenetcisi:
    """Sunucuların robots.txt kurallarını indirir, önbellekte tutar ve sunucu başına istek aralığını uygular."""

    def __init__(self, http: httpx.AsyncClient, ajan: str = URUN_ADI, varsayilan_bekleme: float = 1.0):
        self.http, self.ajan, self.varsayilan_bekleme = http, ajan, varsayilan_bekleme
        self._kurallar: dict[str, Kurallar] = {}
        self._kilitler: dict[str, asyncio.Lock] = {}
        self._son_istek: dict[str, float] = {}

    def _kilit(self, anahtar: str) -> asyncio.Lock:
        return self._kilitler.setdefault(anahtar, asyncio.Lock())

    async def kurallar(self, url: str) -> Kurallar:
        k = kok(url)
        if k in self._kurallar:
            return self._kurallar[k]
        async with self._kilit("robots " + k):  # aynı sunucunun robots.txt'si bir kez indirilir
            if k not in self._kurallar:
                self._kurallar[k] = await self._indir(k)
        return self._kurallar[k]

    async def _indir(self, k: str) -> Kurallar:
        try:
            y = await self.http.get(f"{k}/robots.txt", headers={"Accept": "text/plain,*/*"},
                                    timeout=httpx.Timeout(15, connect=8), follow_redirects=True)
        except httpx.HTTPError as e:
            return Kurallar(hepsi_yasak=True, neden=f"robots.txt okunamadı ({e.__class__.__name__}); sunucu taranmadı")
        if 400 <= y.status_code < 500:
            return Kurallar()
        if y.status_code >= 300:  # 5xx ya da çözülemeyen yönlendirme
            return Kurallar(hepsi_yasak=True, neden=f"robots.txt okunamadı (HTTP {y.status_code}); sunucu taranmadı")
        metin = y.content[:EN_BUYUK_BOYUT].decode(y.encoding or "utf-8", errors="replace")
        return Kurallar.metinden(metin, self.ajan)

    async def izinli_mi(self, url: str) -> bool:
        if not url.startswith(("http://", "https://")):
            return True
        return (await self.kurallar(url)).izinli_mi(url)

    async def yasak_nedeni(self, url: str) -> str | None:
        """Adres taranamıyorsa nedeni, taranabiliyorsa None."""
        k = await self.kurallar(url)
        if k.izinli_mi(url):
            return None
        return k.neden or "robots.txt taramaya izin vermiyor"

    async def bekleme(self, url: str) -> float:
        b = (await self.kurallar(url)).bekleme
        return min(EN_UZUN_BEKLEME, b if b is not None else self.varsayilan_bekleme)

    async def sira_bekle(self, url: str) -> None:
        """Aynı sunucuya bir önceki istekten bu yana en az 'bekleme' saniye geçmesini bekler."""
        k, aralik = kok(url), await self.bekleme(url)
        async with self._kilit("sira " + k):
            kalan = self._son_istek.get(k, float("-inf")) + aralik - time.monotonic()
            if kalan > 0:
                await asyncio.sleep(kalan)
            self._son_istek[k] = time.monotonic()
