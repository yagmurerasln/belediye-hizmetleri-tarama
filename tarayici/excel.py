"""Taramada bulunan değişiklikleri kullanıcının Excel çalışmasına (e-devlet çalışması.xlsm) işler.

Dosyanın biçimine dokunmadan yalnızca ilgili hücreler değiştirilir:
  * Hizmet eklendi    -> belediye sütununa "X" (satır yoksa hizmet kendi kategorisinin altına eklenir)
  * Hizmet kaldırıldı -> "X" silinir
  * Hizmet adı değişti -> satırdaki ad güncellenir
  * Kuruma ait sitedeki hizmet eklendi -> X konur ve hücre açık yeşile boyanır; satırı yoksa "Kuruma Ait İnternet
    Sitesi Üzerinden Sunulan Hizmetler" başlığı altına satır eklenir (başlık yoksa oluşturulur)
  * Kuruma ait sitedeki hizmet kaldırıldı -> X ve renk kaldırılır (renk yalnız otomatik boyanmış hücrelerde)
  * Belediyenin hizmet sayısı (4. satır, büyükşehir başlıkları, bölge ve il tabloları) güncellenir
Değişen her hücreye tarihli bir not eklenir ve 'Otomatik Güncellemeler' sayfasına kayıt düşülür.
Son güncellemede değişen hücreler renkli dolguyla işaretlenir (yeşil: eklendi, kırmızı: kaldırıldı,
sarı: ad/sayı değişti). Bir sonraki güncellemede eski dolgular kaldırılıp hücrelerin önceki biçimi geri yüklenir.

Kullanım:
  python -m tarayici.excel --dosya excel/e-devlet-calismasi.xlsm --olaylar yeni_olaylar.json \\
      --durum docs/veri/durum.json --rapor excel_rapor.json
  Tüm dosyayı taramadaki duruma eşitlemek için: --esitle (olaylar dosyası yoksa boş geçilir)
"""

import argparse
import json
import re
import sys
from copy import copy
from datetime import datetime, timedelta, timezone
from pathlib import Path

import openpyxl
from openpyxl.comments import Comment
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from .ayristir import GRUP_ADLARI, KURUM, hizmet_anahtari, hizmet_sayisi
from .metin import bosluk_temizle, sadelestir

TR_SAATI = timezone(timedelta(hours=3))
YAZAR = "Otomatik tarama"
KAYIT_SAYFASI = "Otomatik Güncellemeler"
VURGU_SAYFASI = "_Son Vurgular"  # gizli: son vurgulanan hücreler ve önceki dolguları
VURGU_RENKLERI = {"eklendi": "C6EFCE", "kaldirildi": "FFC7CE", "degisti": "FFEB9C"}
# 'Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler' (örn. CİMER'e giden Bilgi Edinme): X verilmez, hücre bu
# renkle boyanır (sitedeki renkle aynı). Boyanırken not ve kayıt eklenmez; hizmet kaldırılınca renk de kaldırılır.
KURUM_RENGI = "E2EFDA"
# Gizli sayfa: otomatik boyanan kuruma ait hizmet hücreleri (sayfa, belediye, hizmet anahtarı). Yalnız bu
# hücrelerin rengi kaldırılır; aynı renkle elle boyanmış hücrelere dokunulmaz. Satır eklense de geçerli kalması
# için adres yerine belediye ve hizmet anahtarı tutulur.
KURUM_SAYFASI = "_Kurum Hücreleri"
ESLESME_DOSYASI = Path(__file__).resolve().parent.parent / "excel" / "eslesme.json"

# X matrisi içeren sayfalar. Bulunmayan sayfa atlanır.
MATRIS_SAYFALARI = [
    {"ad": "e-devlet hizmetleri", "tur": "ilce", "baslik_satiri": 3, "il_satiri": 2, "sayi_satiri": 4,
     "ilk_veri": 5, "kategorili": True},
    {"ad": "e-devlet hizmetleri (2)", "tur": "ilce", "baslik_satiri": 3, "il_satiri": 2, "sayi_satiri": None,
     "ilk_veri": 5, "kategorili": False},
    {"ad": "BŞ E DEVLET", "tur": "buyuksehir", "baslik_satiri": 1, "il_satiri": None, "sayi_satiri": "baslik",
     "ilk_veri": 3, "kategorili": False},
]
# Sadece hizmet sayısı tutan sayfalar: (İl, İlçe Belediyesi, e-Devlet Hizmet Sayısı) üçlüleri
UCLU_SAYI_SAYFALARI = ["bölgeler yatay tablo", "bölgeler dikey tablo"]
# (Belediye adı, Hizmet Sayısı) ikilileri
IKILI_SAYI_SAYFALARI = ["il belediyeleri e devlet"]

KISALTMALAR = {"g antep": "gaziantep", "k maras": "kahramanmaras", "trab": "trabzon"}


def _bugun() -> str:
    return datetime.now(TR_SAATI).strftime("%d.%m.%Y")


def _x_mi(deger) -> bool:
    return str(deger or "").strip().upper() == "X"


def esdeger_anahtar(anahtar: str) -> str:
    """'cevre-ve-temizlik-vergisi-bildirimi' ile 'cevre-temizlik-vergisi-bildirimi' aynı satırdır."""
    return "-".join(w for w in anahtar.split("-") if w not in ("ve", "ile"))


