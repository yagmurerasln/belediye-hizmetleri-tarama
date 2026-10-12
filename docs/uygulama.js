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
      <span class="zaman" title="Tespit: ${tarih(o.tespit, true)}">${aralik(o.onceki, o.tespit)}</span></li>`;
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
      <div class="kart"><div class="sayi">${sayi(D.belediyeSayisi)}</div><div class="etiket">İzlenen belediye</div></div>
      <div class="kart"><div class="sayi">${sayi(toplamHizmet)}</div><div class="etiket">Toplam hizmet kaydı</div></div>
      <div class="kart"><div class="sayi">${sayi(D.katalog.size)}</div><div class="etiket">Farklı hizmet çeşidi</div></div>
      <div class="kart yesil"><div class="sayi">${sayi(say("HIZMET_EKLENDI"))}</div><div class="etiket">Son 30 günde eklenen</div></div>
      <div class="kart kirmizi"><div class="sayi">${sayi(say("HIZMET_KALDIRILDI"))}</div><div class="etiket">Son 30 günde kaldırılan</div></div>
    </div>
    <div class="kart">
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
  };
  for (const [id, alan] of [["f-arama", "arama"], ["f-il", "il"], ["f-tur", "tur"], ["f-btur", "btur"], ["f-gun", "gun"]]) {
    $("#" + id).addEventListener("input", (e) => { anaDurum[alan] = e.target.value; anaDurum.limit = 200; ciz(); });
  }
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
       <a class="dugme kirmizi" href="#/karsilastir?b=${encodeURIComponent(slug)}">Karşılaştır</a></div>`) +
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

