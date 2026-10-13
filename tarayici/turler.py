"""Belediyenin türünü (büyükşehir / il / ilçe / belde) belirler."""

import json
import re
from functools import lru_cache
from pathlib import Path

from .metin import sadelestir

BUYUKSEHIR = "buyuksehir"
IL = "il"
ILCE = "ilce"
BELDE = "belde"


@lru_cache
def _referans():
    veri = json.loads((Path(__file__).parent / "ilceler.json").read_text("utf-8"))
    iller = {sadelestir(il): il for il in veri["iller"]}
    ilceler = {il: {sadelestir(i) for i in liste} for il, liste in veri["iller"].items()}
    buyuksehirler = set(veri["buyuksehirler"])
    return iller, ilceler, buyuksehirler


def il_adi_bul(metin: str) -> str | None:
    """'bursa', 'Bursa Belediyeleri' veya 'bursa-belediyeleri' -> 'Bursa'."""
    iller, _, _ = _referans()
    anahtar = sadelestir(metin)
    anahtar = re.sub(r"\s*belediyeleri$", "", anahtar)
    return iller.get(anahtar)


def il_sayfalari() -> dict[str, str]:
    """81 ilin adından il sayfası adresleri: {'kahramanmaras': 'Kahramanmaraş'} -> /kahramanmaras-belediyeleri."""
    iller, _, _ = _referans()
    return {anahtar.replace(" ", "-"): il for anahtar, il in iller.items()}


def tur_belirle(il: str, belediye_adi: str) -> str:
    _, ilceler, buyuksehirler = _referans()
    ad = sadelestir(belediye_adi)
    ad = re.sub(r"\s*belediyesi$", "", ad)
    il_s = sadelestir(il)

    if "buyuksehir" in ad:
        return BUYUKSEHIR
    if ad == il_s:
        # Büyükşehir olmayan ilde il adını taşıyan belediye il (merkez) belediyesidir.
        return IL if il not in buyuksehirler else BUYUKSEHIR

    adaylar = [ad]
    if ad.startswith(il_s + " "):
        # Örn. 'Bursa Yıldırım' -> 'Yıldırım'
        adaylar.append(ad[len(il_s) + 1:])
    if any(a in ilceler.get(il, ()) for a in adaylar):
        return ILCE
    # e-Devlet bazı ilçe belediyelerini ön ekle yazar: 'Karadeniz Ereğli' (Zonguldak'ın Ereğli ilçesi)
    if any(ad.endswith(" " + ilce) for ilce in ilceler.get(il, ())):
        return ILCE
    return BELDE
