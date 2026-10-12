import functools
import http.server
import json
import threading
from pathlib import Path

import pytest

from tarayici import ayristir, fark, turler
from tarayici.ayristir import Hizmet
from tarayici.calistir import main

ORNEKLER = Path(__file__).parent / "ornekler"


def oku(ad):
    return (ORNEKLER / ad).read_text("utf-8")


# --- Ayrıştırma -------------------------------------------------------------

def test_il_sayfalari_sadece_turkiye_gov_tr_linklerini_alir():
    iller = ayristir.il_sayfalari(oku("belediyeler.html"))
    assert iller == {"bursa": "Bursa", "kirikkale": "Kırıkkale", "olmayan": "Olmayan"}


def test_belediye_linkleri_sayilari_temizler():
    b = ayristir.belediye_linkleri(oku("bursa-belediyeleri.html"))
    assert b == {
        "bursa-buyuksehir-belediyesi": "Bursa Büyükşehir Belediyesi",
        "yildirim-belediyesi": "Yıldırım Belediyesi",
        "nilufer-belediyesi": "Nilüfer Belediyesi",
        "ornek-belde-belediyesi": "Örnekköy Belediyesi",
    }


def test_hizmetler_onekle_eslesir_ve_tekillestirir():
    h = ayristir.hizmetler(oku("yildirim-belediyesi.html"), "yildirim-belediyesi")
    assert [x.anahtar for x in h] == ["borc-sorgulama", "emlak-beyan-bilgileri", "imar-durumu-sorgulama"]
    assert h[2].baslik == "İmar Durumu Sorgulama"
    assert h[0].url == "https://www.turkiye.gov.tr/yildirim-belediyesi-borc-sorgulama"


def test_belediye_adi_basliktan():
    assert ayristir.belediye_adi(oku("yildirim-belediyesi.html")) == "Yıldırım Belediyesi"


# --- Tür belirleme ----------------------------------------------------------

@pytest.mark.parametrize("il, ad, beklenen", [
    ("Bursa", "Bursa Büyükşehir Belediyesi", turler.BUYUKSEHIR),
    ("Bursa", "Yıldırım Belediyesi", turler.ILCE),
    ("Bursa", "Bursa Yıldırım Belediyesi", turler.ILCE),
    ("Bursa", "Örnekköy Belediyesi", turler.BELDE),
    ("Kırıkkale", "Kırıkkale Belediyesi", turler.IL),
    ("Kırıkkale", "Yahşihan Belediyesi", turler.ILCE),
    ("Mersin", "Yenişehir Belediyesi", turler.ILCE),
])
def test_tur_belirle(il, ad, beklenen):
    assert turler.tur_belirle(il, ad) == beklenen


def test_il_adi_bul():
    assert turler.il_adi_bul("kirikkale") == "Kırıkkale"
    assert turler.il_adi_bul("Kırıkkale Belediyeleri") == "Kırıkkale"
    assert turler.il_adi_bul("istanbul") == "İstanbul"
    assert turler.il_adi_bul("olmayan") is None


# --- Fark hesabı ------------------------------------------------------------

def sonuc(zaman, hizmetler, il_okundu=True):
    belediyeler = [fark.BelediyeSonucu(slug, slug.title(), "Bursa", "ilce", f"u/{slug}",
                                       None if h is None else [Hizmet(a, b, f"u/{a}") for a, b in h])
                   for slug, h in hizmetler.items()]
    return fark.TaramaSonucu(zaman, {"Bursa"} if il_okundu else set(), belediyeler)


def test_ilk_tarama_olay_uretmez():
    durum, olaylar, _ = fark.uygula({}, sonuc("t1", {"a": [("borc", "Borç")]}))
    assert olaylar == []
    assert durum["belediyeler"]["a"]["hizmetler"]["borc"]["ilk_goruldu"] == "t1"


def test_eklenen_kaldirilan_ve_degisen_hizmetler():
    d1, _, _ = fark.uygula({}, sonuc("t1", {"a": [("borc", "Borç"), ("imar", "İmar")], "b": []}))
    d2, olaylar, _ = fark.uygula(d1, sonuc("t2", {"a": [("borc", "Borç Sorgulama"), ("nikah", "Nikah")],
                                                   "b": [], "c": [("borc", "Borç")]}))
    turler_ = sorted((o["tur"], o["belediye"], o.get("anahtar")) for o in olaylar)
    assert turler_ == [
        ("BELEDIYE_EKLENDI", "c", None),
        ("HIZMET_ADI_DEGISTI", "a", "borc"),
        ("HIZMET_EKLENDI", "a", "nikah"),
        ("HIZMET_KALDIRILDI", "a", "imar"),
    ]
    assert all(o["onceki"] == "t1" for o in olaylar if o["belediye"] == "a")
    assert d2["belediyeler"]["a"]["hizmetler"]["borc"]["ilk_goruldu"] == "t1"
    assert d2["belediyeler"]["a"]["hizmetler"]["nikah"]["ilk_goruldu"] == "t2"


