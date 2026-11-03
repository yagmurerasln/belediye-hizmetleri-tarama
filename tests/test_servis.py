import http.server
import json
import threading
import time

import httpx
import pytest

from tarayici import servis
from tests.test_tarayici import sunucu  # noqa: F401  (e-Devlet örnek sayfalarını sunan fikstür)


class _Webhook(http.server.BaseHTTPRequestHandler):
    gelen: list = []

    def do_POST(self):
        govde = self.rfile.read(int(self.headers["Content-Length"]))
        _Webhook.gelen.append((dict(self.headers), json.loads(govde)))
        self.send_response(200)
        self.end_headers()

    def log_message(self, *a):
        pass


@pytest.fixture
def servis_adresi(sunucu, tmp_path, monkeypatch):  # noqa: F811
    taban, kok = sunucu
    wh = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Webhook)
    threading.Thread(target=wh.serve_forever, daemon=True).start()
    _Webhook.gelen.clear()
    site = tmp_path / "site"
    (site / "veri").mkdir(parents=True)
    (site / "index.html").write_text("<h1>site</h1>", "utf-8")
    (site / "veri" / "taramalar.json").write_text("[]", "utf-8")  # tohum veri
    (tmp_path / "gizli.txt").write_text("gizli", "utf-8")
    for ad, deger in {"PORT": "0", "SITE_DIZINI": str(site), "VERI_DIZINI": str(tmp_path / "kalici" / "veri"),
                      "EXCEL_DOSYA": str(tmp_path / "yok.xlsm"), "EXCEL_TOHUM": str(tmp_path / "yok.xlsm"),
                      "YEDEK_DIZINI": str(tmp_path / "yedek"), "EN_AZ_ARALIK": "0",
                      "TARAMA_ARGUMANLARI": f"--taban-url {taban} --bekleme 0 --il bursa",
                      "WEBHOOK_URL": f"http://127.0.0.1:{wh.server_port}/", "WEBHOOK_ANAHTAR": "gizli",
                      "SITE_URL": "https://ornek/"}.items():
        monkeypatch.setenv(ad, deger)
    for ad in ("BILDIRIM_EPOSTA", "SMTP_KULLANICI", "SMTP_SIFRE", "BILDIRIM_FILTRE", "EXCEL_RAPOR"):
        monkeypatch.delenv(ad, raising=False)
    s = servis.sunucu(servis.Ayarlar())
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_port}", kok, tmp_path
    s.shutdown()
    wh.shutdown()


def _bitir(adres, sure=30):
    for _ in range(int(sure * 10)):
        d = httpx.get(f"{adres}/api/durum").json()
        if not d["calisiyor"]:
            return d["son"]
        time.sleep(0.1)
    raise AssertionError("tarama bitmedi")


def test_servis_siteyi_veriyi_ve_taramayi_yonetir(servis_adresi):
    adres, kok, tmp = servis_adresi
    assert "site" in httpx.get(f"{adres}/").text
    assert httpx.get(f"{adres}/ayarlar.json").json() == {"tetikleme_url": "api/tara"}
    # Veri ilk açılışta tohumdan kopyalanır ve /veri/ altından sunulur; klasör dışına çıkılamaz.
    assert httpx.get(f"{adres}/veri/taramalar.json").json() == []
    assert httpx.get(f"{adres}/veri/..%2f..%2fgizli.txt").status_code == 404
    assert httpx.get(f"{adres}/veri/../../gizli.txt").status_code == 404

    # İlk tarama: başlangıç durumu, bildirim yok.
    assert httpx.post(f"{adres}/api/tara").status_code == 202
    assert httpx.post(f"{adres}/api/tara").status_code == 409  # aynı anda ikinci tarama yok
    son = _bitir(adres)
    assert son["basarili"], son["cikti"]
    assert "yildirim-belediyesi" in httpx.get(f"{adres}/veri/durum.json").json()["belediyeler"]
    assert _Webhook.gelen == []

    # Yıldırım bir hizmet ekler: değişiklik n8n'e (webhook) e-posta olarak gider.
    s = (kok / "yildirim-belediyesi.html").read_text("utf-8")
    (kok / "yildirim-belediyesi.html").write_text(s.replace(
        'href="yildirim-belediyesi-imar-durumu-sorgulama">',
        'href="yildirim-belediyesi-nikah-basvurusu">Nikah Başvurusu</a></li><li><a href="/x">'), "utf-8")
    assert httpx.post(f"{adres}/api/tara").status_code == 202
    assert _bitir(adres)["basarili"]
    (basliklar, veri), = _Webhook.gelen
    assert basliklar["X-Bildirim-Anahtar"] == "gizli"
    assert "Nikah Başvurusu" in veri["metin"] and "https://ornek/" in veri["html"]
    assert len(list((tmp / "yedek").glob("yedek-*.zip"))) == 2

    # Günlük tetikleme: bugün tarama yapıldıysa atlanır, bildirim gitmez.
    assert httpx.post(f"{adres}/api/tara?tur=gunluk").status_code == 202
    son = _bitir(adres)
    assert son["basarili"] and "atlandı" in son["cikti"]
    assert len(_Webhook.gelen) == 1


def test_tarama_basarisizsa_hata_e_postasi_gider(servis_adresi, monkeypatch):
    adres, _, _ = servis_adresi
    monkeypatch.setenv("TARAMA_ARGUMANLARI", "--taban-url http://127.0.0.1:9 --bekleme 0")
    assert httpx.post(f"{adres}/api/tara").status_code == 202
    # Erişilemeyen adreste tarayıcı her sayfayı artan aralıklarla 4 kez dener (~15-19 sn); /belediyeler ve
    # il sayfaları art arda denendiği için başarısızlık 30-40 sn sürebilir.
    assert not _bitir(adres, sure=90)["basarili"]
    (_, veri), = _Webhook.gelen
    assert veri["konu"] == "Belediye taraması başarısız" and veri["excel"] is None
