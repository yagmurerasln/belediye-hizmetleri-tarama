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
from .metin import bosluk_temizle, kucult, sadelestir

_ASCII_HARF = str.maketrans("çğıöşüâîû", "cgiosuaiu")

# Hizmetlerin nasıl okunduğu değiştiğinde artırılır (sahte "eklendi/kaldırıldı" olaylarını önler).
AYRISTIRICI_SURUMU = 3
# Yalnız hizmet okuma/süzme kuralları değiştiğinde artırılır. Portal adresleri korunur (veri baştan kurulmaz);
# her belediyenin yeni kurallarla ilk okunduğu taramadaki hizmet farkları olay sayılmaz.
# 2: menü grup başlıkları, 'Ödeme Noktaları' gibi bilgi sayfaları ve aynı ekrana giden tekrarlar atılır.
# 3: belediye sitesinin içindeki portallarda haber, duyuru, ilan, etiket/kategori ve belge (pdf) linkleri atılır.
HIZMET_SURUMU = 3

# Bir link metninin hizmet sayılması için içermesi gereken kelimeler (sadeleştirilmiş, kelime başı eşleşir).
HIZMET_KOKLERI = (
    "abone", "arsa", "basvur", "belge", "beyan", "borc", "cenaze", "ceza", "cevre", "defin", "dilekce", "dogrula",
    "ecrimisil", "emlak", "encumen", "evlen", "evrak", "fatura", "harc", "ihale", "ihbar", "ilan", "imar",
    "insaat", "isyeri", "iskan", "kira", "makbuz", "mezar", "nikah", "numarataj", "odeme", "ode", "otopark",
    "parsel", "randevu", "rayic", "reklam", "rehber", "ruhsat", "sayac", "sikayet", "sorgu", "tahakkuk", "tahsilat",
    "tahsis", "talep", "tebligat", "temizlik", "tapu", "vergi", "yapi", "zabita",
)
# Kısa olduğu için yalnız tam kelime olarak eşleşenler ('su' -> 'Su Faturası', ama 'sure' değil).
HIZMET_KELIMELERI = {"su", "ada", "plan", "adres", "hal", "pazar", "harita"}
# Hizmet kelimesi içerse de hizmet olmayan (hesap, gizlilik, gezinme) linkler.
HIZMET_DEGIL = (
    "kisisel veri", "kvkk", "aydinlatma metni", "gizlilik", "cerez", "sifre", "giris yap", "uye ol", "uyelik",
    "kayit ol", "oturum", "cikis", "iletisim", "hakkimizda", "yardim", "sikca sorulan", "kullanim kosul",
    "facebook", "twitter", "instagram", "youtube", "whatsapp", "linkedin", "mobil uygulama", "app store",
    "google play", "tumunu gor", "devamini oku", "detay",
    # Bilgi sayfaları: hizmet kelimesi içerir ama bir işlem değildir.
    "odeme noktalari", "odeme noktalarimiz", "hizmet noktalari", "hizmet noktalarimiz", "telefon rehberi",
    "vergi takvimi", "dilekce ve formlar",
)
# Portal belediye sitesinin bir sayfasındaysa sitenin haber, duyuru, meclis/ihale ilanı ve bilgi sayfaları da
# sayfada olur; bunlar orada hizmet sayılmaz. Ayrı portallarda 'İhaleler', 'Encümen Kararları' gerçek hizmettir.
SITE_ICI_DEGIL = (
    "meclis", "gundem", "festival", "baskan", "haber", "duyuru", "etkinlik", "toplanti", "kampanya", "ihale",
    "sonuc ilani", "gerekli belge", "nufus yapisi", "kurumsal", "idari yapi", "rehber", "encumen", "ilani",
    # İlan ve duyuru cümleleri: 'Araç Kiralama Hizmeti Alınacaktır', 'Zabıta Memuru Alımı Başvuru Listesi',
    # 'Başvuru Kılavuzunu Buradan İndirebilirsiniz', 'Güncel vefat ilanları için tıklayın'.
    # 'Vefat ve Defin' (cenaze hizmeti) kalır; vefat ilanları ve listeleri atılır.
    "alinacak", "alimi", "indirebilir", "tiklayin", "vefat ilan", "vefat eden",
)
# Belediye sitesinin içindeki portalda bu yol parçalarından birini taşıyan linkler haber, duyuru, ilan listesi, etiket
# ya da kategori sayfasıdır, hizmet değildir ('/haber/gebze-de-241-hektar-alanda-imar-uygulamasi_7505.html',
# '/duyuru/418-kurum-ici-zabita-memuru-alimi...'). Tekil 'ilan' yok: '#/modules/sifreli/ilan' İlan Reklam Beyanı
# ekranıdır. Ayrı portallarda uygulanmaz ('Admin İşlemleri - Duyurular' gibi ekranlar orada portalın parçasıdır).
SITE_ICI_HABER_YOLU = frozenset({
    "haber", "haberler", "duyuru", "duyurular", "ilanlar", "manset", "mansetler", "guncel", "etkinlik",
    "etkinlikler", "basin", "bulten", "blog", "galeri", "tag", "etiket", "kategori", "category",
})
# Yıl klasörü ('/2024/05/21/...' haber yazısı, '/abld_folder/2022/...' yüklenen dosya) ve belge dosyaları.
_YIL_YOLU = re.compile(r"^(19|20)\d\d$")
_BELGE = re.compile(r"\.(pdf|docx?|xlsx?|pptx?|zip|rar)$", re.I)
# Kesme işaretiyle ek alan özel ad ('Gebze’de', 'Kartal'ın') site içinde haber başlığı izidir.
_OZEL_AD_EKI = re.compile(r"\w['’]\w")
# Etiket ve kategori listeleri portal adresi olamaz ('kazanci.bel.tr/tag/e-belediye/').
_LISTE_YOLU = frozenset({"tag", "etiket", "kategori", "category"})
# Tarih ya da yıl içeren, haber başlığına benzeyen metinler hizmet değildir ('01.06.2026 Tarihli ... İlanı').
_HABER_IZI = re.compile(r"\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\b(19|20)\d\d\b|[:“”\"!?]|\b(ocak|subat|mart|nisan|mayis|"
                        r"haziran|temmuz|agustos|eylul|ekim|kasim|aralik) (19|20)\d\d")
