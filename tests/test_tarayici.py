import functools
import http.server
import json
import threading
from pathlib import Path

import pytest

from tarayici import ayristir, bildirim, fark, turler
from tarayici.ayristir import Hizmet
from tarayici.calistir import main

ORNEKLER = Path(__file__).parent / "ornekler"


def oku(ad):
    return (ORNEKLER / ad).read_text("utf-8")


# --- Ayrıştırma -------------------------------------------------------------

def test_il_sayfalari_secim_menusunden_okunur():
    iller = ayristir.il_sayfalari(oku("belediyeler.html"))
    assert iller == {"bursa": "BURSA", "kirikkale": "KIRIKKALE", "olmayan": "OLMAYAN"}


def test_belediye_linkleri_sayilari_temizler():
    b = ayristir.belediye_linkleri(oku("bursa-belediyeleri.html"))
    # Su idaresi, doğal gaz şirketi gibi belediye olmayan kurumlar alınmaz.
    assert b == {
        "bursa-buyuksehir-belediyesi": "Bursa Büyükşehir Belediyesi",
        "bursa-yenisehir-belediyesi": "Bursa Yenişehir Belediyesi",
        "yildirim-belediyesi": "Yıldırım Belediyesi",
        "nilufer-belediyesi": "Nilüfer Belediyesi",
        "ornek-belde-belediyesi": "Örnekköy Belediyesi",
    }


def test_hizmetler_ada_gore_anahtarlanir():
    h = ayristir.hizmetler(oku("yildirim-belediyesi.html"), "yildirim-belediyesi")
    # Hizmet sınıfı taşımayan dış linkler (kurum sitesi) hizmet değildir.
    assert [x.anahtar for x in h] == ["arsa-metrekare-birim-degeri-sorgulama", "bilgi-edinme-basvurusu-ve-sorgulamasi",
                                      "borc-islemleri", "borc-islemleri-tuzel-kisi", "e-belediye", "e-imar",
                                      "imar-durumu-sorgulama"]
    assert h[6].baslik == "İmar Durumu Sorgulama"
    # Göreli linkler tam adrese çevrilir; belediye önekiyle başlamayan hizmet linkleri de alınır.
    assert h[2].url == "https://www.turkiye.gov.tr/yildirim-belediyesi-borc-islemleri-v3"
    assert h[5].url == "https://www.turkiye.gov.tr/e-imar-6403"


def test_kimlik_dogrulama_ve_kuruma_ait_hizmetler_gruplanir():
    h = {x.anahtar: x for x in ayristir.hizmetler(oku("yildirim-belediyesi.html"), "yildirim-belediyesi")}
    # Adresi hizmet numarasıyla biten hizmetler 'Kimlik Doğrulama Hizmetleri' başlığı altındadır.
    assert h["e-belediye"].grup == h["e-imar"].grup == ayristir.KIMLIK
    # Başka siteye giden hizmet linki 'Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler' başlığı altındadır.
    assert h["bilgi-edinme-basvurusu-ve-sorgulamasi"].grup == ayristir.KURUM
    assert h["bilgi-edinme-basvurusu-ve-sorgulamasi"].url == "https://www.cimer.gov.tr/?bim=abc"
    assert h["borc-islemleri"].grup is None
    assert h["borc-islemleri-tuzel-kisi"].grup is None  # '-v3' gibi sürüm ekleri hizmet numarası değildir


@pytest.mark.parametrize("gruplar, beklenen", [
    ([None, None], 2),
    ([None, "kimlik", "kimlik", "kimlik"], 4),  # kimlik doğrulama hizmetleri tek tek sayılır
    ([None, "kimlik", "kurum", "kurum"], 2),    # kuruma ait hizmetler sayılmaz
    (["kurum"], 0),
    ([], 0),
    # Bağcılar, e-Devlet il sayfası 15.12.2026: "42 e-hizmet" = 41 kendi hizmeti + 1 kimlik doğrulama (+1 kuruma ait)
    ([None] * 41 + ["kimlik", "kurum"], 42),
    # Zeytinburnu: "21 e-hizmet" = 16 kendi hizmeti + 5 kimlik doğrulama
    ([None] * 16 + ["kimlik"] * 5, 21),
])
def test_hizmet_sayisi_edevlet_ile_ayni(gruplar, beklenen):
    assert ayristir.hizmet_sayisi(gruplar) == beklenen


