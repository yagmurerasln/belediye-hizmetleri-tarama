/* Belediye Hizmetleri Tarama — statik arayüz (derleme adımı yok). */
"use strict";

const TURLER = { buyuksehir: "Büyükşehir", il: "İl", ilce: "İlçe", belde: "Belde" };
const OLAY_ADLARI = {
  HIZMET_EKLENDI: "Hizmet eklendi",
  HIZMET_KALDIRILDI: "Hizmet kaldırıldı",
  HIZMET_ADI_DEGISTI: "Adı değişti",
  BELEDIYE_EKLENDI: "Belediye eklendi",
  BELEDIYE_CIKARILDI: "Belediye çıkarıldı",
};
const OLAYLAR = { ...OLAY_ADLARI }; // seçili kaynağa göre güncellenir (kaynakUygula)

/* Veri kaynakları. e-Devlet: turkiye.gov.tr'deki belediye hizmetleri. e-Belediye: belediyelerin kendi portalları.
   İki kaynakta belediyeler aynı kısa adla (slug) tutulur; seçim değişince tüm sayfalar o kaynağın verisiyle çizilir. */
const KAYNAKLAR = {
  edevlet: {
    ad: "e-Devlet", dizin: "veri/", markaAlt: "e-Devlet değişiklik takibi", tazelikSaat: 14,
    aciklama: "turkiye.gov.tr'deki belediye hizmetleri",
    acDugme: "e-Devlet'te aç",
    not: `Veriler <a href="https://www.turkiye.gov.tr/belediyeler" target="_blank" rel="noopener">turkiye.gov.tr</a> sayfalarından okunur. Resmî site değildir.`,
    alt: `İl ve ilçe belediyelerinin e-Devlet hizmetleri günde iki kez taranır. Kaynak: <a href="https://www.turkiye.gov.tr/belediyeler" target="_blank" rel="noopener">turkiye.gov.tr</a>.`,
    tanitim: "Belediyelerin e-Devlet'e eklediği, kaldırdığı ve adını değiştirdiği hizmetler, günde iki taramayla.",
    topluKim: "e-Devlet", olayAdlari: {},
  },
  ebelediye: {
    ad: "e-Belediye", dizin: "veri/ebelediye/", markaAlt: "e-Belediye değişiklik takibi", tazelikSaat: 30,
    aciklama: "Belediyelerin kendi e-Belediye portallarındaki hizmetler",
    acDugme: "e-Belediye portalını aç",
    not: "Veriler belediyelerin kendi e-Belediye portallarından okunur. Portal yazılımları farklı olduğundan hizmet adları belediyeden belediyeye değişebilir. Resmî site değildir.",
    alt: "Belediyelerin e-Belediye portalları günde bir kez taranır. Portal adresi e-Devlet'teki yönlendirmeden, belediyenin sitesinden ya da alan adından bulunur.",
    tanitim: "Belediyelerin kendi e-Belediye portallarına eklediği, kaldırdığı ve adını değiştirdiği hizmetler, günde bir taramayla.",
    topluKim: "portal yazılımı", olayAdlari: { BELEDIYE_EKLENDI: "Portal eklendi" },
  },
};
const KAYNAK_ANAHTARI = "veri-kaynagi";
let KAYNAK = "edevlet";
const K = () => KAYNAKLAR[KAYNAK];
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

