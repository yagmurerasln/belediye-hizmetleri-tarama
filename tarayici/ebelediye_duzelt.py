"""e-Belediye portallarından okunan hizmet listesindeki yanlışları düzeltir.

Okuyucular (genel ayrıştırıcı, yazılıma özel okuyucular, --js) linkleri ve menü öğelerini olduğu gibi verir. Buradaki
kurallar hepsinin ortak son adımıdır:

  1. Ad temizlenir: ikon adları ('credit_card Hızlı Ödeme chevron_right'), baştaki/sondaki işaretler ('| Yapı Ruhsatı',
     'Borçlarınız *'), karttan karışan açıklama ve bozuk harfler ('?deme Bilgileri') atılır.
  2. Hizmet olmayanlar atılır: form düğmeleri ('Doğrulama Kodu Gönder'), yönetici ekranları, hesap işlemleri, belgeler;
     portal belediye sitesinin bir sayfasıysa haber, proje, ihale, duyuru başlıkları ve müdürlük tanıtımları.

Aynı kurallar kayıtlı listeye de uygulanır (kayitlari_duzelt): o gün okunamayan portalın korunan eski listesinde de
yanlış kalmaz. Kurallar tekrar uygulanınca sonuç değişmez. Ağ erişimi yoktur.
"""

import re
from urllib.parse import unquote, urlsplit

from .ayristir import Hizmet, hizmet_anahtari
from .ebelediye_ayristir import ayri_portal_mi, tekrarlari_birlestir
from .metin import bosluk_temizle, sadelestir

# --- Ad temizliği -------------------------------------------------------------------------------------------

# Material Icons yazı tipi ikonları metin olarak okunur. Alt çizgili adlar her zaman ikondur; tek kelimelikler
# yalnız büyük harfle başlayan bir adın önündeyse atılır.
_IKON_BASI = re.compile(r"^(?:[a-z]+(?:_[a-z]+)+|(?:business|description|favorite|login|payments|school|verified)"
                        r"(?=\s+[A-ZÇĞİÖŞÜ]))\s+")
_IKON_SONU = re.compile(r"\s+(?:chevron_right|open_in_new|arrow_forward)$")
_ISARET = re.compile(r"^[|\s]+|\s*(?:\(\*\)|[*|])\s*$")
_ACIKLAMA = re.compile(
    r"\s+(?:Online kredi kartı ile ödeme yapabilrisiniz\.?|Güncel vefat ilanları için tıklayın\.?|Hizmete Git|"
    r"Borçlarınızı yapılandırmak için online başvuru yapın\.?|Takip kodu ile durum sorgulama|"
    r"Öneri, şikâyet ve hizmet talebi|Evlilik için Bilgiler|Online & Güvenli|Sizi Dinliyoruz|Birimlerimizden randevu alın\.?|e-İmzalı belge)$")
# Menü grubunun adı, tek başına da anlaşılan hizmet adına eklenmişse ('Tarifeler - Emlak Tarifeleri') atılır.
_GRUP_ONEKI = re.compile(r"^(?:Kayıtlı Bilgilerim|Online Başvurular|Online Ödeme|Tarifeler|Bilgilendirmeler) - "
                         r"(?=\S*[ /])")
# Kaynağında bozuk ya da tek başına anlaşılmayan adlar (sadeleştirilmiş ad -> doğrusu).
_DOGRU_AD = {
    "sikayetoneri": "Şikayet Öneri",
    "resmi nobet sorgulamasina ulas": "Nöbetçi Eczaneler",
    "defin islemlerini": "Defin İşlemleri",
    "06 basvurular belediye sayfasi": "Yardım Başvurusu",
    "vefat edenler": "Vefat İlanları",
    "hizmet destek kart basvurusu": "Destek Kart Başvurusu",
    "hizmet ramazan kart basvurusu": "Ramazan Kart Başvurusu",
    "hizmet engelsiz evde temizlik hizmeti": "Engelsiz Evde Temizlik Hizmeti",
    "e mezarlik mezarlik sistemi": "E-Mezarlık Sistemi",
    "borc ode e belediye": "Borç Ödeme",
    "borc odeme e belediye": "Borç Ödeme",
    "e belediye hizmetleri hizli tahsilat online odeme": "Hızlı Tahsilat Online Ödeme",
    "guncel ilanlar guncel ilanlar": "Güncel İlanlar",
    "guncel ilanlar boyabat belediyesi": "Güncel İlanlar",
    "guncel ilanlar tasoluk belediyesi": "Güncel İlanlar",
    "1 1000 olcekli uyguulama imar plani degisikli": "1/1000 Ölçekli Uygulama İmar Planı Değişikliği",
}
# Ekranı adından anlaşılmayan öğeler: (sadeleştirilmiş ad, adreste geçen parça) -> doğrusu.
_ADRESE_GORE_AD = {
    ("basvur", "hizliodeme"): "Hızlı Ödeme",
    ("sorgula", "/fastpayment"): "Hızlı Ödeme",
    ("sorgulama", "crm-oneri-sorgulama"): "Öneri Sorgulama",  # OLGU: üst menüsünün adı görünmeyen öğe
}