@pytest.mark.parametrize("baslik, anahtar", [
    ("Borç İşlemleri", "borc-islemleri"),
    ("Borç İşlemleri (Tüzel Kişi)", "borc-islemleri-tuzel-kisi"),
    ("Emlak Vergisi Bildirim Sureti(Rayiç Bedel) Belgesi Sorgulama",
     "emlak-vergisi-bildirim-sureti-rayic-bedel-belgesi-sorgulama"),
    ("Emlak Vergisi Bildirim Sureti (Rayiç Bedel) Belgesi Sorgulama",
     "emlak-vergisi-bildirim-sureti-rayic-bedel-belgesi-sorgulama"),
    ("e-İmar", "e-imar"),
])
def test_hizmet_anahtari(baslik, anahtar):
    assert ayristir.hizmet_anahtari(baslik) == anahtar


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
    ("Zonguldak", "Karadeniz Ereğli Belediyesi", turler.ILCE),
    ("Gümüşhane", "Tekke Belediyesi", turler.BELDE),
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
    # Hizmet: (anahtar, ad) ya da gruplu hizmet için (anahtar, ad, grup)
    belediyeler = [fark.BelediyeSonucu(slug, slug.title(), "Bursa", "ilce", f"u/{slug}",
                                       None if h is None else [Hizmet(x[0], x[1], f"u/{x[0]}", *x[2:]) for x in h])
                   for slug, h in hizmetler.items()]
    return fark.TaramaSonucu(zaman, {"Bursa"} if il_okundu else set(), belediyeler)


def test_ilk_tarama_olay_uretmez():
    durum, olaylar, _ = fark.uygula({}, sonuc("t1", {"a": [("borc", "Borç")]}))
    assert olaylar == []
    assert durum["belediyeler"]["a"]["hizmetler"]["borc"]["ilk_goruldu"] == "t1"


def test_hizmet_grubu_kaydedilir_ve_belediye_sayisi_edevlet_gibi_sayilir():
    d1, _, _ = fark.uygula({}, sonuc("t1", {"a": [("borc", "Borç"), ("ebel", "e-Belediye", "kimlik")]}))
    assert d1["belediyeler"]["a"]["hizmetler"]["ebel"]["grup"] == "kimlik"
    assert "grup" not in d1["belediyeler"]["a"]["hizmetler"]["borc"]
    d2, olaylar, _ = fark.uygula(d1, sonuc("t2", {
        "a": [("borc", "Borç"), ("ebel", "e-Belediye")],  # grubu kalktıysa kayıttan da silinir
        "b": [("borc", "Borç"), ("ebel", "e-Belediye", "kimlik"), ("eimar", "e-İmar", "kimlik"),
              ("cimer", "Bilgi Edinme", "kurum")]}))
    assert "grup" not in d2["belediyeler"]["a"]["hizmetler"]["ebel"]
    assert [(o["tur"], o["hizmet_sayisi"]) for o in olaylar] == [("BELEDIYE_EKLENDI", 3)]


def test_kuruma_ait_hizmet_eklendi_olarak_bildirilir_ve_grubu_yazilir():
    d1, _, _ = fark.uygula({}, sonuc("t1", {"a": [("borc", "Borç")]}))
    d2, olaylar, _ = fark.uygula(d1, sonuc("t2", {"a": [("borc", "Borç"), ("cimer", "Bilgi Edinme", "kurum")]}))
    assert [(o["tur"], o["anahtar"], o.get("grup")) for o in olaylar] == [("HIZMET_EKLENDI", "cimer", "kurum")]
    assert d2["belediyeler"]["a"]["hizmetler"]["cimer"]["grup"] == "kurum"


def test_eklenen_kaldirilan_hizmetler_ve_yazim_farki():
    d1, _, _ = fark.uygula({}, sonuc("t1", {"a": [("borc", "Borç(Tahsilat)"), ("imar", "İmar")], "b": []}))
    d2, olaylar, _ = fark.uygula(d1, sonuc("t2", {"a": [("borc", "Borç (Tahsilat)"), ("nikah", "Nikah")],
                                                   "b": [], "c": [("borc", "Borç")]}))
    turler_ = sorted((o["tur"], o["belediye"], o.get("anahtar")) for o in olaylar)
    # Aynı anahtarda sadece yazımı değişen ad olay üretmez, ad güncellenir.
    assert turler_ == [
        ("BELEDIYE_EKLENDI", "c", None),
        ("HIZMET_EKLENDI", "a", "nikah"),
        ("HIZMET_KALDIRILDI", "a", "imar"),
    ]
    assert all(o["onceki"] == "t1" for o in olaylar if o["belediye"] == "a")
    assert d2["belediyeler"]["a"]["hizmetler"]["borc"] == {"baslik": "Borç (Tahsilat)", "url": "u/borc", "ilk_goruldu": "t1"}
    assert d2["belediyeler"]["a"]["hizmetler"]["nikah"]["ilk_goruldu"] == "t2"