const D = { durum: null, olaylar: [], taramalar: [], okunamayanlar: [], katalog: new Map(), belediyeSayisi: 0, ilkTarama: null };
const ONBELLEK = {}; // kaynak -> yüklenmiş veri (geçişte yeniden indirilmesin)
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
    slug, ad: b.ad, il: b.il, tur: TURLER[b.tur] ?? b.tur, sayi: hizmetSayisi(b),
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
// e-Belediye hizmetinin portaldaki ekranı (yalnız http/https adresler).
const portalAdresi = (url) => (KAYNAK === "ebelediye" && /^https?:\/\//i.test(url ?? "") ? url : "");
function portalLink(url, metin) {
  return `<a href="${kacis(url)}" target="_blank" rel="noopener">${metin} ${ikon("dis")}<span class="gorunmez"> (portalda, yeni sekmede açılır)</span></a>`;
}
// Belediye sayfasındaki hizmet: e-Belediye'de adı portaldaki ekranı açar, yanındaki bağlantı bu hizmeti sunan
// belediyeleri gösterir. e-Devlet'te (ya da adres yoksa) sitedeki hizmet sayfasına gider.
function belediyeHizLink(h, q = "") {
  const url = portalAdresi(h.url);
  if (!url) return hizLink(h.anahtar, h.baslik, q);
  return `${portalLink(url, vurgula(h.baslik, q))} <a class="soluk kucuk-yazi" href="#/hizmet/${encodeURIComponent(h.anahtar)}" title="Bu hizmeti sunan belediyeler">diğer belediyeler</a>`;
}
function iller() {
  return [...new Set(Object.values(D.durum.belediyeler).map((b) => b.il))].sort(trSirala.compare);
}
function secenekler(liste, secili, bos) {
  return (bos === undefined ? "" : `<option value="">${kacis(bos)}</option>`) + liste.map(([d, e]) =>
    `<option value="${kacis(d)}"${d === secili ? " selected" : ""}>${kacis(e)}</option>`).join("");
}

/* Ayrı renkle gösterilen hizmet grupları. Anahtar: e-Devlet adından üretilen hizmet anahtarı.
   veriden: grup, tarayıcının hizmete yazdığı "grup" alanından gelir (e-Devlet'teki ayrı başlıklar). Bu başlıkların
   altındaki hizmetler e-Devlet'in "N e-hizmet" sayısına şöyle girer: Kimlik Doğrulama tek tek, Kuruma Ait hiç (hizmetSayisi). */
const HIZMET_GRUPLARI = {
  kimlik: {
    ad: "Kimlik Doğrulama Hizmetleri",
    excelRenk: "FFE4DFEC",
    veriden: true,
    anahtarlar: [],
  },
  kurum: {
    ad: "Kuruma Ait İnternet Sitesi Üzerinden Sunulan Hizmetler (e-Devlet'in hizmet sayısına girmez)",
    excelRenk: "FFE2EFDA",
    veriden: true,
    anahtarlar: [],
  },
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
const hizmetGrubu = (anahtar) => Object.keys(HIZMET_GRUPLARI).find((g) => HIZMET_GRUPLARI[g].anahtarlar.includes(anahtar))
  ?? D.katalog?.get(anahtar)?.grup ?? "";
/* Yalnız e-Devlet'teki ayrı başlıktan gelen grup (kimlik, kurum). Belediye, hizmet ve karşılaştırma listeleri bunu kullanır;
   su/tahsilat gibi elle tanımlı gruplar yalnız "Tüm belediyelerle" karşılaştırmasında renklendirilir. */
const baslikGrubu = (anahtar) => D.katalog?.get(anahtar)?.grup ?? "";
/* gruplar: açıklamada gösterilecek gruplar (varsayılan: hepsi). */
const grupAciklamasi = (gruplar = Object.keys(HIZMET_GRUPLARI)) => gruplar.length ? `<p class="grup-aciklama">${gruplar.map((g) =>
  `<span><span class="grup-isaret ${g}" aria-hidden="true"></span>${kacis(HIZMET_GRUPLARI[g].ad)}</span>`).join("")}</p>` : "";
/* Hizmet türü süzgeci (e-Devlet başlığına göre): normal, Kimlik Doğrulama, Kuruma Ait. Seçim sayfalar arasında korunur.
   g: baslikGrubu değeri ("", "kimlik", "kurum"). */
const GRUP_SUZGECI = [["normal", "Normal hizmetler"], ["kimlik", "Kimlik Doğrulama"], ["kurum", "Kuruma Ait"]];
let grupFiltre = "";
const grupUyar = (g) => !grupFiltre || (grupFiltre === "normal" ? !g : g === grupFiltre);
/* gruplar: listedeki satırların baslikGrubu değerleri. Listede ayrı başlıklı hizmet yoksa (ör. e-Belediye) süzgeç gösterilmez. */
function grupSecici(id, gruplar) {
  if (!gruplar.some((g) => g === "kimlik" || g === "kurum")) { if (grupFiltre) grupFiltre = ""; return ""; }
  const say = (d) => gruplar.filter((g) => (d === "normal" ? !g : g === d)).length;
  return `<select id="${id}" aria-label="Hizmet türü">${secenekler(GRUP_SUZGECI.map(([d, e]) => [d, `${e} (${say(d)})`]),
    grupFiltre, `Tüm hizmetler (${gruplar.length})`)}</select>`;
}
const grupSinifi = (g) => (g ? ` grup-${g}" title="${kacis(HIZMET_GRUPLARI[g].ad)}` : "");
/* Belediyenin e-Devlet'teki "N e-hizmet" sayısı: 'Kimlik Doğrulama' hizmetleri tek tek sayılır, 'Kuruma Ait İnternet
   Sitesi' hizmetleri sayılmaz (e-Devlet il sayfalarıyla doğrulandı). Grup bilgisi olmayan (e-Belediye) veride kayıt sayısıdır. */
function hizmetSayisi(b) {
  return Object.values(b.hizmetler).filter((h) => h.grup !== "kurum").length;
}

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
/* Excel indirir. ekSecenekler (hepsi isteğe bağlı):
   sayfaAdi: ilk sayfanın adı; satirGruplari: ilk sayfanın veri satırlarının (başlık hariç) HIZMET_GRUPLARI anahtarı, boşsa renksiz;
   baglantilar: ilk sayfada {hucre: "B2", hedef: "'Detay'!A5"} biçiminde dosya içi bağlantılar;
   ekSayfalar: [{ad, satirlar}] ilk sayfadan sonra eklenecek sayfalar. */
function excelIndir(dosyaAdi, satirlar, { sayfaAdi = "Sayfa1", satirGruplari = [], baglantilar = [], ekSayfalar = [] } = {}) {
  const gruplar = Object.keys(HIZMET_GRUPLARI), G = gruplar.length;
  const x = (d) => String(d).replace(/[<>&"]/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;" }[c]))
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "");
  const ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"';
  const rns = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"';
  // Hücre biçimleri: 0 varsayılan, 1 başlık, sonra (bağlantı yok / var) × (grup yok / grup 1..G).
  const bicim = (bag, g) => 2 + (bag ? G + 1 : 0) + (g + 1);
  const sayfalar = [{ ad: sayfaAdi, satirlar, satirGruplari, baglantilar },
    ...ekSayfalar.map((s) => ({ satirGruplari: [], baglantilar: [], ...s }))].map((s) => ({ ...s, ad: s.ad.slice(0, 31) }));
  const sutunSayisi = (s) => Math.max(...s.satirlar.map((r) => r.length));
  const sayfaXml = (s) => {
    const genislik = Array.from({ length: sutunSayisi(s) }, (_, j) =>
      Math.min(60, Math.max(8, ...s.satirlar.map((r) => String(r[j] ?? "").length + 2))));
    const bagli = new Map(s.baglantilar.map((b) => [b.hucre, b.hedef]));
    const veri = s.satirlar.map((satir, i) => `<row r="${i + 1}">` + satir.map((h, j) => {
      const r = `${sutunAdi(j)}${i + 1}`;
      const g = i > 0 ? gruplar.indexOf(s.satirGruplari[i - 1] ?? "") : -1;
      const n = i === 0 ? 1 : bicim(bagli.has(r), g);
      const stil = n === 2 ? "" : ` s="${n}"`;
      if (typeof h === "number" && isFinite(h)) return `<c r="${r}"${stil}><v>${h}</v></c>`;
      return `<c r="${r}" t="inlineStr"${stil}><is><t xml:space="preserve">${x(h ?? "")}</t></is></c>`;
    }).join("") + `</row>`).join("");
    const son = `${sutunAdi(sutunSayisi(s) - 1)}${s.satirlar.length}`;
    const linkler = bagli.size
      ? `<hyperlinks>${[...bagli].map(([hucre, hedef]) => `<hyperlink ref="${hucre}" location="${x(hedef)}" display="Belediyeleri göster"/>`).join("")}</hyperlinks>` : "";
    return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet ${ns} ${rns}><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${genislik.map((g, j) => `<col min="${j + 1}" max="${j + 1}" width="${g}" customWidth="1"/>`).join("")}</cols><sheetData>${veri}</sheetData><autoFilter ref="A1:${son}"/>${linkler}</worksheet>`;
  };
  const iliski = (id, tur, hedef) => `<Relationship Id="${id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/${tur}" Target="${hedef}"/>`;
  const dolgular = [`<fill><patternFill patternType="none"/></fill>`, `<fill><patternFill patternType="gray125"/></fill>`,
    `<fill><patternFill patternType="solid"><fgColor rgb="FF1B2A47"/></patternFill></fill>`,
    ...gruplar.map((g) => `<fill><patternFill patternType="solid"><fgColor rgb="${HIZMET_GRUPLARI[g].excelRenk}"/></patternFill></fill>`)];
  const xf = (font, fill) => `<xf numFmtId="0" fontId="${font}" fillId="${fill}" borderId="0" xfId="0"${font ? ' applyFont="1"' : ""}${fill ? ' applyFill="1"' : ""}/>`;
  const bicimler = [xf(0, 0), xf(1, 2)];
  for (const bag of [0, 1]) for (let g = -1; g < G; g++) bicimler.push(xf(bag ? 2 : 0, g < 0 ? 0 : 3 + g));
  const dosyalar = {
    "[Content_Types].xml": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>${sayfalar.map((_, k) => `<Override PartName="/xl/worksheets/sheet${k + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join("")}<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>`,
    "_rels/.rels": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">${iliski("rId1", "officeDocument", "xl/workbook.xml")}</Relationships>`,
    "xl/workbook.xml": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook ${ns} ${rns}><sheets>${sayfalar.map((s, k) => `<sheet name="${x(s.ad)}" sheetId="${k + 1}" r:id="rId${k + 1}"/>`).join("")}</sheets><definedNames>${sayfalar.map((s, k) => `<definedName name="_xlnm._FilterDatabase" localSheetId="${k}" hidden="1">'${x(s.ad)}'!$A$1:$${sutunAdi(sutunSayisi(s) - 1)}$${s.satirlar.length}</definedName>`).join("")}</definedNames></workbook>`,
    "xl/_rels/workbook.xml.rels": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">${sayfalar.map((_, k) => iliski(`rId${k + 1}`, "worksheet", `worksheets/sheet${k + 1}.xml`)).join("")}${iliski(`rId${sayfalar.length + 1}`, "styles", "styles.xml")}</Relationships>`,
    "xl/styles.xml": `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet ${ns}><fonts count="3"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font><font><u/><sz val="11"/><color rgb="FF0563C1"/><name val="Calibri"/></font></fonts><fills count="${dolgular.length}">${dolgular.join("")}</fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="${bicimler.length}">${bicimler.join("")}</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`,
  };
  sayfalar.forEach((s, k) => { dosyalar[`xl/worksheets/sheet${k + 1}.xml`] = sayfaXml(s); });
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
async function getir(yol, varsayilan, agHatasi = varsayilan) {
  try {
    const y = await fetch(`${yol}?v=${Date.now()}`, { cache: "no-store" });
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
      (e.gruplar ??= new Set()).add(h.grup ?? "");
      e.basliklar.set(h.baslik, (e.basliklar.get(h.baslik) || 0) + 1);
      if (h.ilk_goruldu < e.ilk) e.ilk = h.ilk_goruldu;
    }
  }
  for (const e of k.values()) {
    e.baslik = [...e.basliklar.entries()].sort((a, b) => b[1] - a[1])[0][0];
    e.sayi = e.belediyeler.length;
    // Ortak listelerde (hizmetler, karşılaştırma) yalnız her belediyede aynı başlık altındaysa renklendirilir.
    e.grup = e.gruplar.size === 1 ? [...e.gruplar][0] : "";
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
    // Kimlik Doğrulama / Kuruma Ait başlıkları altındaki hizmetlerin değişiklikleri de ayrı renkte gösterilir.
    const grup = o.tur.startsWith("HIZMET_")
      ? o.grup ?? D.durum.belediyeler[o.belediye]?.hizmetler?.[o.anahtar]?.grup ?? "" : "";
    const ipucu = o.onceki ? `Değişiklik ${tarih(o.onceki, true)} ile ${tarih(o.tespit, true)} arasında oldu` : tarih(o.tespit, true);
    return `<li class="${grupSinifi(grup)}"><span><span class="rozet ${o.tur}">${OLAYLAR[o.tur] ?? o.tur}</span></span>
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
      <a class="ozet-hucre" href="#/belediyeler"><span class="etiket">${KAYNAK === "ebelediye" ? "Portalı okunan belediye" : "İzlenen belediye"}</span><span class="sayi">${sayi(D.belediyeSayisi)}</span></a>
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

const belDurum = { arama: "", il: "", tur: "", yazilim: "" };

function sayfaBelediyeler() {
  const sonDegisim = new Map();
  for (const o of D.olaylar) if (!sonDegisim.has(o.belediye)) sonDegisim.set(o.belediye, o.tespit);
  const tum = Object.entries(D.durum.belediyeler).map(([slug, b]) => ({
    slug, ad: b.ad, il: b.il, tur: TURLER[b.tur] ?? b.tur, turKod: b.tur,
    sayi: hizmetSayisi(b), son: sonDegisim.get(slug) ?? "", yazilim: b.saglayici ?? "",
  }));
  const eb = KAYNAK === "ebelediye";
  const yazilimlar = [...new Set(tum.map((b) => b.yazilim).filter(Boolean))].sort(trSirala.compare);
  if (!eb) belDurum.yazilim = "";

  icerik.innerHTML = sayfaBaslik("Belediyeler", KISAYOL) + `
    <div class="kart">
      <div class="suzgec">
        <input type="search" id="f-arama" placeholder="Belediye ara" value="${kacis(belDurum.arama)}" aria-label="Belediye ara">
        <select id="f-il" aria-label="İl">${secenekler(iller().map((i) => [i, i]), belDurum.il, "Tüm iller")}</select>
        <select id="f-tur" aria-label="Tür">${secenekler(Object.entries(TURLER), belDurum.tur, "Tüm türler")}</select>
        ${eb && yazilimlar.length ? `<select id="f-yazilim" aria-label="Portal yazılımı" title="Portal yazılımı (sayfadaki firma adından tahmin edilir)">${
          secenekler([...yazilimlar.map((y) => [y, y]), ["-", "Bilinmeyen"]], belDurum.yazilim, "Tüm yazılımlar")}</select>` : ""}
      </div>
      <div class="sonuc-satiri" id="bel-sonuc"></div>
      <div class="tablo-kap"><table id="tablo">
        <thead><tr><th data-sirala="ad">Belediye</th><th data-sirala="il">İl</th><th data-sirala="tur">Tür</th>
        ${eb ? `<th data-sirala="yazilim">Yazılım</th>` : ""}
        <th data-sirala="sayi" class="sag">Hizmet</th><th data-sirala="son" class="sag">Son değişiklik</th></tr></thead>
        <tbody></tbody></table></div>
    </div>${eb ? okunamayanKarti() : ""}`;

  const suz = () => {
    const q = kucuk(belDurum.arama.trim());
    return tum.filter((b) => (!belDurum.il || b.il === belDurum.il) && (!belDurum.tur || b.turKod === belDurum.tur) && (!q || kucuk(b.ad).includes(q))
      && (!belDurum.yazilim || (belDurum.yazilim === "-" ? !b.yazilim : b.yazilim === belDurum.yazilim)));
  };
  const q = () => kucuk(belDurum.arama.trim());
  const guncelle = siralanabilir($("#tablo"), suz(), (b) => `<tr>
      <td>${belLink(b.slug, b.ad, q())}</td><td>${kacis(b.il)}</td><td>${kacis(b.tur)}</td>
      ${eb ? `<td class="soluk">${kacis(b.yazilim || "—")}</td>` : ""}<td class="sag">${b.sayi}</td><td class="sag soluk">${b.son ? tarih(b.son) : "—"}</td></tr>`, ["sayi", -1], 50);
  const sonuc = () => sonucSatiri($("#bel-sonuc"), suz().length, "belediye", belDurum.arama || belDurum.il || belDurum.tur || belDurum.yazilim, () => {
    Object.assign(belDurum, { arama: "", il: "", tur: "", yazilim: "" });
    $("#f-arama").value = ""; $("#f-il").value = ""; $("#f-tur").value = "";
    if ($("#f-yazilim")) $("#f-yazilim").value = "";
    guncelle(suz()); sonuc();
  });
  for (const [id, alan] of [["f-arama", "arama"], ["f-il", "il"], ["f-tur", "tur"], ["f-yazilim", "yazilim"]]) {
    $("#" + id)?.addEventListener("input", (e) => { belDurum[alan] = e.target.value; guncelle(suz()); sonuc(); });
  }
  sonuc();
  if (eb) okunamayanlariKur();
}

/* ---------- e-Belediye'ye özgü bölümler ---------- */
const KAYNAK_YOLU = { elle: "elle girilen adres", onceki: "önceki taramada bulunan adres",
  "e-devlet": "e-Devlet'teki e-Belediye yönlendirmesi", "web-sitesi": "belediyenin internet sitesindeki link", tahmin: "alan adı tahmini",
  sertifika: "sertifika kayıtlarındaki alt alan adı" };

/* Belediye sayfasında portal adresi, yazılımı ve adresin nasıl bulunduğu (yalnız e-Belediye). */
function portalBilgisi(b) {
  if (KAYNAK !== "ebelediye") return "";
  const host = (() => { try { return new URL(b.url).host; } catch { return b.url; } })();
  return `<p class="portal-bilgi"><span>Portal: <b>${kacis(host)}</b></span>
    ${b.saglayici ? `<span title="Sayfadaki firma adından tahmin edilir">Yazılım: <b>${kacis(b.saglayici)}</b></span>` : ""}
    ${b.kaynak ? `<span>Bulunma yolu: ${kacis(KAYNAK_YOLU[b.kaynak] ?? b.kaynak)}</span>` : ""}
    ${b.son_hata ? `<span class="rozet gri" title="Son başarısız deneme: ${tarih(b.son_hata, true)}">son taramada okunamadı; önceki liste gösteriliyor</span>` : ""}</p>`;
}

/* Seçili kaynakta olmayan belediye: e-Belediye'de portalı bulunamamış/okunamamış olabilir. */
function belediyeYok(slug) {
  const o = D.okunamayanlar.find((x) => x.belediye === slug);
  const diger = KAYNAK === "edevlet" ? "ebelediye" : "edevlet";
  icerik.innerHTML = `<div class="ekmek"><a href="#/belediyeler">Belediyeler</a></div>` + (o
    ? sayfaBaslik(`${kacis(o.ad)} <span class="soluk baslik-ek">${kacis(o.il)}</span>`) + `<div class="kart">
        <h2>e-Belediye hizmetleri okunamadı</h2>
        <p>${kacis(o.neden ?? "")}${o.portal ? ` · Portal: <a href="${kacis(o.portal)}" target="_blank" rel="noopener">${kacis(o.portal)}</a>` : ""}</p>
        <p class="soluk kucuk-yazi">Portal adresi biliniyorsa <code>tarayici/ebelediye_adresleri.json</code> dosyasına eklenebilir.</p>
        <button type="button" class="dugme ikincil" data-kaynak-gec="edevlet">e-Devlet hizmetlerini gör</button></div>`
    : `<div class="kart bos"><p>Bu belediye ${K().ad} verilerinde yok.</p>
        <button type="button" class="dugme ikincil" data-kaynak-gec="${diger}">${KAYNAKLAR[diger].ad} verilerine bak</button></div>`);
}

const okuDurum = { arama: "", neden: "" };
function okunamayanKarti() {
  const n = D.okunamayanlar.length;
  if (!n) return "";
  const portalsiz = D.okunamayanlar.filter((o) => !o.portal).length;
  return `<details class="kart" id="okunamayan-karti"><summary><b>Hizmetleri okunamayan ${sayi(n)} belediye</b>
      <span class="soluk"> · ${sayi(portalsiz)} belediyenin portalı bulunamadı, ${sayi(n - portalsiz)} portalın hizmet listesi okunamadı</span></summary>
    <div class="suzgec" style="margin-top:12px">
      <input type="search" id="o-arama" placeholder="Belediye ara" aria-label="Okunamayan belediyelerde ara">
      <select id="o-neden" aria-label="Durum">${secenekler([["portalsiz", "Portalı bulunamayanlar"], ["okunamayan", "Portalı olup okunamayanlar"]], okuDurum.neden, "Tümü")}</select>
    </div>
    <div class="tablo-kap"><table id="o-tablo"><thead><tr><th data-sirala="ad">Belediye</th><th data-sirala="il">İl</th>
      <th data-sirala="portal">Portal</th><th data-sirala="neden">Neden</th></tr></thead><tbody></tbody></table></div></details>`;
}
function okunamayanlariKur() {
  if (!$("#o-tablo")) return;
  const suz = () => {
    const q = kucuk(okuDurum.arama.trim());
    return D.okunamayanlar.filter((o) => (!q || kucuk(`${o.ad} ${o.il}`).includes(q)) &&
      (!okuDurum.neden || (okuDurum.neden === "portalsiz" ? !o.portal : !!o.portal))).map((o) => ({ ...o, portal: o.portal ?? "" }));
  };
  const guncelle = siralanabilir($("#o-tablo"), suz(), (o) => `<tr><td>${kacis(o.ad)}</td><td>${kacis(o.il)}</td>
    <td class="kirp">${o.portal ? `<a href="${kacis(o.portal)}" target="_blank" rel="noopener">${kacis(o.portal.replace(/^https?:\/\//, ""))}</a>` : "—"}</td>
    <td class="soluk kucuk-yazi">${kacis(o.neden ?? "")}</td></tr>`, ["il", 1], 50);
  $("#o-arama").addEventListener("input", (e) => { okuDurum.arama = e.target.value; guncelle(suz()); });
  $("#o-neden").addEventListener("input", (e) => { okuDurum.neden = e.target.value; guncelle(suz()); });
}

function sayfaBelediye(slug) {
  const b = belediye(slug);
  if (!b) { belediyeYok(slug); return; }
  const hizmetler = Object.entries(b.hizmetler).map(([anahtar, h]) => ({
    anahtar, baslik: h.baslik, url: h.url, yeni: h.ilk_goruldu > D.ilkTarama, ilk: h.ilk_goruldu, grup: h.grup ?? "",
  }));
  const hSayi = hizmetSayisi(b);
  const varOlanGruplar = Object.keys(HIZMET_GRUPLARI).filter((g) => hizmetler.some((h) => h.grup === g));
  const sayiAciklama = hSayi !== hizmetler.length
    ? ` title="${hizmetler.length} kayıt; Kuruma Ait İnternet Sitesi hizmetleri e-Devlet'in hizmet sayısına girmez"` : "";
  const olaylar = D.olaylar.filter((o) => o.belediye === slug);
  const ayniTur = Object.values(D.durum.belediyeler).filter((x) => x.tur === b.tur);
  const eksik = [...D.katalog.values()].filter((k) => !(k.anahtar in b.hizmetler))
    .map((k) => ({ ...k, turSayi: ayniTur.filter((x) => k.anahtar in x.hizmetler).length }))
    .sort((x, y) => y.turSayi - x.turSayi || y.sayi - x.sayi).slice(0, 15);

  const diger = KAYNAK === "edevlet" ? "ebelediye" : "edevlet";
  icerik.innerHTML = `<div class="ekmek"><a href="#/belediyeler">Belediyeler</a> › ${kacis(b.il)}</div>` +
    sayfaBaslik(`${kacis(b.ad)} <span class="soluk baslik-ek"${sayiAciklama}>${kacis(b.il)} · ${hSayi} hizmet</span>`,
      `<div class="suzgec"><a class="dugme ikincil" href="${kacis(b.url)}" target="_blank" rel="noopener">${K().acDugme} ${ikon("dis")}<span class="gorunmez"> (yeni sekmede açılır)</span></a>
       <button type="button" class="dugme ikincil" data-kaynak-gec="${diger}">${KAYNAKLAR[diger].ad} hizmetleri</button>
       <a class="dugme kirmizi" href="#/karsilastir?ana=${encodeURIComponent(slug)}">Karşılaştır</a></div>`) + portalBilgisi(b) + `
    <div class="izgara">
      <div class="kart"><h2>Hizmetler <span class="soluk baslik-ek"${sayiAciklama}>(${hSayi})</span></h2>
        ${grupAciklamasi(varOlanGruplar)}
        ${hizmetler.length > 8 || varOlanGruplar.length ? `<div class="suzgec">${hizmetler.length > 8 ? `<input type="search" id="h-arama" placeholder="Bu belediyenin hizmetlerinde ara" aria-label="Hizmetlerde ara">` : ""}
          ${grupSecici("h-grup", hizmetler.map((h) => h.grup))}</div>` : ""}
        <ul class="duz-liste" id="h-liste"></ul>
      </div>
      <div>
        ${olaylar.length ? `<div class="kart"><h2>Değişiklikler</h2>${olayListesi(olaylar, { belediyeGoster: false })}</div>` : ""}
        <div class="kart"><h2>Bu belediyede olmayanlar</h2>
          <p class="soluk kucuk-yazi" style="margin-top:0">Aynı türdeki belediyelerde en sık görülen, burada bulunmayan hizmetler.</p>
          <div class="tablo-kap"><table><thead><tr><th>Hizmet</th><th class="sag" title="Aynı türdeki (${TURLER[b.tur] ?? ""}) belediyelerden kaçında var">${TURLER[b.tur] ?? ""} belediyelerinde</th></tr></thead><tbody>
          ${eksik.map((k) => `<tr class="${grupSinifi(k.grup)}"><td>${hizLink(k.anahtar, k.baslik)}</td><td class="sag">${k.turSayi}</td></tr>`).join("")
            || `<tr><td colspan="2" class="bos">Yok</td></tr>`}
          </tbody></table></div>
        </div>
      </div>
    </div>`;
  // Gruplu hizmetler e-Devlet'teki gibi ayrı başlıklarının altında, listenin sonunda.
  const grupSirasi = (h) => (h.grup ? Object.keys(HIZMET_GRUPLARI).indexOf(h.grup) + 1 : 0);
  const sirali = hizmetler.sort((x, y) => grupSirasi(x) - grupSirasi(y) || trSirala.compare(x.baslik, y.baslik));
  const hCiz = () => {
    const q = kucuk(($("#h-arama")?.value ?? "").trim());
    const s = sirali.filter((h) => grupUyar(h.grup) && (!q || kucuk(h.baslik).includes(q)));
    $("#h-liste").innerHTML = s.map((h) => `<li class="${grupSinifi(h.grup)}">${belediyeHizLink(h, q)}${h.yeni
      ? ` <span class="rozet HIZMET_EKLENDI" title="İlk görülme: ${tarih(h.ilk, true)}">yeni</span>` : ""}</li>`).join("")
      || `<li class="soluk">Eşleşen hizmet yok.</li>`;
  };
  $("#h-arama")?.addEventListener("input", hCiz);
  $("#h-grup")?.addEventListener("change", (e) => { grupFiltre = e.target.value; hCiz(); });
  hCiz();
}

const hizDurum = { arama: "", nadir: false };

function sayfaHizmetler() {
  const tum = [...D.katalog.values()].map((k) => ({ anahtar: k.anahtar, baslik: k.baslik, sayi: k.sayi, grup: baslikGrubu(k.anahtar) }));
  const varOlanGruplar = Object.keys(HIZMET_GRUPLARI).filter((g) => tum.some((h) => h.grup === g));
  icerik.innerHTML = sayfaBaslik("Hizmetler", `<div class="suzgec">${KISAYOL}<button class="dugme ikincil" id="excel">${ikon("indir")} Excel'e aktar</button></div>`) + `
    <div class="kart">
      <div class="suzgec">
        <input type="search" id="f-arama" placeholder="Hizmet ara" value="${kacis(hizDurum.arama)}" aria-label="Hizmet ara">
        ${grupSecici("f-grup", tum.map((h) => h.grup))}
        <label title="En fazla 5 belediyede bulunan, özgün hizmetler"><input type="checkbox" id="f-nadir"${hizDurum.nadir ? " checked" : ""}> Yalnız az belediyede olanlar (≤ 5)</label>
      </div>
      <div class="sonuc-satiri" id="hiz-sonuc"></div>
      ${grupAciklamasi(varOlanGruplar)}
      <div class="tablo-kap"><table id="tablo"><thead><tr><th data-sirala="baslik">Hizmet</th>
        <th data-sirala="sayi" class="sag">Kaç belediyede</th></tr></thead><tbody></tbody></table></div>
    </div>`;
  const suz = () => {
    const q = kucuk(hizDurum.arama.trim());
    return tum.filter((h) => (!hizDurum.nadir || h.sayi <= 5) && grupUyar(h.grup) && (!q || kucuk(h.baslik).includes(q)));
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (h) => `<tr class="${grupSinifi(h.grup)}"><td>${hizLink(h.anahtar, h.baslik, kucuk(hizDurum.arama.trim()))}</td>
      <td class="sag">${h.sayi}</td></tr>`, ["sayi", -1], 50);
  const sonuc = () => sonucSatiri($("#hiz-sonuc"), suz().length, "hizmet", hizDurum.arama || hizDurum.nadir || grupFiltre, () => {
    Object.assign(hizDurum, { arama: "", nadir: false }); grupFiltre = "";
    $("#f-arama").value = ""; $("#f-nadir").checked = false; if ($("#f-grup")) $("#f-grup").value = "";
    guncelle(suz()); sonuc();
  });
  $("#f-arama").addEventListener("input", (e) => { hizDurum.arama = e.target.value; guncelle(suz()); sonuc(); });
  $("#f-nadir").addEventListener("change", (e) => { hizDurum.nadir = e.target.checked; guncelle(suz()); sonuc(); });
  $("#f-grup")?.addEventListener("change", (e) => { grupFiltre = e.target.value; guncelle(suz()); sonuc(); });
  sonuc();
  $("#excel").addEventListener("click", () => {
    const s = suz();
    excelIndir(`hizmetler-${KAYNAK}.xlsx`, [["Hizmet", "Belediye sayısı"], ...s.map((h) => [h.baslik, h.sayi])],
      { satirGruplari: s.map((h) => h.grup) });
  });
}

function sayfaHizmet(anahtar) {
  const k = D.katalog.get(anahtar);
  const olaylar = D.olaylar.filter((o) => o.anahtar === anahtar);
  if (!k && !olaylar.length) { icerik.innerHTML = `<p class="bos">Hizmet bulunamadı.</p>`; return; }
  const sahip = (k?.belediyeler ?? []).map((slug) => {
    const b = belediye(slug);
    return { slug, ad: b.ad, il: b.il, tur: TURLER[b.tur] ?? b.tur, url: portalAdresi(b.hizmetler[anahtar]?.url) };
  });
  const portalSutunu = sahip.some((b) => b.url);
  const baslik = k?.baslik ?? olaylar[0].baslik;
  icerik.innerHTML = `<div class="ekmek"><a href="#/hizmetler">Hizmetler</a></div>` +
    sayfaBaslik(`${kacis(baslik)} <span class="soluk baslik-ek">${sahip.length} belediyede</span>`) + `
    <div class="izgara">
      <div class="kart"><h2>Sunan belediyeler</h2>
        <div class="tablo-kap"><table id="tablo"><thead><tr><th data-sirala="ad">Belediye</th><th data-sirala="il">İl</th>
          <th data-sirala="tur">Tür</th>${portalSutunu ? "<th>Portalda</th>" : ""}</tr></thead><tbody></tbody></table></div></div>
      ${olaylar.length ? `<div class="kart"><h2>Değişiklikler</h2>${olayListesi(olaylar)}</div>` : ""}
    </div>`;
  siralanabilir($("#tablo"), sahip, (b) => `<tr><td>${belLink(b.slug, b.ad)}</td><td>${kacis(b.il)}</td><td>${kacis(b.tur)}</td>${portalSutunu
    ? `<td>${b.url ? portalLink(b.url, "Aç") : ""}</td>` : ""}</tr>`, ["ad", 1]);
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
    return { anahtar, baslik: k?.baslik ?? anahtar, varlik, adet: varlik.filter(Boolean).length, sayi: k?.sayi ?? 0,
      grup: baslikGrubu(anahtar) };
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
        ${grupSecici("k-grup", satirlar.map((s) => s.grup))}
        <input type="search" id="k-arama" placeholder="Hizmet ara" aria-label="Hizmet ara">
        <button class="dugme ikincil" id="excel">${ikon("indir")} Excel'e aktar</button>
      </div>
      ${grupAciklamasi(Object.keys(HIZMET_GRUPLARI).filter((g) => satirlar.some((s) => s.grup === g)))}
      <div class="tablo-kap matris-kap"><table class="matris" id="tablo"><thead><tr>
        <th data-sirala="baslik" class="sabit">Hizmet</th>
        ${bels.map((b, i) => `<th class="bel orta${i === 0 ? " ana-sutun" : ""}">${i === 0 ? ikon("yildiz", "dolu") + " " : ""}${belLink(sirali[i], b.ad)}</th>`).join("")}
        <th data-sirala="sayi" class="sag" title="Türkiye'deki tüm belediyeler içinde">Türkiye'de</th>
      </tr></thead><tbody></tbody></table></div>
    </div>`;

  siralanabilir($("#ozet-tablo"), bels.map((b, i) => {
    const h = Object.keys(b.hizmetler);
    return { slug: sirali[i], ad: b.ad, sayi: hizmetSayisi(b), anadaYok: i === 0 ? -1 : h.filter((k) => !(k in anaH)).length };
  }), (o) => `<tr class="${o.slug === ana ? "ana-satir" : ""}"><td>${o.slug === ana ? ikon("yildiz", "dolu") + " " : ""}${belLink(o.slug, o.ad)}</td>
      <td class="sag">${o.sayi}</td><td class="sag">${o.anadaYok < 0 ? "—" : o.anadaYok}</td></tr>`, ["sayi", -1]);

  const suz = () => {
    const q = kucuk(($("#k-arama")?.value ?? "").trim());
    return satirlar.filter((s) => grupUyar(s.grup) && (!q || kucuk(s.baslik).includes(q)) && filtreler[karFiltre][1](s));
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (s) => `<tr class="${s.varlik[0] ? "" : "eksik"}">
      <td class="sabit${grupSinifi(s.grup)}">${hizLink(s.anahtar, s.baslik)}</td>
      ${s.varlik.map((v, i) => `<td class="${v ? "var" : "yok"}${i === 0 ? " ana-sutun" : ""}" >${v ? ikon("onay") + '<span class="gorunmez">var</span>' : '<span class="tire" aria-hidden="true"></span><span class="gorunmez">yok</span>'}</td>`).join("")}
      <td class="sag soluk">${s.sayi}</td></tr>`, ["sayi", -1]);
  icerik.querySelectorAll("input[name=kf]").forEach((r) => r.addEventListener("change", () => { karFiltre = r.value; guncelle(suz()); }));
  $("#k-arama").addEventListener("input", () => guncelle(suz()));
  $("#k-grup")?.addEventListener("change", (e) => { grupFiltre = e.target.value; guncelle(suz()); });
  $("#excel").addEventListener("click", () => excelIndir(`karsilastirma-${KAYNAK}-${ana}.xlsx`, [
    ["Hizmet", ...bels.map((b, i) => (i === 0 ? `${b.ad} (ana)` : b.ad)), "Türkiye'de belediye sayısı"],
    ...suz().map((s) => [s.baslik, ...s.varlik.map((v) => (v ? "Var" : "Yok")), s.sayi]),
  ], { satirGruplari: suz().map((s) => s.grup) }));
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
        oran: Math.round((sahip.length / kume.size) * 1000) / 10, ilde, turkiye: k.sayi, grup: hizmetGrubu(k.anahtar),
        baslikGrup: baslikGrubu(k.anahtar) });
    }
    return { kumeBoyu: kume.size, satirlar };
  };

  let veri = hesapla();
  $("#sonuc").innerHTML = `
    <div class="kart">
      <div class="suzgec">
        <div class="secenekler" role="radiogroup" aria-label="Hangi belediyelerle">
          ${Object.entries(kapsamlar).map(([d, [e]]) => `<label><input type="radio" name="tk" value="${d}"${tumDurum.kapsam === d ? " checked" : ""}>${kacis(e)}</label>`).join("")}
        </div>
        <select id="t-enaz" class="kucuk-secim" aria-label="En az kaç belediyede">
          ${EN_AZ.map((n) => `<option value="${n}"${tumDurum.enAz === n ? " selected" : ""}>${n === 1 ? "En az 1 belediyede" : `En az ${n} belediyede`}</option>`).join("")}
        </select>
        ${grupSecici("t-grup", veri.satirlar.map((s) => s.baslikGrup))}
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

  const suz = () => {
    const q = kucuk(tumDurum.arama.trim());
    return veri.satirlar.filter((s) => s.sayi >= tumDurum.enAz && grupUyar(s.baslikGrup) && (!q || kucuk(s.baslik).includes(q)));
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (s) => `<tr${s.grup ? ` class="grup-${s.grup}" title="${kacis(HIZMET_GRUPLARI[s.grup].ad)}"` : ""}>
      <td>${hizLink(s.anahtar, s.baslik, kucuk(tumDurum.arama.trim()))}</td>
      <td class="sag">${sayi(s.sayi)}</td>
      <td class="sag soluk">%${s.oran.toLocaleString("tr-TR")}</td>
      <td class="sag">${s.ilde || '<span class="soluk">—</span>'}</td></tr>`, ["sayi", -1], 50);
  const sonuc = () => {
    const adet = suz().length;
    const filtreVar = tumDurum.arama || tumDurum.enAz > 1 || tumDurum.kapsam !== "tumu" || grupFiltre;
    $("#t-sonuc").innerHTML = `<span>${sayi(veri.kumeBoyu)} belediyeyle karşılaştırıldı: <b>${kacis(anaB.ad)}</b>'nde olmayan
      <b>${sayi(adet)}</b> hizmet</span>${filtreVar ? `<button type="button" class="bag-dugme">Filtreleri temizle</button>` : ""}`;
    $("#t-sonuc button")?.addEventListener("click", () => {
      Object.assign(tumDurum, { kapsam: "tumu", enAz: 1, arama: "" }); grupFiltre = "";
      tumBelediyelerleKarsilastir(ana);
    });
  };
  const yenile = () => { guncelle(suz()); sonuc(); };
  $("#sonuc").querySelectorAll("input[name=tk]").forEach((r) => r.addEventListener("change", () => {
    tumDurum.kapsam = r.value; veri = hesapla();
    $("#t-grup")?.replaceWith(...new DOMParser().parseFromString(grupSecici("t-grup", veri.satirlar.map((s) => s.baslikGrup)), "text/html").body.childNodes);
    $("#t-grup")?.addEventListener("change", (e) => { grupFiltre = e.target.value; yenile(); });
    yenile();
  }));
  $("#t-enaz").addEventListener("change", (e) => { tumDurum.enAz = +e.target.value; yenile(); });
  $("#t-arama").addEventListener("input", (e) => { tumDurum.arama = e.target.value; yenile(); });
  $("#t-grup")?.addEventListener("change", (e) => { grupFiltre = e.target.value; yenile(); });
  sonuc();
  $("#excel").addEventListener("click", () => {
    const sirali = suz().sort((a, b) => b.sayi - a.sayi);
    // "Detay" sayfası: her hizmeti sunan belediyeler. Ana sayfadaki sayı, o hizmetin Detay'daki ilk satırına bağlanır.
    const detay = [["Hizmet", "Belediye", "İl", "Tür"]], baglantilar = [];
    const tr = (a, b) => a.localeCompare(b, "tr");
    sirali.forEach((s, i) => {
      baglantilar.push({ hucre: `B${i + 2}`, hedef: `'Detay'!A${detay.length + 1}` });
      const bels = s.sahip.map(belediye).sort((a, b) => tr(a.il, b.il) || tr(a.ad, b.ad));
      for (const b of bels) detay.push([s.baslik, b.ad, b.il, TURLER[b.tur] ?? b.tur]);
    });
    excelIndir(`eksik-hizmetler-${ana}.xlsx`, [
      [`${anaB.ad}'nde olmayan hizmet`, `Sunan belediye (${kapsamlar[tumDurum.kapsam][0]})`, "Oran (%)", `${anaB.il} ilinde`, "Türkiye'de belediye sayısı", "Not"],
      ...sirali.map((s) => [s.baslik, s.sayi, s.oran, s.ilde, s.turkiye, s.grup ? HIZMET_GRUPLARI[s.grup].ad : ""]),
    ], { satirGruplari: sirali.map((s) => s.grup), baglantilar, ekSayfalar: [{ ad: "Detay", satirlar: detay }] });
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
    <p><b>Bu sayfa ne gösterir?</b> ${K().tanitim} Üstteki <b>e-Devlet / e-Belediye</b> düğmesiyle kaynağı değiştirebilirsiniz.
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
  icerik.innerHTML = sayfaBaslik("Henüz veri yok") + (KAYNAK === "ebelediye"
    ? `<div class="kart bos"><p>e-Belediye taraması henüz yapılmadı. İlk tarama tamamlandığında belediyelerin e-Belediye portallarındaki
        hizmetler burada görünecek.</p><p class="soluk kucuk-yazi">GitHub'da <b>Actions → e-Belediye taraması → Run workflow</b> ile başlatılabilir.</p>
        <button type="button" class="dugme ikincil" data-kaynak-gec="edevlet">e-Devlet verilerine dön</button></div>`
    : `<div class="kart bos">İlk tarama tamamlandığında bilgiler burada görünecek.</div>`);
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
  const t = ONBELLEK.edevlet?.taramalar?.[0]?.bitis;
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
    const durum = await getir("veri/durum.json", null);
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
  dugme.hidden = KAYNAK !== "edevlet";
  // Düğme e-Devlet taramasını başlatır; e-Belediye seçiliyken de e-Devlet'in son taramasına bakılır.
  const onceki = ONBELLEK.edevlet?.durum?.son_tarama ?? null;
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
      <label class="satir-etiket"><input type="checkbox" id="i-toplu"${istDurum.topluHaric ? " checked" : ""}> ${KAYNAK === "ebelediye" ? "Toplu değişiklikleri (yazılım güncellemeleri) çıkar" : "e-Devlet'in toplu değişikliklerini çıkar"}</label>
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
        <p class="soluk">Aynı taramada aynı hizmet en az ${TOPLU_ESIK} belediyede ${eklemeMi ? "eklenmiş" : "kaldırılmış"}. Bunu belediyeler tek tek değil, ${K().topluKim} toplu olarak yapmış olmalı.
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

