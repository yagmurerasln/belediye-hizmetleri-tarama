"""e-Devlet sayfa yapısını incelemek için teşhis aracı.

Kullanım: python -m tarayici.teshis [/yol ...]
Her sayfa için durum kodunu, başlığı, linkleri, select seçeneklerini ve form/script ipuçlarını yazdırır.
"""

import re
import sys

import httpx
from selectolax.lexbor import LexborHTMLParser as HTMLParser

from .calistir import KULLANICI_AJANI, VARSAYILAN_TABAN

VARSAYILAN_YOLLAR = ["/nilufer-belediyesi", "/nilufer-belediyesi?belediye=TumHizmetler",
                     "/nilufer-belediyesi?kimlikDogrulama=Hizmetleri"]
# Her sayfada tekrar eden üst/alt menü linkleri (çıktıyı kısaltmak için gizlenir)
GURULTU = re.compile(r"^(#|/$|javascript:|/bilgilendirme|/iletisim|/cok-kullanilan|/yeni-eklenen|/hizmetler$|/non-citizens"
                     r"|/site-haritasi|/e-devlette-engel-yok|/cumhurbaskanligi-iletisim|https?://(giris\.turkiye|detsis|www\.facebook"
                     r"|twitter|www\.youtube|www\.instagram|siberguvenlik|www\.turksat))")


def incele(http: httpx.Client, yol: str):
    print(f"\n{'=' * 100}\n{yol}")
    try:
        y = http.get(VARSAYILAN_TABAN + yol)
    except httpx.HTTPError as e:
        print(f"  HATA: {e}")
        return
    print(f"  durum={y.status_code} son_url={y.url} boyut={len(y.text)} "
          f"tur={y.headers.get('content-type')}")
    agac = HTMLParser(y.text)
    baslik = agac.css_first("title")
    print(f"  başlık: {baslik.text(strip=True) if baslik else '-'}")
    h1 = agac.css_first("h1")
    print(f"  h1: {h1.text(strip=True) if h1 else '-'}")

    linkler = agac.css("a[href]")
    print(f"  link sayısı: {len(linkler)}")
    for a in linkler[:400]:
        if GURULTU.match(a.attributes.get("href") or ""):
            continue
        metin = re.sub(r"\s+", " ", a.text(separator=" ")).strip()[:70]
        sinif = a.attributes.get("class") or ""
        print(f"    A  {a.attributes.get('href')!s:<75} | {metin} | class={sinif}")

    for s in agac.css("select"):
        secenekler = s.css("option")
        print(f"  SELECT name={s.attributes.get('name')} id={s.attributes.get('id')} "
              f"seçenek={len(secenekler)}")
        for o in secenekler[:100]:
            print(f"    O  value={o.attributes.get('value')!s:<40} | {o.text(strip=True)[:60]}")

    for f in agac.css("form"):
        print(f"  FORM action={f.attributes.get('action')} method={f.attributes.get('method')}")

    for sc in agac.css("script"):
        src = sc.attributes.get("src")
        icerik = sc.text() or ""
        if src:
            print(f"  SCRIPT src={src}")
        elif re.search(r"belediye|\.json|ajax|fetch\(|url", icerik, re.I):
            print(f"  SCRIPT (satır içi, {len(icerik)} karakter): {' '.join(icerik.split())[:300]}")

    # Hizmet listesinin başlık yapısı (örn. 'Kimlik Doğrulama Hizmetleri', 'Kuruma Ait İnternet Sitesi Üzerinden
    # Sunulan Hizmetler'): hizmet linklerini içeren bölümdeki başlıklar ve linkler sayfadaki sırasıyla yazılır.
    ilk = agac.css_first("a.integratedService")
    kap = ilk
    for _ in range(4):
        if kap is not None and kap.parent is not None and kap.parent.tag != "body":
            kap = kap.parent
    if kap is not None:
        print(f"  YAPI ({kap.tag} class={kap.attributes.get('class')}):")
        for d in kap.traverse():
            if d.tag in ("h1", "h2", "h3", "h4", "h5", "h6", "legend", "dt", "strong", "b") or (
                    d.tag in ("div", "span", "p", "li", "ul", "section") and re.search(
                        r"title|baslik|head|categor|group", d.attributes.get("class") or "", re.I)):
                metin = re.sub(r"\s+", " ", d.text(separator=" ")).strip()[:90]
                print(f"    B  <{d.tag} class={d.attributes.get('class')}> {metin}")
            elif d.tag == "a":
                metin = re.sub(r"\s+", " ", d.text(separator=" ")).strip()[:60]
                print(f"    A  {metin} | class={d.attributes.get('class')}")

    # Ham HTML'den ipucu: 'belediye' geçen ilk kısımlar
    for m in list(re.finditer(r"belediye", y.text, re.I))[:0]:
        parca = re.sub(r"\s+", " ", y.text[max(0, m.start() - 200): m.end() + 200])
        print(f"  HAM …{parca}…")


def main(argv=None):
    yollar = (sys.argv[1:] if argv is None else argv) or VARSAYILAN_YOLLAR
    with httpx.Client(timeout=30, follow_redirects=True,
                      headers={"User-Agent": KULLANICI_AJANI, "Accept-Language": "tr-TR,tr;q=0.9"}) as http:
        for yol in yollar:
            incele(http, yol)


if __name__ == "__main__":
    main()