def test_yazim_farki_mi():
    assert fark.yazim_farki_mi({"tur": "HIZMET_ADI_DEGISTI", "eski": "Sureti(Rayiç Bedel)", "yeni": "Sureti (Rayiç Bedel)"})
    assert not fark.yazim_farki_mi({"tur": "HIZMET_ADI_DEGISTI", "eski": "Borç", "yeni": "Borç Ödeme", "eski_anahtar": "borc"})
    assert not fark.yazim_farki_mi({"tur": "HIZMET_EKLENDI", "baslik": "x"})


def test_adi_degisen_hizmet_adresinden_taninir():
    d1, _, _ = fark.uygula({}, sonuc("t1", {"a": [("borc-islemleri", "Borç İşlemleri")]}))
    d1["belediyeler"]["a"]["hizmetler"]["borc-islemleri"]["url"] = "u/ortak"
    s2 = fark.TaramaSonucu("t2", {"Bursa"}, [fark.BelediyeSonucu(
        "a", "A", "Bursa", "ilce", "u/a", [Hizmet("borc-odeme", "Borç Ödeme", "u/ortak")])])
    d2, olaylar, _ = fark.uygula(d1, s2)
    assert [(o["tur"], o["eski"], o["yeni"]) for o in olaylar] == [("HIZMET_ADI_DEGISTI", "Borç İşlemleri", "Borç Ödeme")]
    assert d2["belediyeler"]["a"]["hizmetler"] == {"borc-odeme": {"baslik": "Borç Ödeme", "url": "u/ortak", "ilk_goruldu": "t1"}}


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
        if (Path(self.directory) / f"{yol}.tasindi").exists():
            # e-Devlet kaldırılan adresleri 200 kodlu /404.html sayfasına yönlendirir.
            self.send_response(302)
            self.send_header("Location", "/404.html")
            self.end_headers()
            return
        if yol == "404.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<html><body>Sayfa bulunamadı</body></html>".encode())
            return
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
           "--il", "bursa", "--il", "kirikkale", "--belde-haric"]

    assert main(arg) == 0
    durum = json.loads((veri / "durum.json").read_text("utf-8"))
    assert set(durum["belediyeler"]) == {"bursa-buyuksehir-belediyesi", "bursa-yenisehir-belediyesi",
                                         "yildirim-belediyesi", "nilufer-belediyesi", "kirikkale-belediyesi"}
    assert durum["belediyeler"]["bursa-yenisehir-belediyesi"]["tur"] == "ilce"
    yildirim = durum["belediyeler"]["yildirim-belediyesi"]["hizmetler"]
    assert len(yildirim) == 7  # 4 hizmet + 2 kimlik doğrulama + 1 kuruma ait (e-Devlet'te 6 e-hizmet sayılır)
    assert ayristir.hizmet_sayisi(h.get("grup") for h in yildirim.values()) == 6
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
    s = s.replace('href="yildirim-belediyesi-imar-durumu-sorgulama">',
                  'href="yildirim-belediyesi-nikah-basvurusu">Nikah Başvurusu</a></li><li><a href="/x">')
    s = s.replace("borc-islemleri-v3", "borc-islemleri-v4")  # sürüm yükseltmesi değişiklik sayılmaz
    (kok / "yildirim-belediyesi.html").write_text(s, "utf-8")

    assert main(arg + ["--olay-dosyasi", str(tmp_path / "yeni.json")]) == 0
    olaylar = json.loads((veri / "olaylar.json").read_text("utf-8"))
    assert json.loads((tmp_path / "yeni.json").read_text("utf-8")) == olaylar
    assert sorted((o["tur"], o["anahtar"]) for o in olaylar) == [
        ("HIZMET_EKLENDI", "nikah-basvurusu"), ("HIZMET_KALDIRILDI", "imar-durumu-sorgulama")]
    assert len(json.loads((veri / "taramalar.json").read_text("utf-8"))) == 2


def test_erisim_engellenirse_veri_degismez(tmp_path):
    veri = tmp_path / "veri"
    # Siteye hiç ulaşılamıyorsa 81 il tek tek denenmez; ayrı çıkış koduyla hemen biter (iş akışı yeniden dener).
    assert main(["--veri-dizini", str(veri), "--taban-url", "http://127.0.0.1:9", "--bekleme", "0"]) == 2
    assert not veri.exists()


# --- Bildirim ---------------------------------------------------------------


