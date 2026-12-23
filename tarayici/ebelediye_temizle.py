"""e-Belediye hizmet adlarını düzeltir ve hizmet olmayan kayıtları ayıklar.

Portal hangi okuyucuyla okunursa okunsun (genel ayrıştırıcı, OLGU, Kent, Sampaş, Belsoft, --js) okunan liste
son adım olarak buradan geçer. Aynı kurallar daha önce kaydedilmiş veriye de uygulanır (durumu_temizle): bu taramada
açılmayan portalın eski kaydı korunduğu için, yalnız yeni okunan sayfaları süzmek yetmez.

  1. baslik_duzelt: adın çevresindeki süsler (simge adları, '|', '(*)', 'Hizmete Git'), bozuk harfler ve yazım
     farkları. Aynı hizmetin farklı yazımları tek adda toplanır ('Borç Sorgula & Öde' -> 'Borç Sorgulama ve Ödeme').
  2. hizmet_mi: hesap/giriş düğmeleri, menü sekmeleri, birim sayfaları, haber ve ilan başlıkları hizmet değildir.

Ağ erişimi yoktur.
"""

import re

from .ayristir import Hizmet, hizmet_anahtari
from .ebelediye_ayristir import ayri_portal_mi, hizmet_metni_mi
from .metin import bosluk_temizle, kucult, sadelestir

# --- Hizmet adının düzeltilmesi ------------------------------------------------------------------------------------

# Simge yazı tipi (Material Icons) adı metin olarak okunur: 'credit_card Hızlı Ödeme chevron_right'.
_SIMGE = re.compile(r"^(?:[a-z]+(?:_[a-z]+)+|business|description|favorite|login|payments|school|verified)\s+(?=\S)"
                    r"|\s+(?:[a-z]+(?:_[a-z]+)+)$")
_SUS = re.compile(r"^[\s|•·]+|(?:\s*(?:\(\*\)|[|*•]))+\s*$|\s+hizmete git$|\s+online kredi kartı ile ödeme.*$", re.I)
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]")
# Portalın kendi verisinde bozulmuş harfler (Karaman '?deme Bilgileri', Evren 'Cenaze \ufffd\ufffdlemleri').
_BOZUK = ((re.compile(r"[?\ufffd]+deme\b"), "Ödeme"), (re.compile(r"\bG[?\ufffd]+venlik\b"), "Güvenlik"),
          (re.compile(r"(?<!\w)[?\ufffd]+lemleri\b"), "İşlemleri"))
_YAZIM = ((re.compile(r"\bİş Yeri\b", re.I), "İşyeri"), (re.compile(r"\bSorgula$"), "Sorgulama"),
          (re.compile(r"\bsorgula$"), "sorgulama"), (re.compile(r"\bSORGULA$"), "SORGULAMA"),
          (re.compile(r"\bDoğrula$"), "Doğrulama"), (re.compile(r"\bdoğrula$"), "doğrulama"),
          (re.compile(r"\bS[ıi]hh[ıi]\b"), "Sıhhi"), (re.compile(r"\b[Mm]üraacat"), "Müracaat"),
          (re.compile(r"\bE-Imza\b"), "E-İmza"), (re.compile(r"\bEncumen\b"), "Encümen"))
# Tümü büyük harfle yazılmış adlarda olduğu gibi kalan kısaltmalar.
_KISALTMA = {"ÇTV", "Ç.T.V.", "TC", "T.C.", "TCNO", "EFT", "EFT/HAVALE", "HPV", "SGK", "SMS", "ALDOS", "MEBİS", "TOKİ"}