function sayfaKarsilastir(parametreler) {
  let secilen = (parametreler.get("b") || "").split(",").map(decodeURIComponent).filter((s) => belediye(s));
  // Adreste seçim yoksa (menüden gelindiyse) son seçimi geri yükle; "Temizle" ise boş 'b=' bırakır, o zaman boş kalır.
  if (!parametreler.has("b")) {
    secilen = secim().filter((s) => belediye(s));
    if (!secilen.length && belediye("yildirim-belediyesi")) secilen = ["yildirim-belediyesi"];
  }
  secilen = [...new Set(secilen)];
  secimKaydet(secilen);
  const git = (liste) => { location.hash = `#/karsilastir?b=${liste.map(encodeURIComponent).join(",")}`; };

  const tumBel = Object.entries(D.durum.belediyeler).sort((a, b) => trSirala.compare(a[1].ad, b[1].ad));
  icerik.innerHTML = sayfaBaslik("Karşılaştır", "Bir ana belediye seçin, karşılaştırmak istediğiniz belediyeleri ekleyin") + `
    <div class="kart">
      <form class="suzgec" id="ekle-form">
        <input type="text" id="ekle" list="bel-listesi" placeholder="Belediye adı yazın… (örn. Nilüfer)" aria-label="Belediye ekle" autocomplete="off">
        <datalist id="bel-listesi">${tumBel.map(([, b]) => `<option value="${kacis(`${b.ad} (${b.il})`)}"></option>`).join("")}</datalist>
        <button class="dugme" type="submit">+ Belediye ekle</button>
        <select id="il-ekle" aria-label="İldeki tüm belediyeleri ekle">${secenekler(iller().map((i) => [i, i]), "", "İldeki tümünü ekle…")}</select>
      </form>
      <div class="cipler">${secilen.map((s, i) => `<span class="cip${i === 0 ? " ana" : ""}">
          ${i === 0 ? "<b>Ana:</b> " : `<a href="#" data-ana="${kacis(s)}" title="Ana belediye yap" style="color:inherit">`}${kacis(belediye(s).ad)}${i === 0 ? "" : "</a>"}
          <button type="button" data-cikar="${kacis(s)}" aria-label="${kacis(belediye(s).ad)} çıkar">×</button></span>`).join("")}
        ${secilen.length ? `<button class="dugme ikincil kucuk" type="button" id="temizle">Temizle</button>` : ""}</div>
      <p class="hata kucuk-yazi" id="ekle-hata" style="color:var(--kaldirildi)"></p>
    </div>
    <div id="sonuc"></div>`;

  $("#ekle-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const deger = kucuk($("#ekle").value.trim());
    if (!deger) return;
    const bul = tumBel.find(([, b]) => kucuk(`${b.ad} (${b.il})`) === deger)
      ?? tumBel.find(([, b]) => kucuk(b.ad) === deger || kucuk(b.ad).replace(/ belediyesi$/, "") === deger)
      ?? tumBel.find(([, b]) => kucuk(b.ad).startsWith(deger))
      ?? tumBel.find(([, b]) => kucuk(`${b.ad} ${b.il}`).includes(deger));
    if (!bul) { $("#ekle-hata").textContent = "Belediye bulunamadı. Listeden seçmeyi deneyin."; return; }
    git([...secilen.filter((s) => s !== bul[0]), bul[0]]);
  });
  $("#il-ekle").addEventListener("change", (e) => {
    const yeni = tumBel.filter(([, b]) => b.il === e.target.value).map(([s]) => s);
    git([...new Set([...secilen, ...yeni])]);
  });
  icerik.querySelectorAll("[data-cikar]").forEach((d) => d.addEventListener("click", () => git(secilen.filter((s) => s !== d.dataset.cikar))));
  icerik.querySelectorAll("[data-ana]").forEach((d) => d.addEventListener("click", (e) => {
    e.preventDefault(); git([d.dataset.ana, ...secilen.filter((s) => s !== d.dataset.ana)]);
  }));
  $("#temizle")?.addEventListener("click", () => git([]));

  if (secilen.length < 2) {
    $("#sonuc").innerHTML = `<div class="kart bos">Karşılaştırma için en az iki belediye seçin.
      ${secilen.length ? "" : `<br><a href="#/belediyeler">Belediyeler listesinden seçebilirsiniz.</a>`}</div>`;
    return;
  }

  const ana = secilen[0];
  const bels = secilen.map((s) => belediye(s));
  const anahtarlar = new Set(bels.flatMap((b) => Object.keys(b.hizmetler)));
  const satirlar = [...anahtarlar].map((anahtar) => {
    const varlik = bels.map((b) => anahtar in b.hizmetler);
    const k = D.katalog.get(anahtar);
    return { anahtar, baslik: k?.baslik ?? anahtar, varlik, adet: varlik.filter(Boolean).length, oran: (k?.sayi ?? 0) / D.belediyeSayisi };
  });
  const anadaYok = satirlar.filter((s) => !s.varlik[0]);
  const sadeceAnada = satirlar.filter((s) => s.varlik[0] && s.adet === 1);

  $("#sonuc").innerHTML = `
    <div class="ozet">
      ${bels.map((b, i) => `<div class="kart${i === 0 ? "" : ""}"><div class="sayi">${Object.keys(b.hizmetler).length}</div>
        <div class="etiket">${i === 0 ? "<b>Ana · </b>" : ""}${kacis(b.ad)}</div></div>`).join("")}
      <div class="kart kirmizi"><div class="sayi">${anadaYok.length}</div><div class="etiket">${kacis(bels[0].ad)}'nde olmayan</div></div>
      <div class="kart yesil"><div class="sayi">${sadeceAnada.length}</div><div class="etiket">Sadece ${kacis(bels[0].ad)}'nde olan</div></div>
    </div>
    <div class="kart">
      <div class="suzgec">
        <div class="secenekler" role="radiogroup" aria-label="Filtre">
          ${[["tumu", `Tümü (${satirlar.length})`], ["eksik", `Ana belediyede olmayanlar (${anadaYok.length})`],
             ["ozel", `Sadece ana belediyede (${sadeceAnada.length})`], ["farkli", "Farklı olanlar"], ["ortak", "Hepsinde olanlar"]]
            .map(([d, e]) => `<label><input type="radio" name="kf" value="${d}"${karFiltre === d ? " checked" : ""}>${e}</label>`).join("")}
        </div>
        <input type="search" id="k-arama" placeholder="Hizmet ara…" aria-label="Hizmet ara">
        <button class="dugme ikincil" id="csv">Excel'e aktar (CSV)</button>
      </div>
      <div class="tablo-kap"><table class="matris" id="tablo"><thead><tr>
        <th data-sirala="baslik">Hizmet</th>
        <th data-sirala="oran" class="sag" title="Tüm belediyeler içinde bu hizmetin bulunma oranı. Düşük oran = özgün hizmet">Türkiye geneli</th>
        ${bels.map((b, i) => `<th class="bel orta">${i === 0 ? "★ " : ""}${belLink(secilen[i], b.ad)}</th>`).join("")}
      </tr></thead><tbody></tbody></table></div>
      <p class="soluk kucuk-yazi">Türkiye geneli oranı düşük olan hizmetler az sayıda belediyede bulunan, özgün hizmetlerdir.</p>
    </div>`;

  const suz = () => {
    const q = kucuk(($("#k-arama")?.value ?? "").trim());
    return satirlar.filter((s) => {
      if (q && !kucuk(s.baslik).includes(q)) return false;
      switch (karFiltre) {
        case "eksik": return !s.varlik[0];
        case "ozel": return s.varlik[0] && s.adet === 1;
        case "farkli": return s.adet !== bels.length;
        case "ortak": return s.adet === bels.length;
        default: return true;
      }
    });
  };
  const guncelle = siralanabilir($("#tablo"), suz(), (s) => `<tr class="${s.varlik[0] ? "" : "eksik"}">
      <td>${hizLink(s.anahtar, s.baslik)}</td><td class="sag soluk">${yuzde(s.oran)}</td>
      ${s.varlik.map((v) => v ? `<td class="var" aria-label="var">✓</td>` : `<td class="yok" aria-label="yok">–</td>`).join("")}</tr>`, ["oran", -1]);
  icerik.querySelectorAll("input[name=kf]").forEach((r) => r.addEventListener("change", () => { karFiltre = r.value; guncelle(suz()); }));
  $("#k-arama").addEventListener("input", () => guncelle(suz()));
  $("#csv").addEventListener("click", () => csvIndir(`karsilastirma-${ana}.csv`, [
    ["Hizmet", "Türkiye geneli (%)", ...bels.map((b) => b.ad)],
    ...suz().map((s) => [s.baslik, Math.round(s.oran * 100), ...s.varlik.map((v) => (v ? "Var" : "Yok"))]),
  ]));
}

