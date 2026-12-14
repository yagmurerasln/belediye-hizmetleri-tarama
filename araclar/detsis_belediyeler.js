// DETSİS'teki belediyeleri ve künye bilgilerini (web adresi dahil) CSV olarak indirir.
//
// Kullanım:
//   1. Tarayıcıda https://detsis.gov.tr/birim/24350161/24350161/<bugünün tarihi> sayfasını açın.
//   2. F12 → Console sekmesine bu dosyanın tamamını yapıştırıp Enter'a basın.
//      (Chrome ilk seferde "allow pasting" yazmanızı isteyebilir.)
//   3. Bitince "detsis_belediyeler.csv" ve yanıt örnekleri ("detsis_ornek.json") iner.
//
// DETSİS sunucusu yurt dışı IP adreslerini kabul etmediği için betik tarayıcıda (Türkiye'den) çalışır.
//
// API (yetkiliapi.detsis.gov.tr/api/backoffice/unauthorizedaccessdata):
//   kategorikbirimler/<tarih>/<birimId>?pageSize=&page=  → {page, pageSize, totalCount, data: [birim...]}
//     birim: birimId, birimAdi, kategoriGrubuMu, birimUavtIlAdi, birimUavtIlceAdi...
//   birimkunye?birimId=&kilometreTasiTarih=               → birimin künyesi (web adresi burada)
// 24350161 (Mahalli idareler) → 82150602 "Belediyeler" → belediyeler / belediye grupları.