# Aynı hizmetin farklı yazımları: ortak ad -> diğer yazımlar (sadeleştirilmiş). Yalnız anlamı aynı olduğu açık olanlar
# yazılır; benzer ama farklı olabilecek adlar ('Borç Bilgileri' ile 'Borç Listesi') birleştirilmez.
ES_ADLAR = {
    "Borç Sorgulama": ("borcumu sorgulama", "borc sorgulamaya basla"),
    "Borç Sorgulama ve Ödeme": ("borc sorgula ode", "borc sorgula ve ode", "borc sorgulama odeme",
                                "borc sorgulama ve odeme sistemi"),
    "Borç Ödeme": ("borc ode", "borc ode e belediye", "borc odeme e belediye", "e belediye borc ode",
                   "e belediye online borc odeme"),
    "Hızlı Borç Ödeme": ("hizli borc ode",),
    "Hızlı Ödeme": ("hizli odeme online guvenli",),
    "Hızlı Tahsilat": ("e belediye hizmetleri hizli tahsilat online odeme",),
    "Online Ödeme": ("online odemeler", "online odeme islemleri", "cevrimici odeme",
                     "e belediye online odemelerinizi yapabilirsiniz"),
    "E-Ödeme": ("e odeme hizmetleri",),
    "Yapılandırma Başvurusu": ("yapilandirma basvurusu borclarinizi yapilandirmak icin online basvuru yapin",),
    "Belge Doğrulama": ("belge dogrula e imzali belge",),
    "E-İmzalı Belge Doğrulama": ("e imza belge dogrulama", "imzali belge dogrulama", "imzali belgeleri dogrulama"),
    "Evrak Doğrulama": ("evrak dogrulama hizmeti", "evrak dogrulama islemi"),
    "Sicil Sorgulama": ("sicil sorgu",),
    "Ruhsat Başvuru Sorgulama": ("ruhsat basvurusu sorgulama",),
    "İmar Durumu Sorgulama": ("imar durum sorgulama",),
    "İmar Sorgulama": ("imar sorgu",),
    "Askıda İmar Planı Sorgulama": ("askida imar plan sorgulama",),
    "İşyeri Ruhsat Başvurusu": ("isyeri ruhsat basvuru", "isyeri ruhsati basvurusu"),
    "Nikah Başvurusu": ("nikah basvuru",),
    "Nikah İşlemleri": ("nikah islemleri evlilik icin bilgiler",),
    "Nikah Müracaat Rezervasyon": ("nikah muracaat rez",),
    "Kurs Başvurusu": ("kurs basvuru",),
    "Spor Okulları Başvurusu": ("spor okullari basvuru",),
    "Temel Meslek Kursları Başvurusu": ("temek meslek kurslari basvuru",),
    "Arsa Rayiç Değerleri": ("arsa rayic", "arsa rayic bedelleri"),
    "İnşaat Maliyet Bedelleri": ("insaat maliyet",),
    "Emlak Beyanı Oluştur": ("emlak beyan olusturma",),
    "Emlak Beyanı Oluştur (Bina-Arsa)": ("emlak beyani olustur bina arsa",),
    "İlan Reklam Beyanı Oluştur": ("ilan reklam beyan olustur", "ilan reklam beyan olusturma"),
    "İlan Reklam Beyannamesi": ("ilan ve reklam beyannamesi",),
    "İstek / Şikayet": ("istek sikayet", "istek ve sikayet", "istek ve sikayetler"),
    "İstek / Şikayet / Öneri": ("istek sikayet oneri", "istek sikayet ve oneri"),
    "Dilek / Şikayet": ("dilek sikayet", "dilek ve sikayet"),
    "Şikayet / Öneri": ("sikayetoneri",),
    "Talep / Şikayet": ("talep sikayet", "talep ve sikayet"),
    "Talep / Şikayet Oluşturma": ("talep sikayet olustur", "talep sikayet olusturma"),
    "Talep Oluşturma": ("talep olustur oneri sikayet ve hizmet talebi", "cevrim ici talep olustur"),
    "Talep Takibi": ("talep takip", "talep takibi takip kodu ile durum sorgulama"),
    "Talep ve Öneri": ("talep ve oneri sizi dinliyoruz",),
    "Mezarlık Bilgi Sistemi": ("mezarlik bilgi sistemi mebis",),
    "E-Mezarlık Sistemi": ("e mezarlik mezarlik sistemi",),
    "Vefat İlanları": ("vefat edenler guncel vefat ilanlari icin tiklayin",),
    "Defin İşlemleri": ("defin islemlerini",),
    "Destek Kart Başvurusu": ("hizmet destek kart basvurusu",),
    "Ramazan Kart Başvurusu": ("hizmet ramazan kart basvurusu",),
    "E-Proje": ("e proje elektronik proje kayit ve arsiv sistemi",),
    "Engelsiz Evde Temizlik Hizmeti": ("hizmet engelsiz evde temizlik hizmeti",),
}
_ORTAK_AD = {y: ad for ad, yazimlar in ES_ADLAR.items() for y in (*yazimlar, sadelestir(ad))}

# Tek başına anlaşılmayan adlar (hızlı ödeme ekranındaki düğme, OLGU'da üst menüsüz öğe): ekranın adresinden tanınır.
_ADRESTEN_AD = {("sorgula", "/FastPayment"): "Hızlı Ödeme",
                ("basvurular", "/moloz-basvurusu"): "Moloz Başvurusu",
                ("sorgulama", "/crm-oneri-sorgulama"): "Talep ve Öneri Sorgulama"}


def _buyuk_harfi_kucult(metin: str) -> str:
    """'HIZLI BORÇ ÖDEME' -> 'Hızlı Borç Ödeme', 'E-İMAR' -> 'E-İmar'. Karışık yazılmış ada dokunmaz."""
    if metin != metin.translate({ord("i"): "İ", ord("ı"): "I"}).upper() or metin in _KISALTMA:
        return metin

    def parca(m: re.Match) -> str:
        k = kucult(m[0])
        return {"i": "İ", "ı": "I"}.get(k[0], k[0].upper()) + k[1:]
    return " ".join(k if k in _KISALTMA else "ve" if k == "VE" else re.sub(r"[^\W\d_]+", parca, k)
                    for k in metin.split())