def test_okunamayan_veya_bosalan_sayfa_durumu_bozmaz():
    d1, _, _ = fark.uygula({}, sonuc("t1", {"a": [("borc", "Borç")], "b": [("imar", "İmar")]}))
    d2, olaylar, hatalar = fark.uygula(d1, sonuc("t2", {"a": None, "b": []}))
    assert olaylar == []
    assert len(hatalar) == 2
    assert d2["belediyeler"]["a"]["hizmetler"] == d1["belediyeler"]["a"]["hizmetler"]
    assert d2["belediyeler"]["b"]["hizmetler"] == d1["belediyeler"]["b"]["hizmetler"]


def test_belediye_sadece_il_listesi_okunduysa_cikarilir():
    d1, _, _ = fark.uygula({}, sonuc("t1", {"a": [], "b": []}))
    _, olaylar, _ = fark.uygula(d1, sonuc("t2", {"a": []}, il_okundu=False))
    assert olaylar == []
    d3, olaylar, _ = fark.uygula(d1, sonuc("t2", {"a": []}))
    assert [o["tur"] for o in olaylar] == ["BELEDIYE_CIKARILDI"]
    assert "b" not in d3["belediyeler"]


# --- Uçtan uca (yerel sunucu ile) --------------------------------------------

class _Sunucu(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        yol = self.path.split("?")[0].strip("/")
        dosya = Path(self.directory) / f"{yol}.html"
        if not dosya.exists():
            self.send_error(404)
            return
        govde = dosya.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(govde)

    def log_message(self, *a):
        pass


@pytest.fixture
def sunucu(tmp_path):
    kok = tmp_path / "site"
    kok.mkdir()
    for f in ORNEKLER.iterdir():
        (kok / f.name).write_bytes(f.read_bytes())
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Sunucu, directory=str(kok)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}", kok
    srv.shutdown()


def test_uctan_uca(sunucu, tmp_path):
    taban, kok = sunucu
    veri = tmp_path / "veri"
    arg = ["--veri-dizini", str(veri), "--taban-url", taban, "--bekleme", "0",
           "--il", "bursa", "--il", "kirikkale"]

    assert main(arg) == 0
    durum = json.loads((veri / "durum.json").read_text("utf-8"))
    assert set(durum["belediyeler"]) == {"bursa-buyuksehir-belediyesi", "yildirim-belediyesi",
                                         "nilufer-belediyesi", "kirikkale-belediyesi"}
    assert durum["belediyeler"]["kirikkale-belediyesi"]["tur"] == "il"
    assert json.loads((veri / "olaylar.json").read_text("utf-8")) == []
    haric = json.loads((veri / "haric_tutulanlar.json").read_text("utf-8"))
    assert [h["belediye"] for h in haric] == ["ornek-belde-belediyesi"]
    tarama = json.loads((veri / "taramalar.json").read_text("utf-8"))[0]
    assert tarama["ilk_tarama"]
    # 'olmayan' il tanınmaz, yahsihan sayfası yok (404)
    assert sorted(h["belediye"] for h in tarama["hatalar"]) == ["olmayan-belediyeleri", "yahsihan-belediyesi"]

    # Yıldırım bir hizmet ekliyor, bir hizmeti kaldırıyor.
    s = (kok / "yildirim-belediyesi.html").read_text("utf-8")
    s = s.replace('<li><a href="/yildirim-belediyesi-imar-durumu-sorgulama">',
                  '<li><a href="/yildirim-belediyesi-nikah-basvurusu">Nikah Başvurusu</a></li><li><a href="/x">')
    (kok / "yildirim-belediyesi.html").write_text(s, "utf-8")

    assert main(arg) == 0
    olaylar = json.loads((veri / "olaylar.json").read_text("utf-8"))
    assert sorted((o["tur"], o["anahtar"]) for o in olaylar) == [
        ("HIZMET_EKLENDI", "nikah-basvurusu"), ("HIZMET_KALDIRILDI", "imar-durumu-sorgulama")]
    assert len(json.loads((veri / "taramalar.json").read_text("utf-8"))) == 2


def test_erisim_engellenirse_veri_degismez(tmp_path):
    veri = tmp_path / "veri"
    assert main(["--veri-dizini", str(veri), "--taban-url", "http://127.0.0.1:9", "--bekleme", "0"]) == 1
    assert not veri.exists()