EN_COK_KELIME = 8
# Portalın hizmet listesini içerebilecek alt sayfalar.
ALT_SAYFA = re.compile(r"\b(online|e) (islem|hizmet)|tum hizmet|hizmetler$|islemler$|e belediye", re.I)
# e-Belediye linkini tanımak için (adres ve metin).
EBELEDIYE_ADRES = re.compile(r"e-?belediye|ebel\b|online-?islem|eislem|e-?hizmet", re.I)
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
# 'require.js': e-hizmet.<ad>.bel.tr portallarının (70'ten fazla belediye) hizmetleri bununla yüklenir.
_SPA_IZI = re.compile(r'<div id="(root|app)">\s*</div>|ng-app|<app-root|__NEXT_DATA__|data-reactroot|'
                      r'/require\.js|type="module"', re.I)


def sunucu_adi(url: str) -> str:
    return (urlsplit(url).hostname or "").lower()


def kayitli_alan(host: str) -> str:
    """'ebelediye.yildirim.bel.tr' -> 'yildirim.bel.tr' (aynı kuruma ait alt alan adlarını eşlemek için)."""
    parca = host.lower().removeprefix("www.").split(".")
    ikinci_duzey = len(parca) >= 3 and parca[-2] in ("bel", "gov", "com", "org", "net", "edu", "k12", "web", "gen")
    return ".".join(parca[-3:] if ikinci_duzey else parca[-2:])


def _dis_site_mi(host: str) -> bool:
    return any(host == d or host.endswith("." + d) for d in DIS_SITE)