OLAYLAR = [
    {"tur": "HIZMET_EKLENDI", "tespit": "2026-10-12T03:17:00+00:00", "onceki": "2026-10-11T03:17:00+00:00",
     "belediye": "yildirim-belediyesi", "belediye_adi": "Yıldırım Belediyesi", "il": "Bursa",
     "anahtar": "nikah-basvurusu", "baslik": "Nikah <Başvurusu>", "url": "https://x/nikah"},
    {"tur": "HIZMET_KALDIRILDI", "tespit": "2026-10-12T03:17:00+00:00", "onceki": "2026-10-11T03:17:00+00:00",
     "belediye": "kadikoy-belediyesi", "belediye_adi": "Kadıköy Belediyesi", "il": "İstanbul",
     "anahtar": "hal", "baslik": "Hal Fiyatları", "url": "https://x/hal"},
]


@pytest.mark.parametrize("filtre, beklenen", [
    ("", 2), ("bursa", 1), ("Yıldırım", 1), ("Kadıköy Belediyesi, Ankara", 1),
    ("kadikoy-belediyesi", 1), ("İSTANBUL", 1), ("Ankara", 0),
])
def test_bildirim_filtresi(filtre, beklenen):
    assert len(bildirim.filtrele(OLAYLAR, filtre)) == beklenen


def test_eposta_icerigi():
    m = bildirim.eposta_olustur(OLAYLAR, "https://ornek.github.io/site/", "gonderen@gmail.com", ["a@b.com", "c@d.com"])
    assert m["Subject"] == "Belediye hizmetleri: 2 belediyede 1 eklendi, 1 kaldırıldı (12.10.2026)"
    assert m["To"] == "a@b.com, c@d.com"
    duz = m.get_body(("plain",)).get_content()
    htm = m.get_body(("html",)).get_content()
    assert "[Eklendi] Nikah <Başvurusu>  (11.10.2026 – 12.10.2026)" in duz
    assert "Nikah &lt;Başvurusu&gt;" in htm and "<Başvurusu>" not in htm
    assert "https://ornek.github.io/site/#/belediye/yildirim-belediyesi" in htm


class _SahteSMTP:
    gonderilen = []

    def __init__(self, sunucu, port, timeout):
        self.adres = (sunucu, port)

    def starttls(self, context):
        self.tls = True

    def login(self, k, s):
        self.giris = (k, s)

    def send_message(self, m):
        _SahteSMTP.gonderilen.append((self.adres, self.giris, m))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


def test_bildir_eposta_gonderir(monkeypatch, tmp_path):
    for d in ("WEBHOOK_URL", "SITE_URL", "BILDIRIM_FILTRE", "SMTP_SUNUCU", "SMTP_PORT"):
        monkeypatch.delenv(d, raising=False)
    monkeypatch.setattr(bildirim.smtplib, "SMTP", _SahteSMTP)
    monkeypatch.setenv("BILDIRIM_EPOSTA", "a@b.com")
    monkeypatch.setenv("SMTP_KULLANICI", "gonderen@gmail.com")
    monkeypatch.setenv("SMTP_SIFRE", "sifre")
    monkeypatch.setenv("BILDIRIM_FILTRE", "Bursa")
    monkeypatch.setenv("GITHUB_REPOSITORY", "Kisi/repo")
    dosya = tmp_path / "olaylar.json"
    dosya.write_text(json.dumps(OLAYLAR), "utf-8")

    _SahteSMTP.gonderilen.clear()
    assert bildirim.main([str(dosya)]) == 0
    (adres, giris, m), = _SahteSMTP.gonderilen
    assert adres == ("smtp.gmail.com", 587) and giris == ("gonderen@gmail.com", "sifre")
    assert "1 belediyede 1 eklendi" in m["Subject"]
    assert "https://kisi.github.io/repo/" in m.get_body(("html",)).get_content()

    # Değişiklik yoksa e-posta gitmez.
    dosya.write_text("[]", "utf-8")
    assert bildirim.main([str(dosya)]) == 0
    assert len(_SahteSMTP.gonderilen) == 1


def test_bildirim_ayarlanmamissa_sessizce_gecer(monkeypatch, tmp_path):
    for d in ("BILDIRIM_EPOSTA", "SMTP_KULLANICI", "SMTP_SIFRE", "WEBHOOK_URL", "BILDIRIM_FILTRE"):
        monkeypatch.delenv(d, raising=False)
    assert bildirim.bildir(OLAYLAR) == 0


