// Maze OS — Weather proxy (Cloudflare Worker)
// A chave do OpenWeatherMap vive como SEGREDO do Worker (OWM_API_KEY) e
// NUNCA aparece no código do cliente. O PWA/artefato chama este Worker;
// o Worker repassa ao OpenWeatherMap e devolve o JSON.
//
// Rotas espelhadas (o cliente só troca a base da URL):
//   GET /data/2.5/weather?lat=..&lon=..&units=metric&lang=pt_br
//   GET /data/2.5/forecast?lat=..&lon=..&units=metric&lang=pt_br
// Respostas em cache por 10 min por coordenada (protege a cota da API).

const OWM_BASE = "https://api.openweathermap.org";
const ALLOWED = new Set(["/data/2.5/weather", "/data/2.5/forecast"]);
const CACHE_TTL = 600; // 10 minutos

function corsHeaders() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Cache-Control": "no-store",
  };
}

function jsonError(message, status) {
  return new Response(JSON.stringify({ error: message }), {
    status,
    headers: { "Content-Type": "application/json", ...corsHeaders() },
  });
}

export default {
  async fetch(request, env, ctx) {
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders() });
    }
    if (request.method !== "GET") return jsonError("method not allowed", 405);

    const url = new URL(request.url);
    if (!ALLOWED.has(url.pathname)) return jsonError("unknown path", 404);

    const lat = parseFloat(url.searchParams.get("lat"));
    const lon = parseFloat(url.searchParams.get("lon"));
    if (!Number.isFinite(lat) || !Number.isFinite(lon) || lat < -90 || lat > 90 || lon < -180 || lon > 180) {
      return jsonError("lat/lon inválidos", 400);
    }
    if (!env.OWM_API_KEY) return jsonError("OWM_API_KEY não configurado no Worker", 500);

    // Cache por 10 min, chaveado pela URL do proxy (sem a chave da API).
    const cache = caches.default;
    const cacheKey = new Request(url.toString(), { method: "GET" });
    let res = await cache.match(cacheKey);
    if (!res) {
      const owm = new URL(OWM_BASE + url.pathname);
      owm.searchParams.set("lat", String(lat));
      owm.searchParams.set("lon", String(lon));
      owm.searchParams.set("appid", env.OWM_API_KEY);
      owm.searchParams.set("units", url.searchParams.get("units") || "metric");
      owm.searchParams.set("lang", url.searchParams.get("lang") || "pt_br");
      res = await fetch(owm.toString(), { headers: { Accept: "application/json" } });
      if (res.ok) {
        const fresh = new Response(res.body, res);
        fresh.headers.set("Cache-Control", "public, max-age=" + CACHE_TTL);
        ctx.waitUntil(cache.put(cacheKey, fresh.clone()));
        res = fresh;
      }
    }

    const out = new Response(res.body, res);
    out.headers.set("Content-Type", "application/json");
    const h = corsHeaders();
    for (const [k, v] of Object.entries(h)) out.headers.set(k, v);
    return out;
  },
};