def _ad(b: dict) -> str:
    """'Yıldırım Belediyesi' -> 'yildirim'."""
    return sadelestir(b["ad"]).removesuffix(" belediyesi").removesuffix(" buyuksehir")


class Belediyeler:
    """Excel'deki belediye adlarını taramadaki belediyelerle eşleştirir."""

    def __init__(self, durum: dict):
        self.durum = durum

    def bul(self, ad: str, il: str | None = None, tur: str = "ilce") -> str | None:
        ad_s = sadelestir(re.sub(r"\d+\s*$", "", str(ad)))
        ad_s = KISALTMALAR.get(ad_s, ad_s)
        if tur == "buyuksehir":
            for slug, b in self.durum.items():
                if b["tur"] == "buyuksehir" and sadelestir(b["il"]) == ad_s:
                    return slug
            return None
        il_s = KISALTMALAR.get(sadelestir(il or ""), sadelestir(il or ""))
        adaylar = []
        for slug, b in self.durum.items():
            bad = _ad(b)
            il_b = sadelestir(b["il"])
            if bad == ad_s or bad == f"{il_b} {ad_s}":
                adaylar.append((slug, il_b))
        if len(adaylar) > 1 and il_s:
            adaylar = [a for a in adaylar if a[1].startswith(il_s[:4])]
        return adaylar[0][0] if len(adaylar) == 1 else None

    def hizmet_sayisi(self, slug: str) -> int:
        """e-Devlet'teki gibi: Kimlik Doğrulama hizmetleri tek tek sayılır, Kuruma Ait hizmetler sayılmaz."""
        return hizmet_sayisi(h.get("grup") for h in self.durum[slug]["hizmetler"].values())

    def kurum_mu(self, slug: str, anahtar: str) -> bool:
        """Hizmet belediyede 'Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler' başlığı altında mı."""
        return self.durum.get(slug, {}).get("hizmetler", {}).get(anahtar, {}).get("grup") == KURUM


def _birlesik_deger(ws, satir: int, sutun: int):
    """Birleştirilmiş hücre içindeyse aralığın sol üst değerini döner."""
    for aralik in ws.merged_cells.ranges:
        if aralik.min_row <= satir <= aralik.max_row and aralik.min_col <= sutun <= aralik.max_col:
            return ws.cell(aralik.min_row, aralik.min_col).value
    return ws.cell(satir, sutun).value


def satir_ekle(ws, idx: int, sablon: int):
    """idx konumuna, sablon satırının biçimiyle boş bir satır ekler.

    openpyxl'in insert_rows'u birleştirilmiş hücreleri, satır yüksekliklerini ve otomatik filtreyi
    kaydırmaz; bunlar burada elle kaydırılır.
    """
    birlesikler = list(ws.merged_cells.ranges)
    kaydirilacak = []
    for aralik in birlesikler:
        if aralik.max_row >= idx:
            ws.unmerge_cells(str(aralik))
            kaydirilacak.append(aralik)
    yukseklikler = {r: d.height for r, d in ws.row_dimensions.items() if r >= idx and d.height is not None}
    sablon_yukseklik = ws.row_dimensions[sablon].height

    ws.insert_rows(idx)

    for aralik in kaydirilacak:
        min_r = aralik.min_row + (1 if aralik.min_row >= idx else 0)
        ws.merge_cells(start_row=min_r, start_column=aralik.min_col,
                       end_row=aralik.max_row + 1, end_column=aralik.max_col)
    for r in sorted(yukseklikler, reverse=True):
        ws.row_dimensions[r + 1].height = yukseklikler[r]
    ws.row_dimensions[idx].height = sablon_yukseklik
    kaynak = sablon + (1 if sablon >= idx else 0)
    for sutun in range(1, ws.max_column + 1):
        ws.cell(idx, sutun)._style = copy(ws.cell(kaynak, sutun)._style)
    if ws.auto_filter.ref:
        bas, son = ws.auto_filter.ref.split(":")
        m = re.match(r"([A-Z]+)(\d+)", son)
        if int(m.group(2)) >= idx - 1:
            ws.auto_filter.ref = f"{bas}:{m.group(1)}{int(m.group(2)) + 1}"


def kategori_puani(kategori: str, baslik: str) -> int:
    """e-Devlet kategorisi ('Arsa ve İmar') ile Excel başlığı ('ARSA VE İMAR HİZMETLERİ') benzerliği."""
    dolgu = {"ve", "hizmet", "hizmetler", "hizmetleri", "islemleri", "islemler"}
    k = [w for w in sadelestir(kategori).split() if len(w) > 2 and w not in dolgu]
    b = [w for w in sadelestir(baslik).split() if len(w) > 2 and w not in dolgu]
    return sum(1 for w in k if any(x[:5] == w[:5] for x in b))


