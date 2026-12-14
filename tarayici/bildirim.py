"""Tarama sonucunda bulunan değişiklikleri e-posta (ve isteğe bağlı webhook) ile bildirir.

Ortam değişkenleri:
  BILDIRIM_EPOSTA  Alıcılar, virgülle: "ben@ornek.com, ekip@ornek.com"
  SMTP_KULLANICI   Gönderen hesap (Gmail için Gmail adresi)
  SMTP_SIFRE       Gmail için "uygulama şifresi" (normal şifre çalışmaz)
  SMTP_SUNUCU      Varsayılan: smtp.gmail.com
  SMTP_PORT        Varsayılan: 587 (STARTTLS). 465 verilirse SSL kullanılır.
  BILDIRIM_FILTRE  İsteğe bağlı: "Bursa, Ankara, Kadıköy Belediyesi" (boş = tüm belediyeler)
  WEBHOOK_URL      İsteğe bağlı: n8n vb. adresine e-postanın hazır hâlini JSON olarak gönderir (bkz. n8n/)
  WEBHOOK_ANAHTAR  İsteğe bağlı: webhook isteğine 'X-Bildirim-Anahtar' başlığı olarak eklenir
  SITE_URL         İsteğe bağlı: sitenin adresi (yoksa GitHub Pages adresi tahmin edilir)
  EXCEL_RAPOR      İsteğe bağlı: tarayici.excel'in yazdığı rapor; Excel değiştiyse dosya e-postaya eklenir
  EXCEL_DOSYA      Eklenecek Excel dosyası
  EXCEL_AD         Ekin adı (varsayılan: e-devlet çalışması.xlsm)

Kullanım: python -m tarayici.bildirim <olaylar.json>
"""

import base64
import html
import json
import os
import smtplib
import ssl
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
from pathlib import Path

import httpx

from .metin import sadelestir

TR_SAATI = timezone(timedelta(hours=3))
ETIKET = {
    "HIZMET_EKLENDI": ("Eklendi", "#18794e", "#e3f4ea"),
    "HIZMET_KALDIRILDI": ("Kaldırıldı", "#b42318", "#fde8e6"),
    "HIZMET_ADI_DEGISTI": ("Adı değişti", "#8a5a00", "#fff3d6"),
    "BELEDIYE_EKLENDI": ("Yeni belediye", "#18794e", "#e3f4ea"),
    "BELEDIYE_CIKARILDI": ("Belediye çıkarıldı", "#b42318", "#fde8e6"),
}
# Ayrı renkle gösterilen hizmet grupları (sitedeki renklerle aynı): satırın zemin rengi ve açıklaması.
GRUP_RENKLERI = {
    "kimlik": ("#ece6f6", "Kimlik Doğrulama Hizmetleri"),
    "kurum": ("#e2f0da", "Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler"),
}


def filtrele(olaylar: list[dict], filtre: str) -> list[dict]:
    """Filtre il adı, belediye adı veya belediye kodu (slug) içerebilir; virgülle ayrılır."""
    istenen = {sadelestir(p) for p in filtre.split(",") if p.strip()}
    if not istenen:
        return olaylar

    def uyar(o):
        ad = sadelestir(o["belediye_adi"])
        return bool({sadelestir(o["il"]), ad, ad.removesuffix(" belediyesi"), sadelestir(o["belediye"])} & istenen)

    return [o for o in olaylar if uyar(o)]


def site_adresi() -> str | None:
    if os.environ.get("SITE_URL"):
        return os.environ["SITE_URL"].rstrip("/") + "/"
    repo = os.environ.get("GITHUB_REPOSITORY")
    if repo and "/" in repo:
        sahip, ad = repo.split("/", 1)
        return f"https://{sahip.lower()}.github.io/{ad}/"
    return None


def _tarih(iso: str) -> str:
    return datetime.fromisoformat(iso).astimezone(TR_SAATI).strftime("%d.%m.%Y")


def _aralik(o) -> str:
    return f"{_tarih(o['onceki'])} – {_tarih(o['tespit'])}" if o.get("onceki") else _tarih(o["tespit"])