/* ---------- Veri kaynağı (e-Devlet / e-Belediye) ---------- */
async function veriYukle(kaynak) {
  if (ONBELLEK[kaynak]) return ONBELLEK[kaynak];
  const d = KAYNAKLAR[kaynak].dizin;
  const [durum, olaylar, taramalar, okunamayanlar] = await Promise.all([
    getir(`${d}durum.json`, null, false), getir(`${d}olaylar.json`, []), getir(`${d}taramalar.json`, []),
    kaynak === "ebelediye" ? getir(`${d}okunamayanlar.json`, []) : [],
  ]);
  const v = { durum, olaylar, taramalar, okunamayanlar };
  if (durum !== false) ONBELLEK[kaynak] = v; // bağlantı hatası önbelleğe alınmaz, sonra yeniden denenir
  return v;
}

/* Yüklenen veriyi D'ye yerleştirir; kaynağa bağlı metinleri ve düğmeleri günceller. */
function kaynakUygula(v) {
  Object.assign(D, { durum: v.durum, olaylar: v.olaylar, taramalar: v.taramalar, okunamayanlar: v.okunamayanlar,
    katalog: new Map(), belediyeSayisi: 0, ilkTarama: null });
  Object.assign(OLAYLAR, OLAY_ADLARI, K().olayAdlari);
  document.querySelectorAll("[data-kaynak]").forEach((d) => d.setAttribute("aria-pressed", String(d.dataset.kaynak === KAYNAK)));
  $("#kaynak-aciklama").textContent = K().aciklama;
  $("#marka-alt").textContent = K().markaAlt;
  $("#kaynak-notu").innerHTML = K().not;
  $("#alt-metin").innerHTML = K().alt;
  document.title = `Belediye Hizmetleri Tarama · ${K().ad}`;
  const st = $("#son-tarama");
  st.innerHTML = ""; st.title = "";
  if (D.durum?.belediyeler) {
    katalogOlustur();
    D.belediyeSayisi = Object.keys(D.durum.belediyeler).length;
    // İlk tarama = en eski 'ilk görülme' zamanı (o taramada görülen her şey başlangıç durumudur).
    D.ilkTarama = Object.values(D.durum.belediyeler).reduce((m, b) => (b.ilk_goruldu < m ? b.ilk_goruldu : m), D.durum.son_tarama);
    const saat = (Date.now() - new Date(D.durum.son_tarama)) / 36e5, eski = saat > K().tazelikSaat;
    st.innerHTML = `<span class="taze${eski ? " eski" : ""}" aria-hidden="true"></span>${kacis(K().ad)} son tarama <b>${goreli(D.durum.son_tarama)}</b>`;
    st.title = `${tarih(D.durum.son_tarama, true)}${eski ? " — beklenenden eski; Taramalar sayfasına bakın" : ""}`;
  }
  // "Şimdi tara" yalnız e-Devlet taramasını başlatır.
  const tara = $("#simdi-tara");
  tara.hidden = !tara.dataset.url || KAYNAK !== "edevlet";
}

