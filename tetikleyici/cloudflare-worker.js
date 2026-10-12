// Sitedeki "Şimdi tara" butonundan gelen isteği GitHub Actions'a iletir.
// GitHub token'ı burada (Worker'ın gizli değişkeninde) saklanır; sitede görünmez.
//
// Cloudflare panelinde Worker → Settings → Variables and Secrets:
//   GITHUB_TOKEN  (Secret)  : Sadece bu repo için "Actions: Read and write" yetkili fine-grained token
//   GITHUB_REPO   (Text)    : yagmurerasln/belediye-hizmetleri-tarama
//   IZINLI_ADRES  (Text)    : https://yagmurerasln.github.io
//
// Art arda tetiklemeye karşı koruma workflow tarafındadır (son 30 dakikada tarama yapıldıysa atlanır).

export default {
  async fetch(istek, env) {
    const kaynak = istek.headers.get("Origin") || "";
    const cors = {
      "Access-Control-Allow-Origin": env.IZINLI_ADRES,
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      Vary: "Origin",
    };
    if (istek.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (istek.method !== "POST") return new Response("Sadece POST", { status: 405, headers: cors });
    if (kaynak !== env.IZINLI_ADRES) return new Response("İzin yok", { status: 403, headers: cors });

    const yanit = await fetch(
      `https://api.github.com/repos/${env.GITHUB_REPO}/actions/workflows/tarama.yml/dispatches`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${env.GITHUB_TOKEN}`,
          Accept: "application/vnd.github+json",
          "User-Agent": "belediye-tarama-tetikleyici",
        },
        body: JSON.stringify({ ref: "main", inputs: { kaynak: "site" } }),
      },
    );
    if (!yanit.ok) {
      return new Response(`GitHub hatası: ${yanit.status} ${await yanit.text()}`, { status: 502, headers: cors });
    }
    return new Response(JSON.stringify({ durum: "baslatildi" }), {
      status: 202,
      headers: { ...cors, "Content-Type": "application/json" },
    });
  },
};
