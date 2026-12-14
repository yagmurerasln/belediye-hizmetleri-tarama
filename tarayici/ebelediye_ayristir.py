"""Belediyelerin kendi e-Belediye portallarından hizmet listesini çıkarır.

e-Belediye portalları belediyeden belediyeye farklı yazılımlarla (farklı firmalar) kurulur; ortak bir sayfa
yapısı yoktur. Bu yüzden ayrıştırma sınıf adlarına değil, link metinlerine dayanır:

  1. Portal adresi bulunur: e-Devlet'teki "e-Belediye" hizmet sayfasındaki dış link, belediyenin sitesindeki
     "e-Belediye" linki ya da alan adı tahmini (ebelediye.<ad>.bel.tr).
  2. Portalın ana sayfasındaki (ve "Online İşlemler" gibi en fazla birkaç alt sayfadaki) linklerden,
     metni bir belediye hizmetine benzeyenler (borç, ödeme, sorgulama, beyan, ruhsat, imar...) alınır;
     "Giriş", "İletişim", "KVKK" gibi gezinme linkleri atılır.

Ağ erişimi yoktur; yalnız HTML üzerinde çalışır, bu yüzden kolay test edilir.
"""

import re
from urllib.parse import urljoin, urlsplit

from selectolax.lexbor import LexborHTMLParser as HTMLParser

from .ayristir import Hizmet, hizmet_anahtari
from .metin import bosluk_temizle, sadelestir

# Hizmetlerin nasıl okunduğu değiştiğinde artırılır (sahte "eklendi/kaldırıldı" olaylarını önler).
AYRISTIRICI_SURUMU = 2  # 2: haber/ilan/müdürlük adları ve kart açıklamaları ayıklanıyor, portal seçimi sıkılaştı

# Bir link metninin hizmet sayılması için içermesi gereken kelimeler (sadeleştirilmiş, kelime başı eşleşir).
HIZMET_KOKLERI = (
    "abone", "arsa", "basvur", "belge", "beyan", "borc", "cenaze", "ceza", "cevre", "defin", "dilekce", "dogrula",
    "ecrimisil", "emlak", "evlen", "evrak", "fatura", "harc", "ihbar", "imar",
    "insaat", "isyeri", "iskan", "kira", "makbuz", "mezar", "nikah", "numarataj", "odeme", "ode", "otopark",
    "parsel", "randevu", "rayic", "reklam", "ruhsat", "sayac", "sikayet", "sorgu", "tahakkuk", "tahsilat",
    "tahsis", "talep", "tebligat", "temizlik", "tapu", "vergi", "yapi", "zabita",
)
# Kısa olduğu için yalnız tam kelime olarak eşleşenler ('su' -> 'Su Faturası', ama 'sure' değil).
HIZMET_KELIMELERI = {"su", "ada", "adres", "harita"}
# Kök listesinde olmasa da hizmet sayılan ifadeler.
HIZMET_IFADELERI = ("kent rehberi",)
# Hizmet kelimesi içerse de hizmet olmayan linkler: hesap/gizlilik/gezinme, birim adları, haber ve ilanlar,
# mevzuat ve bilgi sayfaları. Sadeleştirilmiş metinde kelime başında aranır.
HIZMET_DEGIL = (
    "kisisel veri", "kvkk", "aydinlatma metni", "gizlilik", "cerez", "sifre", "giris yap", "uye ol", "uyelik",
    "kayit ol", "oturum", "cikis", "iletisim", "hakkimizda", "yardim", "sikca sorulan", "kullanim kosul",
    "facebook", "twitter", "instagram", "youtube", "whatsapp", "linkedin", "mobil uygulama", "app store",
    "google play", "abone ol", "bulten", "tumunu gor", "devamini oku", "detay", "tiklayiniz", "acik riza",
    # birimler ve yönetim
    "mudurlugu", "mudurlugun", "baskanligi", "baskanligin", "memurlugu", "meclis", "encumen", "komisyon",
    "stratejik", "faaliyet rapor", "idari yapi", "ekonomik yapi", "nufus",
    # haber, ilan, duyuru
    "haber", "duyuru", "vefat", "festival", "toren", "proje", "belgesel", "ihale", "askida", "askidaki", "kurs",
    # mevzuat, bilgi ve doğrulama adımları
    "yonetmelik", "kanun", "sayili", "tarife", "kalite belge", "kilavuz", "rehberi", "dogrulama linki",
    "dogrulama kodu", "telefon dogrulama", "posta dogrulama", "ornekleri",
)
_DEGIL = re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(d) for d in HIZMET_DEGIL) + ")")
# Haber başlığı izleri: tarih, "2 yıl önce", tırnak, iki nokta, üç nokta.
_HABER_IZI = re.compile(
    r"\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\b\d{1,2}\s+(ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|"
    r"kasim|aralik)\b|\b(ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik)\s+\d{4}\b|"
    r"\b\d+\s+(dakika|saat|gun|hafta|ay|yil)\s+once\b|\b(pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar)$")