def test_en_az_aralik_dolmadan_tarama_atlanir(tmp_path):
    veri = tmp_path / "veri"
    veri.mkdir()
    from datetime import datetime, timezone
    simdi = datetime.now(timezone.utc).isoformat()
    (veri / "taramalar.json").write_text(json.dumps([{"bitis": simdi}]), "utf-8")
    # Erişilemeyen adres: tarama başlasaydı 1 dönerdi.
    assert main(["--veri-dizini", str(veri), "--taban-url", "http://127.0.0.1:9", "--en-az-aralik", "30"]) == 0
    assert not (veri / "durum.json").exists()


def test_gunde_bir_bugun_taranduysa_atlanir(tmp_path):
    from datetime import datetime, timedelta, timezone
    veri = tmp_path / "veri"
    veri.mkdir()
    simdi = datetime.now(timezone.utc)
    arg = ["--veri-dizini", str(veri), "--taban-url", "http://127.0.0.1:9", "--bekleme", "0", "--gunde-bir"]
    (veri / "taramalar.json").write_text(json.dumps([{"bitis": simdi.isoformat()}]), "utf-8")
    assert main(arg) == 0  # bugün taranmış: erişilemeyen adrese hiç gidilmez
    (veri / "taramalar.json").write_text(json.dumps([{"bitis": (simdi - timedelta(days=2)).isoformat()}]), "utf-8")
    assert main(arg) == 2  # dün/önceki gün: tarama denenir (adres erişilemez -> 2)


def test_excel_degistiyse_e_postaya_eklenir(monkeypatch, tmp_path):
    dosya = tmp_path / "calisma.xlsm"
    dosya.write_bytes(b"excel-icerigi")
    rapor = tmp_path / "rapor.json"
    rapor.write_text(json.dumps({"degisiklikler": [
        {"tarih": "t", "sayfa": "s", "hucre": "J55", "belediye": "Yıldırım", "hizmet": "x", "islem": "Eklendi"},
        {"tarih": "t", "sayfa": "s", "hucre": "J4", "belediye": "Yıldırım", "hizmet": "", "islem": "Hizmet sayısı 14 → 15"},
    ], "uyarilar": ["deneme uyarısı"]}), "utf-8")
    monkeypatch.setenv("EXCEL_RAPOR", str(rapor))
    monkeypatch.setenv("EXCEL_DOSYA", str(dosya))
    monkeypatch.delenv("EXCEL_AD", raising=False)
    ek = bildirim.excel_eki()
    m = bildirim.eposta_olustur(OLAYLAR, None, "g@gmail.com", ["a@b.com"], ek)
    ekler = list(m.iter_attachments())
    assert [e.get_filename() for e in ekler] == ["e-devlet çalışması.xlsm"]
    assert ekler[0].get_content() == b"excel-icerigi"
    assert "1 hizmet hücresi, 1 hizmet sayısı" in m.get_body(("plain",)).get_content()
    assert "deneme uyarısı" in m.get_body(("html",)).get_content()

    rapor.write_text(json.dumps({"degisiklikler": [], "uyarilar": []}), "utf-8")
    assert bildirim.excel_eki() is None


def test_once_haric_tutulan_belediye_yeni_eklendi_sayilmaz(tmp_path):
    from tarayici.calistir import kaydet
    veri = tmp_path / "veri"
    s1 = fark.TaramaSonucu("t1", {"Bursa"}, [fark.BelediyeSonucu("a", "A", "Bursa", "ilce", "u", [])])
    kaydet(veri, s1, [{"belediye": "b", "ad": "B", "il": "Bursa"}], "t1")
    s2 = fark.TaramaSonucu("t2", {"Bursa"}, [fark.BelediyeSonucu("a", "A", "Bursa", "ilce", "u", []),
                                             fark.BelediyeSonucu("b", "B", "Bursa", "ilce", "u", []),
                                             fark.BelediyeSonucu("c", "C", "Bursa", "ilce", "u", [])])
    ozet = kaydet(veri, s2, [], "t2")
    assert [o["belediye"] for o in ozet["olaylar"]] == ["c"]


def test_ayristirici_surumu_degisince_hizmet_farki_bildirilmez():
    d1, _, _ = fark.uygula({}, sonuc("t1", {"a": [("borc", "Borç")]}))
    d1["ayristirici_surumu"] = fark.AYRISTIRICI_SURUMU - 1  # eski sürümle kaydedilmiş durum
    d2, olaylar, _ = fark.uygula(d1, sonuc("t2", {"a": [("borc", "Borç"), ("cimer", "Bilgi Edinme")], "b": []}))
    assert [o["tur"] for o in olaylar] == ["BELEDIYE_EKLENDI"]
    assert "cimer" in d2["belediyeler"]["a"]["hizmetler"]
    _, olaylar, _ = fark.uygula(d2, sonuc("t3", {"a": [("borc", "Borç")], "b": []}))
    assert [o["tur"] for o in olaylar] == ["HIZMET_KALDIRILDI"]