class MatrisSayfasi:
    def __init__(self, ws, ayar: dict, belediyeler: Belediyeler, esleme: dict, haric_adlar: set[str]):
        self.ws, self.ayar, self.bel, self.esleme, self.haric_adlar = ws, ayar, belediyeler, esleme, haric_adlar
        self.uyarilar: list[str] = []
        self._sutunlari_bul()
        self.yenile()

    def _sutunlari_bul(self):
        ws, a = self.ws, self.ayar
        self.sutunlar: dict[str, int] = {}
        for sutun in range(2, ws.max_column + 1):
            ad = ws.cell(a["baslik_satiri"], sutun).value
            if not ad or not str(ad).strip():
                continue
            il = _birlesik_deger(ws, a["il_satiri"], sutun) if a["il_satiri"] else None
            slug = self.bel.bul(str(ad), str(il or ""), a["tur"])
            if slug:
                self.sutunlar[slug] = sutun
            elif sadelestir(str(ad)) not in ("sorumlu mudurluk", "mis karsiligi olan bilgi"):
                self.uyarilar.append(f"{a['ad']}: '{str(ad).strip()}' sütunu taramadaki bir belediyeyle eşleşmedi")
        self.son_veri_sutunu = max(self.sutunlar.values(), default=1)

    def _anahtar(self, etiket: str) -> str | None:
        s = sadelestir(etiket)
        if s in self.haric_adlar:
            return None
        return self.esleme.get(s) or s.replace(" ", "-")

    def yenile(self):
        """Satırları yeniden okur (satır eklendikten sonra çağrılır)."""
        ws, a = self.ws, self.ayar
        self.satirlar: dict[str, int] = {}
        self.satir_anahtari: dict[int, str] = {}   # satır -> asıl anahtar
        self.bolumler: list[tuple[str, int]] = []   # (başlık, satır)
        self.son_satir = a["ilk_veri"] - 1
        haric = False
        for r in range(a["ilk_veri"], ws.max_row + 1):
            etiket = ws.cell(r, 1).value
            if etiket is None or not str(etiket).strip():
                continue
            etiket = str(etiket)
            if a["kategorili"] and self._bolum_basligi_mi(r):
                haric = sadelestir(etiket) in {sadelestir(h) for h in self.esleme_haric}
                self.bolumler.append((etiket, r))
                continue
            self.son_satir = max(self.son_satir, r)
            if haric:
                continue
            anahtar = self._anahtar(etiket)
            if anahtar:
                self.satirlar.setdefault(anahtar, r)
                self.satir_anahtari.setdefault(r, anahtar)
                self.satirlar.setdefault(esdeger_anahtar(anahtar), r)

    def satir(self, anahtar: str) -> int | None:
        return self.satirlar.get(anahtar) or self.satirlar.get(esdeger_anahtar(anahtar))

    esleme_haric: list[str] = []

    def _bolum_basligi_mi(self, r: int) -> bool:
        if not self.ws.cell(r, 1).font.b:
            return False
        return not any(_x_mi(self.ws.cell(r, s).value) for s in self.sutunlar.values())

    # --- Satır ekleme -------------------------------------------------------------------------
    def ekleme_yeri(self, kategori: str | None) -> tuple[int, int]:
        """(eklenecek satır, biçim alınacak satır)."""
        if not self.ayar["kategorili"] or not self.bolumler:
            return self.son_satir + 1, self.son_satir
        gecerli = [(b, r) for b, r in self.bolumler
                   if sadelestir(b) not in {sadelestir(h) for h in self.esleme_haric}]
        secilen = None
        if kategori:
            puanlar = [(kategori_puani(kategori, b), r) for b, r in gecerli]
            en_iyi = max(puanlar, default=(0, None))
            if en_iyi[0] > 0:
                secilen = en_iyi[1]
        if secilen is None:
            # Kategori bulunamazsa hariç tutulan bölümden ('EKLENECEK HİZMETLER') önceki son bölüm.
            ilk_haric = min((r for b, r in self.bolumler if (b, r) not in gecerli), default=None)
            adaylar = [r for _, r in gecerli if ilk_haric is None or r < ilk_haric]
            secilen = max(adaylar) if adaylar else gecerli[-1][1]
        sonraki = min((r for _, r in self.bolumler if r > secilen), default=self.son_satir + 1)
        son_dolu = max((r for r in range(secilen + 1, sonraki) if self.ws.cell(r, 1).value), default=secilen)
        if son_dolu > secilen:
            return son_dolu + 1, son_dolu
        # Bölüm boş (yeni eklenmiş başlık): biçim, başlık değil, önceki bölümün son hizmet satırından alınır.
        basliklar = {r for _, r in self.bolumler}
        onceki = max((r for r in range(self.ayar["ilk_veri"], secilen)
                      if self.ws.cell(r, 1).value and r not in basliklar), default=secilen + 1)
        return secilen + 1, onceki