_HABER_ISARETI = re.compile(r"[“”\"«»:]|\.\.\.|…")
# Material/Font Awesome ikon adları ('verified', 'open_in_new', 'chevron_right') ve yön işaretleri.
_IKON_ADI = re.compile(r"^[a-z]+(_[a-z]+)*$")
_KENAR = "|•·-–—›»→↗>*:;,. "
# Portalın hizmet listesini içerebilecek alt sayfalar.
ALT_SAYFA = re.compile(r"\b(online|e) (islem|hizmet)|tum hizmet|^hizmetler$|islemler$|e belediye", re.I)
# e-Belediye linkini tanımak için (adres ve metin). Kelime başında aranır: 'gelistirme-hizmetleri' eşleşmez.
EBELEDIYE_ADRES = re.compile(r"(?<![a-z0-9])(e-?belediye|ebel(?![a-z])|online-?islem|e-?islem|e-?hizmet)", re.I)
# Portal (e-Belediye yazılımı) olduğu alan adından anlaşılan sunucular: ebelediye.x.bel.tr, online.x.bel.tr...
PORTAL_ALT_ALANI = re.compile(r"^(e-?belediye|online|onlineislem|e-?islem|e-?hizmet(ler)?|ebys|portal|eportal|"
                              r"ebelediyeportal|vatandas|e-?odeme)\d*\.", re.I)
EBELEDIYE_METIN = re.compile(r"\be ?belediye\b|online (islem|hizmet|odeme)|e (islem|hizmet)", re.I)

DIS_SITE = ("turkiye.gov.tr", "cimer.gov.tr", "facebook.com", "twitter.com", "x.com", "instagram.com",
            "youtube.com", "linkedin.com", "google.com", "apple.com", "whatsapp.com", "gib.gov.tr")

# Portal yazılımını tahmin etmek için sayfada aranan izler. Tahminidir: firma adı sayfada (çoğunlukla alt
# bilgide) geçiyorsa yazılır. Yeni bir firma eklemek için bu sözlüğe satır eklemek yeterlidir.
SAGLAYICILAR = {
    "Ulakbel": ("ulakbel", "ulak bilisim", "ulakbilisim"),
    "Sampaş": ("sampas",),
    "Univera": ("univera",),
    "Netcad": ("netcad",),
    "İnnova": ("innova.com.tr", "innova bilisim"),
}

# JavaScript ile çizilen (tek sayfa uygulaması) portalların izleri: bunlarda hizmet linkleri HTML'de yoktur.
_SPA_IZI = re.compile(r'<div id="(root|app)">\s*</div>|ng-app|<app-root|__NEXT_DATA__|data-reactroot', re.I)


def _host(url: str) -> str:
    return (urlsplit(url).hostname or "").lower()


def kayitli_alan(host: str) -> str:
    """'ebelediye.yildirim.bel.tr' -> 'yildirim.bel.tr' (aynı kuruma ait alt alan adlarını eşlemek için)."""
    parca = host.lower().removeprefix("www.").split(".")
    ikinci_duzey = len(parca) >= 3 and parca[-2] in ("bel", "gov", "com", "org", "net", "edu", "k12", "web", "gen")
    return ".".join(parca[-3:] if ikinci_duzey else parca[-2:])