function veriYuklenemedi() {
  icerik.innerHTML = `<div class="kart bos"><h2>Veriler yüklenemedi</h2>
    <p>Tarama sonuçları sunucudan alınamadı. İnternet bağlantınızı kontrol edip tekrar deneyin.</p>
    <button type="button" class="dugme" onclick="location.reload()">Tekrar dene</button></div>`;
}

async function kaynakDegistir(kaynak) {
  if (!KAYNAKLAR[kaynak]) return;
  KAYNAK = kaynak;
  try { localStorage.setItem(KAYNAK_ANAHTARI, kaynak); } catch { /* yok say */ }
  // Adres çubuğunda ?kaynak=ebelediye: bağlantı paylaşılınca aynı kaynak açılır.
  const u = new URL(location.href);
  kaynak === "edevlet" ? u.searchParams.delete("kaynak") : u.searchParams.set("kaynak", kaynak);
  history.replaceState(null, "", u);
  if (!ONBELLEK[kaynak]) icerik.innerHTML = `<p class="bilgi">Yükleniyor…</p>`;
  const v = await veriYukle(kaynak);
  if (kaynak !== KAYNAK) return; // bu sırada başka kaynak seçildi
  kaynakUygula(v);
  if (D.durum === false) { veriYuklenemedi(); return; }
  // Seçimin kaynaktan bağımsız filtreleri korunur; belediye listesine bağlı sayfa numaraları sıfırlanır.
  anaDurum.sayfa = 1; tarDurum.sayfa = 1;
  yonlendir();
}