def hizmet_metni_mi(metin: str, site_ici: bool = False) -> bool:
    """Link metni bir hizmet adına benziyor mu? site_ici: portal belediye sitesinin bir sayfasında (daha sıkı)."""
    s = sadelestir(metin)
    if not 3 <= len(s) <= 90 or len(s.split()) > EN_COK_KELIME or s.isdigit():
        return False
    if _HABER_IZI.search(kucult(metin).translate(_ASCII_HARF)) or _HABER_IZI.search(s):
        return False
    if any(d in s for d in HIZMET_DEGIL) or (site_ici and any(d in s for d in SITE_ICI_DEGIL)):
        return False
    if site_ici and _OZEL_AD_EKI.search(metin):
        return False
    kelimeler = s.split()
    return any(k in HIZMET_KELIMELERI or k.startswith(HIZMET_KOKLERI) for k in kelimeler)


# Kart biçimindeki linklerde ('Borç Ödeme' + 'Vergi borcunuzu ... yapabilirsiniz.') başlığı taşıyan öğe.
_BASLIK_OGESI = "h1, h2, h3, h4, h5, h6, strong, b, [class*=title], [class*=baslik], [class*=header], [class*=name]"


# Link metnine eklenen erişilebilirlik ve sayaç ekleri: 'Online Ödeme ↗ (yeni sekmede açılır)', 'Nikâh Hizmetleri 2'.
_METIN_EKI = re.compile(r"\s*(\((yeni|ayrı) (sekme|pencere)[^)]*\)|[↗↘→›»]+|\s\d{1,3})\s*$", re.I)


def _baslik_temizle(metin: str) -> str:
    onceki = None
    while metin and metin != onceki:
        onceki, metin = metin, _METIN_EKI.sub("", metin).strip()
    return metin


def _metin(dugum) -> str:
    tum = bosluk_temizle(dugum.text(separator=" "))
    if len(tum.split()) > 4 and (b := dugum.css_first(_BASLIK_OGESI)) is not None:
        if baslik := bosluk_temizle(b.text(separator=" ")):
            return _baslik_temizle(baslik)
    return _baslik_temizle(tum
                           or bosluk_temizle(dugum.attributes.get("title") or "")
                           or bosluk_temizle(dugum.attributes.get("aria-label") or ""))


# Alt menüyü açan grup başlığı ('Başvurular ▾'): kendisi bir ekran açmaz, hizmetler altındaki linklerdir.
_ACILIR_MENU = ("dropdown", "collapse", "submenu")


def _menu_basligi_mi(dugum) -> bool:
    """Adresi olmayan, yalnız alt menüsünü açan öğe mi? (Bootstrap 'dropdown-toggle', aria-haspopup ya da
    aynı liste öğesinde alt menüsü olan başlık.)"""
    nit = dugum.attributes
    if any((nit.get(a) or "").lower() in _ACILIR_MENU for a in ("data-toggle", "data-bs-toggle")):
        return True
    if (nit.get("aria-haspopup") or "false").lower() not in ("false", ""):
        return True
    if any(k in (nit.get("class") or "").lower() for k in ("dropdown-toggle", "submenu-toggle", "menu-toggle")):
        return True
    ust = dugum.parent
    if ust is None or ust.tag != "li":
        return False
    for alt in ust.css("ul a[href], ol a[href]"):
        href = (alt.attributes.get("href") or "").strip()
        if href and not href.startswith(("#", "javascript:")):
            return True
    return False


def _adres_ozu(url: str) -> str:
    """Aynı ekranı gösteren adresleri eşlemek için: '/Borc/Index/' == '/Borc/Index'. '#/yol' gibi tek sayfa
    uygulaması yolları ekranı belirlediği için korunur."""
    p = urlsplit(url)
    yol = p.path.rstrip("/") or "/"
    spa_yolu = p.fragment if p.fragment.startswith("/") and p.fragment.strip("/") else ""
    return f"{p.scheme}://{p.netloc.lower()}{yol}?{p.query}#{spa_yolu}"