class Guncelleyici:
    def __init__(self, wb, durum: dict, esleme: dict, kategori_bul=None):
        self.wb = wb
        self.bel = Belediyeler(durum)
        self.esleme = esleme.get("satirlar", {})
        self.haric_bolumler = esleme.get("haric_bolumler", [])
        self.kategori_bul = kategori_bul or (lambda slug, baslik: None)
        self.kayitlar: list[dict] = []
        self.renklendi = False  # kuruma ait hizmet hücresi boyandı (kayıt düşülmez ama dosya kaydedilir)
        self.uyarilar: list[str] = []
        self.tarih = _bugun()
        MatrisSayfasi.esleme_haric = self.haric_bolumler
        self.haric_adlar = self._haric_adlari()
        self.sayfalar = [MatrisSayfasi(wb[a["ad"]], a, self.bel, self.esleme, self.haric_adlar)
                         for a in MATRIS_SAYFALARI if a["ad"] in wb.sheetnames]
        for s in self.sayfalar:
            self.uyarilar += s.uyarilar
        self.kurum_hucreleri = self._kurum_hucrelerini_oku()

    def _haric_adlari(self) -> set[str]:
        """'EKLENECEK HİZMETLER' gibi bölümlerdeki satır adları; diğer sayfalarda da dokunulmaz."""
        adlar = set()
        ana = next((a for a in MATRIS_SAYFALARI if a["kategorili"] and a["ad"] in self.wb.sheetnames), None)
        if not ana:
            return adlar
        ws = self.wb[ana["ad"]]
        haric = False
        hb = {sadelestir(h) for h in self.haric_bolumler}
        for r in range(ana["ilk_veri"], ws.max_row + 1):
            etiket = ws.cell(r, 1).value
            if not etiket:
                continue
            if ws.cell(r, 1).font.b and not any(_x_mi(ws.cell(r, s).value) for s in range(2, ws.max_column + 1)):
                haric = sadelestir(str(etiket)) in hb
                continue
            if haric:
                adlar.add(sadelestir(str(etiket)))
        return adlar

    def _kaydet(self, ws, hucre, slug, hizmet, islem):
        b = self.bel.durum.get(slug, {})
        self.kayitlar.append({"tarih": self.tarih, "sayfa": ws.title, "hucre": hucre.coordinate,
                              "belediye": b.get("ad", slug), "hizmet": hizmet, "islem": islem})

    def _kayitlari_kaydir(self, sayfa: str, idx: int):
        """Araya satır eklenince daha önce kaydedilen hücre adreslerini de kaydır."""
        for k in self.kayitlar:
            m = re.match(r"([A-Z]+)(\d+)$", k["hucre"])
            if k["sayfa"] == sayfa and m and int(m.group(2)) >= idx:
                k["hucre"] = f"{m.group(1)}{int(m.group(2)) + 1}"

    def _not(self, hucre, metin):
        eski = hucre.comment.text + "\n" if hucre.comment else ""
        hucre.comment = Comment(f"{eski}{self.tarih}: {metin} ({YAZAR})", YAZAR, width=260, height=90)

    # --- Olaylar ------------------------------------------------------------------------------
    def uygula(self, olaylar: list[dict]):
        etkilenen: set[str] = set()
        adi_degisen: set[tuple[str, str]] = set()
        for o in olaylar:
            tur = o["tur"]
            if tur not in ("HIZMET_EKLENDI", "HIZMET_KALDIRILDI", "HIZMET_ADI_DEGISTI"):
                continue
            etkilenen.add(o["belediye"])
            for s in self.sayfalar:
                if o["belediye"] not in s.sutunlar:
                    if tur == "HIZMET_ADI_DEGISTI" and "eski_anahtar" in o:
                        self._ad_degistir(s, o, adi_degisen)
                    continue
                if tur == "HIZMET_EKLENDI":
                    self._ekle(s, o)
                elif tur == "HIZMET_KALDIRILDI":
                    self._kaldir(s, o)
                elif "eski_anahtar" in o:
                    self._ad_degistir(s, o, adi_degisen)
        # Sayılar tüm belediyeler için taramadaki duruma eşitlenir (yalnız farklı olan hücreler yazılır): olay üretmeyen
        # değişiklikler de (örn. ayrıştırıcı sürümü değişince sessizce eklenen kuruma ait hizmetler) sayıya yansır.
        self._sayilari_guncelle(etkilenen | set(self.bel.durum))
        return self.kayitlar

    def _kurum_hucrelerini_oku(self) -> set[tuple[str, str, str]]:
        if KURUM_SAYFASI not in self.wb.sheetnames:
            # Gizli sayfa eklenmeden önce boyanmış hücreler: renkli ve durumda kuruma ait olanlar kayda alınır.
            bulunan = set()
            for s in self.sayfalar:
                for slug, sutun in s.sutunlar.items():
                    for r, anahtar in s.satir_anahtari.items():
                        dolgu = s.ws.cell(r, sutun).fill
                        if (dolgu.fill_type == "solid" and str(dolgu.fgColor.rgb).endswith(KURUM_RENGI)
                                and self.bel.kurum_mu(slug, anahtar)):
                            bulunan.add((s.ws.title, slug, anahtar))
            return bulunan
        return {(str(a), str(b), str(c)) for a, b, c, *_ in self.wb[KURUM_SAYFASI].iter_rows(min_row=2, values_only=True)
                if a and b and c}

    def kurum_sayfasini_yaz(self):
        if KURUM_SAYFASI in self.wb.sheetnames:
            self.wb.remove(self.wb[KURUM_SAYFASI])
        if not self.kurum_hucreleri:
            return
        ws = self.wb.create_sheet(KURUM_SAYFASI)
        ws.sheet_state = "hidden"
        ws.append(["Sayfa", "Belediye", "Hizmet anahtarı"])
        for satir in sorted(self.kurum_hucreleri):
            ws.append(list(satir))

    def _renklendir(self, s: MatrisSayfasi, r: int, slug: str):
        """Kuruma ait sitedeki hizmet hücresi (X'e ek olarak) açık yeşile boyanır ve boyandığı kaydedilir."""
        hucre = s.ws.cell(r, s.sutunlar[slug])
        if not (hucre.fill.fill_type == "solid" and str(hucre.fill.fgColor.rgb).endswith(KURUM_RENGI)):
            hucre.fill = PatternFill("solid", fgColor=KURUM_RENGI)
            self.renklendi = True
        anahtar = (s.ws.title, slug, s.satir_anahtari.get(r, ""))
        if anahtar[2] and anahtar not in self.kurum_hucreleri:
            self.kurum_hucreleri.add(anahtar)
            self.renklendi = True

    def _kurum_rengini_kaldir(self, s: MatrisSayfasi, r: int, slug: str, baslik: str, islem: str | None,
                              neden: str = "Kuruma ait sitedeki hizmet e-Devlet'ten kaldırıldı") -> bool:
        """Otomatik boyanmış kuruma ait hizmet hücresinin rengini kaldırır (hizmet artık kuruma ait değil ya da yok).

        islem None ise not ve kayıt düşülmez (aynı hücre için X kaldırma kaydı zaten yazılmıştır)."""
        anahtar = (s.ws.title, slug, s.satir_anahtari.get(r, ""))
        if anahtar not in self.kurum_hucreleri:
            return False
        self.kurum_hucreleri.discard(anahtar)
        self.renklendi = True
        hucre = s.ws.cell(r, s.sutunlar[slug])
        if hucre.fill.fill_type == "solid" and str(hucre.fill.fgColor.rgb).endswith(KURUM_RENGI):
            hucre.fill = PatternFill(fill_type=None)
            if islem:
                self._not(hucre, f"{neden}, renk kaldırıldı")
                self._kaydet(s.ws, hucre, slug, baslik, islem)
        return True

    def _ekle(self, s: MatrisSayfasi, o: dict):
        r = s.satir(o["anahtar"])
        if r is None:
            self._yeni_satir(s, o)
            return
        kurum = o.get("grup") == KURUM or self.bel.kurum_mu(o["belediye"], o["anahtar"])
        hucre = s.ws.cell(r, s.sutunlar[o["belediye"]])
        if not _x_mi(hucre.value):
            hucre.value = "X"
            self._not(hucre, "e-Devlet'e eklendi" + (" (kuruma ait site)" if kurum else ""))
            self._kaydet(s.ws, hucre, o["belediye"], o["baslik"], "Eklendi" + (" (kuruma ait site)" if kurum else ""))
        if kurum:
            self._renklendir(s, r, o["belediye"])

    def _kaldir(self, s: MatrisSayfasi, o: dict):
        r = s.satir(o["anahtar"])
        if r is None:
            return
        hucre = s.ws.cell(r, s.sutunlar[o["belediye"]])
        if _x_mi(hucre.value):
            hucre.value = None
            self._not(hucre, "e-Devlet'ten kaldırıldı")
            self._kaydet(s.ws, hucre, o["belediye"], o["baslik"], "Kaldırıldı")
            self._kurum_rengini_kaldir(s, r, o["belediye"], o["baslik"], None)
        else:
            self._kurum_rengini_kaldir(s, r, o["belediye"], o["baslik"], "Kaldırıldı (kuruma ait site)")

    def _ad_degistir(self, s: MatrisSayfasi, o: dict, yapilan: set):
        r = s.satir(o["eski_anahtar"])
        if r is None or (s.ws.title, o["eski_anahtar"]) in yapilan:
            if r is None and o["belediye"] in s.sutunlar:
                self._ekle(s, o)
            return
        # Satır ortaktır: ad yalnız bir belediyede değiştiyse (başka belediyeler hizmeti eski adla sunmaya devam
        # ediyorsa) ya da yeni adın zaten kendi satırı varsa satırın adı değiştirilmez; yalnız bu belediyenin X'i yeni
        # satıra taşınır. (09.11.2026: Konak'ta "Tahsilat Bilgileri Sorgulama" -> "Borç İşlemleri" olunca satır herkes
        # için yeniden adlandırılmış, iki "Borç İşlemleri" satırı oluşmuştu.)
        yeni_r = s.satir(o["anahtar"])
        eskiyi_kullanan = any(o["eski_anahtar"] in self.bel.durum[sl]["hizmetler"]
                              for sl in s.sutunlar if sl != o["belediye"])
        if (yeni_r is not None and yeni_r != r) or eskiyi_kullanan:
            if o["belediye"] in s.sutunlar:
                self._kaldir(s, {**o, "anahtar": o["eski_anahtar"], "baslik": o.get("eski", o["baslik"])})
                self._ekle(s, o)
            return
        yapilan.add((s.ws.title, o["eski_anahtar"]))
        hucre = s.ws.cell(r, 1)
        s.satirlar[o["anahtar"]] = r
        if hizmet_anahtari(str(hucre.value)) == o["eski_anahtar"]:  # kısaltılmış adlara dokunma
            hucre.value = o["yeni"]
            self._not(hucre, f"Adı değişti, eski adı: {o['eski']}")
            self._kaydet(s.ws, hucre, o["belediye"], o["yeni"], f"Adı değişti ({o['eski']})")
        else:
            self.esleme[sadelestir(str(hucre.value))] = o["anahtar"]

    def _kategori(self, s: MatrisSayfasi, o: dict) -> str | None:
        """Yeni satırın bölümü. Kimlik Doğrulama ve Kuruma Ait hizmetler e-Devlet'teki başlıklarının altına girer;
        Kuruma Ait başlığı sayfada yoksa Kimlik Doğrulama bölümünden sonra (hariç bölümlerden önce) eklenir."""
        grup = o.get("grup") or self.bel.durum.get(o["belediye"], {}).get("hizmetler", {}).get(o["anahtar"], {}).get("grup")
        if grup not in GRUP_ADLARI:
            return self.kategori_bul(o["belediye"], o["baslik"])
        baslik = GRUP_ADLARI[grup]
        if not any(sadelestir(b) == sadelestir(baslik) for b, _ in s.bolumler):
            self._bolum_ekle(s, baslik)
        return baslik

    def _bolum_ekle(self, s: MatrisSayfasi, baslik: str):
        """Hariç tutulan ilk bölümden ('EKLENECEK HİZMETLER') önce, bir bölüm başlığının biçimiyle yeni başlık ekler."""
        haric = {sadelestir(h) for h in self.haric_bolumler}
        ilk_haric = min((r for b, r in s.bolumler if sadelestir(b) in haric), default=s.son_satir + 1)
        oncekiler = [r for _, r in s.bolumler if r < ilk_haric]
        sablon = max(oncekiler) if oncekiler else (s.bolumler[0][1] if s.bolumler else s.son_satir)
        satir_ekle(s.ws, ilk_haric, sablon)
        self._kayitlari_kaydir(s.ws.title, ilk_haric)
        s.ws.cell(ilk_haric, 1).value = baslik
        self._kaydet(s.ws, s.ws.cell(ilk_haric, 1), "", baslik, "Yeni bölüm başlığı")
        s.yenile()

    def _yeni_satir(self, s: MatrisSayfasi, o: dict):
        kategori = self._kategori(s, o) if s.ayar["kategorili"] else None
        idx, sablon = s.ekleme_yeri(kategori)
        satir_ekle(s.ws, idx, sablon)
        self._kayitlari_kaydir(s.ws.title, idx)
        etiket = s.ws.cell(idx, 1)
        etiket.value = o["baslik"]
        self._not(etiket, "Yeni hizmet, otomatik eklendi" + (f" (kategori: {kategori})" if kategori else
                                                              " (kategorisi belirlenemedi)" if s.ayar["kategorili"] else ""))
        self._kaydet(s.ws, etiket, o["belediye"], o["baslik"], "Yeni hizmet satırı")
        for slug, sutun in s.sutunlar.items():
            if o["anahtar"] in self.bel.durum[slug]["hizmetler"]:
                hucre = s.ws.cell(idx, sutun)
                hucre.value = "X"
                kurum = self.bel.kurum_mu(slug, o["anahtar"])
                self._kaydet(s.ws, hucre, slug, o["baslik"], "Eklendi" + (" (kuruma ait site)" if kurum else ""))
        if s.ayar["kategorili"] and not kategori:
            self.uyarilar.append(f"'{o['baslik']}' hizmetinin kategorisi bulunamadı; {s.ws.title} sayfasında "
                                 f"{idx}. satıra eklendi, yerini kontrol edin.")
        s.yenile()
        for slug in s.sutunlar:
            if self.bel.kurum_mu(slug, o["anahtar"]):
                self._renklendir(s, idx, slug)

    # --- Hizmet sayıları ----------------------------------------------------------------------
    def _sayi_yaz(self, ws, hucre, slug, yeni):
        if hucre.value != yeni:
            eski = hucre.value
            hucre.value = yeni
            self._kaydet(ws, hucre, slug, "", f"Hizmet sayısı {eski} → {yeni}")

    def _sayilari_guncelle(self, etkilenen: set[str]):
        for s in self.sayfalar:
            for slug in etkilenen & set(s.sutunlar):
                n = self.bel.hizmet_sayisi(slug)
                if s.ayar["sayi_satiri"] == "baslik":
                    hucre = s.ws.cell(s.ayar["baslik_satiri"], s.sutunlar[slug])
                    m = re.match(r"^(.*?)(\d+)(\s*)$", str(hucre.value or ""))
                    if m and int(m.group(2)) != n:
                        self._sayi_yaz(s.ws, hucre, slug, f"{m.group(1)}{n}{m.group(3)}")
                elif s.ayar["sayi_satiri"]:
                    hucre = s.ws.cell(s.ayar["sayi_satiri"], s.sutunlar[slug])
                    if isinstance(hucre.value, (int, float)) or hucre.value is None:
                        self._sayi_yaz(s.ws, hucre, slug, n)
        for ad in UCLU_SAYI_SAYFALARI:
            if ad not in self.wb.sheetnames:
                continue
            ws = self.wb[ad]
            for sutun in range(1, ws.max_column - 1):
                if sadelestir(str(ws.cell(2, sutun).value or "")) != "il":
                    continue
                for r in range(3, ws.max_row + 1):
                    il, ilce = ws.cell(r, sutun).value, ws.cell(r, sutun + 1).value
                    if not il or not ilce:
                        continue
                    slug = self.bel.bul(str(ilce), str(il))
                    if slug in etkilenen and isinstance(ws.cell(r, sutun + 2).value, (int, float)):
                        self._sayi_yaz(ws, ws.cell(r, sutun + 2), slug, self.bel.hizmet_sayisi(slug))
        for ad in IKILI_SAYI_SAYFALARI:
            if ad not in self.wb.sheetnames:
                continue
            ws = self.wb[ad]
            for r in range(1, ws.max_row + 1):
                isim = ws.cell(r, 1).value
                if not isim or not isinstance(ws.cell(r, 2).value, (int, float)):
                    continue
                aday = sadelestir(str(isim)).removesuffix(" belediyesi")
                slug = next((sl for sl, b in self.bel.durum.items()
                             if b["tur"] == "il" and _ad(b) == aday), None)
                if slug in etkilenen:
                    self._sayi_yaz(ws, ws.cell(r, 2), slug, self.bel.hizmet_sayisi(slug))

    # --- Tam eşitleme -------------------------------------------------------------------------
    def esitle(self, slugler: set[str] | None = None, islem_eki: str = "Eşitleme"):
        """X işaretlerini ve hizmet sayılarını taramadaki duruma eşitler (olaylardan bağımsız).

        Sadece eşleşen satır ve sütunlara dokunulur; satırı olmayan hizmetler kendi kategorisine eklenir.
        Kuruma ait sitedeki hizmetler de X alır, hücreleri ayrıca açık yeşile boyanır.
        """
        hedef = set(self.bel.durum) if slugler is None else slugler
        for s in self.sayfalar:
            for slug, sutun in s.sutunlar.items():
                if slug not in hedef:
                    continue
                hizmetler = self.bel.durum[slug]["hizmetler"]
                kurum = {k for k, h in hizmetler.items() if h.get("grup") == KURUM}
                kurum |= {esdeger_anahtar(k) for k in kurum}
                varolan = {esdeger_anahtar(k) for k in hizmetler} | set(hizmetler)
                for r, anahtar in s.satir_anahtari.items():
                    hucre = s.ws.cell(r, sutun)
                    var = anahtar in varolan or esdeger_anahtar(anahtar) in varolan
                    ad = str(s.ws.cell(r, 1).value).strip()
                    if var and not _x_mi(hucre.value):
                        hucre.value = "X"
                        self._not(hucre, "e-Devlet ile karşılaştırıldı: hizmet e-Devlet'te var, X eklendi")
                        self._kaydet(s.ws, hucre, slug, ad, f"{islem_eki}: eklendi")
                    elif not var and _x_mi(hucre.value):
                        hucre.value = None
                        self._not(hucre, "e-Devlet ile karşılaştırıldı: hizmet e-Devlet'te yok, X kaldırıldı")
                        self._kaydet(s.ws, hucre, slug, ad, f"{islem_eki}: kaldırıldı")
                    if var and (anahtar in kurum or esdeger_anahtar(anahtar) in kurum):
                        self._renklendir(s, r, slug)
                    elif var:
                        self._kurum_rengini_kaldir(s, r, slug, ad, f"{islem_eki}: renk kaldırıldı (kendi hizmeti)",
                                                   "Hizmet artık kuruma ait sitede değil")
                    else:
                        self._kurum_rengini_kaldir(s, r, slug, ad, f"{islem_eki}: kaldırıldı (kuruma ait site)")
                for anahtar, h in sorted(hizmetler.items()):
                    if s.satir(anahtar) is None:
                        self._yeni_satir(s, {"belediye": slug, "anahtar": anahtar, "baslik": h["baslik"],
                                             "grup": h.get("grup")})
        self._sayilari_guncelle(hedef)
        return self.kayitlar

    # --- Son değişiklik vurgusu ---------------------------------------------------------------
    def eski_vurgulari_temizle(self):
        """Önceki güncellemenin dolgularını kaldırır (satır eklenmeden önce, adresler geçerliyken çağrılır)."""
        if VURGU_SAYFASI not in self.wb.sheetnames:
            return
        kayit = self.wb[VURGU_SAYFASI]
        for r in range(2, kayit.max_row + 1):
            sayfa, adres = kayit.cell(r, 1).value, kayit.cell(r, 2).value
            if sayfa in self.wb.sheetnames and adres:
                self.wb[sayfa][adres].fill = copy(kayit.cell(r, 3).fill)
        self.wb.remove(kayit)

    def vurgula(self):
        """Bu güncellemede değişen hücreleri boyar; önceki dolguları gizli sayfada saklar."""
        kayit = self.wb.create_sheet(VURGU_SAYFASI)
        kayit.sheet_state = "hidden"
        kayit.append(["Sayfa", "Hücre", "Önceki dolgu"])
        yapilan = set()
        for k in self.kayitlar:
            if (k["sayfa"], k["hucre"]) in yapilan:
                continue
            yapilan.add((k["sayfa"], k["hucre"]))
            islem = k["islem"].lower()
            renk = VURGU_RENKLERI["kaldirildi" if "kaldırıldı" in islem else
                                  "eklendi" if "eklendi" in islem or islem.startswith("yeni") else "degisti"]
            hucre = self.wb[k["sayfa"]][k["hucre"]]
            kayit.append([k["sayfa"], k["hucre"]])
            kayit.cell(kayit.max_row, 3).fill = copy(hucre.fill)
            hucre.fill = PatternFill("solid", fgColor=renk)

    def kayit_sayfasini_yaz(self):
        if not self.kayitlar:
            return
        if KAYIT_SAYFASI in self.wb.sheetnames:
            ws = self.wb[KAYIT_SAYFASI]
        else:
            ws = self.wb.create_sheet(KAYIT_SAYFASI)
            basliklar = ["Tarih", "Sayfa", "Hücre", "Belediye", "Hizmet", "İşlem"]
            ws.append(basliklar)
            for i, g in enumerate([12, 26, 9, 30, 55, 34], start=1):
                ws.column_dimensions[get_column_letter(i)].width = g
                ws.cell(1, i).font = Font(bold=True)
                ws.cell(1, i).fill = PatternFill("solid", fgColor="D9E1F2")
            ws.freeze_panes = "A2"
        for k in self.kayitlar:
            ws.append([k["tarih"], k["sayfa"], k["hucre"], k["belediye"], k["hizmet"], k["islem"]])


