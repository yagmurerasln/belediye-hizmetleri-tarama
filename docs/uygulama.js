/* Belediye Hizmetleri Tarama — statik arayüz (derleme adımı yok). */
"use strict";

const TURLER = { buyuksehir: "Büyükşehir", il: "İl", ilce: "İlçe", belde: "Belde" };
const OLAYLAR = {
  HIZMET_EKLENDI: "Hizmet eklendi",
  HIZMET_KALDIRILDI: "Hizmet kaldırıldı",
  HIZMET_ADI_DEGISTI: "Adı değişti",
  BELEDIYE_EKLENDI: "Belediye eklendi",
  BELEDIYE_CIKARILDI: "Belediye çıkarıldı",
};
/* Tek tip çizgi ikonlar (currentColor ile renk alır). Emoji ve Unicode simgeleri ikon olarak kullanılmaz. */
const IKON_YOL = {
  yildiz: '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/>',
  carpi: '<path d="M6 6l12 12M18 6L6 18"/>',
  onay: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  dis: '<path d="M14 5h5v5M19 5l-8 8M17 14v4a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1h4"/>',
  indir: '<path d="M12 4v11M7 10.5l5 5 5-5M5 19.5h14"/>',
  sol: '<path d="M14.5 6l-6 6 6 6"/>',
  sag: '<path d="M9.5 6l6 6-6 6"/>',
  yukari: '<path d="M6 14.5l6-6 6 6"/>',
  asagi: '<path d="M6 9.5l6 6 6-6"/>',
};
const ikon = (ad, sinif = "") => `<svg class="ikon ${sinif}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${IKON_YOL[ad]}</svg>`;
const SECIM_ANAHTARI = "karsilastirma-secimi";
const ANA_ANAHTARI = "ana-belediye";

const D = { durum: null, olaylar: [], taramalar: [], katalog: new Map(), belediyeSayisi: 0, ilkTarama: null };
const $ = (s, k = document) => k.querySelector(s);
const icerik = $("#icerik");

/* ---------- Yardımcılar ---------- */
const kacis = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const trSirala = new Intl.Collator("tr", { sensitivity: "base", numeric: true });
// Arama için sadeleştirme: büyük/küçük harf ve Türkçe karakter farkı gözetilmez ("inegol" = "İnegöl").
const TR_SADE = { ç: "c", ğ: "g", ı: "i", ö: "o", ş: "s", ü: "u", â: "a", î: "i", û: "u" };
const kucuk = (s) => String(s ?? "").toLocaleLowerCase("tr").replace(/[çğıöşüâîû]/g, (h) => TR_SADE[h]);
const sayi = (n) => Number(n).toLocaleString("tr-TR");

function tarih(iso, saatli = false) {
  if (!iso) return "—";
  const t = new Date(iso);
  return saatli
    ? t.toLocaleString("tr-TR", { day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" })
    : t.toLocaleDateString("tr-TR", { day: "2-digit", month: "2-digit", year: "numeric" });
}
function gunOnce(gun) { return new Date(Date.now() - gun * 864e5).toISOString(); }
// "3 saat önce", "dün" gibi göreli zaman.
function goreli(iso) {
  const dk = Math.round((Date.now() - new Date(iso)) / 60000);
  if (dk < 1) return "az önce";
  if (dk < 60) return `${dk} dakika önce`;
  const sa = Math.round(dk / 60);
  if (sa < 24) return `${sa} saat önce`;
  const gun = Math.round(sa / 24);
  return gun === 1 ? "dün" : `${gun} gün önce`;
}
// Olay listesindeki gün başlığı: "Bugün", "Dün" ya da "26 Ekim 2026, Pazartesi".
function gunEtiketi(iso) {
  const g = new Date(iso), bugun = new Date();
  const fark = Math.round((new Date(bugun.toDateString()) - new Date(g.toDateString())) / 864e5);
  if (fark === 0) return "Bugün";
  if (fark === 1) return "Dün";
  return g.toLocaleDateString("tr-TR", { day: "numeric", month: "long", year: "numeric", weekday: "long" });
}
// Aranan ifadeyi metin içinde <mark> ile gösterir (Türkçe karakter farkı gözetilmez).
function vurgula(metin, q) {
  const s = String(metin ?? "");
  if (!q) return kacis(s);
  const sade = kucuk(s);
  if (sade.length !== s.length) return kacis(s);
  let sonuc = "", i = 0, j;
  while ((j = sade.indexOf(q, i)) !== -1) {
    sonuc += kacis(s.slice(i, j)) + `<mark>${kacis(s.slice(j, j + q.length))}</mark>`;
    i = j + q.length;
  }
  return sonuc + kacis(s.slice(i));
}
// Liste üstünde "N sonuç · Filtreleri temizle" satırı.
function sonucSatiri(kap, adet, birim, filtreVar, temizle) {
  kap.innerHTML = `<span>${sayi(adet)} ${birim}</span>${filtreVar ? `<button type="button" class="bag-dugme">Filtreleri temizle</button>` : ""}`;
  kap.querySelector("button")?.addEventListener("click", temizle);
}
const KISAYOL = `<span class="kisayol-ipucu soluk kucuk-yazi">Aramak için <kbd class="kisayol">/</kbd> tuşuna basın</span>`;

function secim() {
  try { return JSON.parse(localStorage.getItem(SECIM_ANAHTARI)) || []; } catch { return []; }
}
function secimKaydet(liste) {
  try { localStorage.setItem(SECIM_ANAHTARI, JSON.stringify(liste)); } catch { /* özel pencere */ }
}
function anaOku() {
  try { return localStorage.getItem(ANA_ANAHTARI) || ""; } catch { return ""; }
}
function anaKaydet(slug) {
  try { slug ? localStorage.setItem(ANA_ANAHTARI, slug) : localStorage.removeItem(ANA_ANAHTARI); } catch { /* yok say */ }
}

/* Yazdıkça öneri gösteren belediye seçici (Türkçe karaktere duyarsız, klavye ile kullanılabilir). */
function belediyeSecici(kap, { yerTutucu, haric = new Set(), secince }) {
  const tum = Object.entries(D.durum.belediyeler).map(([slug, b]) => ({
    slug, ad: b.ad, il: b.il, tur: TURLER[b.tur] ?? b.tur, sayi: Object.keys(b.hizmetler).length,
    ara: kucuk(`${b.ad} ${b.il}`), adSade: kucuk(b.ad),
  }));
  const id = `oneri-${Math.random().toString(36).slice(2, 8)}`;
  kap.innerHTML = `<div class="secici">
      <input type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="${id}"
        autocomplete="off" placeholder="${kacis(yerTutucu)}">
      <ul class="oneriler" id="${id}" role="listbox" hidden></ul></div>`;
  const girdi = kap.querySelector("input"), liste = kap.querySelector("ul");
  let sonuclar = [], aktif = 0;
  const kapat = () => { liste.hidden = true; girdi.setAttribute("aria-expanded", "false"); };
  const ciz = () => {
    const q = kucuk(girdi.value.trim());
    if (!q) { kapat(); return; }
    sonuclar = tum.filter((b) => !haric.has(b.slug) && b.ara.includes(q))
      .sort((a, b) => (b.adSade.startsWith(q) - a.adSade.startsWith(q)) || trSirala.compare(a.ad, b.ad)).slice(0, 8);
    aktif = 0;
    liste.innerHTML = sonuclar.length ? sonuclar.map((b, i) => `<li role="option" data-i="${i}" id="${id}-${i}"
        aria-selected="${i === aktif}"><span>${kacis(b.ad)}</span><span class="soluk kucuk-yazi">${kacis(b.il)} · ${kacis(b.tur)} · ${b.sayi} hizmet</span></li>`).join("")
      : `<li class="soluk bos-oneri">Eşleşen belediye yok</li>`;
    liste.hidden = false;
    girdi.setAttribute("aria-expanded", "true");
    girdi.setAttribute("aria-activedescendant", sonuclar.length ? `${id}-0` : "");
  };
  const isaretle = () => liste.querySelectorAll("li[data-i]").forEach((li, i) => {
    li.setAttribute("aria-selected", String(i === aktif));
    if (i === aktif) { li.scrollIntoView({ block: "nearest" }); girdi.setAttribute("aria-activedescendant", li.id); }
  });
  const sec = (i) => { const b = sonuclar[i]; if (!b) return; girdi.value = ""; kapat(); secince(b.slug); };
  girdi.addEventListener("input", ciz);
  girdi.addEventListener("focus", ciz);
  girdi.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown" && sonuclar.length) { e.preventDefault(); aktif = (aktif + 1) % sonuclar.length; isaretle(); }
    else if (e.key === "ArrowUp" && sonuclar.length) { e.preventDefault(); aktif = (aktif - 1 + sonuclar.length) % sonuclar.length; isaretle(); }
    else if (e.key === "Enter") { e.preventDefault(); sec(aktif); }
    else if (e.key === "Escape") kapat();
  });
  liste.addEventListener("mousedown", (e) => { const li = e.target.closest("li[data-i]"); if (li) { e.preventDefault(); sec(+li.dataset.i); } });
  girdi.addEventListener("blur", () => setTimeout(kapat, 150));
  return girdi;
}

function belediye(slug) { return D.durum.belediyeler[slug]; }
function belLink(slug, ad, q = "") {
  return `<a href="#/belediye/${encodeURIComponent(slug)}">${vurgula(ad ?? belediye(slug)?.ad ?? slug, q)}</a>`;
}
function hizLink(anahtar, baslik, q = "") {
  return `<a href="#/hizmet/${encodeURIComponent(anahtar)}">${vurgula(baslik ?? D.katalog.get(anahtar)?.baslik ?? anahtar, q)}</a>`;
}
function iller() {
  return [...new Set(Object.values(D.durum.belediyeler).map((b) => b.il))].sort(trSirala.compare);
}
function secenekler(liste, secili, bos) {
  return (bos === undefined ? "" : `<option value="">${kacis(bos)}</option>`) + liste.map(([d, e]) =>
    `<option value="${kacis(d)}"${d === secili ? " selected" : ""}>${kacis(e)}</option>`).join("");
}

/* Ayrı renkle gösterilen hizmet grupları (eksik hizmetler tablosu ve Excel'i). Anahtar: e-Devlet adından üretilen hizmet anahtarı. */
const HIZMET_GRUPLARI = {
  su: {
    ad: "Su ve kanalizasyon hizmet standardı",
    excelRenk: "FFDDEBF7",
    anahtarlar: ["abonelik-bilgileri-sorgulama", "borc-bilgileri-sorgulama-ve-odeme", "fatura-bilgileri-sorgulama",
      "baraj-doluluk-oranlari", "su-analiz-raporu", "ariza-ve-bakim-bilgisi-sorgulama",
      "yeni-abonelik-abonelik-devri-isim-degisikligi-basvurusu-ve-takibi", "abonelik-sozlesme-feshi-basvurusu",
      "abonelige-bagli-ariza-basvurusu", "borc-yapilandirma-basvurusu", "fatura-itiraz-basvurusu",
      "sayacin-tuketim-endeks-beyani", "su-aboneligi-sorgulama", "su-faturasi-sorgulama"],
  },
  tahsilat: {
    ad: "Kaldırılıp Borç İşlemleri altında birleştiriliyor (Tahsilat / Tahakkuk)",
    excelRenk: "FFFCE4D6",
    anahtarlar: ["tahsilat-bilgileri-sorgulama", "tahakkuk-bilgileri-sorgulama"],
  },
};
const hizmetGrubu = (anahtar) => Object.keys(HIZMET_GRUPLARI).find((g) => HIZMET_GRUPLARI[g].anahtarlar.includes(anahtar)) ?? "";
const grupAciklamasi = () => `<p class="grup-aciklama">${Object.entries(HIZMET_GRUPLARI).map(([g, v]) =>
  `<span><span class="grup-isaret ${g}" aria-hidden="true"></span>${kacis(v.ad)}</span>`).join("")}</p>`;