def baslik_duzelt(baslik: str, url: str = "") -> str:
    metin = _EMOJI.sub("", baslik)
    for kalip, yeni in _BOZUK:
        metin = kalip.sub(yeni, metin)
    onceki = None
    while metin != onceki:
        onceki = metin
        metin = bosluk_temizle(_SUS.sub("", _SIMGE.sub("", metin)))
    ham = sadelestir(metin)
    for (ad, son), yeni in _ADRESTEN_AD.items():
        if ham == ad and re.sub(r"#[^/]*$", "", url.split("?")[0]).endswith(son):
            return yeni
    if ortak := _ORTAK_AD.get(ham):
        return ortak
    metin = _buyuk_harfi_kucult(metin)
    for kalip, yeni in _YAZIM:
        metin = kalip.sub(yeni, metin)
    return _ORTAK_AD.get(sadelestir(metin), metin)


# --- Hizmet olmayan kayıtlar ---------------------------------------------------------------------------------------

# Tek başına hangi hizmet olduğu anlaşılmayan adlar: menü sekmeleri ve form düğmeleri. (Eşkom portallarındaki
# 'Sorgulama İşlemleri' yalnız menü sekmesidir; altındaki ekranlar ayrıca okunur.)
_GENEL_ADLAR = {"sorgulama islemleri", "sorgulama", "sorgulamalar", "dogrulama", "basvuru", "basvurular", "basvur",
                "basvuru hizmetleri", "basvurular belgeler", "basvurular ve diger siteler", "toplam tutari ode",
                "e belediye", "aldos"}
# Her portalda elenen metinler (sadeleştirilmiş adın içinde geçerse).
_DEGIL = re.compile(
    # hesap, doğrulama ve form düğmeleri
    r"telefonu dogrulama|e posta dogrulama|dogrulama kod|kodu dogrula|^dogrula ve |guvenle gonder|"
    r"^(ad soyad|kisi kodu|tc no|unvan|vergi no) ile sorgula|"
    # yönetici, personel ve kurum girişleri (vatandaşa açık değil)
    r"^admin |kullanici yonetimi|menu ayarlari|web sabit bilgileri|makbuz test|personel (portali|giris)|"
    r"paydas kurum sistemi|^tapu (dairesi )?giris|"
    # bilgi sayfaları
    r"guvenlik metni|sayfa yapisi|erisilebilirlik|odeme ?noktalari|diger odeme yerleri|"
    r"odeme yapabileceginiz yerler|banka bilgileri|iban bilgileri|^banka .*ptt ile tahsilat$|k[iı]?lavuzu|gerekli (belge|evrak)|stratejik plan|"
    r"yonetme[nl]ligi|"
    # birimler ve sayfa başlıkları
    r"(mudurlugu|amirligi|memurlugu|karakollari|birim hizmetleri)$|belediye baskanligi|\bbel tr$|"
    # yapım işi ve alım ilanları
    r"(yapim|alim) isi$|isci alimi")
# Portal belediye sitesinin içindeyse sitenin haber, ilan ve tanıtım sayfaları da okunur; bunlar orada elenir.
_SITE_ICI_DEGIL = re.compile(
    # haber cümleleri
    r"devam ediyor|basladi$|baslandi$|kavusuyor$|yapildi$|tamamlandi$|yapilacaktir$|yapilabilecek$|kutladik$|"
    r"(temizlik|hijyen) calismasi$|zabita denetimi|son gunu|panayiri|kura cekimi|dokunusu?$|belediyesi n?den |"
    # belirli bir yere ait plan/ilan
    r"\bmahallesi\b|\bada imar\b|\bhk$|sayili|hektar|madde (uygulamasi|imar uyg)|olcekli|imar pilan|"
    r"uygulama imar plani degisikligi|kamu yarari|toplu konut|^aski |^ilan (imar|tutanagi)|18 uygulamalari|"
    r"^(guncel|tum|belediye) ilan|^ilanlar$|^ilan (panosu|portali)$|"
    # tanıtım
    r"cografi|sosyo ekonomik|belgeseli|cevre duzenlemesi|sanat merkezi|kapali pazar|nikah salonu proje|"
    r"cevreci belediye|politika belgesi|odenek cetveli|harcirah|kaynak(lari| dosyalar)$|^plan ve raporlar$|"
    r"is bankasi|camii$|belediye sayfasi|^hizmet bul")