def test_webhook_e_postanin_hazir_halini_ve_exceli_gonderir(monkeypatch, tmp_path):
    import base64
    dosya = tmp_path / "calisma.xlsm"
    dosya.write_bytes(b"excel-icerigi")
    rapor = tmp_path / "rapor.json"
    rapor.write_text(json.dumps({"degisiklikler": [
        {"tarih": "t", "sayfa": "s", "hucre": "J55", "belediye": "Yıldırım", "hizmet": "x", "islem": "Eklendi"}],
        "uyarilar": []}), "utf-8")
    for d in ("BILDIRIM_EPOSTA", "SMTP_KULLANICI", "SMTP_SIFRE", "BILDIRIM_FILTRE", "EXCEL_AD"):
        monkeypatch.delenv(d, raising=False)
    monkeypatch.setenv("EXCEL_RAPOR", str(rapor))
    monkeypatch.setenv("EXCEL_DOSYA", str(dosya))
    monkeypatch.setenv("WEBHOOK_URL", "https://n8n.ornek.com/webhook/belediye-bildirim")
    monkeypatch.setenv("WEBHOOK_ANAHTAR", "gizli")
    monkeypatch.setenv("SITE_URL", "https://ornek.github.io/site/")
    giden = []

    class Yanit:
        def raise_for_status(self):
            pass

    monkeypatch.setattr(bildirim.httpx, "post", lambda url, **k: giden.append((url, k)) or Yanit())
    assert bildirim.bildir(OLAYLAR) == 0
    (url, k), = giden
    assert k["headers"] == {"X-Bildirim-Anahtar": "gizli"}
    v = k["json"]
    assert v["konu"] == bildirim.konu(OLAYLAR)
    assert "https://ornek.github.io/site/" in v["html"] and "1 hizmet hücresi" in v["metin"]
    assert v["excel"]["ad"] == "e-devlet çalışması.xlsm"
    assert base64.b64decode(v["excel"]["icerik"]) == b"excel-icerigi"


def test_webhook_basarisizsa_smtp_yedek_olarak_gonderir(monkeypatch):
    for d in ("BILDIRIM_FILTRE", "SMTP_SUNUCU", "SMTP_PORT", "WEBHOOK_ANAHTAR", "EXCEL_RAPOR"):
        monkeypatch.delenv(d, raising=False)
    monkeypatch.setenv("WEBHOOK_URL", "https://n8n.ornek.com/webhook/belediye-bildirim")
    monkeypatch.setenv("BILDIRIM_EPOSTA", "a@b.com")
    monkeypatch.setenv("SMTP_KULLANICI", "gonderen@gmail.com")
    monkeypatch.setenv("SMTP_SIFRE", "sifre")
    monkeypatch.setattr(bildirim.smtplib, "SMTP", _SahteSMTP)
    _SahteSMTP.gonderilen.clear()

    class Yanit:
        def __init__(self, hata):
            self.hata = hata

        def raise_for_status(self):
            if self.hata:
                raise bildirim.httpx.HTTPError("n8n kapalı")

    # n8n çalışıyorsa e-posta GitHub'dan ikinci kez gönderilmez.
    monkeypatch.setattr(bildirim.httpx, "post", lambda url, **k: Yanit(False))
    assert bildirim.bildir(OLAYLAR) == 0 and not _SahteSMTP.gonderilen
    # n8n'e ulaşılamazsa SMTP devreye girer.
    monkeypatch.setattr(bildirim.httpx, "post", lambda url, **k: Yanit(True))
    assert bildirim.bildir(OLAYLAR) == 0 and len(_SahteSMTP.gonderilen) == 1


def test_il_menusu_okunamasa_da_il_adindan_uretilen_adresle_taranir(sunucu, tmp_path):
    taban, kok = sunucu
    (kok / "belediyeler.html").unlink()  # /belediyeler sayfası açılmıyor
    veri = tmp_path / "veri"
    assert main(["--veri-dizini", str(veri), "--taban-url", taban, "--bekleme", "0", "--il", "bursa"]) == 0
    durum = json.loads((veri / "durum.json").read_text("utf-8"))
    assert "yildirim-belediyesi" in durum["belediyeler"]
    tarama = json.loads((veri / "taramalar.json").read_text("utf-8"))[0]
    assert any(h["belediye"] == "belediyeler" for h in tarama["hatalar"])


