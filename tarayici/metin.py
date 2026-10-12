"""Türkçe metin yardımcıları: karşılaştırma için sadeleştirme."""

import re

_TR_KUCUK = str.maketrans({"I": "ı", "İ": "i"})
_ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def kucult(metin: str) -> str:
    return metin.translate(_TR_KUCUK).lower()


def sadelestir(metin: str) -> str:
    """'Yıldırım Belediyesi' -> 'yildirim belediyesi' (eşleştirme anahtarı)."""
    metin = kucult(metin).translate(_ASCII)
    metin = re.sub(r"[^a-z0-9]+", " ", metin)
    return metin.strip()


def bosluk_temizle(metin: str) -> str:
    return re.sub(r"\s+", " ", metin or "").strip()