document.querySelectorAll("[data-kaynak]").forEach((d) => d.addEventListener("click", () => {
  if (d.dataset.kaynak !== KAYNAK) kaynakDegistir(d.dataset.kaynak);
}));
// Sayfaların içindeki "e-Devlet hizmetleri / e-Belediye hizmetleri" düğmeleri.
icerik.addEventListener("click", (e) => {
  const d = e.target.closest("[data-kaynak-gec]");
  if (d) kaynakDegistir(d.dataset.kaynakGec);
});

(async function baslat() {
  icerik.innerHTML = `<div class="iskelet" role="status"><span class="gorunmez">Veriler yükleniyor</span>
    <div class="iskelet-baslik"></div><div class="iskelet-serit"></div><div class="iskelet-liste"></div></div>`;
  let secilen = new URLSearchParams(location.search).get("kaynak");
  if (!secilen) { try { secilen = localStorage.getItem(KAYNAK_ANAHTARI); } catch { /* yok say */ } }
  KAYNAK = KAYNAKLAR[secilen] ? secilen : "edevlet";
  const [v, ayarlar] = await Promise.all([veriYukle(KAYNAK),
    fetch("ayarlar.json", { cache: "no-store" }).then((y) => (y.ok ? y.json() : {})).catch(() => ({}))]);
  if (ayarlar?.tetikleme_url) $("#simdi-tara").dataset.url = ayarlar.tetikleme_url;
  kaynakUygula(v);
  if (ayarlar?.tetikleme_url && KAYNAK !== "edevlet") await veriYukle("edevlet"); // "Şimdi tara" e-Devlet verisine bakar
  taramaButonunuKur(ayarlar?.tetikleme_url);
  if (D.durum === false) { veriYuklenemedi(); return; }
  window.addEventListener("hashchange", yonlendir);
  yonlendir();
})();
