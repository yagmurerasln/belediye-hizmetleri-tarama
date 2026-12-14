// DETSİS'teki belediyeleri ve künye bilgilerini (web adresi dahil) CSV olarak indirir.
//
// Kullanım:
//   1. Tarayıcıda https://detsis.gov.tr/birim/24350161/24350161/<bugünün tarihi> sayfasını açın.
//   2. F12 → Console sekmesine bu dosyanın tamamını yapıştırıp Enter'a basın.
//      (Chrome ilk seferde "allow pasting" yazmanızı isteyebilir.)
//   3. Bitince "detsis_belediyeler.csv" iner. Ayrıca ilk yanıtlar "detsis_ornek.json" olarak iner;
//      CSV beklenmedik çıkarsa bu dosya yanıtların yapısını görmek için kullanılır.
//
// DETSİS sunucusu yurt dışı IP adreslerini kabul etmediği için betik tarayıcıda (Türkiye'den) çalışır.

(async () => {
  const KOK = 24350161;                       // DETSİS'te belediyelerin listelendiği birim
  const TARIH = new Date().toLocaleDateString("sv-SE", { timeZone: "Europe/Istanbul" });
  const API = "https://yetkiliapi.detsis.gov.tr/api/backoffice/unauthorizedaccessdata";
  const SAYFA_BOYUTLARI = [100, 50, 20, 10, 5, 3];  // sunucu büyük sayfada 500 hatası veriyor; kabul edileni bulur
  let sayfaBoyutu = null;
  const ESZAMAN = 6;                          // aynı anda en fazla bu kadar istek
  const ALT_BIRIMLERE_IN = true;              // belediyelerin altındaki belediyeleri de ara (ör. il → ilçe)

  const ornekler = {};
  async function al(yol, deneme = 4) {
    for (let i = 1; ; i++) {
      try {
        const r = await fetch(API + yol, {
          headers: { accept: "application/json, text/plain, */*", "accept-version": "v1" },
          credentials: "omit",
        });
        if (r.status >= 400 && r.status < 600 && r.status !== 429 && r.status !== 503 && deneme === 1) return null;
        if (!r.ok) throw new Error("HTTP " + r.status);
        const j = await r.json();
        const tur = yol.split("?")[0].split("/")[1];
        if (!ornekler[tur]) ornekler[tur] = { yol, yanit: j };
        return j;
      } catch (e) {
        if (i >= deneme) { console.warn("alınamadı:", yol, e.message); return null; }
        await new Promise((s) => setTimeout(s, 1000 * i));
      }
    }
  }

  // Yanıtın yapısı bilinmediği için içindeki birim nesnelerini genel olarak bulur:
  // kimliği ve adı olan, içinde başka nesne listesi olmayan nesneler.
  const ID_ANAHTAR = /^(birimId|id|detsisNo|birimKodu|kurumId)$/i;
  const AD_ANAHTAR = /^(birimAdi|birimAd|adi|ad|name|kurumAdi|unvan|birimUnvani)$/i;
  function birimleriBul(j, cikti = []) {
    if (Array.isArray(j)) { j.forEach((x) => birimleriBul(x, cikti)); return cikti; }
    if (!j || typeof j !== "object") return cikti;
    const anahtarlar = Object.keys(j);
    const idK = anahtarlar.find((k) => ID_ANAHTAR.test(k) && /^\d+$/.test(String(j[k])));
    const adK = anahtarlar.find((k) => AD_ANAHTAR.test(k) && typeof j[k] === "string");
    const listeVar = anahtarlar.some((k) => Array.isArray(j[k]) && j[k].some((x) => x && typeof x === "object"));
    if (idK && adK && !listeVar) cikti.push({ id: String(j[idK]), ad: j[adK].trim() });
    anahtarlar.forEach((k) => { if (j[k] && typeof j[k] === "object") birimleriBul(j[k], cikti); });
    return cikti;
  }
  const belediyeMi = (ad) => /belediye/i.test(ad) && !/^belediyeler$/i.test(ad.trim());

  const katYolu = (id, boyut, sayfa) => `/kategorikbirimler/${TARIH}/${id}?pageSize=${boyut}&page=${sayfa}`;
  async function sayfaBoyutuBul(id) {
    for (const b of SAYFA_BOYUTLARI) {
      const j = await al(katYolu(id, b, 1), 1);
      if (j) { console.log("Kabul edilen sayfa boyutu:", b); return b; }
      console.log("pageSize", b, "kabul edilmedi");
    }
    return null;
  }
  async function altBirimler(id) {
    const bulunan = new Map();
    for (let sayfa = 1; sayfa <= 2000; sayfa++) {
      const j = await al(katYolu(id, sayfaBoyutu, sayfa));
      if (!j) break;
      const once = bulunan.size;
      birimleriBul(j).forEach((b) => { if (b.id !== String(id)) bulunan.set(b.id, b); });
      if (bulunan.size === once) break;      // yeni birim gelmediyse sayfalar bitti
    }
    return [...bulunan.values()];
  }

  async function havuz(isler, fn) {
    let i = 0;
    await Promise.all(Array.from({ length: ESZAMAN }, async () => {
      while (i < isler.length) { const n = i++; await fn(isler[n], n); }
    }));
  }

  console.log("Belediye listesi alınıyor…", TARIH);
  sayfaBoyutu = await sayfaBoyutuBul(KOK);
  if (!sayfaBoyutu) {
    console.error("Sunucu hiçbir sayfa boyutunu kabul etmedi. Sayfadaki 'Belediyeler' bölümünün birim numarasını kontrol edin.");
    return;
  }
  const ilk = await al(katYolu(KOK, sayfaBoyutu, 1));
  console.log("İlk yanıt (yapıyı görmek için, bunu Claude'a gönderin):\n" + JSON.stringify(ilk).slice(0, 3000));
  const belediyeler = new Map();
  let kuyruk = (await altBirimler(KOK)).filter((b) => belediyeMi(b.ad));
  kuyruk.forEach((b) => belediyeler.set(b.id, b));
  console.log("Kök birimde", kuyruk.length, "belediye bulundu.");

  while (ALT_BIRIMLERE_IN && kuyruk.length) {
    const yeni = [];
    await havuz(kuyruk, async (b, n) => {
      for (const a of await altBirimler(b.id)) {
        if (belediyeMi(a.ad) && !belediyeler.has(a.id)) { belediyeler.set(a.id, a); yeni.push(a); }
      }
      if (n % 100 === 0) console.log(`alt birimler: ${n}/${kuyruk.length}, toplam ${belediyeler.size}`);
    });
    console.log("Alt birimlerden", yeni.length, "belediye daha bulundu.");
    kuyruk = yeni;
  }

  // Künyeler
  const liste = [...belediyeler.values()];
  const duz = (o, on = "", c = {}) => {
    if (o && typeof o === "object") Object.entries(o).forEach(([k, v]) => duz(v, on ? on + "." + k : k, c));
    else if (o !== null && o !== undefined && o !== "") c[on] = String(o);
    return c;
  };
  const bul = (d, re) => { const k = Object.keys(d).find((k) => re.test(k.split(".").pop())); return k ? d[k] : ""; };
  const WEB = /^(https?:\/\/|www\.)|\.(bel|gov|k12)\.tr(\/|$)|\.(com|org|net)(\.tr)?(\/|$)|\.[a-z]+\/?$/i;

  await havuz(liste, async (b, n) => {
    const k = await al(`/birimkunye?birimId=${b.id}&kilometreTasiTarih=${TARIH}`);
    const d = k ? duz(k) : {};
    const webK = Object.keys(d).find((x) => /web|site|url|internet/i.test(x) && WEB.test(d[x].trim()))
      || Object.keys(d).find((x) => !/mail|posta/i.test(x) && /^(https?:\/\/|www\.)/i.test(d[x].trim()));
    b.web = webK ? d[webK].trim() : "";
    b.il = bul(d, /^il(Adi|Ad)?$/i);
    b.ilce = bul(d, /^ilce(Adi|Ad)?$/i);
    b.eposta = bul(d, /e?-?posta|mail/i);
    b.telefon = bul(d, /telefon|tel$/i);
    b.kunye = k ? JSON.stringify(k) : "";
    if (n % 100 === 0) console.log(`künye: ${n}/${liste.length}`);
  });

  const alanlar = ["id", "ad", "web", "il", "ilce", "eposta", "telefon", "kunye"];
  const hucre = (v) => '"' + String(v ?? "").replace(/"/g, '""') + '"';
  const csv = "﻿" + [alanlar.join(";"), ...liste.map((b) => alanlar.map((a) => hucre(b[a])).join(";"))].join("\r\n");

  const indir = (ad, icerik, tur) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([icerik], { type: tur }));
    a.download = ad; document.body.appendChild(a); a.click(); a.remove();
  };
  indir("detsis_belediyeler.csv", csv, "text/csv;charset=utf-8");
  indir("detsis_ornek.json", JSON.stringify(ornekler, null, 1), "application/json");
  console.log(`Bitti: ${liste.length} belediye, ${liste.filter((b) => b.web).length} tanesinde web adresi var.`);
})();