def ad_duzelt(ad: str, url: str = "") -> str:
    ad = bosluk_temizle(ad)
    onceki = None
    while ad != onceki:
        onceki = ad
        for kural in (_IKON_BASI, _IKON_SONU, _ISARET, _ACIKLAMA, _GRUP_ONEKI):
            ad = kural.sub("", ad).strip()
    ad = re.sub(r"(?<!\S)\?deme\b", "Ödeme", ad)
    ad = re.sub(r"(?<!\S)\ufffd+lemleri\b", "İşlemleri", ad)
    ad = re.sub(r"\bOdeme\b", "Ödeme", ad)
    ad = re.sub(r"\bMüraacat", "Müracaat", ad)
    ad = re.sub(r"\bm ?²|\bm 2\b", "m2", ad)
    ad = re.sub(r"\bM ?²|\bM 2\b", "M2", ad)
    s, adres = sadelestir(ad), url.lower()
    for (bozuk, parca), dogru in _ADRESE_GORE_AD.items():
        if s == bozuk and parca in adres:
            return dogru
    return _DOGRU_AD.get(s, ad)


# --- Hizmet olmayanlar ---------------------------------------------------------------------------------------

# Her portalda: bir hizmetin adı değil, formun düğmesi / menü başlığı / hesap işlemi (sadeleştirilmiş tam ad).
_DEGIL_TAM = {
    "sorgula", "dogrula", "basvur", "kodu dogrula", "toplam tutari ode", "makbuz test", "basvuruyu guvenle gonder",
    "dogrula ve borclarimi goster", "sayfa yapisi", "sayfa yapisini kapat",
    "sorgulama islemleri", "sorgulamalar", "basvuru islemleri", "bilgilendirmeler", "kayitli bilgilerim",
    "e posta dogrulama linki", "cep telefonu dogrulama", "g venlik metni",
    "e devlet hizmetleri", "odemenoktalari", "odeme yapabileceginiz yerler", "diger odeme yerleri",
}
_DEGIL_AD = re.compile(
    r"\bdogrulama kodu(nu)? gonder$|^(ad soyad|kisi kodu|tc no|unvan|vergi no) ile sorgula$|"
    r"\bgerekli (belge|evrak)|\bbasvuru (kilavuz|klavuz|rehber|kaynak)|\bkullanim kilavuzu$|\bkaynak dosyalar$|"
    r"belediye baskanligi e belediye uygulamasi$|\bodemelerinizi yapabilirsiniz$|\bilanlarini goruntule$|\bbel tr$")
# Yönetici ve hesap ekranları, menü başlıkları (Sampaş '/anasayfa/tarifeler'), ödeme noktaları, belge dosyaları.
_DEGIL_ADRES = re.compile(r"/admin-islemleri/|/menu-control$|/administrator/user/|/anasayfa/[^/]+$|/odemenoktalari/?$|/tag/[^/]+/?$|"
                          r"\.(pdf|docx?|xlsx?)$")

# Yalnız portal belediye sitesinin bir sayfasıysa: haber, proje, ihale ve duyuru sayfaları.
_SITE_ADRES = re.compile(r"/(haber|haberler|duyuru|duyurular|proje|projeler|video|etkinlik|etkinlikler|ihaleler)"
                         r"/[^/]+(/\d+)?/?$|/duyuru\.php$|/guncel-|itirazlarin-degerlendirilmesi")