def _dis_site_mi(host: str) -> bool:
    return any(host == d or host.endswith("." + d) for d in DIS_SITE)


def hizmet_metni_mi(metin: str) -> bool:
    if _HABER_ISARETI.search(metin):
        return False
    s = sadelestir(metin)
    kelimeler = s.split()
    if not 3 <= len(s) <= 70 or len(kelimeler) > 8 or s.isdigit():
        return False
    if any(i == s or s.endswith(" " + i) for i in HIZMET_IFADELERI):
        return True
    if _DEGIL.search(s) or _HABER_IZI.search(s):
        return False
    # 'İlan Reklam Vergisi' hizmettir, 'Kira İhale İlanı' / 'İmar ve Şehircilik İlanları' değildir.
    if any(k.startswith("ilan") for k in kelimeler) and "reklam" not in kelimeler:
        return False
    # 'Zabıta Hizmetleri', 'Temizlik ve Atık Hizmetleri' gibi birim/tanıtım sayfaları.
    if kelimeler[-1] in ("hizmetleri", "hizmeti", "hizmetlerimiz"):
        return False
    return (any(i in s for i in HIZMET_IFADELERI)
            or any(k in HIZMET_KELIMELERI or k.startswith(HIZMET_KOKLERI) for k in kelimeler))


def _parcalar(dugum) -> list[str]:
    """Düğümün metin parçaları; ikon adları ve kenardaki işaretler atılır."""
    sonuc = []
    for p in dugum.text(separator="\n").split("\n"):
        p = re.sub(r"\s*\(yeni sekmede açılır\)$", "", bosluk_temizle(p), flags=re.I).strip(_KENAR)
        if p and not _IKON_ADI.match(p):
            sonuc.append(p)
    return sonuc