def tekrarlari_birlestir(liste: list[Hizmet]) -> list[Hizmet]:
    """Aynı ekrana giden ve adı diğerinin adını tümüyle içeren hizmetten biri atılır: 'Borç Sorgulama' ile
    'Borç Sorgulama ve Ödeme' aynı adrese gidiyorsa ikincisi kalır. Adları farklı olanlar ('Hızlı Ödeme') kalır."""
    gruplar: dict[str, list[Hizmet]] = {}
    for h in liste:
        gruplar.setdefault(_adres_ozu(h.url), []).append(h)
    atilan: set[str] = set()
    for grup in gruplar.values():
        for h in grup:
            kelimeler = set(h.anahtar.split("-"))
            if any(d.anahtar != h.anahtar and d.anahtar not in atilan and kelimeler < set(d.anahtar.split("-"))
                   for d in grup):
                atilan.add(h.anahtar)
    return [h for h in liste if h.anahtar not in atilan]


def _temiz_agac(html: str):
    agac = HTMLParser(html)
    for gereksiz in agac.css("script, style, noscript, template"):
        gereksiz.decompose()
    return agac


def portal_linki(html: str, sayfa_url: str, *, her_dis_link: bool = False) -> str | None:
    """portal_linkleri()'nin en iyi adayı."""
    adaylar = portal_linkleri(html, sayfa_url, her_dis_link=her_dis_link)
    return adaylar[0] if adaylar else None


