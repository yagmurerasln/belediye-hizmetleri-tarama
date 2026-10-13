"""Kendi sunucunuzda çalışan tarama servisi: siteyi yayınlar, taramayı başlatır, Excel'i günceller, bildirim gönderir.

GitHub Actions'taki adımların (tara → Excel → bildirim) sunucudaki karşılığıdır; aynı komutları sırayla çalıştırır.

  GET  /              site (docs/ klasörü)
  GET  /veri/...      tarama verisi (VERI_DIZINI)
  POST /api/tara      taramayı arka planda başlatır (site butonu). ?tur=gunluk: o gün tarama yapıldıysa atlar (n8n zamanlayıcısı)
  GET  /api/durum     tarama sürüyor mu, son taramanın sonucu

Ortam değişkenleri (hepsi isteğe bağlı):
  PORT            Varsayılan 8080
  SITE_DIZINI     Varsayılan: docs
  VERI_DIZINI     Varsayılan: docs/veri. Boşsa ilk açılışta SITE_DIZINI/veri'den kopyalanır.
  EXCEL_DOSYA     Güncellenecek Excel çalışması. Yoksa ve EXCEL_TOHUM varsa ondan kopyalanır.
  EXCEL_TOHUM     Varsayılan: excel/e-devlet-calismasi.xlsm
  YEDEK_DIZINI    Her taramadan önce veri ve Excel'in yedeği buraya alınır (son YEDEK_SAYISI kadar tutulur)
  YEDEK_SAYISI    Varsayılan 60
  EN_AZ_ARALIK    Siteden art arda tarama arasında beklenecek dakika. Varsayılan 30
  TARAMA_ARGUMANLARI  Tarayıcıya eklenecek argümanlar, örn. "--es-zamanli 2 --bekleme 1"
  Bildirim için: WEBHOOK_URL, WEBHOOK_ANAHTAR, SITE_URL, BILDIRIM_FILTRE ve/veya SMTP ayarları (bkz. tarayici/bildirim.py)

Kullanım: python -m tarayici.servis
"""

import html
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx

KOK = Path(__file__).resolve().parent.parent


def _yol(ad: str, varsayilan: Path) -> Path:
    deger = os.environ.get(ad)
    return Path(deger) if deger else varsayilan


class Ayarlar:
    def __init__(self):
        self.port = int(os.environ.get("PORT") or 8080)
        self.site = _yol("SITE_DIZINI", KOK / "docs")
        self.veri = _yol("VERI_DIZINI", self.site / "veri")
        self.excel = _yol("EXCEL_DOSYA", KOK / "excel" / "e-devlet-calismasi.xlsm")
        self.excel_tohum = _yol("EXCEL_TOHUM", KOK / "excel" / "e-devlet-calismasi.xlsm")
        yedek = os.environ.get("YEDEK_DIZINI")
        self.yedek = Path(yedek) if yedek else None
        self.yedek_sayisi = int(os.environ.get("YEDEK_SAYISI") or 60)
        self.en_az_aralik = int(os.environ.get("EN_AZ_ARALIK") or 30)


def hazirla(a: Ayarlar) -> None:
    """İlk açılışta veri ve Excel'i hazır dosyalardan (repodaki son durumdan) kopyalar; böylece farklar kaldığı yerden sürer."""
    tohum = a.site / "veri"
    a.veri.mkdir(parents=True, exist_ok=True)
    if not any(a.veri.glob("*.json")) and tohum.resolve() != a.veri.resolve() and tohum.is_dir():
        for f in tohum.glob("*.json"):
            shutil.copy2(f, a.veri / f.name)
        print(f"Veri {tohum} klasöründen kopyalandı.", flush=True)
    if not a.excel.exists() and a.excel_tohum.exists() and a.excel_tohum.resolve() != a.excel.resolve():
        a.excel.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(a.excel_tohum, a.excel)
        print(f"Excel {a.excel_tohum} dosyasından kopyalandı.", flush=True)