def _yinelenen_yari(metin: str) -> str:
    """'ENCÜMEN KARARLARI ENCÜMEN KARARLARI' -> 'ENCÜMEN KARARLARI'."""
    k = metin.split()
    if len(k) % 2 == 0 and k[: len(k) // 2] == k[len(k) // 2:]:
        return " ".join(k[: len(k) // 2])
    return metin


def _metin(dugum) -> str:
    """Linkin görünen adı. Kartlarda (başlık + açıklama) yalnız başlık alınır."""
    for secici in ("h1, h2, h3, h4, h5, h6", "strong, b", "[class*=title], [class*=baslik], [class*=name]"):
        baslik = dugum.css_first(secici)
        if baslik:
            p = _parcalar(baslik)
            if p:
                return _yinelenen_yari(p[0])
    parcalar = _parcalar(dugum)
    if len(parcalar) > 1:
        # Kategori etiketi + başlık + açıklama: hizmete benzeyen ilk parça başlıktır.
        for p in parcalar:
            if hizmet_metni_mi(p):
                return _yinelenen_yari(p)
        return _yinelenen_yari(parcalar[0])
    if parcalar:
        return _yinelenen_yari(parcalar[0])
    return (bosluk_temizle(dugum.attributes.get("title") or "")
            or bosluk_temizle(dugum.attributes.get("aria-label") or ""))


def _temiz_agac(html: str, ana_site: bool = False):
    """Script, stil ve ikonlar atılmış ağaç. ana_site=True ise (belediyenin kurumsal sitesindeki bir sayfa)
    üst menü, alt bilgi, haber ve duyuru bölümleri de atılır: oradaki linkler o sayfanın hizmetleri değildir."""
    agac = HTMLParser(html)
    for gereksiz in agac.css("script, style, noscript, template, svg, i, [class*=icon], [class*=material]"):
        gereksiz.decompose()
    # Haber, duyuru, alt bilgi her sayfada atılır; üst menü yalnız kurumsal sitede (portalda menü = hizmet listesi).
    secici = ("footer, [class*=footer], [id*=footer], [class*=haber], [class*=news], [class*=duyuru], "
              "[class*=slider], [class*=breadcrumb]")
    if ana_site:
        secici += ", header, nav, aside, [class*=menu], [id*=menu], [class*=header], [id*=header]"
    for gereksiz in agac.css(secici):
        gereksiz.decompose()
    return agac


def portal_sunucusu_mu(url: str) -> bool:
    """Adres, belediyenin ayrı e-Belediye sunucusunda mı (ebelediye.x.bel.tr, online.x.bel.tr)?"""
    return bool(PORTAL_ALT_ALANI.match(_host(url)))


def portal_linki(html: str, sayfa_url: str, *, her_dis_link: bool = False) -> str | None:
    """Bir sayfadaki e-Belediye portalı linki.

    Belediye sitesinin ana sayfasında 'e-Belediye' / 'Online İşlemler' linki aranır. her_dis_link=True ise
    (e-Devlet'in 'e-Belediye' hizmet sayfası gibi kurumun sitesine yönlendiren sayfalarda) e-Devlet dışına giden
    herhangi bir belediye linki de aday sayılır.
    """
    adaylar: list[tuple[int, int, str]] = []
    agac = _temiz_agac(html)
    dugumler = agac.css("a[href], form[action]")
    for sira, a in enumerate(dugumler):
        href = (a.attributes.get("href") or a.attributes.get("action") or "").strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        url = urljoin(sayfa_url, href)
        parca = urlsplit(url)
        host = (parca.hostname or "").lower()
        if parca.scheme not in ("http", "https") or not host or _dis_site_mi(host):
            continue
        metin = sadelestir(_metin(a) if a.tag == "a" else "")
        puan = 0
        if EBELEDIYE_ADRES.search(host) or EBELEDIYE_ADRES.search(parca.path):
            puan += 3
        if PORTAL_ALT_ALANI.match(host):
            puan += 2  # ayrı portal sunucusu, sitedeki tanıtım sayfasından iyidir
        if EBELEDIYE_METIN.search(metin):
            puan += 2
        if her_dis_link and (host.endswith(".bel.tr") or puan):
            puan += 1
        if puan and not izinli_sunucu(host, sayfa_url):
            continue
        if puan:
            adaylar.append((-puan, sira, url))
    return min(adaylar)[2] if adaylar else None


def izinli_sunucu(host: str, kaynak_url: str) -> bool:
    """Belediyeye ait sayılabilecek sunucu: .bel.tr uzantılı ya da linki veren sitenin alan adında.
    Başka kurumların sitelerine (örn. su idaresi aski.gov.tr) giden linkler portal sayılmaz."""
    if host.endswith(".bel.tr"):
        return True
    kaynak = _host(kaynak_url)
    return kaynak != "www.turkiye.gov.tr" and kaynak_alan(kaynak) == kaynak_alan(host)


def kaynak_alan(host: str) -> str:
    return kayitli_alan(host)


def alt_sayfalar(html: str, sayfa_url: str, sinir: int = 3) -> list[str]:
    """Portal içinde hizmet listesini taşıyabilecek alt sayfalar ('Online İşlemler', 'Tüm Hizmetler'...)."""
    alan = kayitli_alan(_host(sayfa_url))
    sonuc: list[str] = []
    for a in _temiz_agac(html, ana_site=not portal_sunucusu_mu(sayfa_url)).css("a[href]"):
        href = (a.attributes.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        url = urljoin(sayfa_url, href).split("#")[0]
        if kayitli_alan(_host(url)) != alan or url.rstrip("/") == sayfa_url.split("#")[0].rstrip("/"):
            continue
        if ALT_SAYFA.search(sadelestir(_metin(a))) and url not in sonuc:
            sonuc.append(url)
        if len(sonuc) >= sinir:
            break
    return sonuc


def hizmetler(html: str, sayfa_url: str) -> list[Hizmet]:
    """Portal sayfasındaki hizmetler. Linkler ve düğmeler okunur; metni hizmete benzemeyenler atılır.

    Başka kurumlara (e-Devlet, sosyal medya) giden linkler alınmaz. Adresi olmayan düğmelerin ve aynı adrese giden
    birden çok hizmetin adresi, adı değişen hizmetin yanlış tanınmaması için '#anahtar' ile ayrılır.
    """
    alan = kayitli_alan(_host(sayfa_url))
    bulunan: dict[str, Hizmet] = {}
    for dugum in _temiz_agac(html, ana_site=not portal_sunucusu_mu(sayfa_url)).css("a, button, [role=menuitem]"):
        metin = _metin(dugum)
        if not hizmet_metni_mi(metin):
            continue
        href = (dugum.attributes.get("href") or "").strip()
        if href and not href.startswith(("#", "javascript:")):
            url = urljoin(sayfa_url, href)
            parca = urlsplit(url)
            if parca.scheme not in ("http", "https"):
                continue
            host = (parca.hostname or "").lower()
            if _dis_site_mi(host) or (kayitli_alan(host) != alan and not host.endswith(".bel.tr")):
                continue
        else:
            url = sayfa_url.split("#")[0]
        anahtar = hizmet_anahtari(metin)
        if anahtar and anahtar not in bulunan:
            bulunan[anahtar] = Hizmet(anahtar, metin, url)

    adres_sayisi: dict[str, int] = {}
    for h in bulunan.values():
        adres_sayisi[h.url] = adres_sayisi.get(h.url, 0) + 1
    return sorted((Hizmet(h.anahtar, h.baslik, f"{h.url.split('#')[0]}#{h.anahtar}") if adres_sayisi[h.url] > 1 else h
                   for h in bulunan.values()), key=lambda h: h.anahtar)


def saglayici(html: str, url: str = "") -> str | None:
    """Portal yazılımının firması (tahmini)."""
    iz = sadelestir(html[-20000:] + " " + html[:5000]) + " " + url.lower()
    for ad, izler in SAGLAYICILAR.items():
        if any(i in iz for i in izler):
            return ad
    return None


def giris_sayfasi_mi(url: str, html: str) -> bool:
    """Portal yalnız giriş formu gösteriyor mu (hizmetler girişten sonra)?"""
    yol = urlsplit(url).path.lower()
    if re.search(r"login|giris|signin|oturum", yol):
        return True
    agac = HTMLParser(html)
    return bool(agac.css_first("input[type=password]")) and len(agac.css("a[href]")) < 25


def js_ile_mi(html: str) -> bool:
    """Sayfa içeriği JavaScript ile mi çiziliyor (linkler HTML'de yok)?"""
    return bool(_SPA_IZI.search(html)) and len(HTMLParser(html).css("a[href]")) < 15


def belediye_sayfasi_mi(html: str, ad: str, il: str, il_de_aransin: bool) -> bool:
    """Tahminle bulunan bir sitenin bu belediyeye ait olup olmadığı: sayfada belediyenin adı (ve gerekirse il) geçmeli."""
    metin = " " + sadelestir(_temiz_agac(html).text(separator=" ")) + " "
    cekirdek = re.sub(r"\s*(buyuksehir )?belediyesi$", "", sadelestir(ad))
    if f" {cekirdek} " not in metin:
        return False
    return not il_de_aransin or f" {sadelestir(il)} " in metin


def alan_adi_tahminleri(slug: str, il: str, tur: str) -> list[str]:
    """Belediyenin olası alan adları: 'yildirim-belediyesi' -> ['yildirim.bel.tr'].

    Büyükşehirler il adını kullanır ('bursa.bel.tr'). e-Devlet bazı ilçeleri il önekiyle yazar
    ('bursa-yenisehir-belediyesi'): hem 'bursayenisehir' hem 'yenisehir' denenir.
    """
    il_s = sadelestir(il).replace(" ", "")
    ad = re.sub(r"-(buyuksehir-)?belediyesi$", "", slug)
    adaylar = [il_s] if tur == "buyuksehir" else []
    adaylar += [ad.replace("-", ""), ad]
    if ad.startswith(il_s + "-"):
        adaylar.append(ad[len(il_s) + 1:].replace("-", ""))
    sonuc: list[str] = []
    for a in adaylar:
        if a and f"{a}.bel.tr" not in sonuc:
            sonuc.append(f"{a}.bel.tr")
    return sonuc