def _aciklama(o) -> str:
    if o["tur"] == "HIZMET_ADI_DEGISTI":
        return f"{o['eski']} → {o['yeni']}"
    if o["tur"] == "BELEDIYE_EKLENDI":
        return f"e-Devlet'e eklendi ({o.get('hizmet_sayisi', 0)} hizmet)"
    if o["tur"] == "BELEDIYE_CIKARILDI":
        return f"e-Devlet listesinden çıkarıldı ({o.get('hizmet_sayisi', 0)} hizmet vardı)"
    return o["baslik"]


def _grupla(olaylar):
    gruplar = defaultdict(list)
    for o in olaylar:
        gruplar[(o["belediye"], o["belediye_adi"], o["il"])].append(o)
    return sorted(gruplar.items(), key=lambda g: (g[0][2], g[0][1]))


def konu(olaylar: list[dict]) -> str:
    eklenen = sum(o["tur"] == "HIZMET_EKLENDI" for o in olaylar)
    kaldirilan = sum(o["tur"] == "HIZMET_KALDIRILDI" for o in olaylar)
    belediye = len({o["belediye"] for o in olaylar})
    parca = [f"{eklenen} eklendi" if eklenen else "", f"{kaldirilan} kaldırıldı" if kaldirilan else ""]
    detay = ", ".join(p for p in parca if p) or f"{len(olaylar)} değişiklik"
    return f"Belediye hizmetleri: {belediye} belediyede {detay} ({_tarih(olaylar[0]['tespit'])})"


def duz_metin(olaylar: list[dict], site: str | None) -> str:
    satirlar = [konu(olaylar), "", "Değişiklik, belirtilen iki tarama tarihi arasında olmuştur.", ""]
    for (slug, ad, il), grup in _grupla(olaylar):
        satirlar.append(f"{ad} ({il})")
        satirlar += [f"  [{ETIKET[o['tur']][0]}] {_aciklama(o)}  ({_aralik(o)})" for o in grup]
        if site:
            satirlar.append(f"  {site}#/belediye/{slug}")
        satirlar.append("")
    if site:
        satirlar.append(f"Tüm değişiklikler: {site}")
    return "\n".join(satirlar)


def html_metin(olaylar: list[dict], site: str | None) -> str:
    e = html.escape
    bloklar = []
    for (slug, ad, il), grup in _grupla(olaylar):
        ad_h = f'<a href="{e(site)}#/belediye/{e(slug)}" style="color:#1b2a47;text-decoration:none">{e(ad)}</a>' if site else e(ad)
        satirlar = []
        for o in grup:
            etiket, renk, zemin = ETIKET[o["tur"]]
            aciklama = e(_aciklama(o))
            if o.get("url") and o["tur"] in ("HIZMET_EKLENDI", "HIZMET_ADI_DEGISTI"):
                aciklama = f'<a href="{e(o["url"])}" style="color:#1f5ea8">{aciklama}</a>'
            grup = GRUP_RENKLERI.get(o.get("grup"))
            tr = f'<tr style="background:{grup[0]}" title="{e(grup[1])}">' if grup else "<tr>"
            satirlar.append(
                f'{tr}<td style="padding:6px 8px;border-top:1px solid #e3e7ed;white-space:nowrap;vertical-align:top;width:120px">'
                f'<span style="background:{zemin};color:{renk};border-radius:10px;padding:2px 8px;font-size:12px;font-weight:600">{etiket}</span></td>'
                f'<td style="padding:6px 8px;border-top:1px solid #e3e7ed">{aciklama}</td>'
                f'<td style="padding:6px 8px;border-top:1px solid #e3e7ed;color:#5f6b7a;font-size:12px;white-space:nowrap;text-align:right">{_aralik(o)}</td></tr>')
        bloklar.append(
            f'<div style="background:#fff;border:1px solid #d9dee6;border-radius:4px;margin:0 0 12px;padding:12px">'
            f'<div style="font-weight:600;font-size:15px;margin-bottom:6px">{ad_h} '
            f'<span style="color:#5f6b7a;font-weight:400">· {e(il)}</span></div>'
            f'<table style="width:100%;border-collapse:collapse;font-size:14px">{"".join(satirlar)}</table></div>')
    dugme = (f'<p style="text-align:center;margin:20px 0 4px"><a href="{e(site)}" style="background:#d0021b;color:#fff;'
             f'padding:10px 18px;border-radius:4px;text-decoration:none;font-weight:600">Tüm değişiklikleri gör</a></p>') if site else ""
    return f"""<!doctype html><html lang="tr"><body style="margin:0;background:#eef1f5;font-family:'Segoe UI',Roboto,Arial,sans-serif;color:#1f2933">
<div style="max-width:680px;margin:0 auto">
<div style="background:#1b2a47;border-top:4px solid #d0021b;color:#fff;padding:16px 20px;font-size:18px">Belediye Hizmetleri <b>Tarama</b></div>
<div style="padding:16px 20px">
<h1 style="font-size:18px;margin:0 0 4px">{e(konu(olaylar))}</h1>
<p style="color:#5f6b7a;margin:0 0 16px;font-size:13px">Tarihler, değişikliğin olduğu iki tarama arasındaki aralığı gösterir.</p>
{"".join(bloklar)}{dugme}
</div>
<div style="color:#5f6b7a;font-size:12px;padding:0 20px 20px">Bu e-posta otomatik tarama tarafından gönderilmiştir.</div>
</div></body></html>"""