def yedekle(a: Ayarlar) -> None:
    if not a.yedek:
        return
    a.yedek.mkdir(parents=True, exist_ok=True)
    zaman = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    with zipfile.ZipFile(a.yedek / f"yedek-{zaman}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in a.veri.glob("*.json"):
            z.write(f, f"veri/{f.name}")
        if a.excel.exists():
            z.write(a.excel, f"excel/{a.excel.name}")
    for eski in sorted(a.yedek.glob("yedek-*.zip"))[:-a.yedek_sayisi]:
        eski.unlink()


class Tarama:
    """Aynı anda tek tarama çalışır. Adımlar ayrı süreçte çalışır; bir hata servisi durdurmaz."""

    def __init__(self, a: Ayarlar):
        self.a = a
        self.kilit = threading.Lock()
        self.calisiyor = False
        self.son: dict | None = None

    def baslat(self, gunluk: bool) -> bool:
        with self.kilit:
            if self.calisiyor:
                return False
            self.calisiyor = True
        threading.Thread(target=self._calistir, args=(gunluk,), daemon=True).start()
        return True

    def _adim(self, ad: str, komut: list[str], cikti: list[str], ek_ortam: dict | None = None) -> int:
        print(f"== {ad}", flush=True)
        s = subprocess.run([sys.executable, "-m", *komut], cwd=KOK, capture_output=True, text=True,
                           env={**os.environ, **(ek_ortam or {})})
        metin = (s.stdout + s.stderr).strip()
        print(metin, flush=True)
        cikti.append(f"== {ad} (çıkış kodu {s.returncode})\n{metin}")
        return s.returncode

    def _calistir(self, gunluk: bool) -> None:
        a, cikti = self.a, []
        baslangic = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        basarili = False
        try:
            with tempfile.TemporaryDirectory() as gecici:
                olaylar, rapor = Path(gecici) / "olaylar.json", Path(gecici) / "excel_rapor.json"
                yedekle(a)
                komut = ["tarayici", "--veri-dizini", str(a.veri), "--olay-dosyasi", str(olaylar)]
                komut += ["--gunde-bir"] if gunluk else ["--en-az-aralik", str(a.en_az_aralik)]
                komut += shlex.split(os.environ.get("TARAMA_ARGUMANLARI", ""))
                basarili = self._adim("Tarama", komut, cikti) == 0
                if basarili and olaylar.exists() and a.excel.exists():
                    self._adim("Excel", ["tarayici.excel", "--dosya", str(a.excel), "--olaylar", str(olaylar),
                                         "--durum", str(a.veri / "durum.json"), "--rapor", str(rapor)], cikti)
                if basarili and olaylar.exists():
                    self._adim("Bildirim", ["tarayici.bildirim", str(olaylar)], cikti,
                               {"EXCEL_RAPOR": str(rapor), "EXCEL_DOSYA": str(a.excel)})
        except Exception as e:  # noqa: BLE001
            cikti.append(f"Beklenmeyen hata: {e!r}")
        finally:
            son = {"baslangic": baslangic, "bitis": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                   "basarili": basarili, "cikti": "\n\n".join(cikti)[-8000:]}
            if not basarili:
                hata_bildir(son)
            with self.kilit:
                self.son = son
                self.calisiyor = False


def hata_bildir(son: dict) -> None:
    """Tarama başarısız olursa n8n'e aynı e-posta biçiminde haber verir (e-posta akışı aynen kullanılır)."""
    url = os.environ.get("WEBHOOK_URL")
    if not url:
        return
    basliklar = {"X-Bildirim-Anahtar": os.environ["WEBHOOK_ANAHTAR"]} if os.environ.get("WEBHOOK_ANAHTAR") else {}
    metin = f"Belediye taraması başarısız oldu ({son['baslangic']}). Veri değiştirilmedi.\n\n{son['cikti']}"
    try:
        httpx.post(url, timeout=60, headers=basliklar, json={
            "konu": "Belediye taraması başarısız", "metin": metin, "excel": None, "olaylar": [],
            "html": f"<pre style=\"white-space:pre-wrap;font-family:monospace\">{html.escape(metin)}</pre>"})
    except Exception as e:  # noqa: BLE001  (bildirim hatası servisi kilitlememeli)
        print(f"Hata bildirimi gönderilemedi: {e}", file=sys.stderr, flush=True)


class Isleyici(SimpleHTTPRequestHandler):
    a: Ayarlar
    tarama: Tarama

    def _json(self, kod: int, veri) -> None:
        govde = json.dumps(veri, ensure_ascii=False).encode()
        self.send_response(kod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def translate_path(self, path):
        yol = urlsplit(path).path
        if yol.startswith("/veri/"):
            hedef = (self.a.veri / yol[len("/veri/"):]).resolve()
            return str(hedef) if hedef.is_relative_to(self.a.veri.resolve()) else str(self.a.veri / "__yok__")
        return super().translate_path(path)

    def end_headers(self):
        if urlsplit(self.path).path.startswith("/veri/"):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        yol = urlsplit(self.path).path
        if yol == "/ayarlar.json":
            return self._json(200, {"tetikleme_url": "api/tara"})
        if yol == "/api/durum":
            return self._json(200, {"calisiyor": self.tarama.calisiyor, "son": self.tarama.son})
        if yol.startswith("/api/"):
            return self._json(404, {"hata": "bulunamadı"})
        return super().do_GET()

    def do_POST(self):
        u = urlsplit(self.path)
        if u.path != "/api/tara":
            return self._json(404, {"hata": "bulunamadı"})
        uzunluk = int(self.headers.get("Content-Length") or 0)
        if uzunluk:
            self.rfile.read(min(uzunluk, 10_000))
        gunluk = parse_qs(u.query).get("tur") == ["gunluk"]
        if self.tarama.baslat(gunluk):
            return self._json(202, {"durum": "baslatildi"})
        return self._json(409, {"durum": "suruyor"})

    def log_message(self, bicim, *args):
        if self.command == "POST":
            super().log_message(bicim, *args)


def sunucu(a: Ayarlar) -> ThreadingHTTPServer:
    hazirla(a)
    isleyici = type("Isleyici", (Isleyici,), {"a": a, "tarama": Tarama(a)})
    return ThreadingHTTPServer(("0.0.0.0", a.port), partial(isleyici, directory=str(a.site)))


def main() -> int:
    a = Ayarlar()
    s = sunucu(a)
    print(f"Servis http://0.0.0.0:{a.port} adresinde. Veri: {a.veri}  Excel: {a.excel}", flush=True)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