(async () => {
  const BELEDIYELER = 82150602;               // DETSİS'te "Belediyeler" birimi
  const TARIH = new Date().toLocaleDateString("sv-SE", { timeZone: "Europe/Istanbul" });
  const API = "https://yetkiliapi.detsis.gov.tr/api/backoffice/unauthorizedaccessdata";
  const SAYFA_BOYUTLARI = [100, 50, 20, 10, 5, 3];  // sunucu büyük sayfada 500 hatası veriyor
  const ESZAMAN = 6;                          // aynı anda en fazla bu kadar istek
  // Belediyelerin altında başka belediye var mı diye bakar. İlk tam taramada (1407 belediye) alt birimlerden
  // yeni belediye çıkmadı; süreyi yarıya indirmek için kapalı.
  const ALT_BIRIMLERE_IN = false;
  const ZAMAN_ASIMI = 20000;                  // ms; ağ değişince takılan isteği keser
  const DENEME = 8;

  // Başarılı yanıtlar sekmede saklanır: betik yarıda kalırsa aynı sekmede yeniden yapıştırınca kaldığı yerden sürer.
  const onbellek = (window.__detsisOnbellek ||= new Map());
  if (onbellek.size) console.log("Önceki çalıştırmadan", onbellek.size, "yanıt kullanılacak.");

  const ornekler = {};
  async function al(yol, deneme = DENEME) {
    if (onbellek.has(yol)) return structuredClone(onbellek.get(yol));
    for (let i = 1; ; i++) {
      try {
        const r = await fetch(API + yol, {
          headers: { accept: "application/json, text/plain, */*", "accept-version": "v1" },
          credentials: "omit",
          signal: AbortSignal.timeout(ZAMAN_ASIMI),
        });
        if (!r.ok) throw new Error("HTTP " + r.status);
        const j = await r.json();
        onbellek.set(yol, structuredClone(j));
        const tur = yol.split("?")[0].split("/")[1];
        (ornekler[tur] ||= []).length < 5 && ornekler[tur].push({ yol, yanit: structuredClone(j) });
        return j;
      } catch (e) {
        if (i >= deneme) { if (deneme > 1) console.warn("alınamadı:", yol, e.message); return null; }
        if (deneme > 1 && i >= 2) console.log(`yeniden deneniyor (${i}/${deneme - 1}):`, yol, e.message);
        await new Promise((s) => setTimeout(s, Math.min(1000 * 2 ** (i - 1), 15000)));
      }
    }
  }

  async function havuz(isler, fn) {
    let i = 0;
    await Promise.all(Array.from({ length: ESZAMAN }, async () => {
      while (i < isler.length) { const n = i++; await fn(isler[n], n); }
    }));
  }

  const katYolu = (id, boyut, sayfa) => `/kategorikbirimler/${TARIH}/${id}?pageSize=${boyut}&page=${sayfa}`;
  let boyut = null;
  for (const b of SAYFA_BOYUTLARI) {
    if (await al(katYolu(BELEDIYELER, b, 1), 1)) { boyut = b; break; }
  }
  if (!boyut) { console.error("Sunucu hiçbir sayfa boyutunu kabul etmedi."); return; }
  console.log("Sayfa boyutu:", boyut, "· tarih:", TARIH);

  // Bir birimin bütün alt birimleri (totalCount'a göre bütün sayfalar).
  async function altBirimler(id) {
    const ilk = await al(katYolu(id, boyut, 1));
    if (!ilk || !Array.isArray(ilk.data)) return [];
    const liste = [...ilk.data];
    const sayfaSayisi = Math.ceil((ilk.totalCount || 0) / boyut);
    const sayfalar = Array.from({ length: Math.max(0, sayfaSayisi - 1) }, (_, i) => i + 2);
    await havuz(sayfalar, async (s) => {
      const j = await al(katYolu(id, boyut, s));
      if (j && Array.isArray(j.data)) liste.push(...j.data);
    });
    return liste;
  }

  const ad = (b) => (b.birimAdi || b.kategoriAdi || "").trim();
  // "X Belediyesi" / "X Belediye Başkanlığı" → belediye. "Belde Belediyeleri" gibi gruplar → içine girilir.
  // Adlar büyük harfle de gelir ("BELEDİYESİ"); /i Türkçe İ'yi i saymadığı için önce küçük harfe çevrilir.
  const kucuk = (b) => ad(b).toLocaleLowerCase("tr");
  const belediyeMi = (b) => /belediye(si)?(\s+başkanlığı)?\s*$/.test(kucuk(b)) && !/belediyeler/.test(kucuk(b));
  const grupMu = (b) => b.kategoriGrubuMu || /belediyeler/.test(kucuk(b));

  const belediyeler = new Map();
  const gezilen = new Set([String(BELEDIYELER)]);
  const digerleri = new Map();               // belediye olmayan, atlanan birimler (kontrol için)
  // Bir belediyenin altında yalnız belediyeler ve "… Belediyeleri" grupları izlenir; müdürlüklere inilmez.
  let kuyruk = [{ id: BELEDIYELER, belediyeAlti: false }];
  let derinlik = 0;
  while (kuyruk.length && derinlik < 5) {
    const sonraki = [];
    await havuz(kuyruk, async ({ id, belediyeAlti }, n) => {
      for (const b of await altBirimler(id)) {
        if (!b.birimId) { digerleri.set(ad(b), "birimId yok"); continue; }
        const bid = String(b.birimId);
        if (belediyeMi(b)) {
          if (!belediyeler.has(bid)) belediyeler.set(bid, b);
          if (ALT_BIRIMLERE_IN && !gezilen.has(bid)) { gezilen.add(bid); sonraki.push({ id: bid, belediyeAlti: true }); }
        } else if (belediyeAlti ? /belediyeler/.test(kucuk(b)) : grupMu(b)) {
          if (!gezilen.has(bid)) { gezilen.add(bid); sonraki.push({ id: bid, belediyeAlti }); }
        } else if (!belediyeAlti) digerleri.set(ad(b), bid);
      }
      if (n % 100 === 0) console.log(`seviye ${derinlik}: ${n}/${kuyruk.length} · ${belediyeler.size} belediye`);
    });
    console.log(`seviye ${derinlik} bitti · ${belediyeler.size} belediye`);
    kuyruk = sonraki;
    derinlik++;
  }

  // Künyeler
  const liste = [...belediyeler.values()];
  const duz = (o, on = "", c = {}) => {
    if (o && typeof o === "object") Object.entries(o).forEach(([k, v]) => duz(v, on ? on + "." + k : k, c));
    else if (o !== null && o !== undefined && o !== "") c[on] = String(o);
    return c;
  };
  const bul = (d, re) => { const k = Object.keys(d).find((k) => re.test(k.split(".").pop())); return k ? d[k] : ""; };
  const WEB = /^(https?:\/\/|www\.)|\.(bel|gov|k12)\.tr(\/|$)|\.(com|org|net|tr|istanbul)\/?$/i;

  await havuz(liste, async (b, n) => {
    const k = await al(`/birimkunye?birimId=${b.birimId}&kilometreTasiTarih=${TARIH}`);
    const d = k ? duz(k) : {};
    delete d.message;
    for (const x of Object.keys(d)) if (/logo|bytearray/i.test(x)) delete d[x];
    const webK = Object.keys(d).find((x) => /web|site|url|internet/i.test(x) && WEB.test(d[x].trim()))
      || Object.keys(d).find((x) => !/mail|posta/i.test(x) && /^(https?:\/\/|www\.)/i.test(d[x].trim()));
    b.web = webK ? d[webK].trim() : "";
    b.eposta = bul(d, /e?-?posta|mail/i);
    b.telefon = bul(d, /telefon|tel$/i);
    b.kunye = JSON.stringify(d);
    if (n % 100 === 0) console.log(`künye: ${n}/${liste.length}`);
  });

  const satir = (b) => [b.birimId, ad(b), b.web, b.birimUavtIlAdi, b.birimUavtIlceAdi, b.eposta, b.telefon, b.kunye];
  const basliklar = ["birim_id", "ad", "web", "il", "ilce", "eposta", "telefon", "kunye"];
  const hucre = (v) => '"' + String(v ?? "").replace(/"/g, '""') + '"';
  const csv = "﻿" + [basliklar, ...liste.map(satir)].map((r) => r.map(hucre).join(";")).join("\r\n");

  const indir = (dosya, icerik, tur) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([icerik], { type: tur }));
    a.download = dosya; document.body.appendChild(a); a.click(); a.remove();
  };
  indir("detsis_belediyeler.csv", csv, "text/csv;charset=utf-8");
  indir("detsis_ornek.json", JSON.stringify({ ornekler, atlanan_birimler: Object.fromEntries(digerleri) }, null, 1),
    "application/json");
  console.log(`Bitti: ${liste.length} belediye, ${liste.filter((b) => b.web).length} tanesinde web adresi var.`);
  console.log("Atlanan (belediye sayılmayan) birim adlarından örnekler:", [...digerleri.keys()].slice(0, 30));
})();