def kategori_bul_edevlet(slug: str, baslik: str) -> str | None:
    """Hizmetin e-Devlet'teki kategorisini belediyenin kategori sayfalarından bulur."""
    import httpx
    from selectolax.lexbor import LexborHTMLParser as HTMLParser

    from .calistir import KULLANICI_AJANI, VARSAYILAN_TABAN

    hedef = sadelestir(baslik)
    try:
        with httpx.Client(timeout=30, follow_redirects=True, headers={"User-Agent": KULLANICI_AJANI}) as http:
            ana = HTMLParser(http.get(f"{VARSAYILAN_TABAN}/{slug}").text)
            kategoriler = []
            for a in ana.css("a[href]"):
                href = a.attributes.get("href") or ""
                if "belediye=kategori" in href or "kimlikDogrulama=" in href:
                    metin = re.sub(r"\s*\d+\s*Hizmet\s*$", "", bosluk_temizle(a.text(separator=" ")), flags=re.I)
                    kategoriler.append((metin, href if href.startswith("/") else f"/{href}"))
            for metin, href in kategoriler:
                sayfa = HTMLParser(http.get(VARSAYILAN_TABAN + href).text)
                for a in sayfa.css("a.integratedService"):
                    if sadelestir(a.text(separator=" ")) == hedef:
                        return metin
    except httpx.HTTPError:
        return None
    return None