def test_81_il_adindan_sayfa_adresi_uretilir():
    from tarayici import turler
    adresler = turler.il_sayfalari()
    assert len(adresler) == 81
    assert adresler["sanliurfa"] == "Şanlıurfa" and adresler["kahramanmaras"] == "Kahramanmaraş"
    assert adresler["igdir"] == "Iğdır" and adresler["istanbul"] == "İstanbul"


def test_beldeler_varsayilan_olarak_taranir(sunucu, tmp_path):
    taban, kok = sunucu
    (kok / "ornek-belde-belediyesi.html").write_bytes((kok / "yildirim-belediyesi.html").read_bytes())
    veri = tmp_path / "veri"
    assert main(["--veri-dizini", str(veri), "--taban-url", taban, "--bekleme", "0", "--il", "bursa"]) == 0
    durum = json.loads((veri / "durum.json").read_text("utf-8"))
    assert durum["belediyeler"]["ornek-belde-belediyesi"]["tur"] == "belde"
    assert json.loads((veri / "haric_tutulanlar.json").read_text("utf-8")) == []
    adresler = json.loads((veri / "adresler.json").read_text("utf-8"))
    assert list(adresler["Bursa"]["belde_belediyeleri"]) == ["Örnekköy Belediyesi"]


def test_adres_sozlugu_il_ve_ilce_belediyelerini_ayirir():
    from tarayici.calistir import adres_sozlugu
    durum = {"belediyeler": {
        "bursa-buyuksehir-belediyesi": {"ad": "Bursa Büyükşehir Belediyesi", "il": "Bursa", "tur": "buyuksehir"},
        "yildirim-belediyesi": {"ad": "Yıldırım Belediyesi", "il": "Bursa", "tur": "ilce"},
        "bilecik-belediyesi": {"ad": "Bilecik Belediyesi", "il": "Bilecik", "tur": "il"}}}
    s = adres_sozlugu(durum)
    assert list(s) == ["Bilecik", "Bursa"]
    assert s["Bilecik"]["il_belediyesi"] == {
        "Bilecik Belediyesi": "https://www.turkiye.gov.tr/bilecik-belediyesi?belediye=TumHizmetler"}
    assert s["Bursa"]["ilce_belediyeleri"] == {
        "Yıldırım Belediyesi": "https://www.turkiye.gov.tr/yildirim-belediyesi?belediye=TumHizmetler"}


def test_grup_hizmet_blogunun_basligindan_okunur():
    """e-Devlet'in gerçek yapısı (teşhis çıktısı, Zeytinburnu): başlık bloğundaki hizmetler adresinden bağımsız
    olarak gruplanır; blok dışındaki linklerde adres kuralı geçerlidir."""
    html = """<ul>
      <li class="agencyServiceBlock"><h4 class="contentHeader d-inline-block">Kimlik Doğrulama Hizmetleri</h4>
        <ul><li><a class="integratedService" href="zeytinburnu-belediyesi-eimar">e-İmar</a></li>
            <li><a class="integratedService" href="isyeri-ruhsati-basvuru-sorgulama-gercek-kisi-5409">İşyeri Ruhsatı Başvuru Sorgulama</a></li></ul></li>
      <li class="agencyServiceBlock"><h4 class="contentHeader">Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler</h4>
        <ul><li><a class="integratedService" href="https://www.cimer.gov.tr/">Bilgi Edinme</a></li></ul></li>
      <li class="agencyServiceBlock"><h4 class="contentHeader">Sicil, Ruhsat, Vergi ve Ödeme</h4>
        <ul><li><a class="integratedService" href="zeytinburnu-belediyesi-borc-islemleri-v3">Borç İşlemleri</a></li></ul></li>
    </ul><a class="integratedService" href="e-odeme-6514">e-Belediye</a>"""
    gruplar = {h.baslik: h.grup for h in ayristir.hizmetler(html, "zeytinburnu-belediyesi")}
    assert gruplar == {"e-İmar": ayristir.KIMLIK, "İşyeri Ruhsatı Başvuru Sorgulama": ayristir.KIMLIK,
                       "Bilgi Edinme": ayristir.KURUM, "Borç İşlemleri": None, "e-Belediye": ayristir.KIMLIK}


def test_belediye_web_sitesi_detsis_linkini_almaz():
    """Sitesi olmayan belediyenin e-Devlet sayfasındaki tek dış link DETSIS künyesidir; site sayılmaz."""
    assert ayristir.belediye_web_sitesi('<a href="https://detsis.gov.tr">https://detsis.gov.tr</a>') is None
    html = '<a href="https://detsis.gov.tr/">DETSIS</a><a href="http://www.akyurt.bel.tr">http://www.akyurt.bel.tr</a>'
    assert ayristir.belediye_web_sitesi(html) == "http://www.akyurt.bel.tr"


