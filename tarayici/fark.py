"""Önceki durum ile yeni tarama sonucunu karşılaştırıp olay üretir.

Ağ erişimi yoktur; sadece veri yapıları üzerinde çalışır, bu yüzden kolay test edilir.
"""

from dataclasses import dataclass, field

from .ayristir import AYRISTIRICI_SURUMU, KURUM, Hizmet, hizmet_sayisi
from .metin import sadelestir

BELEDIYE_EKLENDI = "BELEDIYE_EKLENDI"
BELEDIYE_CIKARILDI = "BELEDIYE_CIKARILDI"
HIZMET_EKLENDI = "HIZMET_EKLENDI"
HIZMET_KALDIRILDI = "HIZMET_KALDIRILDI"
HIZMET_ADI_DEGISTI = "HIZMET_ADI_DEGISTI"


@dataclass
class BelediyeSonucu:
    slug: str
    ad: str
    il: str
    tur: str
    url: str
    hizmetler: list[Hizmet] | None  # None: sayfa okunamadı
    hata: str | None = None
    ek: dict = field(default_factory=dict)  # kayda olduğu gibi yazılan ek alanlar (örn. web sitesi, portal yazılımı)


@dataclass
class TaramaSonucu:
    zaman: str
    taranan_iller: set[str]  # il listesi başarıyla okunan iller
    belediyeler: list[BelediyeSonucu]
    hatalar: list[dict] = field(default_factory=list)


def _olay(tur, zaman, onceki, bel, **ek):
    return {"tur": tur, "tespit": zaman, "onceki": onceki,
            "belediye": bel["slug"], "belediye_adi": bel["ad"], "il": bel["il"], **ek}


def _hizmet_kaydi(h: Hizmet, onceki: dict) -> dict:
    """Hizmetin kaydı. Grup ('kimlik', 'kurum') yalnız gruplu hizmetlerde yazılır."""
    kayit = {**onceki, "baslik": h.baslik, "url": h.url}
    if h.grup:
        kayit["grup"] = h.grup
    else:
        kayit.pop("grup", None)
    return kayit


def yazim_farki_mi(olay: dict) -> bool:
    """Sadece yazımı değişen hizmet adı (örn. 'Sureti(Rayiç' -> 'Sureti (Rayiç') gerçek bir değişiklik değildir."""
    return (olay["tur"] == HIZMET_ADI_DEGISTI and "eski_anahtar" not in olay
            and sadelestir(olay.get("eski", "")) == sadelestir(olay.get("yeni", "")))


# Belediye kaydında: kuruma ait sitelerdeki hizmetler bu belediyede okunmaya başlandı mı?
KURUM_OKUNDU = "kurum_okundu"