function sayfaTaramalar() {
  icerik.innerHTML = sayfaBaslik("Taramalar", "Otomatik taramaların geçmişi ve karşılaşılan hatalar",
      `<a class="dugme ikincil" href="veri/haric_tutulanlar.json" target="_blank">Hariç tutulan beldeler</a>`) + `
    <div class="kart"><div class="tablo-kap"><table><thead><tr><th>Tarih</th><th class="sag">Süre</th><th class="sag">İl</th>
      <th class="sag">Belediye</th><th class="sag">Hizmet</th><th class="sag">Değişiklik</th><th>Hatalar</th></tr></thead><tbody>
      ${D.taramalar.map((t) => {
        const sure = Math.round((new Date(t.bitis) - new Date(t.baslangic)) / 60000);
        return `<tr><td>${tarih(t.baslangic, true)} ${t.ilk_tarama ? `<span class="rozet gri">ilk tarama</span>` : ""}</td>
          <td class="sag">${sure} dk</td><td class="sag">${t.il_sayisi}</td><td class="sag">${sayi(t.belediye_sayisi)}</td>
          <td class="sag">${sayi(t.hizmet_sayisi)}</td><td class="sag">${t.olay_sayisi}</td>
          <td>${t.hata_sayisi ? `<details><summary>${t.hata_sayisi} hata</summary><ul class="kucuk-yazi">${t.hatalar
            .map((h) => `<li><code>${kacis(h.belediye)}</code>: ${kacis(h.hata)}</li>`).join("")}</ul></details>` : `<span class="soluk">—</span>`}</td></tr>`;
      }).join("")}
    </tbody></table></div></div>`;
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
    const aktif = a.dataset.sayfa === sayfa || (sayfa === "belediye" && a.dataset.sayfa === "belediyeler") || (sayfa === "hizmet" && a.dataset.sayfa === "hizmetler");
    a.classList.toggle("aktif", aktif);
    aktif ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
  });

  if (!D.durum?.belediyeler || !Object.keys(D.durum.belediyeler).length) return sayfaBos();
  const sayfalar = {
    "": sayfaAna, belediyeler: sayfaBelediyeler, belediye: () => sayfaBelediye(deger),
    hizmetler: sayfaHizmetler, hizmet: () => sayfaHizmet(deger),
    karsilastir: () => sayfaKarsilastir(new URLSearchParams(sorgu)), taramalar: sayfaTaramalar,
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