EXCEL_TURU = "application/vnd.ms-excel.sheet.macroEnabled.12"


def excel_eki() -> dict | None:
    """Excel güncellendiyse {'dosya', 'ad', 'degisiklikler', 'uyarilar'} döner."""
    rapor, dosya = os.environ.get("EXCEL_RAPOR"), os.environ.get("EXCEL_DOSYA")
    if not rapor or not dosya or not Path(rapor).exists() or not Path(dosya).exists():
        return None
    r = json.loads(Path(rapor).read_text("utf-8"))
    if not r.get("degisiklikler"):
        return None
    return {"dosya": Path(dosya), "ad": os.environ.get("EXCEL_AD") or "e-devlet çalışması.xlsm", **r}


def _excel_ozeti(excel: dict) -> list[str]:
    hucre = sum(1 for d in excel["degisiklikler"] if not d["islem"].startswith("Hizmet sayısı"))
    sayi = len(excel["degisiklikler"]) - hucre
    satirlar = [f"Excel çalışmanız güncellendi (ekte): {hucre} hizmet hücresi, {sayi} hizmet sayısı. "
                "Bu güncellemede değişen hücreler renkli dolguyla işaretli (yeşil: eklendi, kırmızı: kaldırıldı, "
                "sarı: ad/sayı değişti); önceki dolgular kaldırıldı. Tam liste 'Otomatik Güncellemeler' sayfasında."]
    satirlar += [f"Uyarı: {u}" for u in excel.get("uyarilar", [])]
    return satirlar


def govdeler(olaylar, site, excel: dict | None = None) -> tuple[str, str]:
    """E-posta metni ve HTML'i (Excel güncellendiyse başında özet kutusu ile)."""
    ek = _excel_ozeti(excel) if excel else []
    metin = "\n".join(ek + ([""] if ek else [])) + duz_metin(olaylar, site)
    govde = html_metin(olaylar, site)
    if ek:
        kutu = ('<div style="background:#e3f4ea;border:1px solid #9fd5b6;border-radius:4px;padding:10px 12px;'
                'margin:0 0 12px;font-size:14px">' + "<br>".join(html.escape(x) for x in ek) + "</div>")
        govde = govde.replace('<div style="padding:16px 20px">', '<div style="padding:16px 20px">' + kutu, 1)
    return metin, govde


def eposta_olustur(olaylar, site, gonderen: str, alicilar: list[str], excel: dict | None = None) -> EmailMessage:
    m = EmailMessage()
    m["Subject"] = konu(olaylar)
    m["From"] = formataddr(("Belediye Hizmetleri Tarama", gonderen))
    m["To"] = ", ".join(alicilar)
    m["Message-ID"] = make_msgid(domain=gonderen.split("@")[-1])
    metin, govde = govdeler(olaylar, site, excel)
    m.set_content(metin)
    m.add_alternative(govde, subtype="html")
    if excel:
        m.add_attachment(excel["dosya"].read_bytes(), maintype="application",
                         subtype=EXCEL_TURU.split("/")[1], filename=excel["ad"])
    return m