_SITE_AD = re.compile(
    r"\b(mudurlugu|muduru|amirligi|memurlugu)$|"  # birim tanıtım sayfaları
    r"\b(yapildi|tamamlandi|basladi|baslandi|yapilacaktir|yapilabilecek|kutladik|kavusuyor|suruyor|surduruyor|devam ediyor)$|"
    r"\b(temizlik|hijyen) calismasi$|\bdokunus$|\bdenetimi$|\bson gunu\b|\bbelgeseli$|\bcozumu$|"
    r"\b(yapim|alim) isi$|\bisci alimi\b|\bsalonu proje\b|\bcamii$|\bsanat merkezi$|"
    r"\bmahallesi \d+ .*\bada\b|\bmahallesi .*\bada imar\b|\bimar .*\bhk$|\bimar .*\braporu$|\bolcekli .*\bimar\b|"
    r"\b(cografi|ekonomik) yapisi$|\bstratejik plan\b|\bplan ve raporlar$|\bodenek cetveli$|"
    r"\byonetmen?ligi$|\bpolitika belgesi$|^erisilebilirlik beyani$|^adres bilgileri$|^hizmet bul\b|"
    r"^cevreci belediye$|^vakifbank\b|\bdiger siteler$|^kapali pazar yeri$")


def hizmet_degil_mi(ad: str, url: str, portal_url: str) -> bool:
    s = sadelestir(ad)
    yol = unquote(urlsplit(url).path).lower()
    if not s or s in _DEGIL_TAM or _DEGIL_AD.search(s) or _DEGIL_ADRES.search(yol):
        return True
    if ayri_portal_mi(portal_url):
        return False
    if _SITE_AD.search(s):
        return True
    m = _SITE_ADRES.search(yol)
    # Bütün sayfaları '/haber/...' altında olan siteler var; bölüm portalın kendi adresinde de geçiyorsa bakılmaz.
    return bool(m) and not (m[1] and f"/{m[1]}/" in urlsplit(portal_url).path.lower())


def duzelt(liste: list[Hizmet], portal_url: str) -> list[Hizmet]:
    """Adları temizler, hizmet olmayanları ve temizlikten sonra aynılaşan tekrarları atar."""
    bulunan: dict[str, Hizmet] = {}
    for h in liste:
        ad = ad_duzelt(h.baslik, h.url)
        if hizmet_degil_mi(ad, h.url, portal_url):
            continue
        anahtar = hizmet_anahtari(ad)
        if anahtar not in bulunan:
            bulunan[anahtar] = h if ad == h.baslik else Hizmet(anahtar, ad, h.url, h.grup)
    return sorted(tekrarlari_birlestir(list(bulunan.values())), key=lambda h: h.anahtar)


def kayitlari_duzelt(durum: dict) -> dict:
    """Kayıtlı durumun (durum.json) düzeltilmiş kopyası. Hizmetin ilk görülme zamanı korunur; hiç hizmeti kalmayan
    belediyenin kaydı silinir (listesi yalnız haber ve ilanlardan oluşuyordu; portalı okunabilmiş değildir)."""
    belediyeler = {}
    for slug, kayit in durum.get("belediyeler", {}).items():
        eski = kayit.get("hizmetler", {})
        ilk: dict[str, str] = {}
        for h in eski.values():
            a = hizmet_anahtari(ad_duzelt(h["baslik"], h["url"]))
            if "ilk_goruldu" in h:
                ilk[a] = min(ilk.get(a, h["ilk_goruldu"]), h["ilk_goruldu"])
        liste = duzelt([Hizmet(a, h["baslik"], h["url"], h.get("grup")) for a, h in eski.items()], kayit.get("url", ""))
        if eski and not liste:
            continue
        yeni = {}
        for h in liste:
            y = {**eski.get(h.anahtar, {}), "baslik": h.baslik, "url": h.url}
            if h.anahtar in ilk:
                y = {**y, "ilk_goruldu": ilk[h.anahtar]}
            if h.grup:
                y["grup"] = h.grup
            yeni[h.anahtar] = y
        belediyeler[slug] = {**kayit, "hizmetler": yeni}
    return {**durum, "belediyeler": belediyeler} if durum else durum
