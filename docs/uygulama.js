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
const yuzde = (n) => `%${Math.round(n * 100)}`;

function tarih(iso, saatli = false) {
  if (!iso) return "—";
  const t = new Date(iso);
  return saatli
    ? t.toLocaleString("tr-TR", { day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" })
    : t.toLocaleDateString("tr-TR", { day: "2-digit", month: "2-digit", year: "numeric" });
}
function aralik(onceki, tespit) {
  if (!onceki) return `${tarih(tespit)} (ilk görülme)`;
  const a = tarih(onceki), b = tarih(tespit);
  return a === b ? a : `${a} – ${b} arası`;
}
function gunOnce(gun) { return new Date(Date.now() - gun * 864e5).toISOString(); }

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
function belLink(slug, ad) {
  return `<a href="#/belediye/${encodeURIComponent(slug)}">${kacis(ad ?? belediye(slug)?.ad ?? slug)}</a>`;
}
function hizLink(anahtar, baslik) {
  return `<a href="#/hizmet/${encodeURIComponent(anahtar)}">${kacis(baslik ?? D.katalog.get(anahtar)?.baslik ?? anahtar)}</a>`;
}
function iller() {
  return [...new Set(Object.values(D.durum.belediyeler).map((b) => b.il))].sort(trSirala.compare);
}
function secenekler(liste, secili, bos) {
  return `<option value="">${kacis(bos)}</option>` + liste.map(([d, e]) =>
    `<option value="${kacis(d)}"${d === secili ? " selected" : ""}>${kacis(e)}</option>`).join("");
}
function cubuk(oran) { return `<div class="cubuk" title="${yuzde(oran)}"><span style="width:${(oran * 100).toFixed(1)}%"></span></div>`; }

function csvIndir(dosyaAdi, satirlar) {
  // Türkçe Excel ';' ayırıcı ve UTF-8 BOM bekler.
  const metin = "﻿" + satirlar.map((s) => s.map((h) => {
    const d = String(h ?? "");
    return /[";\n]/.test(d) ? `"${d.replace(/"/g, '""')}"` : d;
  }).join(";")).join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([metin], { type: "text/csv;charset=utf-8" }));
  a.download = dosyaAdi;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

/* Tablo başlığına tıklayınca sıralama */
function siralanabilir(tablo, veri, satirCiz, varsayilan) {
  let [alan, yon] = varsayilan;
  const govde = tablo.querySelector("tbody");
  const ciz = () => {
    const s = [...veri].sort((a, b) => {
      const x = a[alan], y = b[alan];
      const k = typeof x === "number" ? x - y : trSirala.compare(String(x ?? ""), String(y ?? ""));
      return yon * k;
    });
    govde.innerHTML = s.map(satirCiz).join("") || `<tr><td colspan="20" class="bos">Sonuç yok</td></tr>`;
    tablo.querySelectorAll("th[data-sirala]").forEach((th) => {
      th.setAttribute("aria-sort", th.dataset.sirala === alan ? (yon > 0 ? "ascending" : "descending") : "none");
      th.textContent = th.textContent.replace(/ [▲▼]$/, "") + (th.dataset.sirala === alan ? (yon > 0 ? " ▲" : " ▼") : "");
    });
  };
  tablo.querySelectorAll("th[data-sirala]").forEach((th) => th.addEventListener("click", () => {
    if (alan === th.dataset.sirala) yon = -yon; else { alan = th.dataset.sirala; yon = th.classList.contains("sag") ? -1 : 1; }
    ciz();
  }));
  ciz();
  return (yeniVeri) => { veri = yeniVeri; ciz(); };
}

/* ---------- Veri ---------- */
async function getir(ad, varsayilan) {
  try {
    const y = await fetch(`veri/${ad}?v=${Date.now()}`, { cache: "no-store" });
    return y.ok ? await y.json() : varsayilan;
  } catch { return varsayilan; }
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
function sayfaBaslik(baslik, alt = "", sag = "") {
  return `<div class="sayfa-baslik"><div><h1>${baslik}</h1>${alt ? `<p class="alt-baslik">${alt}</p>` : ""}</div>${sag}</div>`;
}

function olayListesi(olaylar, { belediyeGoster = true } = {}) {
  if (!olaylar.length) return `<p class="bos">Bu ölçütlere uyan değişiklik yok.</p>`;
  return `<ul class="olaylar">` + olaylar.map((o) => {
    let ne;
    if (o.tur.startsWith("BELEDIYE")) ne = `${belLink(o.belediye, o.belediye_adi)} <span class="soluk kucuk-yazi">(${sayi(o.hizmet_sayisi ?? 0)} hizmet)</span>`;
    else if (o.tur === "HIZMET_ADI_DEGISTI") ne = `<span class="soluk">${kacis(o.eski)}</span> → ${hizLink(o.anahtar, o.yeni)}`;
    else ne = hizLink(o.anahtar, o.baslik);
    const kim = belediyeGoster && !o.tur.startsWith("BELEDIYE")
      ? `<div class="kim">${belLink(o.belediye, o.belediye_adi)} · ${kacis(o.il)}</div>` : `<div class="kim">${kacis(o.il)}</div>`;
    return `<li><span><span class="rozet ${o.tur}">${OLAYLAR[o.tur] ?? o.tur}</span></span>
      <div><div class="ne">${ne}</div>${kim}</div>
      <a class="zaman" href="#/tarama/${encodeURIComponent(o.tespit)}" title="Bu değişikliği bulan taramayı aç (${tarih(o.tespit, true)})">${aralik(o.onceki, o.tespit)}</a></li>`;
  }).join("") + `</ul>`;
}

const anaDurum = { arama: "", il: "", tur: "", btur: "", gun: "30", limit: 200 };

function sayfaAna() {
  const otuz = gunOnce(30);
  const son30 = D.olaylar.filter((o) => o.tespit >= otuz);
  const say = (t) => son30.filter((o) => o.tur === t).length;
  const toplamHizmet = Object.values(D.durum.belediyeler).reduce((t, b) => t + Object.keys(b.hizmetler).length, 0);

  const bilgi = !D.olaylar.length
    ? `<div class="uyari">Henüz değişiklik tespit edilmedi. İlk tarama <b>${tarih(D.ilkTarama, true)}</b> tarihinde yapıldı ve
       başlangıç durumu olarak kaydedildi; bundan sonraki taramalarda eklenen ve kaldırılan hizmetler burada listelenecek.</div>` : "";

  icerik.innerHTML = sayfaBaslik("Son Değişiklikler",
      "Belediyelerin e-Devlet hizmetlerinde tespit edilen eklemeler ve çıkarmalar") + bilgi + `
    <div class="ozet">
      <a class="kart tik" href="#/belediyeler" title="Belediyeler listesini aç"><div class="sayi">${sayi(D.belediyeSayisi)}</div><div class="etiket">İzlenen belediye →</div></a>
      <a class="kart tik" href="#/belediyeler" title="Belediyeleri hizmet sayısına göre gör"><div class="sayi">${sayi(toplamHizmet)}</div><div class="etiket">Toplam hizmet kaydı →</div></a>
      <a class="kart tik" href="#/hizmetler" title="Hizmet çeşitlerini ve yaygınlıklarını gör"><div class="sayi">${sayi(D.katalog.size)}</div><div class="etiket">Farklı hizmet çeşidi →</div></a>
      <button type="button" class="kart tik yesil" data-filtre="HIZMET_EKLENDI" title="Listeyi son 30 günde eklenen hizmetlere süz">
        <div class="sayi">${sayi(say("HIZMET_EKLENDI"))}</div><div class="etiket">Son 30 günde eklenen</div></button>
      <button type="button" class="kart tik kirmizi" data-filtre="HIZMET_KALDIRILDI" title="Listeyi son 30 günde kaldırılan hizmetlere süz">
        <div class="sayi">${sayi(say("HIZMET_KALDIRILDI"))}</div><div class="etiket">Son 30 günde kaldırılan</div></button>
    </div>
    <div class="kart" id="liste-karti">
      <div class="suzgec">
        <input type="search" id="f-arama" placeholder="Belediye veya hizmet ara…" value="${kacis(anaDurum.arama)}" aria-label="Ara">
        <select id="f-il" aria-label="İl">${secenekler(iller().map((i) => [i, i]), anaDurum.il, "Tüm iller")}</select>
        <select id="f-btur" aria-label="Belediye türü">${secenekler(Object.entries(TURLER).filter(([k]) => k !== "belde"), anaDurum.btur, "Tüm türler")}</select>
        <select id="f-tur" aria-label="Değişiklik türü">${secenekler(Object.entries(OLAYLAR), anaDurum.tur, "Tüm değişiklikler")}</select>
        <select id="f-gun" aria-label="Dönem">${secenekler([["7", "Son 7 gün"], ["30", "Son 30 gün"], ["90", "Son 90 gün"], ["365", "Son 1 yıl"]], anaDurum.gun, "Tüm zamanlar")}</select>
      </div>
      <div id="liste"></div>
    </div>`;

  const ciz = () => {
    const q = kucuk(anaDurum.arama.trim());
    const sinir = anaDurum.gun ? gunOnce(+anaDurum.gun) : "";
    const s = D.olaylar.filter((o) =>
      (!anaDurum.il || o.il === anaDurum.il) &&
      (!anaDurum.tur || o.tur === anaDurum.tur) &&
      (!anaDurum.btur || belediye(o.belediye)?.tur === anaDurum.btur) &&
      (!sinir || o.tespit >= sinir) &&
      (!q || kucuk(`${o.belediye_adi} ${o.baslik ?? ""} ${o.eski ?? ""}`).includes(q)));
    $("#liste").innerHTML = `<p class="soluk kucuk-yazi">${sayi(s.length)} değişiklik</p>` + olayListesi(s.slice(0, anaDurum.limit)) +
      (s.length > anaDurum.limit ? `<p class="orta"><button class="dugme ikincil" id="daha">Daha fazla göster</button></p>` : "");
    $("#daha")?.addEventListener("click", () => { anaDurum.limit += 200; ciz(); });
    icerik.querySelectorAll("[data-filtre]").forEach((k) => {
      const secili = anaDurum.tur === k.dataset.filtre && anaDurum.gun === "30";
      k.classList.toggle("secili", secili);
      k.setAttribute("aria-pressed", String(secili));
    });
  };
  for (const [id, alan] of [["f-arama", "arama"], ["f-il", "il"], ["f-tur", "tur"], ["f-btur", "btur"], ["f-gun", "gun"]]) {
    $("#" + id).addEventListener("input", (e) => { anaDurum[alan] = e.target.value; anaDurum.limit = 200; ciz(); });
  }
  icerik.querySelectorAll("[data-filtre]").forEach((k) => k.addEventListener("click", () => {
    const kapat = anaDurum.tur === k.dataset.filtre && anaDurum.gun === "30";
    anaDurum.tur = kapat ? "" : k.dataset.filtre;
    anaDurum.gun = "30";
    anaDurum.limit = 200;
    $("#f-tur").value = anaDurum.tur;
    $("#f-gun").value = anaDurum.gun;
    ciz();
    if (!kapat) $("#liste-karti").scrollIntoView({ behavior: "smooth", block: "start" });
  }));
  ciz();
}

const belDurum = { arama: "", il: "", tur: "" };

function sayfaBelediyeler() {
  const sonDegisim = new Map();
  for (const o of D.olaylar) if (!sonDegisim.has(o.belediye)) sonDegisim.set(o.belediye, o.tespit);
  const enCok = Math.max(1, ...Object.values(D.durum.belediyeler).map((b) => Object.keys(b.hizmetler).length));
  const tum = Object.entries(D.durum.belediyeler).map(([slug, b]) => ({
    slug, ad: b.ad, il: b.il, tur: TURLER[b.tur] ?? b.tur, turKod: b.tur,
    sayi: Object.keys(b.hizmetler).length, son: sonDegisim.get(slug) ?? "",
  }));
  const secili = new Set(secim());

  icerik.innerHTML = sayfaBaslik("Belediyeler", "e-Devlet'te hizmeti bulunan il ve ilçe belediyeleri",
      `<button class="dugme kirmizi" id="karsilastir-git">Seçilenleri karşılaştır (<span id="secim-sayi">${secili.size}</span>)</button>`) + `
    <div class="kart">
      <div class="suzgec">
        <input type="search" id="f-arama" placeholder="Belediye ara…" value="${kacis(belDurum.arama)}" aria-label="Belediye ara">
        <select id="f-il" aria-label="İl">${secenekler(iller().map((i) => [i, i]), belDurum.il, "Tüm iller")}</select>
        <select id="f-tur" aria-label="Tür">${secenekler(Object.entries(TURLER).filter(([k]) => k !== "belde"), belDurum.tur, "Tüm türler")}</select>
        <span class="soluk kucuk-yazi" id="adet"></span>
      </div>
      <div class="tablo-kap"><table id="tablo">
        <thead><tr><th class="orta">Seç</th><th data-sirala="ad">Belediye</th><th data-sirala="il">İl</th><th data-sirala="tur">Tür</th>
        <th data-sirala="sayi" class="sag">Hizmet</th><th></th><th data-sirala="son" class="sag">Son değişiklik</th></tr></thead>
        <tbody></tbody></table></div>
    </div>`;

  const suz = () => {
    const q = kucuk(belDurum.arama.trim());
    const s = tum.filter((b) => (!belDurum.il || b.il === belDurum.il) && (!belDurum.tur || b.turKod === belDurum.tur) && (!q || kucuk(b.ad).includes(q)));
    $("#adet").textContent = `${sayi(s.length)} belediye`;
    return s;
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (b) => `<tr>
      <td class="orta"><input type="checkbox" data-slug="${kacis(b.slug)}"${secili.has(b.slug) ? " checked" : ""} aria-label="${kacis(b.ad)} karşılaştırmaya ekle"></td>
      <td>${belLink(b.slug, b.ad)}</td><td>${kacis(b.il)}</td><td>${kacis(b.tur)}</td>
      <td class="sag">${b.sayi}</td><td style="width:120px">${cubuk(b.sayi / enCok)}</td>
      <td class="sag soluk">${b.son ? tarih(b.son) : "—"}</td></tr>`, ["sayi", -1]);

  for (const [id, alan] of [["f-arama", "arama"], ["f-il", "il"], ["f-tur", "tur"]]) {
    $("#" + id).addEventListener("input", (e) => { belDurum[alan] = e.target.value; guncelle(suz()); });
  }
  $("#tablo").addEventListener("change", (e) => {
    const slug = e.target.dataset.slug;
    if (!slug) return;
    e.target.checked ? secili.add(slug) : secili.delete(slug);
    secimKaydet([...secili]);
    $("#secim-sayi").textContent = secili.size;
  });
  $("#karsilastir-git").addEventListener("click", () => {
    location.hash = `#/karsilastir?b=${[...secili].map(encodeURIComponent).join(",")}`;
  });
}

function sayfaBelediye(slug) {
  const b = belediye(slug);
  if (!b) { icerik.innerHTML = `<p class="bos">Belediye bulunamadı: ${kacis(slug)}</p>`; return; }
  const hizmetler = Object.entries(b.hizmetler).map(([anahtar, h]) => ({
    anahtar, baslik: h.baslik, url: h.url, ilk: h.ilk_goruldu, oran: (D.katalog.get(anahtar)?.sayi ?? 0) / D.belediyeSayisi,
  }));
  const olaylar = D.olaylar.filter((o) => o.belediye === slug);
  const ayniTur = Object.values(D.durum.belediyeler).filter((x) => x.tur === b.tur);
  const eksik = [...D.katalog.values()].filter((k) => !(k.anahtar in b.hizmetler))
    .map((k) => ({ ...k, turOran: ayniTur.filter((x) => k.anahtar in x.hizmetler).length / Math.max(1, ayniTur.length) }))
    .sort((x, y) => y.turOran - x.turOran || y.sayi - x.sayi).slice(0, 25);

  icerik.innerHTML = `<div class="ekmek"><a href="#/belediyeler">Belediyeler</a> › ${kacis(b.il)}</div>` +
    sayfaBaslik(kacis(b.ad), `${kacis(b.il)} · ${TURLER[b.tur] ?? b.tur} · ${hizmetler.length} hizmet · ilk görülme ${tarih(b.ilk_goruldu)}`,
      `<div class="suzgec"><a class="dugme ikincil" href="${kacis(b.url)}" target="_blank" rel="noopener">e-Devlet sayfası ↗</a>
       <a class="dugme kirmizi" href="#/karsilastir?ana=${encodeURIComponent(slug)}">Karşılaştır</a></div>`) +
    (b.son_hata ? `<div class="uyari">Son taramada (${tarih(b.son_hata, true)}) bu belediyenin sayfası okunamadı; gösterilen liste bir önceki başarılı taramaya aittir.</div>` : "") + `
    <div class="izgara">
      <div class="kart"><h2>Hizmetler</h2>
        <div class="tablo-kap"><table id="tablo"><thead><tr><th data-sirala="baslik">Hizmet</th>
          <th data-sirala="oran" class="sag" title="Bu hizmetin bulunduğu belediyelerin oranı">Yaygınlık</th>
          <th data-sirala="ilk" class="sag">Eklenme</th></tr></thead><tbody></tbody></table></div>
      </div>
      <div>
        <div class="kart"><h2>Değişiklik geçmişi</h2>${olaylar.length ? olayListesi(olaylar, { belediyeGoster: false })
          : `<p class="bilgi">İlk taramadan (${tarih(D.ilkTarama)}) bu yana değişiklik yok.</p>`}</div>
        <div class="kart"><h2>Burada olmayan yaygın hizmetler</h2>
          <p class="soluk kucuk-yazi">Aynı türdeki (${TURLER[b.tur] ?? b.tur}) belediyelerde en sık görülen, bu belediyede bulunmayan hizmetler.</p>
          <div class="tablo-kap"><table><thead><tr><th>Hizmet</th><th class="sag">${TURLER[b.tur] ?? ""} bel.</th><th class="sag">Tümü</th></tr></thead><tbody>
          ${eksik.map((k) => `<tr><td>${hizLink(k.anahtar, k.baslik)}</td><td class="sag">${yuzde(k.turOran)}</td><td class="sag soluk">${k.sayi}</td></tr>`).join("")
            || `<tr><td colspan="3" class="bos">Yok</td></tr>`}
          </tbody></table></div>
        </div>
      </div>
    </div>`;

  siralanabilir($("#tablo"), hizmetler, (h) => `<tr><td>${hizLink(h.anahtar, h.baslik)}
      <a class="soluk kucuk-yazi" href="${kacis(h.url)}" target="_blank" rel="noopener" title="e-Devlet'te aç">↗</a></td>
      <td class="sag">${yuzde(h.oran)}</td><td class="sag soluk">${h.ilk <= D.ilkTarama ? "ilk taramada vardı" : tarih(h.ilk)}</td></tr>`, ["baslik", 1]);
}

const hizDurum = { arama: "", nadir: false };

function sayfaHizmetler() {
  const tum = [...D.katalog.values()].map((k) => ({ anahtar: k.anahtar, baslik: k.baslik, sayi: k.sayi, oran: k.sayi / D.belediyeSayisi, ilk: k.ilk }));
  icerik.innerHTML = sayfaBaslik("Hizmetler", "Tüm belediyelerdeki hizmet çeşitleri ve ne kadar yaygın oldukları",
      `<button class="dugme ikincil" id="csv">Excel'e aktar (CSV)</button>`) + `
    <div class="kart">
      <div class="suzgec">
        <input type="search" id="f-arama" placeholder="Hizmet ara…" value="${kacis(hizDurum.arama)}" aria-label="Hizmet ara">
        <label><input type="checkbox" id="f-nadir"${hizDurum.nadir ? " checked" : ""}> Sadece nadir hizmetler (en fazla 5 belediyede)</label>
        <span class="soluk kucuk-yazi" id="adet"></span>
      </div>
      <div class="tablo-kap"><table id="tablo"><thead><tr><th data-sirala="baslik">Hizmet</th><th data-sirala="sayi" class="sag">Belediye</th>
        <th data-sirala="oran" class="sag">Oran</th><th></th><th data-sirala="ilk" class="sag">İlk görülme</th></tr></thead><tbody></tbody></table></div>
    </div>`;
  const suz = () => {
    const q = kucuk(hizDurum.arama.trim());
    const s = tum.filter((h) => (!hizDurum.nadir || h.sayi <= 5) && (!q || kucuk(h.baslik + " " + h.anahtar).includes(q)));
    $("#adet").textContent = `${sayi(s.length)} hizmet`;
    return s;
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (h) => `<tr><td>${hizLink(h.anahtar, h.baslik)}</td>
      <td class="sag">${h.sayi}</td><td class="sag">${yuzde(h.oran)}</td><td style="width:140px">${cubuk(h.oran)}</td>
      <td class="sag soluk">${h.ilk <= D.ilkTarama ? "ilk tarama" : tarih(h.ilk)}</td></tr>`, ["sayi", -1]);
  $("#f-arama").addEventListener("input", (e) => { hizDurum.arama = e.target.value; guncelle(suz()); });
  $("#f-nadir").addEventListener("change", (e) => { hizDurum.nadir = e.target.checked; guncelle(suz()); });
  $("#csv").addEventListener("click", () => csvIndir("hizmetler.csv",
    [["Hizmet", "Anahtar", "Belediye sayısı", "Oran (%)"], ...suz().map((h) => [h.baslik, h.anahtar, h.sayi, Math.round(h.oran * 100)])]));
}

function sayfaHizmet(anahtar) {
  const k = D.katalog.get(anahtar);
  const olaylar = D.olaylar.filter((o) => o.anahtar === anahtar);
  if (!k && !olaylar.length) { icerik.innerHTML = `<p class="bos">Hizmet bulunamadı.</p>`; return; }
  const sahip = (k?.belediyeler ?? []).map((slug) => {
    const b = belediye(slug);
    return { slug, ad: b.ad, il: b.il, tur: TURLER[b.tur] ?? b.tur, ilk: b.hizmetler[anahtar].ilk_goruldu };
  });
  const baslik = k?.baslik ?? olaylar[0].baslik;
  icerik.innerHTML = `<div class="ekmek"><a href="#/hizmetler">Hizmetler</a></div>` +
    sayfaBaslik(kacis(baslik), `${sahip.length} belediyede var (${yuzde(sahip.length / D.belediyeSayisi)}) · anahtar: <code>${kacis(anahtar)}</code>`) + `
    <div class="izgara">
      <div class="kart"><h2>Bu hizmeti sunan belediyeler</h2>
        <div class="tablo-kap"><table id="tablo"><thead><tr><th data-sirala="ad">Belediye</th><th data-sirala="il">İl</th>
          <th data-sirala="tur">Tür</th><th data-sirala="ilk" class="sag">Eklenme</th></tr></thead><tbody></tbody></table></div></div>
      <div class="kart"><h2>Değişiklik geçmişi</h2>${olaylar.length ? olayListesi(olaylar) : `<p class="bilgi">İlk taramadan bu yana değişiklik yok.</p>`}</div>
    </div>`;
  siralanabilir($("#tablo"), sahip, (b) => `<tr><td>${belLink(b.slug, b.ad)}</td><td>${kacis(b.il)}</td><td>${kacis(b.tur)}</td>
      <td class="sag soluk">${b.ilk <= D.ilkTarama ? "ilk taramada vardı" : tarih(b.ilk)}</td></tr>`, ["ad", 1]);
}

let karFiltre = "tumu";

function karsilastirmaDurumu(parametreler) {
  const liste = (anahtar) => (parametreler.get(anahtar) || "").split(",").map(decodeURIComponent).filter((s) => belediye(s));
  let ana = liste("ana")[0] ?? "";
  let digerleri = liste("b");
  if (!parametreler.has("ana") && !parametreler.has("b")) {
    // Menüden gelindi: son seçimleri geri yükle.
    ana = belediye(anaOku()) ? anaOku() : "";
    digerleri = secim().filter((s) => belediye(s));
  } else if (!parametreler.has("ana")) {
    // Eski bağlantılar ve Belediyeler sayfası: kayıtlı ana yoksa listenin ilki ana olur.
    ana = belediye(anaOku()) && !digerleri.includes(anaOku()) ? anaOku() : (digerleri.shift() ?? "");
  }
  digerleri = [...new Set(digerleri)].filter((s) => s !== ana);
  return { ana, digerleri };
}

function sayfaKarsilastir(parametreler) {
  const { ana, digerleri } = karsilastirmaDurumu(parametreler);
  anaKaydet(ana);
  secimKaydet(digerleri);
  const git = (a, liste) => {
    const p = new URLSearchParams();
    if (a) p.set("ana", a);
    p.set("b", liste.join(","));
    location.hash = `#/karsilastir?${p.toString().replace(/%2C/g, ",")}`;
  };
  const anaB = belediye(ana);
  const secili = new Set([ana, ...digerleri]);
  const ayniIl = anaB ? Object.entries(D.durum.belediyeler).filter(([s, b]) => b.il === anaB.il && !secili.has(s)).map(([s]) => s) : [];
  const liderler = anaB ? Object.entries(D.durum.belediyeler).filter(([s, b]) => b.tur === anaB.tur && !secili.has(s))
    .sort((x, y) => Object.keys(y[1].hizmetler).length - Object.keys(x[1].hizmetler).length).slice(0, 5).map(([s]) => s) : [];

  icerik.innerHTML = sayfaBaslik("Karşılaştır", "Ana belediyenizi seçin, ardından karşılaştırmak istediğiniz belediyeleri ekleyin") + `
    <div class="kart secim-karti">
      <div class="secim-satiri">
        <div class="secim-etiket"><b>Ana belediye</b><span class="soluk kucuk-yazi">Eksikler bu belediyeye göre hesaplanır</span></div>
        <div class="secim-alani">${anaB ? `<span class="cip ana"><b>★</b> ${kacis(anaB.ad)} <span class="cip-il">${kacis(anaB.il)}</span>
            <button type="button" id="ana-kaldir" aria-label="Ana belediyeyi kaldır">×</button></span>` : `<div id="ana-secici"></div>`}</div>
      </div>
      <div class="secim-satiri">
        <div class="secim-etiket"><b>Karşılaştırılacaklar</b><span class="soluk kucuk-yazi">${digerleri.length} belediye</span></div>
        <div class="secim-alani">
          <div id="diger-secici"></div>
          <div class="cipler">${digerleri.map((s) => `<span class="cip">${kacis(belediye(s).ad)} <span class="cip-il">${kacis(belediye(s).il)}</span>
              <button type="button" class="cip-ana" data-ana="${kacis(s)}" title="Ana belediye yap" aria-label="${kacis(belediye(s).ad)} ana belediye yap">★</button>
              <button type="button" data-cikar="${kacis(s)}" aria-label="${kacis(belediye(s).ad)} çıkar">×</button></span>`).join("")}</div>
          <div class="hizli">
            ${anaB && ayniIl.length ? `<button type="button" class="dugme ikincil kucuk" id="ayni-il">+ ${kacis(anaB.il)}'daki diğer belediyeler (${ayniIl.length})</button>` : ""}
            ${anaB && liderler.length ? `<button type="button" class="dugme ikincil kucuk" id="liderler" title="${kacis(liderler.map((x) => belediye(x).ad).join(", "))}">+ En çok hizmet sunan 5 ${kacis((TURLER[anaB.tur] ?? "").toLocaleLowerCase("tr"))} belediyesi</button>` : ""}
            <select id="il-ekle" class="kucuk-secim" aria-label="Bir ildeki tüm belediyeleri ekle">${secenekler(iller().map((i) => [i, i]), "", "+ Bir ilin tümünü ekle…")}</select>
            ${digerleri.length ? `<button type="button" class="dugme ikincil kucuk" id="temizle">Karşılaştırılanları temizle</button>` : ""}
            ${anaB && digerleri.length ? `<button type="button" class="dugme ikincil kucuk" id="kopyala">Bağlantıyı kopyala</button>` : ""}
          </div>
        </div>
      </div>
    </div>
    <div id="sonuc"></div>`;

  if (!anaB) belediyeSecici($("#ana-secici"), { yerTutucu: "Ana belediye ara… (örn. Yıldırım)", haric: new Set(digerleri),
    secince: (s) => git(s, digerleri) });
  belediyeSecici($("#diger-secici"), { yerTutucu: "Belediye ekle… (örn. nilufer, inegol)", haric: secili,
    secince: (s) => git(ana, [...digerleri, s]) });
  $("#ana-kaldir")?.addEventListener("click", () => git("", digerleri));
  icerik.querySelectorAll("[data-cikar]").forEach((d) => d.addEventListener("click", () => git(ana, digerleri.filter((s) => s !== d.dataset.cikar))));
  icerik.querySelectorAll("[data-ana]").forEach((d) => d.addEventListener("click", () =>
    git(d.dataset.ana, [...(ana ? [ana] : []), ...digerleri.filter((s) => s !== d.dataset.ana)])));
  $("#ayni-il")?.addEventListener("click", () => git(ana, [...digerleri, ...ayniIl]));
  $("#liderler")?.addEventListener("click", () => git(ana, [...digerleri, ...liderler]));
  $("#il-ekle").addEventListener("change", (e) => git(ana, [...digerleri,
    ...Object.entries(D.durum.belediyeler).filter(([s, b]) => b.il === e.target.value && !secili.has(s)).map(([s]) => s)]));
  $("#temizle")?.addEventListener("click", () => git(ana, []));
  $("#kopyala")?.addEventListener("click", async (e) => {
    try { await navigator.clipboard.writeText(location.href); e.target.textContent = "Kopyalandı ✓"; }
    catch { prompt("Bağlantıyı kopyalayın:", location.href); }
  });

  if (!anaB || !digerleri.length) {
    $("#sonuc").innerHTML = `<div class="kart bos">${!anaB
      ? "Önce <b>ana belediyeyi</b> seçin (örneğin kendi belediyeniz)."
      : `${kacis(anaB.ad)} ile karşılaştırmak için yukarıdan belediye ekleyin ya da hızlı ekleme düğmelerini kullanın.`}</div>`;
    return;
  }

  const sirali = [ana, ...digerleri];
  const bels = sirali.map((s) => belediye(s));
  const anaH = anaB.hizmetler;
  const ozetler = bels.map((b, i) => {
    const h = Object.keys(b.hizmetler);
    const ortak = h.filter((k) => k in anaH).length;
    const birlesim = new Set([...h, ...Object.keys(anaH)]).size;
    return { slug: sirali[i], b, sayi: h.length, ortak, anadaYok: h.length - ortak, benzerlik: birlesim ? ortak / birlesim : 0 };
  });
  const anahtarlar = new Set(bels.flatMap((b) => Object.keys(b.hizmetler)));
  const n = bels.length;
  const satirlar = [...anahtarlar].map((anahtar) => {
    const varlik = bels.map((b) => anahtar in b.hizmetler);
    const k = D.katalog.get(anahtar);
    return { anahtar, baslik: k?.baslik ?? anahtar, varlik, adet: varlik.filter(Boolean).length, oran: (k?.sayi ?? 0) / D.belediyeSayisi };
  });
  const sayac = {
    tumu: satirlar.length,
    eksik: satirlar.filter((s) => !s.varlik[0]).length,
    ozel: satirlar.filter((s) => s.varlik[0] && s.adet === 1).length,
    farkli: satirlar.filter((s) => s.adet !== n).length,
    ortak: satirlar.filter((s) => s.adet === n).length,
  };

  $("#sonuc").innerHTML = `
    <div class="ozet">
      <div class="kart"><div class="sayi">${ozetler[0].sayi}</div><div class="etiket"><b>★ ${kacis(anaB.ad)}</b> hizmet sayısı</div></div>
      <div class="kart kirmizi"><div class="sayi">${sayac.eksik}</div><div class="etiket">Karşılaştırılanlarda olup ${kacis(anaB.ad)}'nde olmayan</div></div>
      <div class="kart yesil"><div class="sayi">${sayac.ozel}</div><div class="etiket">Sadece ${kacis(anaB.ad)}'nde olan</div></div>
      <div class="kart"><div class="sayi">${sayac.ortak}</div><div class="etiket">Hepsinde olan</div></div>
    </div>
    <div class="kart"><h2>Özet</h2><div class="tablo-kap"><table id="ozet-tablo"><thead><tr>
      <th data-sirala="ad">Belediye</th><th data-sirala="il">İl</th><th data-sirala="sayi" class="sag">Hizmet</th>
      <th data-sirala="ortak" class="sag" title="Ana belediyede de bulunan hizmetler">Ana ile ortak</th>
      <th data-sirala="anadaYok" class="sag" title="Bu belediyede olup ana belediyede olmayan hizmetler">Anada olmayan</th>
      <th data-sirala="benzerlik" class="sag" title="Ortak hizmetlerin, iki belediyenin toplam hizmet çeşidine oranı">Benzerlik</th><th></th>
    </tr></thead><tbody></tbody></table></div></div>
    <div class="kart">
      <div class="suzgec">
        <div class="secenekler" role="radiogroup" aria-label="Filtre">
          ${[["tumu", "Tümü"], ["eksik", `${kacis(anaB.ad)}'nde olmayanlar`], ["ozel", `Sadece ${kacis(anaB.ad)}'nde`],
             ["farkli", "Farklı olanlar"], ["ortak", "Hepsinde olanlar"]]
            .map(([d, e]) => `<label><input type="radio" name="kf" value="${d}"${karFiltre === d ? " checked" : ""}>${e} (${sayac[d]})</label>`).join("")}
        </div>
        <input type="search" id="k-arama" placeholder="Hizmet ara…" aria-label="Hizmet ara">
        <button class="dugme ikincil" id="csv">Excel'e aktar (CSV)</button>
      </div>
      <div class="tablo-kap matris-kap"><table class="matris" id="tablo"><thead><tr>
        <th data-sirala="baslik" class="sabit">Hizmet</th>
        <th data-sirala="adet" class="sag" title="Seçilen ${n} belediyeden kaçında var">Seçilenlerde</th>
        <th data-sirala="oran" class="sag" title="Tüm belediyeler içinde bu hizmetin bulunma oranı. Düşük oran = özgün hizmet">Türkiye geneli</th>
        ${bels.map((b, i) => `<th class="bel orta${i === 0 ? " ana-sutun" : ""}">${i === 0 ? "★ " : ""}${belLink(sirali[i], b.ad)}<div class="soluk kucuk-yazi">${kacis(b.il)}</div></th>`).join("")}
      </tr></thead><tbody></tbody></table></div>
      <p class="soluk kucuk-yazi">"Seçilenlerde" sütunu hizmetin seçtiğiniz belediyelerin kaçında bulunduğunu, "Türkiye geneli" tüm belediyeler
        içindeki yaygınlığını gösterir. Türkiye geneli oranı düşük olanlar az belediyede bulunan, özgün hizmetlerdir.</p>
    </div>`;

  siralanabilir($("#ozet-tablo"), ozetler.map((o) => ({ ...o, ad: o.b.ad, il: o.b.il })), (o) => `<tr class="${o.slug === ana ? "ana-satir" : ""}">
      <td>${o.slug === ana ? "★ " : ""}${belLink(o.slug, o.b.ad)}</td><td>${kacis(o.b.il)}</td><td class="sag">${o.sayi}</td>
      <td class="sag">${o.slug === ana ? "—" : o.ortak}</td><td class="sag">${o.slug === ana ? "—" : o.anadaYok}</td>
      <td class="sag">${o.slug === ana ? "—" : yuzde(o.benzerlik)}</td>
      <td style="width:110px">${o.slug === ana ? "" : cubuk(o.benzerlik)}</td></tr>`, ["sayi", -1]);

  const suz = () => {
    const q = kucuk(($("#k-arama")?.value ?? "").trim());
    return satirlar.filter((s) => {
      if (q && !kucuk(s.baslik).includes(q)) return false;
      switch (karFiltre) {
        case "eksik": return !s.varlik[0];
        case "ozel": return s.varlik[0] && s.adet === 1;
        case "farkli": return s.adet !== n;
        case "ortak": return s.adet === n;
        default: return true;
      }
    });
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (s) => `<tr class="${s.varlik[0] ? "" : "eksik"}">
      <td class="sabit">${hizLink(s.anahtar, s.baslik)}</td><td class="sag">${s.adet}/${n}</td><td class="sag soluk">${yuzde(s.oran)}</td>
      ${s.varlik.map((v, i) => `<td class="${v ? "var" : "yok"}${i === 0 ? " ana-sutun" : ""}" aria-label="${v ? "var" : "yok"}">${v ? "✓" : "–"}</td>`).join("")}</tr>`,
    ["adet", -1]);
  icerik.querySelectorAll("input[name=kf]").forEach((r) => r.addEventListener("change", () => { karFiltre = r.value; guncelle(suz()); }));
  $("#k-arama").addEventListener("input", () => guncelle(suz()));
  $("#csv").addEventListener("click", () => csvIndir(`karsilastirma-${ana}.csv`, [
    ["Hizmet", `Seçilenlerde (/${n})`, "Türkiye geneli (%)", ...bels.map((b, i) => (i === 0 ? `${b.ad} (ana)` : b.ad))],
    ...suz().map((s) => [s.baslik, s.adet, Math.round(s.oran * 100), ...s.varlik.map((v) => (v ? "Var" : "Yok"))]),
  ]));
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

function sayfaTaramalar() {
  icerik.innerHTML = sayfaBaslik("Taramalar", "Her satıra tıklayarak o taramada bulunan değişiklikleri görebilirsiniz",
      `<a class="dugme ikincil" href="veri/haric_tutulanlar.json" target="_blank">Hariç tutulan beldeler</a>`) + `
    <div class="kart"><div class="tablo-kap"><table id="taramalar"><thead><tr><th>Tarih</th><th class="sag">Süre</th>
      <th class="sag">Belediye</th><th class="sag">Hizmet</th><th>Değişiklikler</th><th class="sag">Hata</th><th></th></tr></thead><tbody>
      ${D.taramalar.map((t) => {
        const sure = Math.max(1, Math.round((new Date(t.bitis) - new Date(t.baslangic)) / 60000));
        const o = taramaOlaylari(t), c = olaySayaci(o);
        const degisiklik = t.ilk_tarama ? `<span class="rozet gri">ilk tarama · başlangıç</span>`
          : !o.length ? `<span class="soluk">Değişiklik yok</span>`
          : [c.eklendi && `<span class="rozet HIZMET_EKLENDI">${c.eklendi} eklendi</span>`,
             c.kaldirildi && `<span class="rozet HIZMET_KALDIRILDI">${c.kaldirildi} kaldırıldı</span>`,
             c.degisti && `<span class="rozet HIZMET_ADI_DEGISTI">${c.degisti} adı değişti</span>`].filter(Boolean).join(" ");
        return `<tr class="tik-satir" data-href="${taramaLinki(t)}" tabindex="0">
          <td><a href="${taramaLinki(t)}">${tarih(t.baslangic, true)}</a></td><td class="sag">${sure} dk</td>
          <td class="sag">${sayi(t.belediye_sayisi)}</td><td class="sag">${sayi(t.hizmet_sayisi)}</td><td>${degisiklik}</td>
          <td class="sag">${t.hata_sayisi ? `<span class="rozet HIZMET_KALDIRILDI">${t.hata_sayisi}</span>` : `<span class="soluk">—</span>`}</td>
          <td class="sag soluk">›</td></tr>`;
      }).join("")}
    </tbody></table></div></div>`;
  icerik.querySelectorAll("tr[data-href]").forEach((tr) => {
    tr.addEventListener("click", (e) => { if (!e.target.closest("a")) location.hash = tr.dataset.href; });
    tr.addEventListener("keydown", (e) => { if (e.key === "Enter") location.hash = tr.dataset.href; });
  });
}

const taramaDurum = { tur: "" };

function sayfaTarama(baslangic) {
  const sira = D.taramalar.findIndex((t) => t.baslangic === baslangic);
  const t = D.taramalar[sira];
  if (!t) { icerik.innerHTML = `<p class="bos">Tarama bulunamadı. <a href="#/taramalar">Taramalara dön</a></p>`; return; }
  const olaylar = taramaOlaylari(t), c = olaySayaci(olaylar);
  const yeni = D.taramalar[sira - 1], eski = D.taramalar[sira + 1];  // liste yeniden eskiye sıralı
  const sure = Math.max(1, Math.round((new Date(t.bitis) - new Date(t.baslangic)) / 60000));

  icerik.innerHTML = `<div class="ekmek"><a href="#/taramalar">Taramalar</a> › ${tarih(t.baslangic, true)}</div>` +
    sayfaBaslik(`${tarih(t.baslangic, true)} taraması`,
      `${sayi(t.belediye_sayisi)} belediye · ${sayi(t.hizmet_sayisi)} hizmet · ${sure} dk` +
      (eski ? ` · bir önceki tarama: ${tarih(eski.baslangic, true)}` : ""),
      `<div class="suzgec">${eski ? `<a class="dugme ikincil" href="${taramaLinki(eski)}">‹ Önceki tarama</a>` : ""}
        ${yeni ? `<a class="dugme ikincil" href="${taramaLinki(yeni)}">Sonraki tarama ›</a>` : ""}</div>`) +
    (t.ilk_tarama ? `<div class="uyari">Bu ilk taramadır; o günkü durum başlangıç olarak kaydedildi, değişiklik hesaplanmadı.</div>` : "") + `
    <div class="ozet">
      ${[["", "Tüm değişiklikler", olaylar.length, ""], ["eklendi", "Eklenen", c.eklendi, "yesil"],
         ["kaldirildi", "Kaldırılan", c.kaldirildi, "kirmizi"], ["degisti", "Adı değişen", c.degisti, ""]]
        .map(([d, e, n, r]) => `<button type="button" class="kart tik ${r}" data-tf="${d}"><div class="sayi">${n}</div><div class="etiket">${e}</div></button>`).join("")}
      <div class="kart${t.hata_sayisi ? " kirmizi" : ""}"><div class="sayi">${t.hata_sayisi}</div><div class="etiket">Okunamayan sayfa</div></div>
    </div>
    <div class="kart"><h2>Değişiklikler</h2>
      <div class="suzgec"><input type="search" id="t-arama" placeholder="Belediye veya hizmet ara…" aria-label="Ara"></div>
      <div id="t-liste"></div></div>
    ${t.hata_sayisi ? `<div class="kart"><h2>Okunamayan sayfalar</h2>
      <p class="soluk kucuk-yazi">Bu belediyelerde önceki taramanın verisi korundu; bir sonraki taramada yeniden denenir.</p>
      <ul class="kucuk-yazi">${t.hatalar.map((h) => `<li>${belediye(h.belediye) ? belLink(h.belediye) : `<code>${kacis(h.belediye)}</code>`}: ${kacis(h.hata)}</li>`).join("")}</ul></div>` : ""}`;

  const grup = { eklendi: ["HIZMET_EKLENDI", "BELEDIYE_EKLENDI"], kaldirildi: ["HIZMET_KALDIRILDI", "BELEDIYE_CIKARILDI"], degisti: ["HIZMET_ADI_DEGISTI"] };
  const ciz = () => {
    const q = kucuk($("#t-arama").value.trim());
    const s = olaylar.filter((o) => (!taramaDurum.tur || grup[taramaDurum.tur].includes(o.tur)) &&
      (!q || kucuk(`${o.belediye_adi} ${o.il} ${o.baslik ?? ""} ${o.eski ?? ""}`).includes(q)));
    $("#t-liste").innerHTML = olaylar.length ? olayListesi(s)
      : `<p class="bos">${t.ilk_tarama ? "İlk taramada değişiklik hesaplanmaz." : "Bu taramada değişiklik bulunmadı."}</p>`;
    icerik.querySelectorAll("[data-tf]").forEach((k) => {
      k.classList.toggle("secili", k.dataset.tf === taramaDurum.tur);
      k.setAttribute("aria-pressed", String(k.dataset.tf === taramaDurum.tur));
    });
  };
  icerik.querySelectorAll("[data-tf]").forEach((k) => k.addEventListener("click", () => { taramaDurum.tur = k.dataset.tf; ciz(); }));
  $("#t-arama").addEventListener("input", ciz);
  ciz();
}

function sayfaBos() {
  icerik.innerHTML = sayfaBaslik("Henüz veri yok") + `<div class="kart">
    <p>İlk tarama henüz yapılmamış. GitHub'da <b>Actions → Belediye taraması → Run workflow</b> ile taramayı başlatın
    ya da bilgisayarınızda <code>python -m tarayici</code> komutunu çalıştırıp <code>docs/veri</code> klasörünü gönderin.</p>
    <p class="soluk">Tarama bittikten birkaç dakika sonra bu sayfa otomatik olarak dolacaktır.</p></div>`;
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
      if (!yanit.ok) throw new Error(`HTTP ${yanit.status}`);
    } catch (e) {
      dugme.disabled = false;
      durumGoster("hata", `<span>Tarama başlatılamadı (${kacis(e.message)}). Tetikleme adresi (docs/ayarlar.json) ve
        n8n / Worker ayarlarını kontrol edin.</span>`);
      return;
    }
    bekleyenYaz({ zaman: Date.now(), onceki });
    taramayiBekle(onceki);
  });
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
    tarama: () => sayfaTarama(deger),
  };
  (sayfalar[sayfa] ?? sayfaAna)();
  window.scrollTo(0, 0);
}

(async function baslat() {
  let ayarlar;
  [D.durum, D.olaylar, D.taramalar, ayarlar] = await Promise.all([
    getir("durum.json", null), getir("olaylar.json", []), getir("taramalar.json", []),
    fetch("ayarlar.json", { cache: "no-store" }).then((y) => (y.ok ? y.json() : {})).catch(() => ({})),
  ]);
  if (D.durum?.belediyeler) {
    katalogOlustur();
    D.belediyeSayisi = Object.keys(D.durum.belediyeler).length;
    // İlk tarama = en eski 'ilk görülme' zamanı (o taramada görülen her şey başlangıç durumudur).
    D.ilkTarama = Object.values(D.durum.belediyeler).reduce((m, b) => (b.ilk_goruldu < m ? b.ilk_goruldu : m), D.durum.son_tarama);
    $("#son-tarama").textContent = `Son tarama: ${tarih(D.durum.son_tarama, true)}`;
  }
  window.addEventListener("hashchange", yonlendir);
  yonlendir();
  taramaButonunuKur(ayarlar?.tetikleme_url);
})();