/* Excel (.xlsx) dosyası üretir. Dış kütüphane kullanmaz: xlsx, birkaç XML dosyasının sıkıştırılmamış zip'idir. */
const CRC_TABLO = Array.from({ length: 256 }, (_, n) => {
  for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1;
  return n >>> 0;
});
function crc32(veri) {
  let c = 0xffffffff;
  for (const b of veri) c = CRC_TABLO[(c ^ b) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}
function zip(dosyalar) {
  const kodla = new TextEncoder(), parcalar = [], merkez = [];
  let konum = 0;
  for (const [ad, icerik] of Object.entries(dosyalar)) {
    const adB = kodla.encode(ad), veri = kodla.encode(icerik), crc = crc32(veri);
    const baslik = (imza, ek) => {
      const t = new DataView(new ArrayBuffer(ek));
      t.setUint32(0, imza, true);
      return t;
    };
    const yerel = baslik(0x04034b50, 30);
    yerel.setUint16(4, 20, true); yerel.setUint16(6, 0x0800, true);
    yerel.setUint32(14, crc, true); yerel.setUint32(18, veri.length, true); yerel.setUint32(22, veri.length, true);
    yerel.setUint16(26, adB.length, true);
    const m = baslik(0x02014b50, 46);
    m.setUint16(4, 20, true); m.setUint16(6, 20, true); m.setUint16(8, 0x0800, true);
    m.setUint32(16, crc, true); m.setUint32(20, veri.length, true); m.setUint32(24, veri.length, true);
    m.setUint16(28, adB.length, true); m.setUint32(42, konum, true);
    parcalar.push(yerel, adB, veri);
    merkez.push(m, adB);
    konum += 30 + adB.length + veri.length;
  }
  const merkezBoy = merkez.reduce((t, p) => t + p.byteLength, 0);
  const son = new DataView(new ArrayBuffer(22));
  son.setUint32(0, 0x06054b50, true);
  son.setUint16(8, merkez.length / 2, true); son.setUint16(10, merkez.length / 2, true);
  son.setUint32(12, merkezBoy, true); son.setUint32(16, konum, true);
  return new Blob([...parcalar, ...merkez, son], { type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" });
}
function sutunAdi(i) {
  let ad = "";
  for (i++; i > 0; i = Math.floor((i - 1) / 26)) ad = String.fromCharCode(65 + ((i - 1) % 26)) + ad;
  return ad;
}
/* Coğrafi bölgeler (Detay sayfasında belediye sütunlarını gruplamak için), çalışma dosyasındaki sırayla. */
const BOLGELER = [
  ["MARMARA B.", ["Balıkesir", "Bilecik", "Bursa", "Çanakkale", "Edirne", "İstanbul", "Kırklareli", "Kocaeli", "Sakarya", "Tekirdağ", "Yalova"]],
  ["EGE B.", ["Afyonkarahisar", "Aydın", "Denizli", "İzmir", "Kütahya", "Manisa", "Muğla", "Uşak"]],
  ["AKDENİZ B.", ["Adana", "Antalya", "Burdur", "Hatay", "Isparta", "Kahramanmaraş", "Mersin", "Osmaniye"]],
  ["İÇ ANADOLU B.", ["Aksaray", "Ankara", "Çankırı", "Eskişehir", "Karaman", "Kayseri", "Kırıkkale", "Kırşehir", "Konya", "Nevşehir", "Niğde", "Sivas", "Yozgat"]],
  ["KARADENİZ B.", ["Amasya", "Artvin", "Bartın", "Bayburt", "Bolu", "Çorum", "Düzce", "Giresun", "Gümüşhane", "Karabük", "Kastamonu", "Ordu", "Rize", "Samsun", "Sinop", "Tokat", "Trabzon", "Zonguldak"]],
  ["DOĞU ANADOLU B.", ["Ağrı", "Ardahan", "Bingöl", "Bitlis", "Elazığ", "Erzincan", "Erzurum", "Hakkari", "Iğdır", "Kars", "Malatya", "Muş", "Tunceli", "Van"]],
  ["GÜNEYDOĞU ANADOLU B.", ["Adıyaman", "Batman", "Diyarbakır", "Gaziantep", "Kilis", "Mardin", "Siirt", "Şanlıurfa", "Şırnak"]],
];
const IL_BOLGE = new Map(BOLGELER.flatMap(([b, iller], i) => iller.map((il) => [il, [i, b]])));

/* Hücre biçimleri. Her biri: font {b, u, sz, renk}, dolgu (ARGB), kenar ("ince" | "kalin"), hiza {y, d, don, sar}. */
const KALIN = "kalin";
const EXCEL_STILLERI = {
  baslik: { font: { b: 1, renk: "FFFFFFFF" }, dolgu: "FF1B2A47" },
  bag: { font: { u: 1, renk: "FF0563C1" } },
  // Detay sayfası: çalışma dosyasındaki "e-devlet hizmetleri (2)" düzeni
  "m-ust": { font: { b: 1, sz: 13, renk: "FFC00000" }, kenar: KALIN, hiza: { y: "center", d: "center", sar: 1 } },
  "m-bolge": { font: { b: 1, renk: "FFFF0000" }, kenar: KALIN, hiza: { y: "center", d: "center" } },
  "m-il": { font: { b: 1 }, dolgu: "FFF2F2F2", kenar: KALIN, hiza: { y: "center", d: "center" } },
  "m-bel": { font: { b: 1 }, kenar: KALIN, hiza: { y: "center", d: "bottom", don: 90 } },
  "m-sayi": { font: { b: 1 }, kenar: KALIN, hiza: { y: "center" } },
  "m-etiket": { font: { b: 1, sz: 12 }, kenar: KALIN, hiza: { y: "center", d: "center", sar: 1 } },
  "m-toplam-bas": { font: { b: 1 }, dolgu: "FFF2F2F2", kenar: KALIN, hiza: { y: "center", d: "bottom", don: 90, sar: 1 } },
  "m-toplam": { font: { b: 1 }, dolgu: "FFF2F2F2", kenar: KALIN, hiza: { y: "center" } },
  "m-hizmet": { kenar: KALIN, hiza: { y: "left", d: "center" } },
  "m-x": { font: { b: 1 }, kenar: KALIN, hiza: { y: "center" } },
  "m-bos": { kenar: KALIN },
};
for (const [g, v] of Object.entries(HIZMET_GRUPLARI)) {
  EXCEL_STILLERI[`grup-${g}`] = { dolgu: v.excelRenk };
  EXCEL_STILLERI[`bag-grup-${g}`] = { font: { u: 1, renk: "FF0563C1" }, dolgu: v.excelRenk };
  EXCEL_STILLERI[`m-hizmet-${g}`] = { kenar: KALIN, dolgu: v.excelRenk, hiza: { y: "left", d: "center" } };
  EXCEL_STILLERI[`m-toplam-${g}`] = { font: { b: 1 }, dolgu: v.excelRenk, kenar: KALIN, hiza: { y: "center" } };
}

/* Excel indirir. ilk sayfa: satirlar (ilk satır başlık), secenekler:
   sayfaAdi; satirGruplari: veri satırlarının HIZMET_GRUPLARI anahtarı (boşsa renksiz);
   baglantilar: [{hucre: "B2", hedef: "'Detay'!A5"}] dosya içi bağlantılar;
   ekSayfalar: [{ad, satirlar, stil(i, j, deger) -> stil adı, birlesik: ["B1:K1"], genislik: [..], yukseklik: {satır: pt},
                 donma: "C5", filtre: false}] ilk sayfadan sonra eklenecek sayfalar. */
function excelIndir(dosyaAdi, satirlar, { sayfaAdi = "Sayfa1", satirGruplari = [], baglantilar = [], ekSayfalar = [] } = {}) {
  const x = (d) => String(d).replace(/[<>&"]/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;" }[c]))
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "");
  const ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"';
  const rns = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"';
  const bagli1 = new Set(baglantilar.map((b) => b.hucre));
  const ilk = {
    ad: sayfaAdi, satirlar, baglantilar, donma: "A2", filtre: true,
    stil: (i, j) => {
      if (i === 0) return "baslik";
      const g = satirGruplari[i - 1];
      const bag = bagli1.has(`${sutunAdi(j)}${i + 1}`);
      return bag ? (g ? `bag-grup-${g}` : "bag") : g ? `grup-${g}` : null;
    },
  };
  const sayfalar = [ilk, ...ekSayfalar].map((s) => ({ baglantilar: [], birlesik: [], yukseklik: {}, ...s, ad: s.ad.slice(0, 31) }));
  const sutunSayisi = (s) => Math.max(...s.satirlar.map((r) => r.length));

  // Kullanılan biçimlerden font / dolgu / kenar / xf listeleri
  const fontlar = ['<font><sz val="11"/><name val="Calibri"/></font>'], dolgular = ['<fill><patternFill patternType="none"/></fill>', '<fill><patternFill patternType="gray125"/></fill>'];
  const kenarlar = ["<border><left/><right/><top/><bottom/><diagonal/></border>"], xfler = ['<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'];
  const sira = (liste, oge) => { let i = liste.indexOf(oge); if (i < 0) { i = liste.length; liste.push(oge); } return i; };
  const stilNo = new Map();
  const stil = (ad) => {
    if (!ad) return 0;
    if (stilNo.has(ad)) return stilNo.get(ad);
    const t = EXCEL_STILLERI[ad] ?? {};
    const f = t.font ?? {};
    const fontId = t.font ? sira(fontlar, `<font>${f.b ? "<b/>" : ""}${f.u ? "<u/>" : ""}<sz val="${f.sz ?? 11}"/>${f.renk ? `<color rgb="${f.renk}"/>` : ""}<name val="Calibri"/></font>`) : 0;
    const fillId = t.dolgu ? sira(dolgular, `<fill><patternFill patternType="solid"><fgColor rgb="${t.dolgu}"/></patternFill></fill>`) : 0;
    const k = (yon) => `<${yon} style="${t.kenar === KALIN ? "medium" : "thin"}"><color auto="1"/></${yon}>`;
    const borderId = t.kenar ? sira(kenarlar, `<border>${k("left")}${k("right")}${k("top")}${k("bottom")}<diagonal/></border>`) : 0;
    const h = t.hiza;
    const hiza = h ? `<alignment${h.y ? ` horizontal="${h.y}"` : ""}${h.d ? ` vertical="${h.d}"` : ""}${h.don ? ` textRotation="${h.don}"` : ""}${h.sar ? ' wrapText="1"' : ""}/>` : "";
    const no = xfler.length;
    xfler.push(`<xf numFmtId="0" fontId="${fontId}" fillId="${fillId}" borderId="${borderId}" xfId="0"${fontId ? ' applyFont="1"' : ""}${fillId ? ' applyFill="1"' : ""}${borderId ? ' applyBorder="1"' : ""}${hiza ? ` applyAlignment="1">${hiza}</xf>` : "/>"}`);
    stilNo.set(ad, no);
    return no;
  };

  const sayfaXml = (s) => {
    const n = sutunSayisi(s);
    const genislik = s.genislik ?? Array.from({ length: n }, (_, j) =>
      Math.min(60, Math.max(8, ...s.satirlar.map((r) => String(r[j] ?? "").length + 2))));
    const veri = s.satirlar.map((satir, i) => {
      const yuk = s.yukseklik[i + 1];
      return `<row r="${i + 1}"${yuk ? ` ht="${yuk}" customHeight="1"` : ""}>` + Array.from({ length: n }, (_, j) => {
        const h = satir[j];
        const r = `${sutunAdi(j)}${i + 1}`;
        const no = stil(s.stil?.(i, j, h));
        const st = no ? ` s="${no}"` : "";
        if (h === undefined || h === null || h === "") return st ? `<c r="${r}"${st}/>` : "";
        if (typeof h === "number" && isFinite(h)) return `<c r="${r}"${st}><v>${h}</v></c>`;
        return `<c r="${r}" t="inlineStr"${st}><is><t xml:space="preserve">${x(h)}</t></is></c>`;
      }).join("") + `</row>`;
    }).join("");
    const son = `${sutunAdi(n - 1)}${s.satirlar.length}`;
    const [, dSut, dSat] = (s.donma ?? "").match(/^([A-Z]+)(\d+)$/) ?? [];
    const xSplit = dSut ? dSut.split("").reduce((t, c) => t * 26 + c.charCodeAt(0) - 64, 0) - 1 : 0, ySplit = dSat ? +dSat - 1 : 0;
    const bolme = xSplit || ySplit
      ? `<pane${xSplit ? ` xSplit="${xSplit}"` : ""}${ySplit ? ` ySplit="${ySplit}"` : ""} topLeftCell="${s.donma}" activePane="${xSplit && ySplit ? "bottomRight" : ySplit ? "bottomLeft" : "topRight"}" state="frozen"/>` : "";
    const linkler = s.baglantilar.length
      ? `<hyperlinks>${s.baglantilar.map((b) => `<hyperlink ref="${b.hucre}" location="${x(b.hedef)}" display="${x(b.metin ?? "Belediyeleri göster")}"/>`).join("")}</hyperlinks>` : "";
    const birlesik = s.birlesik.length ? `<mergeCells count="${s.birlesik.length}">${s.birlesik.map((m) => `<mergeCell ref="${m}"/>`).join("")}</mergeCells>` : "";
    return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet ${ns} ${rns}><sheetViews><sheetView workbookViewId="0">${bolme}</sheetView></sheetViews><cols>${genislik.map((g, j) => `<col min="${j + 1}" max="${j + 1}" width="${g}" customWidth="1"/>`).join("")}</cols><sheetData>${veri}</sheetData>${s.filtre ? `<autoFilter ref="A1:${son}"/>` : ""}${birlesik}${linkler}</worksheet>`;
  };
  const sayfaXmlleri = sayfalar.map(sayfaXml); // biçim listeleri burada dolar, styles.xml ondan sonra yazılır
  const iliski = (id, tur, hedef) => `<Relationship Id="${id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/${tur}" Target="${hedef}"/>`;
  const dosyalar = {
    "[Content_Types].xml": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>${sayfalar.map((_, k) => `<Override PartName="/xl/worksheets/sheet${k + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join("")}<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>`,
    "_rels/.rels": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">${iliski("rId1", "officeDocument", "xl/workbook.xml")}</Relationships>`,
    "xl/workbook.xml": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook ${ns} ${rns}><sheets>${sayfalar.map((s, k) => `<sheet name="${x(s.ad)}" sheetId="${k + 1}" r:id="rId${k + 1}"/>`).join("")}</sheets><definedNames>${sayfalar.map((s, k) => (s.filtre ? `<definedName name="_xlnm._FilterDatabase" localSheetId="${k}" hidden="1">'${x(s.ad)}'!$A$1:$${sutunAdi(sutunSayisi(s) - 1)}$${s.satirlar.length}</definedName>` : "")).join("")}</definedNames></workbook>`,
    "xl/_rels/workbook.xml.rels": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">${sayfalar.map((_, k) => iliski(`rId${k + 1}`, "worksheet", `worksheets/sheet${k + 1}.xml`)).join("")}${iliski(`rId${sayfalar.length + 1}`, "styles", "styles.xml")}</Relationships>`,
    "xl/styles.xml": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet ${ns}><fonts count="${fontlar.length}">${fontlar.join("")}</fonts><fills count="${dolgular.length}">${dolgular.join("")}</fills><borders count="${kenarlar.length}">${kenarlar.join("")}</borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="${xfler.length}">${xfler.join("")}</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`,
  };
  sayfaXmlleri.forEach((xml, k) => { dosyalar[`xl/worksheets/sheet${k + 1}.xml`] = xml; });
  const blob = zip(dosyalar);
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = dosyaAdi;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

/* Tablo başlığına tıklayınca sıralama. boyut verilirse tablo sayfa sayfa gösterilir. */
function siralanabilir(tablo, veri, satirCiz, varsayilan, boyut = 0) {
  let [alan, yon] = varsayilan;
  let sayfa = 1;
  const govde = tablo.querySelector("tbody");
  let gezinti = null;
  if (boyut) {
    gezinti = document.createElement("div");
    gezinti.className = "sayfalama";
    tablo.closest(".tablo-kap").after(gezinti);
  }
  const ciz = () => {
    let s = [...veri].sort((a, b) => {
      const x = a[alan], y = b[alan];
      const k = typeof x === "number" ? x - y : trSirala.compare(String(x ?? ""), String(y ?? ""));
      return yon * k;
    });
    if (gezinti) {
      sayfa = Math.min(sayfa, Math.max(1, Math.ceil(s.length / boyut)));
      sayfalayici(gezinti, { toplam: s.length, sayfa, boyut,
        tikla: (n) => { sayfa = n; ciz(); listeBasinaGit(tablo.closest(".kart") ?? tablo); } });
      s = s.slice((sayfa - 1) * boyut, sayfa * boyut);
    }
    govde.innerHTML = s.map(satirCiz).join("") || `<tr><td colspan="20" class="bos">Sonuç yok</td></tr>`;
    tablo.querySelectorAll("th[data-sirala]").forEach((th) => {
      th.dataset.etiket ??= th.textContent;
      const etkin = th.dataset.sirala === alan;
      th.setAttribute("aria-sort", etkin ? (yon > 0 ? "ascending" : "descending") : "none");
      th.innerHTML = `<button type="button" class="sirala">${kacis(th.dataset.etiket)}${etkin ? ikon(yon > 0 ? "yukari" : "asagi") : ""}</button>`;
    });
  };
  // Başlıklar <button> içerir: klavyeyle de sıralanabilir.
  tablo.querySelectorAll("th[data-sirala]").forEach((th) => th.addEventListener("click", () => {
    if (alan === th.dataset.sirala) yon = -yon; else { alan = th.dataset.sirala; yon = th.classList.contains("sag") ? -1 : 1; }
    sayfa = 1;
    ciz();
  }));
  ciz();
  return (yeniVeri) => { veri = yeniVeri; sayfa = 1; ciz(); };
}

/* Sayfa sayfa liste: numaralı gezinti çubuğu. tikla(n) seçilen sayfayla çağrılır. */
function sayfalayici(kap, { toplam, sayfa, boyut, tikla }) {
  const son = Math.max(1, Math.ceil(toplam / boyut));
  if (toplam <= boyut) { kap.innerHTML = toplam ? `<span class="soluk">${sayi(toplam)} kayıt</span>` : ""; return; }
  const no = new Set([1, son, sayfa - 1, sayfa, sayfa + 1].filter((n) => n >= 1 && n <= son));
  let onceki = 0, dugmeler = "";
  for (const n of [...no].sort((a, b) => a - b)) {
    if (n - onceki > 1) dugmeler += `<span class="sayfa-bosluk">…</span>`;
    dugmeler += `<button type="button" class="sayfa-no${n === sayfa ? " secili" : ""}" data-git="${n}"
      ${n === sayfa ? 'aria-current="page"' : ""} aria-label="Sayfa ${n}">${n}</button>`;
    onceki = n;
  }
  kap.innerHTML = `<span class="soluk">${sayi((sayfa - 1) * boyut + 1)}–${sayi(Math.min(sayfa * boyut, toplam))} / ${sayi(toplam)}</span>
    <div class="sayfa-dugmeleri">
      <button type="button" class="sayfa-no" data-git="${sayfa - 1}" ${sayfa === 1 ? "disabled" : ""} aria-label="Önceki sayfa">${ikon("sol")} Önceki</button>
      ${dugmeler}
      <button type="button" class="sayfa-no" data-git="${sayfa + 1}" ${sayfa === son ? "disabled" : ""} aria-label="Sonraki sayfa">Sonraki ${ikon("sag")}</button>
    </div>`;
  kap.querySelectorAll("[data-git]").forEach((d) => d.addEventListener("click", () => tikla(+d.dataset.git)));
}
// Sayfa değişince listenin başı görünsün (üst kısım ekrandaysa kaydırma yapılmaz).
function listeBasinaGit(el) {
  if (el.getBoundingClientRect().top < 0) el.scrollIntoView({ behavior: "smooth", block: "start" });
}

/* ---------- Veri ---------- */
// Dosya yoksa varsayilan, ağ hatası olursa agHatasi döner (ilk açılışta "veri yok" ile "bağlantı yok" ayrılsın diye).
async function getir(ad, varsayilan, agHatasi = varsayilan) {
  try {
    const y = await fetch(`veri/${ad}?v=${Date.now()}`, { cache: "no-store" });
    return y.ok ? await y.json() : varsayilan;
  } catch { return agHatasi; }
}

function katalogOlustur() {
  const k = new Map();
  for (const [slug, b] of Object.entries(D.durum.belediyeler)) {
    for (const [anahtar, h] of Object.entries(b.hizmetler)) {
      let e = k.get(anahtar);
      if (!e) k.set(anahtar, (e = { anahtar, basliklar: new Map(), belediyeler: [], ilk: h.ilk_goruldu }));
      e.belediyeler.push(slug);
      e.basliklar.set(h.baslik, (e.basliklar.get(h.baslik) || 0) + 1);
      if (h.ilk_goruldu < e.ilk) e.ilk = h.ilk_goruldu;
    }
  }
  for (const e of k.values()) {
    e.baslik = [...e.basliklar.entries()].sort((a, b) => b[1] - a[1])[0][0];
    e.sayi = e.belediyeler.length;
  }
  D.katalog = k;
}

/* ---------- Sayfalar ---------- */
function sayfaBaslik(baslik, sag = "", alt = "") {
  return `<div class="sayfa-baslik"><div><h1>${baslik}</h1>${alt ? `<p class="alt-baslik">${alt}</p>` : ""}</div>${sag}</div>`;
}

/* Değişiklik listesi. gunlu: aynı güne ait kayıtlar tek bir tarih başlığı altında toplanır. q: vurgulanacak arama. */
function olayListesi(olaylar, { belediyeGoster = true, gunlu = true, q = "", bosMetin = "Değişiklik yok." } = {}) {
  if (!olaylar.length) return `<p class="bos">${bosMetin}</p>`;
  const satir = (o) => {
    let ne;
    if (o.tur.startsWith("BELEDIYE")) ne = belLink(o.belediye, o.belediye_adi, q);
    else if (o.tur === "HIZMET_ADI_DEGISTI") ne = `<span class="soluk">${vurgula(o.eski, q)}</span> → ${hizLink(o.anahtar, o.yeni, q)}`;
    else ne = hizLink(o.anahtar, o.baslik, q);
    const kim = belediyeGoster && !o.tur.startsWith("BELEDIYE")
      ? `<div class="kim">${belLink(o.belediye, o.belediye_adi, q)} · ${kacis(o.il)}</div>` : `<div class="kim">${kacis(o.il)}</div>`;
    const ipucu = o.onceki ? `Değişiklik ${tarih(o.onceki, true)} ile ${tarih(o.tespit, true)} arasında oldu` : tarih(o.tespit, true);
    return `<li><span><span class="rozet ${o.tur}">${OLAYLAR[o.tur] ?? o.tur}</span></span>
      <div><div class="ne">${ne}</div>${kim}</div>
      <a class="zaman" href="#/tarama/${encodeURIComponent(o.tespit)}" title="${ipucu}">${gunlu
        ? new Date(o.tespit).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" }) + " taraması" : tarih(o.tespit)}</a></li>`;
  };
  if (!gunlu) return `<ul class="olaylar">${olaylar.map(satir).join("")}</ul>`;
  const gruplar = new Map();
  for (const o of olaylar) {
    const g = new Date(o.tespit).toDateString();
    (gruplar.get(g) ?? gruplar.set(g, []).get(g)).push(o);
  }
  return [...gruplar.values()].map((g) => `<div class="gun-baslik"><span>${gunEtiketi(g[0].tespit)}</span>
      <span class="adet">· ${g.length} değişiklik</span></div><ul class="olaylar gunlu">${g.map(satir).join("")}</ul>`).join("");
}

const anaDurum = { arama: "", il: "", tur: "", gun: "30", sayfa: 1 };
const ANA_BOYUT = 50;

function sayfaAna() {
  const otuz = gunOnce(30);
  const say = (t) => D.olaylar.filter((o) => o.tespit >= otuz && o.tur === t).length;
  const toplamHizmet = Object.values(D.durum.belediyeler).reduce((t, b) => t + Object.keys(b.hizmetler).length, 0);

  const ekl = say("HIZMET_EKLENDI"), kal = say("HIZMET_KALDIRILDI");
  const bulgu = ekl || kal
    ? `Son 30 günde ${sayi(ekl)} hizmet eklendi, ${kal ? `${sayi(kal)} hizmet kaldırıldı` : "hiçbiri kaldırılmadı"}.`
    : "Son 30 günde hizmet eklenmedi ya da kaldırılmadı.";
  icerik.innerHTML = sayfaBaslik("Son değişiklikler", KISAYOL, bulgu) + tanitimKarti() + taramaSeridi() + `
    <div class="ozet" role="group" aria-label="Özet">
      <a class="ozet-hucre" href="#/belediyeler"><span class="etiket">İzlenen belediye</span><span class="sayi">${sayi(D.belediyeSayisi)}</span></a>
      <a class="ozet-hucre" href="#/hizmetler"><span class="etiket">Hizmet kaydı</span><span class="sayi">${sayi(toplamHizmet)}</span></a>
      <button type="button" class="ozet-hucre" data-filtre="HIZMET_EKLENDI"><span class="etiket">Eklenen, 30 gün</span>
        <span class="sayi${ekl ? " olumlu" : ""}">${ekl ? "+" : ""}${sayi(ekl)}</span></button>
      <button type="button" class="ozet-hucre" data-filtre="HIZMET_KALDIRILDI"><span class="etiket">Kaldırılan, 30 gün</span>
        <span class="sayi${kal ? " olumsuz" : ""}">${kal ? "−" : ""}${sayi(kal)}</span></button>
    </div>
    <div class="kart" id="liste-karti">
      <div class="suzgec">
        <input type="search" id="f-arama" placeholder="Belediye veya hizmet ara" value="${kacis(anaDurum.arama)}" aria-label="Ara">
        <select id="f-il" aria-label="İl">${secenekler(iller().map((i) => [i, i]), anaDurum.il, "Tüm iller")}</select>
        <select id="f-gun" aria-label="Dönem">${secenekler([["7", "Son 7 gün"], ["30", "Son 30 gün"], ["365", "Son 1 yıl"]], anaDurum.gun, "Tüm zamanlar")}</select>
      </div>
      <div class="sonuc-satiri" id="ana-sonuc"></div>
      <div id="liste"></div>
      <div class="sayfalama" id="ana-sayfalama"></div>
    </div>`;

  const ciz = () => {
    const q = kucuk(anaDurum.arama.trim());
    const sinir = anaDurum.gun ? gunOnce(+anaDurum.gun) : "";
    const s = D.olaylar.filter((o) =>
      (!anaDurum.il || o.il === anaDurum.il) &&
      (!anaDurum.tur || o.tur === anaDurum.tur) &&
      (!sinir || o.tespit >= sinir) &&
      (!q || kucuk(`${o.belediye_adi} ${o.baslik ?? ""} ${o.eski ?? ""}`).includes(q)));
    anaDurum.sayfa = Math.min(anaDurum.sayfa, Math.max(1, Math.ceil(s.length / ANA_BOYUT)));
    const filtreVar = q || anaDurum.il || anaDurum.tur || anaDurum.gun !== "30";
    sonucSatiri($("#ana-sonuc"), s.length, "değişiklik" + (anaDurum.tur ? ` (${OLAYLAR[anaDurum.tur].toLocaleLowerCase("tr")})` : ""), filtreVar, () => {
      Object.assign(anaDurum, { arama: "", il: "", tur: "", gun: "30", sayfa: 1 });
      $("#f-arama").value = ""; $("#f-il").value = ""; $("#f-gun").value = "30";
      ciz();
    });
    $("#liste").innerHTML = olayListesi(s.slice((anaDurum.sayfa - 1) * ANA_BOYUT, anaDurum.sayfa * ANA_BOYUT), {
      q, bosMetin: filtreVar ? "Bu filtrelere uyan değişiklik yok. Dönemi genişletmeyi ya da filtreleri temizlemeyi deneyin." : "Değişiklik yok." });
    sayfalayici($("#ana-sayfalama"), { toplam: s.length, sayfa: anaDurum.sayfa, boyut: ANA_BOYUT,
      tikla: (n) => { anaDurum.sayfa = n; ciz(); listeBasinaGit($("#liste-karti")); } });
    icerik.querySelectorAll("[data-filtre]").forEach((k) => {
      const secili = anaDurum.tur === k.dataset.filtre;
      k.classList.toggle("secili", secili);
      k.setAttribute("aria-pressed", String(secili));
    });
  };
  for (const [id, alan] of [["f-arama", "arama"], ["f-il", "il"], ["f-gun", "gun"]]) {
    $("#" + id).addEventListener("input", (e) => { anaDurum[alan] = e.target.value; anaDurum.sayfa = 1; ciz(); });
  }
  tanitimiKur();
  icerik.querySelectorAll("[data-filtre]").forEach((k) => k.addEventListener("click", () => {
    anaDurum.tur = anaDurum.tur === k.dataset.filtre ? "" : k.dataset.filtre;
    if (anaDurum.tur) { anaDurum.gun = "30"; $("#f-gun").value = "30"; }
    anaDurum.sayfa = 1;
    ciz();
  }));
  ciz();
}

/* Tarama şeridi: son taramaların her biri bir çubuk. Boy = o taramada bulunan değişiklik sayısı;
   altındaki nokta = okunamayan sayfa. Çubuğa tıklayınca o tarama açılır. */
const SERIT_ADET = 60;
function taramaSeridi() {
  const son = D.taramalar.slice(0, SERIT_ADET).reverse();
  if (son.length < 2) return "";
  const sayac = new Map();
  for (const o of D.olaylar) sayac.set(o.tespit, (sayac.get(o.tespit) ?? 0) + 1);
  const n = son.map((t) => sayac.get(t.baslangic) ?? 0);
  const enCok = Math.max(1, ...n);
  const degisen = n.filter(Boolean).length, toplam = n.reduce((a, b) => a + b, 0);
  const gunler = Math.max(1, Math.round((new Date(son.at(-1).baslangic) - new Date(son[0].baslangic)) / 864e5));
  const cubuk = son.map((t, i) => {
    const yuzde = n[i] ? Math.max(8, Math.round((Math.sqrt(n[i]) / Math.sqrt(enCok)) * 100)) : 2;
    const metin = `${tarih(t.baslangic, true)} · ${n[i] ? `${n[i]} değişiklik` : "değişiklik yok"}${t.hata_sayisi ? ` · ${t.hata_sayisi} sayfa okunamadı` : ""}`;
    return `<a href="${taramaLinki(t)}" class="${n[i] ? "var" : ""}${t.hata_sayisi ? " hata" : ""}" aria-label="${metin}">
      <span class="cubuk" style="height:${yuzde}%"></span><span class="serit-ipucu" aria-hidden="true">${metin}</span></a>`;
  }).join("");
  return `<section class="kart serit-kart" aria-labelledby="serit-baslik">
    <div class="serit-ust"><h2 id="serit-baslik">Son ${son.length} tarama</h2>
      <p>${gunler} günde ${sayi(degisen)} taramada toplam ${sayi(toplam)} değişiklik bulundu</p></div>
    <div class="serit">${cubuk}</div>
    <div class="serit-eksen"><span>${tarih(son[0].baslangic)}</span><span>${tarih(son.at(-1).baslangic)}</span></div>
    <div class="serit-anahtar"><span><i class="k-var"></i>Değişiklik bulunan tarama</span><span><i class="k-yok"></i>Değişiklik yok</span>${
      son.some((t) => t.hata_sayisi) ? `<span><i class="k-hata"></i>Okunamayan sayfa var</span>` : ""}</div>
  </section>`;
}

const belDurum = { arama: "", il: "", tur: "" };

function sayfaBelediyeler() {
  const sonDegisim = new Map();
  for (const o of D.olaylar) if (!sonDegisim.has(o.belediye)) sonDegisim.set(o.belediye, o.tespit);
  const tum = Object.entries(D.durum.belediyeler).map(([slug, b]) => ({
    slug, ad: b.ad, il: b.il, tur: TURLER[b.tur] ?? b.tur, turKod: b.tur,
    sayi: Object.keys(b.hizmetler).length, son: sonDegisim.get(slug) ?? "",
  }));

  icerik.innerHTML = sayfaBaslik("Belediyeler", KISAYOL) + `
    <div class="kart">
      <div class="suzgec">
        <input type="search" id="f-arama" placeholder="Belediye ara" value="${kacis(belDurum.arama)}" aria-label="Belediye ara">
        <select id="f-il" aria-label="İl">${secenekler(iller().map((i) => [i, i]), belDurum.il, "Tüm iller")}</select>
        <select id="f-tur" aria-label="Tür">${secenekler(Object.entries(TURLER), belDurum.tur, "Tüm türler")}</select>
      </div>
      <div class="sonuc-satiri" id="bel-sonuc"></div>
      <div class="tablo-kap"><table id="tablo">
        <thead><tr><th data-sirala="ad">Belediye</th><th data-sirala="il">İl</th><th data-sirala="tur">Tür</th>
        <th data-sirala="sayi" class="sag">Hizmet</th><th data-sirala="son" class="sag">Son değişiklik</th></tr></thead>
        <tbody></tbody></table></div>
    </div>`;

  const suz = () => {
    const q = kucuk(belDurum.arama.trim());
    return tum.filter((b) => (!belDurum.il || b.il === belDurum.il) && (!belDurum.tur || b.turKod === belDurum.tur) && (!q || kucuk(b.ad).includes(q)));
  };
  const q = () => kucuk(belDurum.arama.trim());
  const guncelle = siralanabilir($("#tablo"), suz(), (b) => `<tr>
      <td>${belLink(b.slug, b.ad, q())}</td><td>${kacis(b.il)}</td><td>${kacis(b.tur)}</td>
      <td class="sag">${b.sayi}</td><td class="sag soluk">${b.son ? tarih(b.son) : "—"}</td></tr>`, ["sayi", -1], 50);
  const sonuc = () => sonucSatiri($("#bel-sonuc"), suz().length, "belediye", belDurum.arama || belDurum.il || belDurum.tur, () => {
    Object.assign(belDurum, { arama: "", il: "", tur: "" });
    $("#f-arama").value = ""; $("#f-il").value = ""; $("#f-tur").value = "";
    guncelle(suz()); sonuc();
  });
  for (const [id, alan] of [["f-arama", "arama"], ["f-il", "il"], ["f-tur", "tur"]]) {
    $("#" + id).addEventListener("input", (e) => { belDurum[alan] = e.target.value; guncelle(suz()); sonuc(); });
  }
  sonuc();
}

function sayfaBelediye(slug) {
  const b = belediye(slug);
  if (!b) { icerik.innerHTML = `<p class="bos">Belediye bulunamadı.</p>`; return; }
  const hizmetler = Object.entries(b.hizmetler).map(([anahtar, h]) => ({
    anahtar, baslik: h.baslik, url: h.url, yeni: h.ilk_goruldu > D.ilkTarama, ilk: h.ilk_goruldu,
  }));
  const olaylar = D.olaylar.filter((o) => o.belediye === slug);
  const ayniTur = Object.values(D.durum.belediyeler).filter((x) => x.tur === b.tur);
  const eksik = [...D.katalog.values()].filter((k) => !(k.anahtar in b.hizmetler))
    .map((k) => ({ ...k, turSayi: ayniTur.filter((x) => k.anahtar in x.hizmetler).length }))
    .sort((x, y) => y.turSayi - x.turSayi || y.sayi - x.sayi).slice(0, 15);

  icerik.innerHTML = `<div class="ekmek"><a href="#/belediyeler">Belediyeler</a> › ${kacis(b.il)}</div>` +
    sayfaBaslik(`${kacis(b.ad)} <span class="soluk baslik-ek">${kacis(b.il)} · ${hizmetler.length} hizmet</span>`,
      `<div class="suzgec"><a class="dugme ikincil" href="${kacis(b.url)}" target="_blank" rel="noopener">e-Devlet'te aç ${ikon("dis")}<span class="gorunmez"> (yeni sekmede açılır)</span></a>
       <a class="dugme kirmizi" href="#/karsilastir?ana=${encodeURIComponent(slug)}">Karşılaştır</a></div>`) + `
    <div class="izgara">
      <div class="kart"><h2>Hizmetler <span class="soluk baslik-ek">(${hizmetler.length})</span></h2>
        ${hizmetler.length > 8 ? `<div class="suzgec"><input type="search" id="h-arama" placeholder="Bu belediyenin hizmetlerinde ara" aria-label="Hizmetlerde ara"></div>` : ""}
        <ul class="duz-liste" id="h-liste"></ul>
      </div>
      <div>
        ${olaylar.length ? `<div class="kart"><h2>Değişiklikler</h2>${olayListesi(olaylar, { belediyeGoster: false })}</div>` : ""}
        <div class="kart"><h2>Bu belediyede olmayanlar</h2>
          <p class="soluk kucuk-yazi" style="margin-top:0">Aynı türdeki belediyelerde en sık görülen, burada bulunmayan hizmetler.</p>
          <div class="tablo-kap"><table><thead><tr><th>Hizmet</th><th class="sag" title="Aynı türdeki (${TURLER[b.tur] ?? ""}) belediyelerden kaçında var">${TURLER[b.tur] ?? ""} belediyelerinde</th></tr></thead><tbody>
          ${eksik.map((k) => `<tr><td>${hizLink(k.anahtar, k.baslik)}</td><td class="sag">${k.turSayi}</td></tr>`).join("")
            || `<tr><td colspan="2" class="bos">Yok</td></tr>`}
          </tbody></table></div>
        </div>
      </div>
    </div>`;
  const sirali = hizmetler.sort((x, y) => trSirala.compare(x.baslik, y.baslik));
  const hCiz = () => {
    const q = kucuk(($("#h-arama")?.value ?? "").trim());
    const s = sirali.filter((h) => !q || kucuk(h.baslik).includes(q));
    $("#h-liste").innerHTML = s.map((h) => `<li>${hizLink(h.anahtar, h.baslik, q)}${h.yeni
      ? ` <span class="rozet HIZMET_EKLENDI" title="İlk görülme: ${tarih(h.ilk, true)}">yeni</span>` : ""}</li>`).join("")
      || `<li class="soluk">Eşleşen hizmet yok.</li>`;
  };
  $("#h-arama")?.addEventListener("input", hCiz);
  hCiz();
}

const hizDurum = { arama: "", nadir: false };

function sayfaHizmetler() {
  const tum = [...D.katalog.values()].map((k) => ({ anahtar: k.anahtar, baslik: k.baslik, sayi: k.sayi }));
  icerik.innerHTML = sayfaBaslik("Hizmetler", `<div class="suzgec">${KISAYOL}<button class="dugme ikincil" id="excel">${ikon("indir")} Excel'e aktar</button></div>`) + `
    <div class="kart">
      <div class="suzgec">
        <input type="search" id="f-arama" placeholder="Hizmet ara" value="${kacis(hizDurum.arama)}" aria-label="Hizmet ara">
        <label title="En fazla 5 belediyede bulunan, özgün hizmetler"><input type="checkbox" id="f-nadir"${hizDurum.nadir ? " checked" : ""}> Yalnız az belediyede olanlar (≤ 5)</label>
      </div>
      <div class="sonuc-satiri" id="hiz-sonuc"></div>
      <div class="tablo-kap"><table id="tablo"><thead><tr><th data-sirala="baslik">Hizmet</th>
        <th data-sirala="sayi" class="sag">Kaç belediyede</th></tr></thead><tbody></tbody></table></div>
    </div>`;
  const suz = () => {
    const q = kucuk(hizDurum.arama.trim());
    return tum.filter((h) => (!hizDurum.nadir || h.sayi <= 5) && (!q || kucuk(h.baslik).includes(q)));
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (h) => `<tr><td>${hizLink(h.anahtar, h.baslik, kucuk(hizDurum.arama.trim()))}</td>
      <td class="sag">${h.sayi}</td></tr>`, ["sayi", -1], 50);
  const sonuc = () => sonucSatiri($("#hiz-sonuc"), suz().length, "hizmet", hizDurum.arama || hizDurum.nadir, () => {
    Object.assign(hizDurum, { arama: "", nadir: false });
    $("#f-arama").value = ""; $("#f-nadir").checked = false;
    guncelle(suz()); sonuc();
  });
  $("#f-arama").addEventListener("input", (e) => { hizDurum.arama = e.target.value; guncelle(suz()); sonuc(); });
  $("#f-nadir").addEventListener("change", (e) => { hizDurum.nadir = e.target.checked; guncelle(suz()); sonuc(); });
  sonuc();
  $("#excel").addEventListener("click", () => excelIndir("hizmetler.xlsx",
    [["Hizmet", "Belediye sayısı"], ...suz().map((h) => [h.baslik, h.sayi])]));
}

function sayfaHizmet(anahtar) {
  const k = D.katalog.get(anahtar);
  const olaylar = D.olaylar.filter((o) => o.anahtar === anahtar);
  if (!k && !olaylar.length) { icerik.innerHTML = `<p class="bos">Hizmet bulunamadı.</p>`; return; }
  const sahip = (k?.belediyeler ?? []).map((slug) => {
    const b = belediye(slug);
    return { slug, ad: b.ad, il: b.il, tur: TURLER[b.tur] ?? b.tur };
  });
  const baslik = k?.baslik ?? olaylar[0].baslik;
  icerik.innerHTML = `<div class="ekmek"><a href="#/hizmetler">Hizmetler</a></div>` +
    sayfaBaslik(`${kacis(baslik)} <span class="soluk baslik-ek">${sahip.length} belediyede</span>`) + `
    <div class="izgara">
      <div class="kart"><h2>Sunan belediyeler</h2>
        <div class="tablo-kap"><table id="tablo"><thead><tr><th data-sirala="ad">Belediye</th><th data-sirala="il">İl</th>
          <th data-sirala="tur">Tür</th></tr></thead><tbody></tbody></table></div></div>
      ${olaylar.length ? `<div class="kart"><h2>Değişiklikler</h2>${olayListesi(olaylar)}</div>` : ""}
    </div>`;
  siralanabilir($("#tablo"), sahip, (b) => `<tr><td>${belLink(b.slug, b.ad)}</td><td>${kacis(b.il)}</td><td>${kacis(b.tur)}</td></tr>`, ["ad", 1]);
}

let karFiltre = "tumu";
const tumDurum = { kapsam: "tumu", enAz: 1, arama: "" };

function karsilastirmaDurumu(parametreler) {
  const liste = (anahtar) => (parametreler.get(anahtar) || "").split(",").map(decodeURIComponent).filter((s) => belediye(s));
  let ana = liste("ana")[0] ?? "";
  let digerleri = liste("b");
  if (!parametreler.has("ana") && !parametreler.has("b")) {
    ana = belediye(anaOku()) ? anaOku() : "";
    digerleri = secim().filter((s) => belediye(s));
  } else if (!parametreler.has("ana")) {
    ana = belediye(anaOku()) && !digerleri.includes(anaOku()) ? anaOku() : (digerleri.shift() ?? "");
  }
  digerleri = [...new Set(digerleri)].filter((s) => s !== ana);
  return { ana, digerleri };
}

function sayfaKarsilastir(parametreler) {
  const { ana, digerleri } = karsilastirmaDurumu(parametreler);
  const tumMod = parametreler.get("kapsam") === "tum";
  anaKaydet(ana);
  secimKaydet(digerleri);
  const git = (a, liste, tum = tumMod) => {
    const p = new URLSearchParams();
    if (a) p.set("ana", a);
    p.set("b", liste.join(","));
    if (tum) p.set("kapsam", "tum");
    location.hash = `#/karsilastir?${p.toString().replace(/%2C/g, ",")}`;
  };
  const anaB = belediye(ana);
  const secili = new Set([ana, ...digerleri]);
  const ayniIl = anaB ? Object.entries(D.durum.belediyeler).filter(([s, b]) => b.il === anaB.il && !secili.has(s)).map(([s]) => s) : [];

  icerik.innerHTML = sayfaBaslik("Karşılaştır") + `
    <div class="kart secim-karti">
      <div class="secim-satiri">
        <div class="secim-etiket"><b>Neyle karşılaştırılsın?</b></div>
        <div class="secim-alani"><div class="secenekler" role="radiogroup" aria-label="Karşılaştırma kapsamı">
          <label><input type="radio" name="kmod" value="secili"${tumMod ? "" : " checked"}>Seçtiğim belediyelerle</label>
          <label><input type="radio" name="kmod" value="tum"${tumMod ? " checked" : ""}>Tüm belediyelerle</label>
        </div></div>
      </div>
      <div class="secim-satiri">
        <div class="secim-etiket"><b>Ana belediye</b></div>
        <div class="secim-alani">${anaB ? `<span class="cip ana">${ikon("yildiz", "dolu")} ${kacis(anaB.ad)}
            <button type="button" id="ana-kaldir" aria-label="Ana belediyeyi kaldır">${ikon("carpi")}</button></span>` : `<div id="ana-secici"></div>`}</div>
      </div>
      <div class="secim-satiri"${tumMod ? " hidden" : ""}>
        <div class="secim-etiket"><b>Karşılaştırılacaklar</b></div>
        <div class="secim-alani">
          <div id="diger-secici"></div>
          <div class="cipler">${digerleri.map((s) => `<span class="cip">${kacis(belediye(s).ad)}
              <button type="button" class="cip-ana" data-ana="${kacis(s)}" title="Ana belediye yap" aria-label="${kacis(belediye(s).ad)} ana belediye yap">${ikon("yildiz")}</button>
              <button type="button" data-cikar="${kacis(s)}" aria-label="${kacis(belediye(s).ad)} çıkar">${ikon("carpi")}</button></span>`).join("")}</div>
          <div class="hizli">
            ${anaB && ayniIl.length ? `<button type="button" class="dugme ikincil kucuk" id="ayni-il">+ ${kacis(anaB.il)} belediyeleri</button>` : ""}
            <select id="il-ekle" class="kucuk-secim" aria-label="Bir ilin belediyelerini ekle">${secenekler(iller().map((i) => [i, i]), "", "+ İl ekle")}</select>
            ${digerleri.length ? `<button type="button" class="dugme ikincil kucuk" id="temizle">Temizle</button>` : ""}
          </div>
        </div>
      </div>
    </div>
    <div id="sonuc"></div>`;

  if (!anaB) belediyeSecici($("#ana-secici"), { yerTutucu: "Belediye ara (örn. Yıldırım)", haric: new Set(digerleri),
    secince: (s) => git(s, digerleri) });
  belediyeSecici($("#diger-secici"), { yerTutucu: "Belediye ekle (örn. Nilüfer)", haric: secili,
    secince: (s) => git(ana, [...digerleri, s]) });
  $("#ana-kaldir")?.addEventListener("click", () => git("", digerleri));
  icerik.querySelectorAll("[data-cikar]").forEach((d) => d.addEventListener("click", () => git(ana, digerleri.filter((s) => s !== d.dataset.cikar))));
  icerik.querySelectorAll("[data-ana]").forEach((d) => d.addEventListener("click", () =>
    git(d.dataset.ana, [...(ana ? [ana] : []), ...digerleri.filter((s) => s !== d.dataset.ana)])));
  $("#ayni-il")?.addEventListener("click", () => git(ana, [...digerleri, ...ayniIl]));
  $("#il-ekle").addEventListener("change", (e) => git(ana, [...digerleri,
    ...Object.entries(D.durum.belediyeler).filter(([s, b]) => b.il === e.target.value && !secili.has(s)).map(([s]) => s)]));
  $("#temizle")?.addEventListener("click", () => git(ana, []));
  icerik.querySelectorAll("input[name=kmod]").forEach((r) => r.addEventListener("change", () => git(ana, digerleri, r.value === "tum")));

  if (tumMod) {
    if (!anaB) {
      $("#sonuc").innerHTML = `<div class="kart"><h2>Nasıl kullanılır?</h2><ol class="adimlar">
        <li><b>Ana belediyeyi seçin</b><span>Genellikle kendi belediyeniz.</span></li>
        <li><b>Eksikleri görün</b><span>Türkiye'deki diğer belediyelerde olup ana belediyede olmayan hizmetler, kaç belediyede bulunduklarına göre listelenir; Excel'e aktarılabilir.</span></li>
      </ol></div>`;
      $("#ana-secici input")?.focus({ preventScroll: true });
    } else tumBelediyelerleKarsilastir(ana);
    return;
  }

  if (!anaB || !digerleri.length) {
    $("#sonuc").innerHTML = `<div class="kart"><h2>Nasıl kullanılır?</h2><ol class="adimlar">
      <li class="${anaB ? "tamam" : ""}"><b>Ana belediyeyi seçin</b><span>Genellikle kendi belediyeniz. Diğerleri buna göre karşılaştırılır.</span></li>
      <li class="${digerleri.length ? "tamam" : ""}"><b>Karşılaştırılacakları ekleyin</b><span>Tek tek arayın ya da “+ İl ekle” ile bir ilin tüm belediyelerini ekleyin.</span></li>
      <li><b>Farkları görün</b><span>“…'nde olmayanlar” süzgeci, ana belediyede eksik olan hizmetleri listeler; Excel'e aktarılabilir. Türkiye geneliyle kıyaslamak için “Tüm belediyelerle”yi seçin.</span></li>
    </ol></div>`;
    (anaB ? $("#diger-secici input") : $("#ana-secici input"))?.focus({ preventScroll: true });
    return;
  }

  const sirali = [ana, ...digerleri];
  const bels = sirali.map((s) => belediye(s));
  const anaH = anaB.hizmetler;
  const n = bels.length;
  const satirlar = [...new Set(bels.flatMap((b) => Object.keys(b.hizmetler)))].map((anahtar) => {
    const varlik = bels.map((b) => anahtar in b.hizmetler);
    const k = D.katalog.get(anahtar);
    return { anahtar, baslik: k?.baslik ?? anahtar, varlik, adet: varlik.filter(Boolean).length, sayi: k?.sayi ?? 0 };
  });
  const filtreler = {
    tumu: ["Tümü", () => true],
    eksik: [`${kacis(anaB.ad)}'nde olmayanlar`, (s) => !s.varlik[0]],
    ozel: [`Sadece ${kacis(anaB.ad)}'nde`, (s) => s.varlik[0] && s.adet === 1],
    ortak: ["Hepsinde olanlar", (s) => s.adet === n],
  };

  $("#sonuc").innerHTML = `
    <div class="kart"><div class="tablo-kap"><table id="ozet-tablo"><thead><tr>
      <th data-sirala="ad">Belediye</th><th data-sirala="sayi" class="sag">Hizmet</th>
      <th data-sirala="anadaYok" class="sag">${kacis(anaB.ad)}'nde olmayan</th>
    </tr></thead><tbody></tbody></table></div></div>
    <div class="kart">
      <div class="suzgec">
        <div class="secenekler" role="radiogroup" aria-label="Filtre">
          ${Object.entries(filtreler).map(([d, [e, f]]) => `<label><input type="radio" name="kf" value="${d}"${karFiltre === d ? " checked" : ""}>${e} (${satirlar.filter(f).length})</label>`).join("")}
        </div>
        <input type="search" id="k-arama" placeholder="Hizmet ara" aria-label="Hizmet ara">
        <button class="dugme ikincil" id="excel">${ikon("indir")} Excel'e aktar</button>
      </div>
      <div class="tablo-kap matris-kap"><table class="matris" id="tablo"><thead><tr>
        <th data-sirala="baslik" class="sabit">Hizmet</th>
        ${bels.map((b, i) => `<th class="bel orta${i === 0 ? " ana-sutun" : ""}">${i === 0 ? ikon("yildiz", "dolu") + " " : ""}${belLink(sirali[i], b.ad)}</th>`).join("")}
        <th data-sirala="sayi" class="sag" title="Türkiye'deki tüm belediyeler içinde">Türkiye'de</th>
      </tr></thead><tbody></tbody></table></div>
    </div>`;

  siralanabilir($("#ozet-tablo"), bels.map((b, i) => {
    const h = Object.keys(b.hizmetler);
    return { slug: sirali[i], ad: b.ad, sayi: h.length, anadaYok: i === 0 ? -1 : h.filter((k) => !(k in anaH)).length };
  }), (o) => `<tr class="${o.slug === ana ? "ana-satir" : ""}"><td>${o.slug === ana ? ikon("yildiz", "dolu") + " " : ""}${belLink(o.slug, o.ad)}</td>
      <td class="sag">${o.sayi}</td><td class="sag">${o.anadaYok < 0 ? "—" : o.anadaYok}</td></tr>`, ["sayi", -1]);

  const suz = () => {
    const q = kucuk(($("#k-arama")?.value ?? "").trim());
    return satirlar.filter((s) => (!q || kucuk(s.baslik).includes(q)) && filtreler[karFiltre][1](s));
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (s) => `<tr class="${s.varlik[0] ? "" : "eksik"}">
      <td class="sabit">${hizLink(s.anahtar, s.baslik)}</td>
      ${s.varlik.map((v, i) => `<td class="${v ? "var" : "yok"}${i === 0 ? " ana-sutun" : ""}" >${v ? ikon("onay") + '<span class="gorunmez">var</span>' : '<span class="tire" aria-hidden="true"></span><span class="gorunmez">yok</span>'}</td>`).join("")}
      <td class="sag soluk">${s.sayi}</td></tr>`, ["sayi", -1]);
  icerik.querySelectorAll("input[name=kf]").forEach((r) => r.addEventListener("change", () => { karFiltre = r.value; guncelle(suz()); }));
  $("#k-arama").addEventListener("input", () => guncelle(suz()));
  $("#excel").addEventListener("click", () => excelIndir(`karsilastirma-${ana}.xlsx`, [
    ["Hizmet", ...bels.map((b, i) => (i === 0 ? `${b.ad} (ana)` : b.ad)), "Türkiye'de belediye sayısı"],
    ...suz().map((s) => [s.baslik, ...s.varlik.map((v) => (v ? "Var" : "Yok")), s.sayi]),
  ]));
}

/* Ana belediyeyi taranan tüm belediyelerle karşılaştırır: başka belediyelerde olup anada olmayan hizmetler. */
function tumBelediyelerleKarsilastir(ana) {
  const anaB = belediye(ana);
  const anaH = anaB.hizmetler;
  const tumBel = Object.entries(D.durum.belediyeler).filter(([s]) => s !== ana);
  const turAd = TURLER[anaB.tur] ?? anaB.tur;
  const kapsamlar = {
    tumu: ["Tüm belediyeler", () => true],
    tur: [`${turAd} belediyeleri`, (b) => b.tur === anaB.tur],
    il: [`${anaB.il} belediyeleri`, (b) => b.il === anaB.il],
  };
  if (!kapsamlar[tumDurum.kapsam]) tumDurum.kapsam = "tumu";
  const EN_AZ = [1, 2, 5, 10, 25, 50, 100];

  // Kapsam değişince sayılar yeniden hesaplanır (514+ belediye × birkaç yüz hizmet: anlık).
  const hesapla = () => {
    const uygun = kapsamlar[tumDurum.kapsam][1];
    const kume = new Set(tumBel.filter(([, b]) => uygun(b)).map(([s]) => s));
    const satirlar = [];
    for (const k of D.katalog.values()) {
      if (k.anahtar in anaH) continue;
      const sahip = k.belediyeler.filter((s) => kume.has(s));
      if (!sahip.length) continue;
      const ilde = k.belediyeler.filter((s) => belediye(s).il === anaB.il).length;
      satirlar.push({ anahtar: k.anahtar, baslik: k.baslik, sayi: sahip.length, sahip,
        oran: Math.round((sahip.length / kume.size) * 1000) / 10, ilde, turkiye: k.sayi, grup: hizmetGrubu(k.anahtar) });
    }
    return { kumeBoyu: kume.size, satirlar };
  };

  $("#sonuc").innerHTML = `
    <div class="kart">
      <div class="suzgec">
        <div class="secenekler" role="radiogroup" aria-label="Hangi belediyelerle">
          ${Object.entries(kapsamlar).map(([d, [e]]) => `<label><input type="radio" name="tk" value="${d}"${tumDurum.kapsam === d ? " checked" : ""}>${kacis(e)}</label>`).join("")}
        </div>
        <select id="t-enaz" class="kucuk-secim" aria-label="En az kaç belediyede">
          ${EN_AZ.map((n) => `<option value="${n}"${tumDurum.enAz === n ? " selected" : ""}>${n === 1 ? "En az 1 belediyede" : `En az ${n} belediyede`}</option>`).join("")}
        </select>
        <input type="search" id="t-arama" placeholder="Hizmet ara" value="${kacis(tumDurum.arama)}" aria-label="Hizmet ara">
        <button class="dugme ikincil" id="excel">${ikon("indir")} Excel'e aktar</button>
      </div>
      <div class="sonuc-satiri" id="t-sonuc"></div>
      ${grupAciklamasi()}
      <div class="tablo-kap"><table id="tablo"><thead><tr>
        <th data-sirala="baslik">${kacis(anaB.ad)}'nde olmayan hizmet</th>
        <th data-sirala="sayi" class="sag">Sunan belediye</th>
        <th data-sirala="oran" class="sag">Oran</th>
        <th data-sirala="ilde" class="sag">${kacis(anaB.il)} ilinde</th>
      </tr></thead><tbody></tbody></table></div>
    </div>`;

  let veri = hesapla();
  const suz = () => {
    const q = kucuk(tumDurum.arama.trim());
    return veri.satirlar.filter((s) => s.sayi >= tumDurum.enAz && (!q || kucuk(s.baslik).includes(q)));
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (s) => `<tr${s.grup ? ` class="grup-${s.grup}" title="${kacis(HIZMET_GRUPLARI[s.grup].ad)}"` : ""}>
      <td>${hizLink(s.anahtar, s.baslik, kucuk(tumDurum.arama.trim()))}</td>
      <td class="sag">${sayi(s.sayi)}</td>
      <td class="sag soluk">%${s.oran.toLocaleString("tr-TR")}</td>
      <td class="sag">${s.ilde || '<span class="soluk">—</span>'}</td></tr>`, ["sayi", -1], 50);
  const sonuc = () => {
    const adet = suz().length;
    const filtreVar = tumDurum.arama || tumDurum.enAz > 1 || tumDurum.kapsam !== "tumu";
    $("#t-sonuc").innerHTML = `<span>${sayi(veri.kumeBoyu)} belediyeyle karşılaştırıldı: <b>${kacis(anaB.ad)}</b>'nde olmayan
      <b>${sayi(adet)}</b> hizmet</span>${filtreVar ? `<button type="button" class="bag-dugme">Filtreleri temizle</button>` : ""}`;
    $("#t-sonuc button")?.addEventListener("click", () => {
      Object.assign(tumDurum, { kapsam: "tumu", enAz: 1, arama: "" });
      tumBelediyelerleKarsilastir(ana);
    });
  };
  const yenile = () => { guncelle(suz()); sonuc(); };
  $("#sonuc").querySelectorAll("input[name=tk]").forEach((r) => r.addEventListener("change", () => {
    tumDurum.kapsam = r.value; veri = hesapla(); yenile();
  }));
  $("#t-enaz").addEventListener("change", (e) => { tumDurum.enAz = +e.target.value; yenile(); });
  $("#t-arama").addEventListener("input", (e) => { tumDurum.arama = e.target.value; yenile(); });
  sonuc();
  $("#excel").addEventListener("click", () => {
    const sirali = suz().sort((a, b) => b.sayi - a.sayi);
    // "Detay" sayfası, çalışma dosyasındaki "e-devlet hizmetleri (2)" düzeninde: satırlarda hizmetler, sütunlarda
    // bölge > il > belediye, kesişimde X. Ana sayfadaki "Sunan belediye" sayısı, hizmetin Detay'daki satırına bağlanır.
    const tr = (a, b) => a.localeCompare(b, "tr");
    const ust = (m) => m.toLocaleUpperCase("tr");
    const kisa = (b) => b.ad.replace(/\s+Belediyesi$/i, "");
    const bels = [...new Set(sirali.flatMap((s) => s.sahip))].map((slug) => ({ slug, ...belediye(slug) }))
      .sort((a, b) => (IL_BOLGE.get(a.il)?.[0] ?? 99) - (IL_BOLGE.get(b.il)?.[0] ?? 99) || tr(a.il, b.il) || tr(kisa(a), kisa(b)));
    const ILK = 2; // A: hizmet, B: sunan belediye sayısı, C..: belediyeler
    const detay = [
      [`${anaB.ad}'nde olmayan hizmetler: hangi belediyelerde var`, "Sunan belediye", ...bels.map((b) => IL_BOLGE.get(b.il)?.[1] ?? "")],
      ["", "", ...bels.map((b) => ust(b.il))],
      ["", "", ...bels.map((b) => ust(kisa(b)))],
      ["Hizmetler          →  belediyenin toplam e-Devlet hizmet sayısı", "", ...bels.map((b) => Object.keys(b.hizmetler).length)],
      ...sirali.map((s) => { const v = new Set(s.sahip); return [s.baslik, s.sayi, ...bels.map((b) => (v.has(b.slug) ? "X" : ""))]; }),
    ];
    // Aynı bölge ve aynı il art arda gelen sütunlarda birleştirilir.
    const birlesik = ["A1:A3", "B1:B4"];
    for (const satir of [0, 1]) {
      for (let j = ILK; j < detay[0].length;) {
        let k = j;
        while (k + 1 < detay[0].length && detay[satir][k + 1] === detay[satir][j] && (satir === 0 || detay[0][k + 1] === detay[0][j])) k++;
        if (k > j) birlesik.push(`${sutunAdi(j)}${satir + 1}:${sutunAdi(k)}${satir + 1}`);
        j = k + 1;
      }
    }
    const stil = (i, j, h) => {
      if (i === 0 && j === 0) return "m-ust";
      if (j === 1) return i < 4 ? "m-toplam-bas" : sirali[i - 4].grup ? `m-toplam-${sirali[i - 4].grup}` : "m-toplam";
      if (j === 0) return i === 3 ? "m-etiket" : i < 3 ? "m-ust" : sirali[i - 4].grup ? `m-hizmet-${sirali[i - 4].grup}` : "m-hizmet";
      return ["m-bolge", "m-il", "m-bel", "m-sayi"][i] ?? (h ? "m-x" : "m-bos");
    };
    excelIndir(`eksik-hizmetler-${ana}.xlsx`, [
      [`${anaB.ad}'nde olmayan hizmet`, `Sunan belediye (${kapsamlar[tumDurum.kapsam][0]})`, "Oran (%)", `${anaB.il} ilinde`, "Türkiye'de belediye sayısı", "Not"],
      ...sirali.map((s) => [s.baslik, s.sayi, s.oran, s.ilde, s.turkiye, s.grup ? HIZMET_GRUPLARI[s.grup].ad : ""]),
    ], {
      satirGruplari: sirali.map((s) => s.grup),
      baglantilar: sirali.map((s, i) => ({ hucre: `B${i + 2}`, hedef: `'Detay'!A${i + 5}` })),
      ekSayfalar: [{
        ad: "Detay", satirlar: detay, stil, birlesik, donma: `${sutunAdi(ILK)}5`,
        genislik: [Math.min(60, Math.max(30, ...sirali.map((s) => s.baslik.length + 2))), 6, ...bels.map(() => 3.7)],
        yukseklik: { 1: 22, 2: 16, 3: Math.max(60, Math.min(130, 7 * Math.max(...bels.map((b) => kisa(b).length)))), 4: 18 },
      }],
    });
  });
}

function taramaOlaylari(t) {
  return D.olaylar.filter((o) => o.tespit === t.baslangic);
}
function olaySayaci(olaylar) {
  const say = (t) => olaylar.filter((o) => o.tur === t).length;
  return { eklendi: say("HIZMET_EKLENDI") + say("BELEDIYE_EKLENDI"), kaldirildi: say("HIZMET_KALDIRILDI") + say("BELEDIYE_CIKARILDI"),
    degisti: say("HIZMET_ADI_DEGISTI") };
}
const taramaLinki = (t) => `#/tarama/${encodeURIComponent(t.baslangic)}`;
function degisiklikRozetleri(t, o) {
  const c = olaySayaci(o);
  if (!o.length) return `<span class="soluk">Değişiklik yok</span>`;
  return [c.eklendi && `<span class="rozet HIZMET_EKLENDI">${c.eklendi} eklendi</span>`,
    c.kaldirildi && `<span class="rozet HIZMET_KALDIRILDI">${c.kaldirildi} kaldırıldı</span>`,
    c.degisti && `<span class="rozet HIZMET_ADI_DEGISTI">${c.degisti} adı değişti</span>`].filter(Boolean).join(" ");
}

const tarDurum = { donem: "", filtre: "", boyut: 20, sayfa: 1 };
const TARAMA_FILTRELERI = [["", "Tüm taramalar"], ["degisiklik", "Değişiklik olanlar"], ["eklendi", "Hizmet eklenenler"],
  ["kaldirildi", "Hizmet kaldırılanlar"], ["hata", "Okunamayan sayfa olanlar"]];

function sayfaTaramalar() {
  const olayHaritasi = new Map();
  for (const o of D.olaylar) (olayHaritasi.get(o.tespit) ?? olayHaritasi.set(o.tespit, []).get(o.tespit)).push(o);
  const tum = D.taramalar.map((t) => {
    const o = olayHaritasi.get(t.baslangic) ?? [];
    return { t, o, c: olaySayaci(o) };
  });
  const degisen = tum.filter((x) => x.o.length).length;

  icerik.innerHTML = sayfaBaslik("Taramalar",
    `<p class="alt-baslik">${sayi(tum.length)} tarama · ${sayi(degisen)} taramada değişiklik var</p>`) + `
    <div class="kart" id="tarama-karti">
      <div class="suzgec">
        <select id="t-donem" aria-label="Dönem">${secenekler([["7", "Son 7 gün"], ["30", "Son 30 gün"], ["90", "Son 3 ay"]], tarDurum.donem, "Tüm zamanlar")}</select>
        <select id="t-filtre" aria-label="Filtre">${secenekler(TARAMA_FILTRELERI.slice(1), tarDurum.filtre, TARAMA_FILTRELERI[0][1])}</select>
        <label class="satir-etiket">Sayfa başına
          <select id="t-boyut" aria-label="Sayfa başına tarama">${secenekler([10, 20, 50, 100].map((n) => [String(n), String(n)]), String(tarDurum.boyut))}</select>
        </label>
        <button type="button" class="dugme ikincil kucuk" id="t-temizle" hidden>Filtreleri temizle</button>
      </div>
      <div class="tablo-kap"><table id="taramalar"><thead><tr><th>Tarih</th><th>Değişiklikler</th>
        <th class="sag">Belediye</th><th class="sag">Hizmet</th></tr></thead><tbody></tbody></table></div>
      <div class="sayfalama" id="t-sayfalama"></div>
    </div>`;

  const ciz = () => {
    const sinir = tarDurum.donem ? gunOnce(+tarDurum.donem) : "";
    const f = tarDurum.filtre;
    const s = tum.filter((x) => (!sinir || x.t.baslangic >= sinir) && (
      !f || (f === "degisiklik" && x.o.length) || (f === "eklendi" && x.c.eklendi) ||
      (f === "kaldirildi" && x.c.kaldirildi) || (f === "hata" && x.t.hata_sayisi)));
    tarDurum.sayfa = Math.min(tarDurum.sayfa, Math.max(1, Math.ceil(s.length / tarDurum.boyut)));
    const parca = s.slice((tarDurum.sayfa - 1) * tarDurum.boyut, tarDurum.sayfa * tarDurum.boyut);
    $("#taramalar tbody").innerHTML = parca.map(({ t, o }) => `<tr class="tik-satir" data-href="${taramaLinki(t)}" tabindex="0">
        <td><a href="${taramaLinki(t)}">${tarih(t.baslangic, true)}</a>${t.hata_sayisi
          ? ` <span class="rozet gri" title="Okunamayan sayfa">${t.hata_sayisi} okunamadı</span>` : ""}</td>
        <td>${degisiklikRozetleri(t, o)}</td>
        <td class="sag">${sayi(t.belediye_sayisi)}</td><td class="sag">${sayi(t.hizmet_sayisi)}</td></tr>`).join("")
      || `<tr><td colspan="4" class="bos">Bu filtrelere uyan tarama yok.</td></tr>`;
    icerik.querySelectorAll("tr[data-href]").forEach((tr) => {
      tr.addEventListener("click", (e) => { if (!e.target.closest("a")) location.hash = tr.dataset.href; });
      tr.addEventListener("keydown", (e) => { if (e.key === "Enter") location.hash = tr.dataset.href; });
    });
    sayfalayici($("#t-sayfalama"), { toplam: s.length, sayfa: tarDurum.sayfa, boyut: tarDurum.boyut,
      tikla: (n) => { tarDurum.sayfa = n; ciz(); listeBasinaGit($("#tarama-karti")); } });
    $("#t-temizle").hidden = !tarDurum.donem && !tarDurum.filtre;
  };
  for (const [id, alan] of [["t-donem", "donem"], ["t-filtre", "filtre"], ["t-boyut", "boyut"]]) {
    $("#" + id).addEventListener("input", (e) => {
      tarDurum[alan] = alan === "boyut" ? +e.target.value : e.target.value;
      tarDurum.sayfa = 1;
      ciz();
    });
  }
  $("#t-temizle").addEventListener("click", () => {
    Object.assign(tarDurum, { donem: "", filtre: "", sayfa: 1 });
    $("#t-donem").value = ""; $("#t-filtre").value = "";
    ciz();
  });
  ciz();
}

const taramaDurum = { tur: "" };

function sayfaTarama(baslangic) {
  const sira = D.taramalar.findIndex((t) => t.baslangic === baslangic);
  const t = D.taramalar[sira];
  if (!t) { icerik.innerHTML = `<p class="bos">Tarama bulunamadı. <a href="#/taramalar">Taramalara dön</a></p>`; return; }
  const olaylar = taramaOlaylari(t), c = olaySayaci(olaylar);
  const yeni = D.taramalar[sira - 1], eski = D.taramalar[sira + 1];

  icerik.innerHTML = `<div class="ekmek"><a href="#/taramalar">Taramalar</a></div>` +
    sayfaBaslik(`${tarih(t.baslangic, true)} taraması`,
      `<div class="suzgec">${eski ? `<a class="dugme ikincil" href="${taramaLinki(eski)}">${ikon("sol")} Önceki</a>` : ""}
        ${yeni ? `<a class="dugme ikincil" href="${taramaLinki(yeni)}">Sonraki ${ikon("sag")}</a>` : ""}</div>`) +
    (olaylar.length ? `
    <div class="ozet" role="group" aria-label="Değişiklik türüne göre süz">
      ${[["", "Tümü", olaylar.length, ""], ["eklendi", "Eklenen", c.eklendi, "olumlu"],
         ["kaldirildi", "Kaldırılan", c.kaldirildi, "olumsuz"], ["degisti", "Adı değişen", c.degisti, ""]]
        .map(([d, e, n, r]) => `<button type="button" class="ozet-hucre" data-tf="${d}"><span class="etiket">${e}</span><span class="sayi${n && r ? " " + r : ""}">${sayi(n)}</span></button>`).join("")}
    </div>
    <div class="kart"><div class="suzgec"><input type="search" id="t-arama" placeholder="Belediye veya hizmet ara" aria-label="Ara"></div>
      <div id="t-liste"></div></div>` : `<div class="kart bos">Bu taramada değişiklik yok.</div>`) +
    (t.hata_sayisi ? `<div class="kart"><h2>Okunamayan sayfalar</h2>
      <ul class="kucuk-yazi">${t.hatalar.map((h) => `<li>${belediye(h.belediye) ? belLink(h.belediye) : kacis(h.belediye)}</li>`).join("")}</ul></div>` : "");
  if (!olaylar.length) return;

  const grup = { eklendi: ["HIZMET_EKLENDI", "BELEDIYE_EKLENDI"], kaldirildi: ["HIZMET_KALDIRILDI", "BELEDIYE_CIKARILDI"], degisti: ["HIZMET_ADI_DEGISTI"] };
  const ciz = () => {
    const q = kucuk($("#t-arama").value.trim());
    $("#t-liste").innerHTML = olayListesi(olaylar.filter((o) => (!taramaDurum.tur || grup[taramaDurum.tur].includes(o.tur)) &&
      (!q || kucuk(`${o.belediye_adi} ${o.il} ${o.baslik ?? ""} ${o.eski ?? ""}`).includes(q))), { gunlu: false, q });
    icerik.querySelectorAll("[data-tf]").forEach((k) => {
      k.classList.toggle("secili", k.dataset.tf === taramaDurum.tur);
      k.setAttribute("aria-pressed", String(k.dataset.tf === taramaDurum.tur));
    });
  };
  icerik.querySelectorAll("[data-tf]").forEach((k) => k.addEventListener("click", () => { taramaDurum.tur = k.dataset.tf; ciz(); }));
  $("#t-arama").addEventListener("input", ciz);
  ciz();
}

/* İlk ziyarette sitenin ne işe yaradığını anlatan, kapatılabilir kart. */
const TANITIM_ANAHTARI = "tanitim-kapali";
function tanitimKarti() {
  try { if (localStorage.getItem(TANITIM_ANAHTARI)) return ""; } catch { /* yok say */ }
  return `<div class="kart tanitim" id="tanitim">
    <p><b>Bu sayfa ne gösterir?</b> Belediyelerin e-Devlet'e eklediği, kaldırdığı ve adını değiştirdiği hizmetler, günde iki taramayla.
      Başka bir belediyede olup sizde olmayanlar için <a href="#/karsilastir">Karşılaştır</a>'ı kullanın.</p>
    <button type="button" class="dugme ikincil kucuk" id="tanitim-kapat">Anladım</button></div>`;
}
function tanitimiKur() {
  $("#tanitim-kapat")?.addEventListener("click", () => {
    try { localStorage.setItem(TANITIM_ANAHTARI, "1"); } catch { /* yok say */ }
    $("#tanitim").remove();
  });
}

function sayfaBos() {
  icerik.innerHTML = sayfaBaslik("Henüz veri yok") + `<div class="kart bos">İlk tarama tamamlandığında bilgiler burada görünecek.</div>`;
}

/* ---------- Siteden tarama başlatma ---------- */
const BEKLEYEN_ANAHTARI = "bekleyen-tarama";
const EN_AZ_ARALIK_DK = 30;     // tarama.yml'deki --en-az-aralik ile aynı
const BEKLEME_SINIRI_DK = 75;   // bu süreden sonra beklemeyi bırak

function durumGoster(sinif, html) {
  $("#tarama-durumu").innerHTML = html ? `<div class="uyari ${sinif}">${html}</div>` : "";
}
function bekleyenOku() {
  try { return JSON.parse(localStorage.getItem(BEKLEYEN_ANAHTARI)); } catch { return null; }
}
function bekleyenYaz(deger) {
  try { deger ? localStorage.setItem(BEKLEYEN_ANAHTARI, JSON.stringify(deger)) : localStorage.removeItem(BEKLEYEN_ANAHTARI); } catch { /* yok say */ }
}
function sonTaramaDk() {
  const t = D.taramalar[0]?.bitis;
  return t ? (Date.now() - new Date(t)) / 60000 : Infinity;
}

async function taramayiBekle(onceki) {
  const dugme = $("#simdi-tara");
  dugme.disabled = true;
  dugme.textContent = "Taranıyor…";
  const bekleyen = bekleyenOku();
  const basla = bekleyen?.zaman ?? Date.now();
  durumGoster("", `<span>Tarama başlatıldı (${new Date(basla).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" })}).
    Tüm belediyelerin taranması yaklaşık 15–25 dakika sürer; bu sayfayı açık bırakabilir veya daha sonra dönebilirsiniz.</span>`);
  while (Date.now() - basla < BEKLEME_SINIRI_DK * 60000) {
    await new Promise((r) => setTimeout(r, 60000));
    const durum = await getir("durum.json", null);
    if (durum?.son_tarama && durum.son_tarama !== onceki) {
      bekleyenYaz(null);
      durumGoster("tamam", `<span>Tarama tamamlandı, yeni veriler hazır.</span>
        <button class="dugme" type="button" onclick="location.reload()">Sayfayı yenile</button>`);
      dugme.textContent = "Şimdi tara";
      return;
    }
  }
  bekleyenYaz(null);
  dugme.disabled = false;
  dugme.textContent = "Şimdi tara";
  durumGoster("hata", `<span>Tarama ${BEKLEME_SINIRI_DK} dakikada tamamlanmadı veya veri değişmedi.
    Ayrıntılar için Taramalar sayfasına ya da GitHub Actions kayıtlarına bakın.</span>`);
}

function taramaButonunuKur(url) {
  const dugme = $("#simdi-tara");
  if (!url) return;
  dugme.hidden = false;
  const onceki = D.durum?.son_tarama ?? null;
  const bekleyen = bekleyenOku();
  if (bekleyen && Date.now() - bekleyen.zaman < BEKLEME_SINIRI_DK * 60000 && bekleyen.onceki === onceki) {
    taramayiBekle(onceki);
  } else {
    bekleyenYaz(null);
  }

  dugme.addEventListener("click", async () => {
    const gecen = sonTaramaDk();
    if (gecen < EN_AZ_ARALIK_DK) {
      durumGoster("", `<span>Son tarama ${Math.round(gecen)} dakika önce yapıldı. Yeni bir tarama için
        ${Math.ceil(EN_AZ_ARALIK_DK - gecen)} dakika daha bekleyin.</span>`);
      return;
    }
    if (!confirm("Tüm belediyeler e-Devlet'ten yeniden taranacak. Bu işlem yaklaşık 15–25 dakika sürer. Başlatılsın mı?")) return;
    dugme.disabled = true;
    try {
      // İçerik türü belirtilmez: tarayıcı ön kontrol (preflight) isteği göndermez.
      const yanit = await fetch(url, { method: "POST", body: JSON.stringify({ kaynak: "site" }) });
      // 409: tarama zaten sürüyor (kendi sunucusundaki servis); onu bekleriz.
      if (!yanit.ok && yanit.status !== 409) throw new Error(`HTTP ${yanit.status}`);
    } catch (e) {
      dugme.disabled = false;
      durumGoster("hata", `<span>Tarama başlatılamadı (${kacis(e.message)}). Biraz sonra tekrar deneyin.</span>`);
      return;
    }
    bekleyenYaz({ zaman: Date.now(), onceki });
    taramayiBekle(onceki);
  });
}

/* ---------- İstatistik: değişiklikler haftanın hangi günü ve saatinde oluyor? ----------
   Değişikliğin tam anı bilinmez; yalnız "önceki tarama – tespit" aralığı bilinir. Her değişiklik bu aralığın
   ORTA NOKTASINA (Türkiye saati) yazılır. Aralık 14 saatten uzunsa (tarama atlanmış) saat dilimi "belirsiz" sayılır.
   Sayım varsayılan olarak belediye bazındadır: bir belediyenin aynı taramada eklediği 6 hizmet tek olaydır.
   Toplu değişiklik: aynı taramada aynı hizmet ≥ TOPLU_ESIK belediyede birden eklenmiş/kaldırılmışsa bu,
   belediyelerin değil e-Devlet'in yaptığı bir değişikliktir (ör. 12.11.2026'da "Borç İşlemleri"ne geçiş). */
const GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"];
const DILIMLER = [["sabah", "Sabah", "08–13"], ["ogle", "Öğleden sonra", "13–18"], ["aksam", "Akşam", "18–24"], ["gece", "Gece", "00–08"]];
const TOPLU_ESIK = 5;
const BELIRSIZ_SAAT = 14;
const istDurum = { tur: "HIZMET_EKLENDI", donem: "", sayim: "belediye", topluHaric: true };

const _trSaat = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Istanbul", weekday: "short", hour: "2-digit", hourCycle: "h23" });
const _GUN_NO = { Mon: 0, Tue: 1, Wed: 2, Thu: 3, Fri: 4, Sat: 5, Sun: 6 };
function trGunSaat(ms) {
  const p = Object.fromEntries(_trSaat.formatToParts(new Date(ms)).map((x) => [x.type, x.value]));
  return { gun: _GUN_NO[p.weekday], saat: +p.hour };
}
const dilimBul = (saat) => (saat >= 8 && saat < 13 ? "sabah" : saat >= 13 && saat < 18 ? "ogle" : saat >= 18 ? "aksam" : "gece");
const mesaiMi = (gun, dilim) => gun < 5 && (dilim === "sabah" || dilim === "ogle");

/* Olayları (tespit, belediye) gruplarına ayırır, toplu olanları işaretler, her gruba gün ve saat dilimi verir. */
function istatistikVerisi(tur, sinir) {
  const hizmetOlayi = D.olaylar.filter((o) => o.tur.startsWith("HIZMET_") && o.anahtar && (!sinir || o.tespit >= sinir));
  const kacBelediye = new Map();
  for (const o of hizmetOlayi) {
    const k = `${o.tespit}|${o.tur}|${o.anahtar}`;
    (kacBelediye.get(k) ?? kacBelediye.set(k, new Set()).get(k)).add(o.belediye);
  }
  const topluAnahtar = new Set([...kacBelediye].filter(([, s]) => s.size >= TOPLU_ESIK).map(([k]) => k));
  const topluGrup = new Set(hizmetOlayi.filter((o) => topluAnahtar.has(`${o.tespit}|${o.tur}|${o.anahtar}`))
    .map((o) => `${o.tespit}|${o.belediye}`));

  const gruplar = new Map();
  for (const o of hizmetOlayi) {
    if (o.tur !== tur) continue;
    const k = `${o.tespit}|${o.belediye}`;
    let g = gruplar.get(k);
    if (!g) {
      const b = Date.parse(o.tespit), a = o.onceki ? Date.parse(o.onceki) : b;
      const { gun, saat } = trGunSaat((a + b) / 2);
      const belirsiz = (b - a) / 36e5 > BELIRSIZ_SAAT;
      gruplar.set(k, (g = { tespit: o.tespit, onceki: o.onceki, belediye: o.belediye, belediye_adi: o.belediye_adi,
        gun, dilim: belirsiz ? "belirsiz" : dilimBul(saat), toplu: topluGrup.has(k), hizmetler: [] }));
    }
    g.hizmetler.push(o.baslik);
  }
  return [...gruplar.values()];
}

/* Dönemde haftanın her gününün kaç kez geçtiği (ilk ve son tarama arası, Türkiye saati). */
const _trTarih = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Istanbul" });
function gunTekrarlari(sinir) {
  const t = D.taramalar.filter((x) => !sinir || x.baslangic >= sinir);
  const say = Array(7).fill(0), gorulen = new Set();
  if (!t.length) return say;
  for (let ms = Date.parse(t.at(-1).baslangic), son = Date.parse(t[0].baslangic); ms <= son; ms += 36e5) {
    const gun = _trTarih.format(ms);
    if (!gorulen.has(gun)) { gorulen.add(gun); say[trGunSaat(ms).gun]++; }
  }
  return say;
}

function sayfaIstatistik() {
  const eklemeMi = istDurum.tur === "HIZMET_EKLENDI";
  const fiil = eklemeMi ? "ekleme" : "kaldırma";
  icerik.innerHTML = sayfaBaslik("İstatistik", "", "Hizmetler haftanın hangi günü ve saatinde ekleniyor ya da kaldırılıyor?") + `
    <div class="suzgec">
      <select id="i-tur" aria-label="Değişiklik türü">${secenekler([["HIZMET_EKLENDI", "Eklenen hizmetler"], ["HIZMET_KALDIRILDI", "Kaldırılan hizmetler"]], istDurum.tur)}</select>
      <select id="i-donem" aria-label="Dönem">${secenekler([["30", "Son 30 gün"], ["90", "Son 3 ay"], ["365", "Son 1 yıl"]], istDurum.donem, "Tüm zamanlar")}</select>
      <select id="i-sayim" aria-label="Sayım">${secenekler([["belediye", "Belediye bazında say"], ["hizmet", "Hizmet bazında say"]], istDurum.sayim)}</select>
      <label class="satir-etiket"><input type="checkbox" id="i-toplu"${istDurum.topluHaric ? " checked" : ""}> e-Devlet'in toplu değişikliklerini çıkar</label>
    </div>
    <div id="ist"></div>`;

  const ciz = () => {
    const sinir = istDurum.donem ? gunOnce(+istDurum.donem) : "";
    const tum = istatistikVerisi(istDurum.tur, sinir);
    const toplu = tum.filter((g) => g.toplu);
    const gruplar = istDurum.topluHaric ? tum.filter((g) => !g.toplu) : tum;
    const agirlik = (g) => (istDurum.sayim === "hizmet" ? g.hizmetler.length : 1);
    const birim = istDurum.sayim === "hizmet" ? "hizmet" : `${fiil} olayı`;
    const kap = $("#ist");

    if (!gruplar.length) {
      kap.innerHTML = `<div class="kart"><p class="bos">Bu dönemde ${eklemeMi ? "eklenen" : "kaldırılan"} hizmet yok.</p></div>`;
      return;
    }
    const gun = Array(7).fill(0), hucre = Array.from({ length: 7 }, () => ({}));
    let toplam = 0, haftaIci = 0, mesai = 0, saatiBilinen = 0;
    for (const g of gruplar) {
      const n = agirlik(g);
      toplam += n; gun[g.gun] += n;
      hucre[g.gun][g.dilim] = (hucre[g.gun][g.dilim] ?? 0) + n;
      if (g.gun < 5) haftaIci += n;
      if (g.dilim !== "belirsiz") { saatiBilinen += n; if (mesaiMi(g.gun, g.dilim)) mesai += n; }
    }
    const yuzde = (a, b) => (b ? Math.round((a / b) * 100) : 0);
    const enCok = Math.max(...gun), zirve = gun.indexOf(enCok);
    const tekrar = gunTekrarlari(sinir);
    const belirsizVar = gruplar.some((g) => g.dilim === "belirsiz");
    const kolonlar = belirsizVar ? [...DILIMLER, ["belirsiz", "Belirsiz", "tarama atlandı"]] : DILIMLER;
    const enCokHucre = Math.max(...hucre.flatMap((h) => Object.values(h)));

    const pHaftaIci = yuzde(haftaIci, toplam), pMesai = yuzde(mesai, saatiBilinen);
    const bulgu = `${eklemeMi ? "Eklemelerin" : "Kaldırmaların"} %${pHaftaIci}'i hafta içi, %${pMesai}'i hafta içi mesai saatinde (08–18) yapılmış.`;
    const azVeri = Math.max(...tekrar) < 8;

    const cubuklar = GUNLER.map((ad, i) => {
      const metin = `${ad}: ${sayi(gun[i])} ${birim} · dönemde ${tekrar[i]} ${ad.toLocaleLowerCase("tr")} günü var`;
      return `<div class="gun-satir${i >= 5 ? " haftasonu" : ""}" title="${metin}">
        <span class="gun-ad">${ad}</span>
        <span class="gun-iz"><span class="gun-cubuk" style="width:${gun[i] ? Math.max(2, (gun[i] / enCok) * 100) : 0}%"></span></span>
        <span class="gun-sayi">${sayi(gun[i])}</span></div>`;
    }).join("");

    const isi = `<table class="isi"><thead><tr><th>Gün</th>${kolonlar.map(([, ad, s]) => `<th class="orta">${ad}<span>${s}</span></th>`).join("")}
      <th class="sag">Toplam</th></tr></thead><tbody>${GUNLER.map((ad, i) => `<tr><th scope="row">${ad}</th>${kolonlar.map(([k, kad]) => {
        const n = hucre[i][k] ?? 0, oran = n ? 0.12 + 0.88 * (n / enCokHucre) : 0;
        return `<td class="orta${oran > 0.55 ? " koyu" : ""}${mesaiMi(i, k) ? " mesai" : ""}" style="--oran:${Math.round(oran * 100)}%"
          title="${ad}, ${kad.toLocaleLowerCase("tr")}: ${sayi(n)} ${birim}">${n ? sayi(n) : ""}</td>`;
      }).join("")}<td class="sag">${sayi(gun[i])}</td></tr>`).join("")}</tbody></table>`;

    const topluListe = toplu.length ? (() => {
      const tarama = new Map();
      for (const g of toplu) {
        const t = tarama.get(g.tespit) ?? tarama.set(g.tespit, { bel: 0, hiz: new Map() }).get(g.tespit);
        t.bel++;
        for (const h of g.hizmetler) t.hiz.set(h, (t.hiz.get(h) ?? 0) + 1);
      }
      return `<div class="kart"><h2>Toplu değişiklikler</h2>
        <p class="soluk">Aynı taramada aynı hizmet en az ${TOPLU_ESIK} belediyede ${eklemeMi ? "eklenmiş" : "kaldırılmış"}. Bunu belediyeler tek tek değil, e-Devlet toplu olarak yapmış olmalı.
        ${istDurum.topluHaric ? "Yukarıdaki sayılara katılmadı." : "Yukarıdaki sayılara katıldı."}</p>
        <ul class="toplu-liste">${[...tarama].map(([t, x]) => `<li><a href="#/tarama/${encodeURIComponent(t)}">${tarih(t, true)} taraması</a>
          · ${sayi(x.bel)} belediye · ${[...x.hiz].sort((a, b) => b[1] - a[1]).map(([h, n]) => `${kacis(h)} (${n})`).join(", ")}</li>`).join("")}</ul></div>`;
    })() : "";

    kap.innerHTML = `<p class="ist-bulgu">${bulgu}</p>
      <div class="ozet" role="group" aria-label="Özet">
        <div class="ozet-hucre"><span class="etiket">${istDurum.sayim === "hizmet" ? (eklemeMi ? "Eklenen hizmet" : "Kaldırılan hizmet") : (eklemeMi ? "Ekleme olayı" : "Kaldırma olayı")}</span><span class="sayi">${sayi(toplam)}</span></div>
        <div class="ozet-hucre"><span class="etiket">Hafta içi</span><span class="sayi">%${pHaftaIci}</span></div>
        <div class="ozet-hucre"><span class="etiket">Hafta içi mesai saatinde</span><span class="sayi">%${pMesai}</span></div>
        <div class="ozet-hucre"><span class="etiket">En yoğun gün</span><span class="sayi">${GUNLER[zirve]}</span></div>
      </div>
      <div class="kart"><h2>Haftanın günlerine göre</h2>${cubuklar}</div>
      <div class="kart"><h2>Gün ve saat dilimine göre</h2>
        <p class="soluk">Çerçeveli hücreler hafta içi mesai saatleridir. Renk yoğunlaştıkça ${fiil} sayısı artar.</p>
        <div class="tablo-kap">${isi}</div></div>
      ${topluListe}
      <div class="kart yontem"><h2>Nasıl hesaplanıyor?</h2><ul>
        <li>Bir değişikliğin tam ne zaman yapıldığı bilinmez. Yalnızca iki tarama arasında yapıldığı bilinir. Bu yüzden her değişiklik iki taramanın <b>tam ortasındaki</b> saate (Türkiye saati) yazılır.
          Örneğin akşam 19:30 ile sabah 07:30 taramaları arasında görülen bir değişiklik "gece" sayılır.</li>
        <li>İki tarama arası ${BELIRSIZ_SAAT} saatten uzunsa (bir tarama atlanmışsa) saat dilimi <b>belirsiz</b> sayılır. Bu kayıtlar mesai oranına katılmaz.</li>
        <li><b>Belediye bazında</b> sayımda bir belediyenin aynı taramada ${eklemeMi ? "eklediği" : "kaldırdığı"} birden çok hizmet tek olay sayılır.</li>
        <li>Belediye ilk kez listeye girdiğinde gelen hizmetler sayılmaz. Bunlar "Belediye eklendi" olayıdır.</li>
        ${azVeri ? `<li><b>Veri henüz az.</b> Bu dönemde her gün en fazla ${Math.max(...tekrar)} kez geçti. Günler arasındaki küçük farklar tesadüf olabilir.</li>` : ""}
      </ul></div>`;
  };

  for (const [id, alan] of [["i-tur", "tur"], ["i-donem", "donem"], ["i-sayim", "sayim"]]) {
    $("#" + id).addEventListener("input", (e) => { istDurum[alan] = e.target.value; ciz(); });
  }
  $("#i-toplu").addEventListener("change", (e) => { istDurum.topluHaric = e.target.checked; ciz(); });
  ciz();
}

/* ---------- Yönlendirme ---------- */
function yonlendir() {
  const [yol, sorgu = ""] = location.hash.replace(/^#\/?/, "").split("?");
  const [sayfa, ...parca] = yol.split("/");
  const deger = decodeURIComponent(parca.join("/"));
  document.querySelectorAll("#menu a").forEach((a) => {
    const aktif = a.dataset.sayfa === sayfa || (sayfa === "belediye" && a.dataset.sayfa === "belediyeler") || (sayfa === "hizmet" && a.dataset.sayfa === "hizmetler")
      || (sayfa === "tarama" && a.dataset.sayfa === "taramalar");
    a.classList.toggle("aktif", aktif);
    aktif ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
  });

  if (!D.durum?.belediyeler || !Object.keys(D.durum.belediyeler).length) return sayfaBos();
  const sayfalar = {
    "": sayfaAna, belediyeler: sayfaBelediyeler, belediye: () => sayfaBelediye(deger),
    hizmetler: sayfaHizmetler, hizmet: () => sayfaHizmet(deger),
    karsilastir: () => sayfaKarsilastir(new URLSearchParams(sorgu)), taramalar: sayfaTaramalar,
    tarama: () => sayfaTarama(deger), istatistik: sayfaIstatistik,
  };
  (sayfalar[sayfa] ?? sayfaAna)();
  window.scrollTo(0, 0);
}

/* Açık / koyu tema düğmesi (seçim tarayıcıda hatırlanır; seçilmezse sistem ayarı izlenir). */
(function temaDugmesi() {
  const d = $("#tema");
  const koyuMu = () => document.documentElement.dataset.tema
    ? document.documentElement.dataset.tema === "koyu" : matchMedia("(prefers-color-scheme: dark)").matches;
  const yaz = () => {
    const koyu = koyuMu();
    d.querySelector(".ay").toggleAttribute("hidden", koyu);
    d.querySelector(".gunes").toggleAttribute("hidden", !koyu);
    d.title = d.ariaLabel = koyu ? "Açık temaya geç" : "Koyu temaya geç";
  };
  d.addEventListener("click", () => {
    const yeni = koyuMu() ? "acik" : "koyu";
    // Tema değişirken renk geçişleri aynı anda oynamasın (bulanık geçişi önler).
    const dur = document.createElement("style");
    dur.textContent = "*,*::before,*::after{transition:none!important}";
    document.head.append(dur);
    document.documentElement.dataset.tema = yeni;
    getComputedStyle(document.body).color;
    requestAnimationFrame(() => requestAnimationFrame(() => dur.remove()));
    try { localStorage.setItem("tema", yeni); } catch { /* yok say */ }
    yaz();
  });
  yaz();
})();

/* Telefonda/tablette menü: tam ekran açılır; bir sayfa seçilince ya da Esc ile kapanır. */
(function mobilMenu() {
  const yan = $("#yan"), d = $("#menu-dugme");
  const ayarla = (acik) => {
    yan.classList.toggle("acik", acik);
    d.setAttribute("aria-expanded", String(acik));
    d.querySelector("span").textContent = acik ? "Kapat" : "Menü";
    document.body.style.overflow = acik ? "hidden" : "";
  };
  d.addEventListener("click", () => ayarla(!yan.classList.contains("acik")));
  addEventListener("hashchange", () => ayarla(false));
  addEventListener("keydown", (e) => { if (e.key === "Escape" && yan.classList.contains("acik")) { ayarla(false); d.focus(); } });
})();

/* "/" tuşu sayfadaki arama kutusuna gider. */
addEventListener("keydown", (e) => {
  if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.closest("input, select, textarea, [contenteditable]")) return;
  const kutu = icerik.querySelector("input[type=search], input[type=text]");
  if (kutu) { e.preventDefault(); kutu.focus(); kutu.select?.(); }
});

/* Uzun sayfalarda "Başa dön" düğmesi */
(function basaDon() {
  const d = $("#basa-don");
  addEventListener("scroll", () => { d.hidden = scrollY < 600; }, { passive: true });
  d.addEventListener("click", () => { scrollTo({ top: 0, behavior: "smooth" }); icerik.focus({ preventScroll: true }); });
})();

(async function baslat() {
  icerik.innerHTML = `<div class="iskelet" role="status"><span class="gorunmez">Veriler yükleniyor</span>
    <div class="iskelet-baslik"></div><div class="iskelet-serit"></div><div class="iskelet-liste"></div></div>`;
  let ayarlar;
  [D.durum, D.olaylar, D.taramalar, ayarlar] = await Promise.all([
    getir("durum.json", null, false), getir("olaylar.json", []), getir("taramalar.json", []),
    fetch("ayarlar.json", { cache: "no-store" }).then((y) => (y.ok ? y.json() : {})).catch(() => ({})),
  ]);
  if (D.durum?.belediyeler) {
    katalogOlustur();
    D.belediyeSayisi = Object.keys(D.durum.belediyeler).length;
    // İlk tarama = en eski 'ilk görülme' zamanı (o taramada görülen her şey başlangıç durumudur).
    D.ilkTarama = Object.values(D.durum.belediyeler).reduce((m, b) => (b.ilk_goruldu < m ? b.ilk_goruldu : m), D.durum.son_tarama);
    const st = $("#son-tarama"), saat = (Date.now() - new Date(D.durum.son_tarama)) / 36e5;
    st.innerHTML = `<span class="taze${saat > 14 ? " eski" : ""}" aria-hidden="true"></span>Son tarama <b>${goreli(D.durum.son_tarama)}</b>`;
    st.title = `${tarih(D.durum.son_tarama, true)}${saat > 14 ? " — beklenenden eski; Taramalar sayfasına bakın" : ""}`;
  } else if (D.durum === false) {
    icerik.innerHTML = `<div class="kart bos"><h2>Veriler yüklenemedi</h2>
      <p>Tarama sonuçları sunucudan alınamadı. İnternet bağlantınızı kontrol edip tekrar deneyin.</p>
      <button type="button" class="dugme" onclick="location.reload()">Tekrar dene</button></div>`;
    taramaButonunuKur(ayarlar?.tetikleme_url);
    return;
  }
  window.addEventListener("hashchange", yonlendir);
  yonlendir();
  taramaButonunuKur(ayarlar?.tetikleme_url);
})();