# Yer adına gelen ek ('Karabiga\u2019da', 'Gebze\u2019de', 'BELEDİYESİ\u2019NDEN') haber başlığının izidir.
_YER_EKI = re.compile(r"[\u2019'](n?[dt][ae]n?)\b", re.I)
_SITE_ICI_GENEL = {"zabita", "temizlik", "imar", "imar yapi", "imar ve sehircilik", "imar uygulamasi", "imar plani",
                   "imar plan degisikligi", "imar plani degisikligi"}


def hizmet_mi(baslik: str, site_ici: bool = False) -> bool:
    """Düzeltilmiş ad gerçek bir hizmet mi? site_ici: portal belediyenin genel sitesinin bir sayfası."""
    s = sadelestir(baslik)
    if not s or s in _GENEL_ADLAR or _DEGIL.search(s):
        return False
    return not site_ici or not (s in _SITE_ICI_GENEL or _SITE_ICI_DEGIL.search(s) or _YER_EKI.search(baslik))


# Kendi menü verisinden okunan yazılımlar: kelime listesine göre süzülmez ('Kitap Arama' gerçek bir hizmettir).
_MENUDEN_OKUNAN = {"OLGU", "Kent Yazılım", "Belsoft", "Sampaş", "Gebze Belediyesi"}
_OTURUM = re.compile(r";jsessionid=[^?#]*", re.I)


def adres_duzelt(url: str) -> str:
    """Taramanın oturum kimliği (';jsessionid=...') adreste kalmasın: oturum bitince bağlantı açılmayabilir."""
    return _OTURUM.sub("", url)


def _site_ici_mi(portal: str, saglayici: str | None) -> bool:
    return saglayici not in _MENUDEN_OKUNAN and not ayri_portal_mi(portal)


def _gecerli(ham: str, yeni: str, portal: str, saglayici: str | None) -> bool:
    site_ici = _site_ici_mi(portal, saglayici)
    return hizmet_mi(yeni, site_ici) and (saglayici in _MENUDEN_OKUNAN or hizmet_metni_mi(yeni)) and \
        not (site_ici and _SITE_ICI_DEGIL.search(sadelestir(ham)))


def temizle(hizmetler: list[Hizmet], portal: str, saglayici: str | None = None) -> list[Hizmet]:
    """Okunan listenin son hali. Aynı ada düşen hizmetlerden ilki kalır."""
    sonuc: dict[str, Hizmet] = {}
    for h in hizmetler:
        yeni = baslik_duzelt(h.baslik, h.url)
        if _gecerli(h.baslik, yeni, portal, saglayici):
            a = hizmet_anahtari(yeni)
            sonuc.setdefault(a, Hizmet(a, yeni, adres_duzelt(h.url), h.grup))
    return sorted(sonuc.values(), key=lambda h: h.anahtar)


def durumu_temizle(durum: dict) -> dict:
    """Kaydedilmiş durum aynı kurallarla: ilk görülme tarihleri korunur, hizmeti kalmayan belediye çıkarılır."""
    belediyeler = {}
    for slug, k in durum.get("belediyeler", {}).items():
        yeni: dict[str, dict] = {}
        for h in k.get("hizmetler", {}).values():
            ad = baslik_duzelt(h["baslik"], h.get("url", ""))
            if not _gecerli(h["baslik"], ad, k.get("url", ""), k.get("saglayici")):
                continue
            a = hizmet_anahtari(ad)
            ilk = min(filter(None, (h.get("ilk_goruldu"), yeni.get(a, {}).get("ilk_goruldu"))), default=None)
            yeni.setdefault(a, {**h, "baslik": ad, "url": adres_duzelt(h.get("url", ""))})
            if ilk:
                yeni[a]["ilk_goruldu"] = ilk
        if yeni:
            belediyeler[slug] = {**k, "hizmetler": dict(sorted(yeni.items()))}
    return {**durum, "belediyeler": belediyeler}


def olaylari_temizle(olaylar: list[dict], belediyeler: dict) -> list[dict]:
    """Hizmet sayılmayan adların 'eklendi/kaldırıldı' olayları çıkarılır; kalanların adı ve anahtarı düzeltilir ki
    sitedeki hizmet sayfasına bağlansın. Belediye ve 'adı değişti' olaylarına dokunulmaz."""
    sonuc = []
    for o in olaylar:
        if o["tur"] in ("HIZMET_EKLENDI", "HIZMET_KALDIRILDI"):
            k = belediyeler.get(o["belediye"], {})
            ad = baslik_duzelt(o["baslik"], o.get("url", ""))
            # Olay eski bir portaldan kalmış olabilir: site içi olup olmadığına olayın kendi adresinden bakılır.
            if not _gecerli(o["baslik"], ad, o.get("url") or k.get("url", ""), k.get("saglayici")):
                continue
            o = {**o, "baslik": ad, "anahtar": hizmet_anahtari(ad)}
        sonuc.append(o)
    return sonuc