def uygula(durum: dict, sonuc: TaramaSonucu, surum: int = AYRISTIRICI_SURUMU,
           kurum: bool = False) -> tuple[dict, list[dict], list[dict]]:
    """Durumu günceller. (yeni_durum, olaylar, hatalar) döner.

    İlk taramada (durum boşken) olay üretilmez; bu tarama başlangıç noktasıdır.
    surum: ayrıştırıcı sürümü (e-Devlet ve e-Belediye tarayıcılarının sürümleri ayrıdır).
    kurum: e-Devlet taraması. Kuruma ait sitelerdeki hizmetler (grup 'kurum') önceden okunmuyordu; bir belediyede
    ilk okunduklarında zaten var olan hizmetlerdir, sessizce kaydedilir ("eklendi" olayı ve bildirimi olmaz).
    Belediye kaydına KURUM_OKUNDU yazılır; sonra eklenen ya da kaldırılan kuruma ait hizmetler bildirilir.
    """
    ilk_tarama = not durum.get("belediyeler")
    # Ayrıştırıcı değiştiyse hizmet farkları okuma farkıdır, gerçek değişiklik değildir.
    yeniden_baz = not ilk_tarama and durum.get("ayristirici_surumu", surum) != surum
    eski = durum.get("belediyeler", {})
    yeni = {slug: dict(b) for slug, b in eski.items()}
    olaylar: list[dict] = []
    hatalar = list(sonuc.hatalar)
    z = sonuc.zaman
    gorulen: set[str] = set()

    for b in sonuc.belediyeler:
        gorulen.add(b.slug)
        onceki_kayit = eski.get(b.slug)
        meta = {"slug": b.slug, "ad": b.ad, "il": b.il}

        if b.hizmetler is None:
            hatalar.append({"belediye": b.slug, "hata": b.hata or "sayfa okunamadı"})
            if onceki_kayit is None:
                continue  # Hiç okunamamış yeni belediye: bir sonraki taramada denenir.
            yeni[b.slug] = {**onceki_kayit, "son_hata": z}
            continue

        if onceki_kayit is None:
            yeni[b.slug] = {
                "ad": b.ad, "il": b.il, "tur": b.tur, "url": b.url, **b.ek,
                "ilk_goruldu": z, "son_basarili_tarama": z,
                "hizmetler": {h.anahtar: _hizmet_kaydi(h, {"ilk_goruldu": z}) for h in b.hizmetler},
                **({KURUM_OKUNDU: True} if kurum else {}),
            }
            if not ilk_tarama:
                olaylar.append(_olay(BELEDIYE_EKLENDI, z, None, meta, hizmet_sayisi=hizmet_sayisi(h.grup for h in b.hizmetler)))
            continue

        eski_hizmetler = onceki_kayit.get("hizmetler", {})
        if not b.hizmetler and eski_hizmetler:
            # Tüm hizmetlerin aynı anda kaybolması büyük ihtimalle sayfa/okuma sorunudur.
            hatalar.append({"belediye": b.slug, "hata": "hiç hizmet bulunamadı (önceki durum korundu)"})
            yeni[b.slug] = {**onceki_kayit, "son_hata": z}
            continue

        onceki_zaman = onceki_kayit.get("son_basarili_tarama")
        kurum_sessiz = kurum and not onceki_kayit.get(KURUM_OKUNDU)
        yeni_anahtarlar = {h.anahtar for h in b.hizmetler}
        # Anahtar hizmet adından üretilir. Adı değişen hizmeti, adresi aynı kaldığı için tanırız.
        adresle = {e["url"]: a for a, e in eski_hizmetler.items() if a not in yeni_anahtarlar}
        yeni_hizmetler: dict[str, dict] = {}
        tasinan: set[str] = set()
        for h in b.hizmetler:
            e = eski_hizmetler.get(h.anahtar)
            if e is not None:
                # Anahtar aynıysa ad en fazla yazım olarak değişmiştir (boşluk, noktalama, büyük/küçük harf);
                # bu bir değişiklik sayılmaz, ad sessizce güncellenir.
                yeni_hizmetler[h.anahtar] = _hizmet_kaydi(h, e)
            elif h.url in adresle:
                eski_anahtar = adresle.pop(h.url)
                tasinan.add(eski_anahtar)
                e = eski_hizmetler[eski_anahtar]
                yeni_hizmetler[h.anahtar] = _hizmet_kaydi(h, e)
                olaylar.append(_olay(HIZMET_ADI_DEGISTI, z, onceki_zaman, meta, anahtar=h.anahtar,
                                     eski_anahtar=eski_anahtar, eski=e["baslik"], yeni=h.baslik,
                                     baslik=h.baslik, url=h.url))
            else:
                yeni_hizmetler[h.anahtar] = _hizmet_kaydi(h, {"ilk_goruldu": z})
                if kurum_sessiz and h.grup == KURUM:
                    continue  # önceden okunmayan, zaten var olan hizmet: bildirilmez
                olaylar.append(_olay(HIZMET_EKLENDI, z, onceki_zaman, meta, anahtar=h.anahtar, baslik=h.baslik,
                                     url=h.url, **({"grup": h.grup} if h.grup else {})))
        for anahtar, e in eski_hizmetler.items():
            if anahtar not in yeni_hizmetler and anahtar not in tasinan:
                olaylar.append(_olay(HIZMET_KALDIRILDI, z, onceki_zaman, meta,
                                     anahtar=anahtar, baslik=e["baslik"], url=e["url"],
                                     ilk_goruldu=e.get("ilk_goruldu")))

        kayit = {**onceki_kayit, "ad": b.ad, "il": b.il, "tur": b.tur, "url": b.url, **b.ek,
                 "son_basarili_tarama": z, "hizmetler": yeni_hizmetler}
        if kurum:
            kayit[KURUM_OKUNDU] = True
        kayit.pop("son_hata", None)
        yeni[b.slug] = kayit

    # Listesi başarıyla okunan illerde artık görünmeyen belediyeler çıkarılmıştır.
    for slug, kayit in eski.items():
        if slug not in gorulen and kayit["il"] in sonuc.taranan_iller:
            olaylar.append(_olay(BELEDIYE_CIKARILDI, z, kayit.get("son_basarili_tarama"),
                                 {"slug": slug, "ad": kayit["ad"], "il": kayit["il"]},
                                 hizmet_sayisi=hizmet_sayisi(h.get("grup") for h in kayit.get("hizmetler", {}).values())))
            del yeni[slug]

    if yeniden_baz:
        olaylar = [o for o in olaylar if not o["tur"].startswith("HIZMET_")]
    return ({"son_tarama": z, "ayristirici_surumu": surum, "belediyeler": dict(sorted(yeni.items()))},
            olaylar, hatalar)