def portal_linkleri(html: str, sayfa_url: str, *, her_dis_link: bool = False) -> list[str]:
    """Bir sayfadaki e-Belediye portalı linki.

    Belediye sitesinin ana sayfasında 'e-Belediye' / 'Online İşlemler' linki aranır. her_dis_link=True ise
    (e-Devlet'in 'e-Belediye' hizmet sayfası gibi kurumun sitesine yönlendiren sayfalarda) e-Devlet dışına giden
    herhangi bir belediye linki de aday sayılır.
    """
    adaylar: list[tuple[int, int, str]] = []
    for sira, a in enumerate(_temiz_agac(html).css("a[href]")):
        href = (a.attributes.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        url = urljoin(sayfa_url, href)
        parca = urlsplit(url)
        host = (parca.hostname or "").lower()
        if parca.scheme not in ("http", "https") or not host or _dis_site_mi(host):
            continue
        metin = sadelestir(_metin(a))
        puan = 0
        if EBELEDIYE_ADRES.search(host) or EBELEDIYE_ADRES.search(parca.path):
            puan += 3
        if EBELEDIYE_METIN.search(metin):
            puan += 2
        if her_dis_link and (host.endswith(".bel.tr") or puan):
            puan += 1
        if puan:
            adaylar.append((-puan, sira, url))
    return list(dict.fromkeys(u for _, _, u in sorted(adaylar)))


def alt_sayfalar(html: str, sayfa_url: str, sinir: int = 3) -> list[str]:
    """Portal içinde hizmet listesini taşıyabilecek alt sayfalar ('Online İşlemler', 'Tüm Hizmetler'...)."""
    alan = kayitli_alan(sunucu_adi(sayfa_url))
    sonuc: list[str] = []
    for a in _temiz_agac(html).css("a[href]"):
        href = (a.attributes.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        url = urljoin(sayfa_url, href).split("#")[0]
        if kayitli_alan(sunucu_adi(url)) != alan or url.rstrip("/") == sayfa_url.split("#")[0].rstrip("/"):
            continue
        if ALT_SAYFA.search(sadelestir(_metin(a))) and url not in sonuc:
            sonuc.append(url)
        if len(sonuc) >= sinir:
            break
    return sonuc


_GIRIS_YOLU = re.compile(r"^(.*?/)(giris|login)(/|\.|$)", re.I)


def giris_sayfasi_koku(url: str) -> str | None:
    """Portal adresi bir giriş sayfasıysa ('/Giris/Index/?returnURL=/Borc', '/ebelediye/login.xhtml') portalın
    ana sayfası. Giriş sayfasında menünün bir kısmı görünür; ana sayfada hizmetlerin tamamı vardır."""
    parca = urlsplit(url)
    if not (m := _GIRIS_YOLU.match(parca.path)):
        return None
    return f"{parca.scheme}://{parca.netloc}{m.group(1)}"


def _yol_parcalari(url: str) -> list[str]:
    return [re.sub(r"\.(php|aspx?|html?|jsp|xhtml)$", "", p) for p in urlsplit(url).path.lower().split("/") if p]


def site_ici_haber_linki_mi(url: str, sayfa_url: str) -> bool:
    """Site içi portalda link bir haber, duyuru, ilan listesi, etiket/kategori sayfası ya da belge mi? Portal
    sayfasının kendisine giden linkler (düğmelerin '#' adresleri) sayılmaz: portal '/haber/e-belediye' olabilir."""
    yol = urlsplit(url).path.rstrip("/").lower()
    if yol == urlsplit(sayfa_url).path.rstrip("/").lower():
        return False
    if _BELGE.search(yol):
        return True
    return any(p in SITE_ICI_HABER_YOLU or _YIL_YOLU.match(p) for p in _yol_parcalari(url))


def hizmetler(html: str, sayfa_url: str) -> list[Hizmet]:
    """Portal sayfasındaki hizmetler. Linkler ve düğmeler okunur; metni hizmete benzemeyenler atılır.

    Başka kurumlara (e-Devlet, sosyal medya) giden linkler alınmaz. Adresi olmayan düğmelerin ve aynı adrese giden
    birden çok hizmetin adresi, adı değişen hizmetin yanlış tanınmaması için '#anahtar' ile ayrılır.

    Portal ayrı bir alan adında değil de belediye sitesinin bir sayfasındaysa ('www.x.bel.tr/e-belediye') sitenin
    üst menüsü, alt bilgisi ve yan sütunu (haberler, duyurular, tüm site menüsü) okunmaz; yalnız sayfa gövdesi okunur.
    """
    alan = kayitli_alan(sunucu_adi(sayfa_url))
    agac = _temiz_agac(html)
    site_ici = not ayri_portal_mi(sayfa_url)
    if site_ici:
        for gereksiz in agac.css("header, footer, nav, aside, [role=navigation], [role=banner], [role=contentinfo]"):
            gereksiz.decompose()
    bulunan: dict[str, Hizmet] = {}
    for dugum in agac.css("a, button, [role=menuitem]"):
        metin = _metin(dugum)
        if not hizmet_metni_mi(metin, site_ici):
            continue
        href = (dugum.attributes.get("href") or "").strip()
        gercek_adres = href and not href.startswith(("#", "javascript:"))
        if not gercek_adres and _menu_basligi_mi(dugum):
            continue
        if gercek_adres:
            url = urljoin(sayfa_url, href)
            parca = urlsplit(url)
            if parca.scheme not in ("http", "https"):
                continue
            host = (parca.hostname or "").lower()
            if _dis_site_mi(host) or (kayitli_alan(host) != alan and not host.endswith(".bel.tr")):
                continue
            if site_ici and site_ici_haber_linki_mi(url, sayfa_url):
                continue
        else:
            url = sayfa_url.split("#")[0]
        anahtar = hizmet_anahtari(metin)
        if anahtar and anahtar not in bulunan:
            bulunan[anahtar] = Hizmet(anahtar, metin, url)

    kalan = tekrarlari_birlestir(list(bulunan.values()))
    adres_sayisi: dict[str, int] = {}
    for h in kalan:
        adres_sayisi[h.url] = adres_sayisi.get(h.url, 0) + 1
    return sorted((Hizmet(h.anahtar, h.baslik, f"{h.url.split('#')[0]}#{h.anahtar}") if adres_sayisi[h.url] > 1 else h
                   for h in kalan), key=lambda h: h.anahtar)


def saglayici(html: str, url: str = "") -> str | None:
    """Portal yazılımının firması (tahmini)."""
    iz = sadelestir(html[-20000:] + " " + html[:5000]) + " " + url.lower()
    for ad, izler in SAGLAYICILAR.items():
        if any(i in iz for i in izler):
            return ad
    return None


def js_ile_mi(html: str) -> bool:
    """Sayfa içeriği JavaScript ile mi çiziliyor (linkler HTML'de yok)?"""
    return bool(_SPA_IZI.search(html)) and len(HTMLParser(html).css("a[href]")) < 15


def belediye_sayfasi_mi(html: str, ad: str, il: str, il_de_aransin: bool, sayfa_url: str = "") -> bool:
    """Tahminle bulunan bir sitenin bu belediyeye ait olup olmadığı: sayfada belediyenin adı (ve gerekirse il) geçmeli."""
    metin = " " + sadelestir(_temiz_agac(html).text(separator=" ")) + " "
    cekirdek = ad_cekirdegi(ad, il)
    if f" {cekirdek} " not in metin:
        return False
    return not il_de_aransin or f" {sadelestir(il)} " in metin or (
        bool(sayfa_url) and sadelestir(il).replace(" ", "") in sunucu_adi(sayfa_url).replace("-", ""))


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


# --- Portal adresinin doğrulanması --------------------------------------------------------------------------------

# Portal adresi tahmin edilirken sitenin alan adının önüne eklenen alt alan adları (sırayla denenir).
# Örnekler: ebelediye.yildirim.bel.tr, e-islem.nilufer.bel.tr, e-belediye.bursa-yenisehir.bel.tr
PORTAL_ONEKLERI = ("ebelediye", "e-belediye", "e-islem", "eislem", "online", "onlineislem", "e-hizmet", "ebys",
                   "etahsilat", "e-tahsilat", "tahsilat", "eodeme", "vatandas", "webportal", "ebld", "ebelediyem")

# Ayrı bir e-Belediye portalının alt alan adı ('ebelediye.x.bel.tr', 'online.x.bel.tr', 'e-belediye.x.bel.tr').
_PORTAL_ALT_ALAN = re.compile(r"^(e-?belediye\w*|ebel|ebld|e-?islem\w*|online\w*|e-?hizmet\w*|ebys|e-?odeme|odeme|"
                              r"e-?tahsilat|tahsilat|hizliodeme|e-?portal|portal|vatandas\w*|webportal|kentrehberi)$")
# Belediye sitesinin içindeki e-Belediye sayfası: yol parçalarından biri tam olarak bunlardan biri olmalı.
# ('/e-belediye', '/online-islemler', '/e-hizmetler', '/ebelediye.php'). 'evlendirme-hizmetleri' gibi kelime içinde
# geçen eşleşmeler sayılmaz.
_PORTAL_YOL = re.compile(r"^(e-?belediye\w*|online-?islem\w*|e-?islem\w*|e-?hizmet\w*|online-?hizmet\w*|"
                         r"hizli-?odeme\w*|e-?odeme\w*)$")


_EBELEDIYE_ETIKET = re.compile(r"(^|-)e-?belediye")


def ayri_portal_mi(url: str) -> bool:
    """Adres ayrı bir portal alan adında mı ('ebelediye.x.bel.tr' evet, 'www.x.bel.tr/e-belediye' hayır)?"""
    host = sunucu_adi(url).removeprefix("www.")
    etiketler = host.split(".")
    alt = etiketler[: -len(kayitli_alan(host).split("."))]
    # "ebelediye" etiketin başında ya da tireden sonra olmalı ('ebelediye-x.com', 'x-ebelediye.gov.tr').
    # Etiketin içinde geçmesi yetmez: 'yenic-ebelediye-si.bel.tr' belediyenin genel sitesidir.
    return any(_PORTAL_ALT_ALAN.match(e) for e in alt) or any(_EBELEDIYE_ETIKET.search(e) for e in etiketler)


def portal_adresi_mi(url: str) -> bool:
    """Adres bir e-Belediye portalına mı benziyor? Belediye sitesinin haber, duyuru, 'Evlendirme Hizmetleri' gibi
    genel sayfaları ya da sitenin ana sayfası portal sayılmaz."""
    if ayri_portal_mi(url):
        return True
    parcalar = _yol_parcalari(url)
    if _LISTE_YOLU.intersection(parcalar):
        return False
    return any(_PORTAL_YOL.match(p) for p in parcalar)


def ad_cekirdegi(ad: str, il: str) -> str:
    """'Bursa Yenişehir Belediyesi' -> 'yenisehir', 'Bursa Büyükşehir Belediyesi' -> 'bursa'."""
    c = re.sub(r"\s*(buyuksehir )?belediyesi$", "", sadelestir(ad))
    il_s = sadelestir(il)
    if c.startswith(il_s + " "):
        c = c[len(il_s) + 1:]
    return c


def alan_adi_belediyenin_mi(url: str, ad: str, il: str, site: str | None = None) -> bool:
    """Adresin alan adı bu belediyeye ait olabilir mi?

    Belediyenin bilinen sitesiyle aynı kayıtlı alan adındaysa evet. Değilse alan adında belediyenin adı geçmeli
    ('kepez.bel.tr' ve 'muratpasa-bld.gov.tr' olabilir; 'aski.gov.tr', 'belediye.gov.tr' olamaz).
    Aynı adlı başka belediye olabileceği için bu tek başına yeterli değildir; çağıran sayfada il adını da arar.
    """
    host = sunucu_adi(url)
    if not host or _dis_site_mi(host):
        return False
    alan = kayitli_alan(host)
    if site and alan == kayitli_alan(sunucu_adi(site)):
        return True
    etiket = alan.split(".")[0].replace("-", "")
    cekirdek = ad_cekirdegi(ad, il)
    adaylar = {cekirdek.replace(" ", "")}
    if " " in cekirdek:
        adaylar.add(max(cekirdek.split(), key=len))   # 'karadeniz eregli' -> 'karadeniz' / 'eregli'
        adaylar.update(k for k in cekirdek.split() if len(k) >= 4)
    return any(a and a in etiket for a in adaylar)


def il_adi_geciyor_mu(html: str, url: str, il: str) -> bool:
    """Sayfada (ya da adreste) il adı geçiyor mu? Aynı adlı ilçeleri (Kepez, Hacılar, Yenişehir) ayırmak için."""
    il_s = sadelestir(il)
    if il_s.replace(" ", "") in sunucu_adi(url).replace("-", ""):
        return True
    return f" {il_s} " in " " + sadelestir(_temiz_agac(html).text(separator=" ")) + " "


# --- İçeriğe göre portal tanıma -------------------------------------------------------------------------------
# Her belediyenin portal adresi farklıdır (ebelediye., e-islem., vatandas., ebelediyev2., başka bir alan adı...);
# adres biçimine güvenmek yerine sayfanın içeriğine bakılır.

_PORTAL_BASLIGI = re.compile(r"\be ?belediye\b|\belektronik belediye|online (islem|hizmet|odeme)|"
                             r"\be ?(islem|hizmet)(ler|leri)?\b|vatandas (portal|islem|hizmet)|\bebelediye")
# e-Belediye portallarının neredeyse hepsinde bulunan temel hizmetler (kelime başı).
_TEMEL_HIZMET = ("borc", "beyan", "tahakkuk", "tahsilat", "emlak", "sicil", "rayic", "odeme", "makbuz", "vergi")
_GIRIS_IZI = re.compile(r"\b(tc|t c) kimlik\b|\bkimlik no|\bvergi no|\bsicil no|\be devlet ile giris")
PORTAL_ESIGI = 4


def portal_puani(html: str, url: str = "") -> int:
    """Sayfanın bir e-Belediye portalı olma puanı. PORTAL_ESIGI ve üstü portal sayılır.

    +3 başlıkta (title/h1) 'e-Belediye', 'Online İşlemler', 'e-Hizmetler' gibi bir ad;
    +1 her temel hizmet türü için (borç, beyan, tahakkuk, emlak, sicil... en fazla 4);
    +2 bilinen portal yazılımının izi; +1 T.C. kimlik / vergi no ile giriş alanı.
    Belediyenin genel sitesinde de 'Online Ödeme' linki olur; bu yüzden tek başına birkaç hizmet linki yetmez.
    """
    agac = _temiz_agac(html)
    baslik = sadelestir(" ".join(n.text(separator=" ") for n in agac.css("title, h1")))
    puan = 3 if _PORTAL_BASLIGI.search(baslik) else 0
    kelimeler = {k for d in agac.css("a, button, [role=menuitem]") for k in sadelestir(_metin(d)).split()}
    puan += min(4, sum(1 for t in _TEMEL_HIZMET if any(k.startswith(t) for k in kelimeler)))
    if saglayici(html, url):
        puan += 2
    govde = agac.body.text(separator=" ") if agac.body else ""
    if _GIRIS_IZI.search(sadelestir(govde)):
        puan += 1
    return puan


def alt_alan_linkleri(html: str, sayfa_url: str) -> list[str]:
    """Sayfadaki, aynı kurumun başka bir alt alan adına giden linklerin kök adresleri
    ('www.x.bel.tr' sayfasında 'https://vatandas.x.bel.tr/...' -> 'https://vatandas.x.bel.tr/')."""
    host = sunucu_adi(sayfa_url)
    alan = kayitli_alan(host)
    sonuc: list[str] = []
    for a in _temiz_agac(html).css("a[href]"):
        parca = urlsplit(urljoin(sayfa_url, (a.attributes.get("href") or "").strip()))
        h = (parca.hostname or "").lower()
        if parca.scheme not in ("http", "https") or not h or h == host or kayitli_alan(h) != alan:
            continue
        if h.removeprefix("www.") == host.removeprefix("www.") or _ALTYAPI.match(h.split(".")[0]):
            continue
        kok = f"{parca.scheme}://{h}/"
        if kok not in sonuc:
            sonuc.append(kok)
    return sonuc


# Portal olamayacak altyapı alt alan adları (e-posta, DNS, panel, test...).
_ALTYAPI = re.compile(r"^(www\d*|mail\d*|webmail|e?posta|smtp|imap|pop3?|mx\d*|ns\d*|dns\d*|ftp|sftp|cpanel|whm|"
                      r"webdisk|autodiscover|autoconfig|vpn|sslvpn|remote|owa|exchange|lync|sip|cdn|static|img|"
                      r"images?|media|test\d*|dev|staging|demo|localhost|cloud|yedek|backup)$")


def crt_alt_alanlari(kayitlar: list[dict], alan: str, sinir: int = 15) -> list[str]:
    """crt.sh sertifika kayıtlarından alan adının alt alan adları ('%.nilufer.bel.tr' sorgusunun JSON yanıtı).

    Adı portala benzeyenler (ebelediye., e-islem.) önce gelir; altyapı adları (mail., ftp.) atılır."""
    hostlar: set[str] = set()
    for kayit in kayitlar:
        for ad in str(kayit.get("name_value", "")).lower().split():
            ad = ad.strip().removeprefix("*.")
            if not ad.endswith("." + alan) or not re.fullmatch(r"[a-z0-9.-]+", ad):
                continue
            if _ALTYAPI.match(ad.split(".")[0]):
                continue
            hostlar.add(ad)
    return sorted(hostlar, key=lambda h: (not ayri_portal_mi("https://" + h), h.count("."), h))[:sinir]