def test_tasinan_belediye_sayfasi_il_onekli_adresten_okunur(sunucu, tmp_path):
    """Balıkesir/Gönen olayı: il sayfası eski adrese bağlanıyor, o adres /404.html'e yönleniyor."""
    taban, kok = sunucu
    veri = tmp_path / "veri"
    arg = ["--veri-dizini", str(veri), "--taban-url", taban, "--bekleme", "0", "--il", "bursa"]
    assert main(arg) == 0
    once = json.loads((veri / "durum.json").read_text("utf-8"))["belediyeler"]["yildirim-belediyesi"]

    # Sayfa /bursa-yildirim-belediyesi adresine taşınıyor; il sayfası hâlâ eski adrese bağlı.
    (kok / "bursa-yildirim-belediyesi.html").write_bytes((kok / "yildirim-belediyesi.html").read_bytes())
    (kok / "yildirim-belediyesi.html").unlink()
    (kok / "yildirim-belediyesi.tasindi").touch()

    assert main(arg + ["--olay-dosyasi", str(tmp_path / "yeni.json")]) == 0
    tarama = json.loads((veri / "taramalar.json").read_text("utf-8"))[0]
    assert not any(h["belediye"] == "yildirim-belediyesi" for h in tarama["hatalar"])
    sonra = json.loads((veri / "durum.json").read_text("utf-8"))["belediyeler"]["yildirim-belediyesi"]
    assert sonra["hizmetler"].keys() == once["hizmetler"].keys()
    assert sonra["url"].endswith("/bursa-yildirim-belediyesi")
    assert json.loads((tmp_path / "yeni.json").read_text("utf-8")) == []  # belediye kaldırıldı/eklendi sayılmaz


def test_yonlendirilen_404_sayfasi_hata_olarak_kaydedilir(sunucu, tmp_path):
    """Yeni adres de yoksa 404 sayfası 'hizmeti olmayan sayfa' gibi okunmaz; açık bir hata yazılır."""
    taban, kok = sunucu
    (kok / "yildirim-belediyesi.html").unlink()
    (kok / "yildirim-belediyesi.tasindi").touch()
    veri = tmp_path / "veri"
    assert main(["--veri-dizini", str(veri), "--taban-url", taban, "--bekleme", "0", "--il", "bursa"]) == 0
    tarama = json.loads((veri / "taramalar.json").read_text("utf-8"))[0]
    hata = next(h["hata"] for h in tarama["hatalar"] if h["belediye"] == "yildirim-belediyesi")
    assert "sayfa bulunamadı" in hata and "bursa-yildirim-belediyesi" in hata


def test_il_onekli_bozuk_baglantida_onek_atilmis_adres_denenir(sunucu, tmp_path):
    """Çanakkale/Ayvacık olayı: il sayfası /canakkale-ayvacik-belediyesi adresine bağlanıyor, sayfa /ayvacik-belediyesi'nde."""
    taban, kok = sunucu
    s = (kok / "bursa-belediyeleri.html").read_text("utf-8")
    assert 'href="/yildirim-belediyesi"' in s
    (kok / "bursa-belediyeleri.html").write_text(s.replace('href="/yildirim-belediyesi"',
                                                           'href="/bursa-yildirim-belediyesi"'), "utf-8")
    (kok / "bursa-yildirim-belediyesi.tasindi").touch()
    veri = tmp_path / "veri"
    assert main(["--veri-dizini", str(veri), "--taban-url", taban, "--bekleme", "0", "--il", "bursa"]) == 0
    tarama = json.loads((veri / "taramalar.json").read_text("utf-8"))[0]
    assert not any("yildirim" in h["belediye"] for h in tarama["hatalar"])
    b = json.loads((veri / "durum.json").read_text("utf-8"))["belediyeler"]["bursa-yildirim-belediyesi"]
    assert len(b["hizmetler"]) == 7 and b["url"].endswith("/yildirim-belediyesi")


@pytest.mark.parametrize(("slug", "il", "beklenen"), [
    ("gonen-belediyesi", "balikesir", "balikesir-gonen-belediyesi"),
    ("canakkale-ayvacik-belediyesi", "canakkale", "ayvacik-belediyesi"),
    ("kirikkale-belediyesi", "kirikkale", None),
    ("bursa-buyuksehir-belediyesi", "bursa", None),
    ("gonen-belediyesi", None, None),
])
def test_alternatif_adres(slug, il, beklenen):
    from tarayici.calistir import _alternatif_adres
    assert _alternatif_adres(slug, il) == beklenen
