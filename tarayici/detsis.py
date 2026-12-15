"""DETSİS (Devlet Teşkilatı Merkezi Kayıt Sistemi) belediye listesini e-Belediye taramasının kullanacağı biçime çevirir.

    python -m tarayici.detsis detsis_belediyeler.csv

CSV (';' ile ayrılmış): birim_id, ad, web, il, ilce, eposta, telefon, kunye. Yalnız kurum kimliği (DETSİS no), ad,
il, ilçe ve internet sitesi alınır; e-posta, telefon ve adres alanları dosyaya yazılmaz (bazı belde belediyeleri kişisel
e-posta adresi kullanır). Sonuç tarayici/detsis_belediyeler.json dosyasına yazılır. Ayrıntılar: belgeler/ebelediye.md
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

from .metin import sadelestir

DOSYA = Path(__file__).parent / "detsis_belediyeler.json"


def _il_adlari() -> dict[str, str]:
    veri = json.loads((Path(__file__).parent / "ilceler.json").read_text("utf-8"))
    return {sadelestir(il): il for il in veri["iller"]}


def _baslik(metin: str) -> str:
    """'EREĞLİ' -> 'Ereğli' (Türkçe büyük/küçük harf)."""
    def kelime(k: str) -> str:
        return k[:1] + k[1:].replace("I", "ı").replace("İ", "i").lower()
    return " ".join(kelime(k) for k in metin.split())


def belediye_adi(detsis_adi: str) -> str:
    """'Adana Büyükşehir Belediye Başkanlığı' -> 'Adana Büyükşehir Belediyesi'."""
    ad = re.sub(r"\s+", " ", detsis_adi).strip()
    return re.sub(r"\s*Belediye Başkanlığı$", " Belediyesi", ad).strip()


def site_adresi(web: str) -> str | None:
    """DETSİS'teki internet adresini düzeltir: 'www.x.bel.tr' -> 'https://www.x.bel.tr/'.
    Yanlış girilmiş kayıtlar ('www@mut.bel.tr', 'info@.erentepe.bel.tr') alan adına indirgenir."""
    w = (web or "").strip().replace(" ", "")
    if not w:
        return None
    if "@" in w:
        w = w.rsplit("@", 1)[1].lstrip(".")
    # Önce https denenir; açılmazsa tarayıcı (Getirici) kendiliğinden http'ye düşer.
    w = "https://" + re.sub(r"^https?://", "", w, flags=re.I)
    if not re.match(r"^https?://[\w-]+(\.[\w-]+)+(:\d+)?(/.*)?$", w, re.I):
        return None
    return w if "/" in w.split("://", 1)[1] else w + "/"


def cevir(csv_yolu: Path) -> list[dict]:
    iller = _il_adlari()
    sonuc = []
    with csv_yolu.open(encoding="utf-8-sig", newline="") as f:
        for satir in csv.DictReader(f, delimiter=";"):
            il = iller.get(sadelestir(satir["il"]))
            if not il:
                print(f"Bilinmeyen il, atlandı: {satir['il']} ({satir['birim_id']})", file=sys.stderr)
                continue
            sonuc.append({"detsis": satir["birim_id"].strip(), "ad": belediye_adi(satir["ad"]), "il": il,
                          "ilce": _baslik(satir["ilce"].strip()), "web": site_adresi(satir["web"])})
    return sorted(sonuc, key=lambda k: (sadelestir(k["il"]), sadelestir(k["ad"]), k["detsis"]))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tarayici.detsis", description=__doc__.splitlines()[0])
    p.add_argument("csv", type=Path, help="DETSİS'ten alınan belediye listesi (CSV)")
    p.add_argument("--cikti", type=Path, default=DOSYA)
    a = p.parse_args(argv)
    liste = cevir(a.csv)
    a.cikti.write_text(json.dumps({
        "_aciklama": "DETSİS belediye listesi (yalnız kurum no, ad, il, ilçe, internet sitesi). "
                     "python -m tarayici.detsis <csv> ile üretilir; elle düzenlemeyin. Ayrıntılar: belgeler/ebelediye.md",
        "belediyeler": liste}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"{len(liste)} belediye yazıldı ({sum(1 for k in liste if k['web'])} tanesinin sitesi var): {a.cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