def guncelle(dosya: Path, olaylar: list[dict], durum: dict, esleme: dict, kategori_bul=None,
             esitle: bool = False) -> dict:
    wb = openpyxl.load_workbook(dosya, keep_vba=dosya.suffix.lower() == ".xlsm")
    g = Guncelleyici(wb, durum, esleme, kategori_bul)
    g.eski_vurgulari_temizle()  # değişiklik yoksa dosya kaydedilmez, eski vurgular kalır
    kayitlar = g.esitle() if esitle else g.uygula(olaylar)
    if kayitlar:
        g.vurgula()
        g.kayit_sayfasini_yaz()
    if kayitlar or g.renklendi:
        g.kurum_sayfasini_yaz()
        wb.save(dosya)
    return {"degisiklikler": kayitlar, "uyarilar": g.uyarilar, "esleme": g.esleme}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tarayici.excel", description=__doc__.splitlines()[0])
    p.add_argument("--dosya", type=Path, required=True)
    p.add_argument("--olaylar", type=Path, required=True)
    p.add_argument("--durum", type=Path, default=Path("docs/veri/durum.json"))
    p.add_argument("--esleme", type=Path, default=ESLESME_DOSYASI)
    p.add_argument("--rapor", type=Path)
    p.add_argument("--esitle", action="store_true",
                   help="Olaylara bakmadan tüm X işaretlerini ve sayıları taramadaki duruma eşitle")
    a = p.parse_args(argv)

    olaylar = json.loads(a.olaylar.read_text("utf-8")) if a.olaylar.exists() else []
    if not a.dosya.exists():
        print(f"Excel dosyası yok: {a.dosya}", file=sys.stderr)
        return 0
    durum = json.loads(a.durum.read_text("utf-8"))["belediyeler"]
    esleme = json.loads(a.esleme.read_text("utf-8")) if a.esleme.exists() else {}
    sonuc = guncelle(a.dosya, olaylar, durum, esleme, kategori_bul_edevlet, esitle=a.esitle)

    if sonuc["esleme"] != esleme.get("satirlar", {}):
        esleme["satirlar"] = dict(sorted(sonuc["esleme"].items()))
        a.esleme.write_text(json.dumps(esleme, ensure_ascii=False, indent=1) + "\n", "utf-8")
    if a.rapor:
        a.rapor.write_text(json.dumps({k: sonuc[k] for k in ("degisiklikler", "uyarilar")},
                                      ensure_ascii=False, indent=1), "utf-8")
    print(f"Excel: {len(sonuc['degisiklikler'])} hücre güncellendi.")
    for u in sonuc["uyarilar"]:
        print(f"Uyarı: {u}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