def eposta(olaylar, site):
    alicilar = [a.strip() for a in os.environ["BILDIRIM_EPOSTA"].split(",") if a.strip()]
    kullanici, sifre = os.environ["SMTP_KULLANICI"], os.environ["SMTP_SIFRE"]
    sunucu = os.environ.get("SMTP_SUNUCU") or "smtp.gmail.com"
    port = int(os.environ.get("SMTP_PORT") or 587)
    mesaj = eposta_olustur(olaylar, site, kullanici, alicilar, excel_eki())
    baglam = ssl.create_default_context()
    if port == 465:
        smtp = smtplib.SMTP_SSL(sunucu, port, context=baglam, timeout=30)
    else:
        smtp = smtplib.SMTP(sunucu, port, timeout=30)
        smtp.starttls(context=baglam)
    with smtp:
        smtp.login(kullanici, sifre)
        smtp.send_message(mesaj)
    print(f"E-posta gönderildi: {', '.join(alicilar)}")


def webhook_verisi(olaylar, site, excel: dict | None = None) -> dict:
    """n8n vb. için: e-postanın hazır konusu, metni, HTML'i ve (güncellendiyse) base64 Excel eki."""
    metin, govde = govdeler(olaylar, site, excel)
    veri = {"konu": konu(olaylar), "metin": metin, "html": govde, "site": site, "olaylar": olaylar, "excel": None}
    if excel:
        veri["excel"] = {"ad": excel["ad"], "tur": EXCEL_TURU,
                         "icerik": base64.b64encode(excel["dosya"].read_bytes()).decode("ascii")}
    return veri


def webhook(olaylar, site):
    basliklar = {}
    if os.environ.get("WEBHOOK_ANAHTAR"):
        basliklar["X-Bildirim-Anahtar"] = os.environ["WEBHOOK_ANAHTAR"]
    httpx.post(os.environ["WEBHOOK_URL"], timeout=120, headers=basliklar,
               json=webhook_verisi(olaylar, site, excel_eki())).raise_for_status()
    print("Webhook çağrıldı.")


def kanallar() -> list:
    """Önce webhook (n8n e-postayı kendisi gönderir), o olmazsa ya da başarısız olursa SMTP ile e-posta."""
    k = []
    if os.environ.get("WEBHOOK_URL"):
        k.append(webhook)
    if all(os.environ.get(d) for d in ("BILDIRIM_EPOSTA", "SMTP_KULLANICI", "SMTP_SIFRE")):
        k.append(eposta)
    return k


def bildir(olaylar: list[dict]) -> int:
    """Bildirim hiçbir kanaldan gönderilemediyse 1, aksi hâlde 0 döner.

    Kanallar sırayla denenir ve ilk başarılı olanda durulur: n8n e-postayı gönderdiyse SMTP ile ikinci kez
    gönderilmez; n8n'e ulaşılamazsa SMTP yedek olarak devreye girer.
    """
    olaylar = filtrele(olaylar, os.environ.get("BILDIRIM_FILTRE", ""))
    if not olaylar:
        print("Bildirilecek değişiklik yok.")
        return 0
    secili = kanallar()
    if not secili:
        print("Bildirim ayarlanmamış: SMTP bilgileri (BILDIRIM_EPOSTA, SMTP_KULLANICI, SMTP_SIFRE) "
              "veya WEBHOOK_URL gerekli (belgeler/bildirim.md).")
        return 0
    site = site_adresi()
    for kanal in secili:
        try:
            kanal(olaylar, site)
            return 0
        except (OSError, smtplib.SMTPException, httpx.HTTPError) as e:
            print(f"{kanal.__name__} bildirimi gönderilemedi: {e}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    dosya = Path(argv[0])
    olaylar = json.loads(dosya.read_text("utf-8")) if dosya.exists() else []
    return 1 if bildir(olaylar) else 0


if __name__ == "__main__":
    sys.exit(main())
