/* Maze OS — Service Worker (sw.js, raiz do GitHub Pages)
   Estratégia: NETWORK-FIRST para tudo do próprio domínio.
   A cada abertura do app instalado, a página e os arquivos são buscados
   frescos na rede (cache: no-store); o cache só entra como reserva
   offline. Assim, uma nova publicação no mesmo link aparece ao fechar
   e reabrir o app — sem desinstalar.
   Rotas (v31): a Interface (index.html) e o Status (maze-status.html)
   são páginas distintas no mesmo escopo. Cada navegação é cacheada com
   a sua própria URL e o fallback offline de cada uma é ela mesma. */
var CACHE = "maze-os-v33";
var PAGE = "./";       // este SW vive na raiz do site; a página está no mesmo nível
var CORE = [
  PAGE,
  PAGE + "index.html",
  "./maze-status.html",
  "./manifest.webmanifest",
  "./icon-192.png",
  "./icon-512.png",
  "./icon-maskable-512.png",
  "./apple-touch-icon.png",
  "./ui/sounds/tile.ogg",
  "./ui/sounds/duotone.ogg",
  "./ui/sounds/incoming.ogg",
  "./ui/sounds/upscalling.ogg",
  "./ui/sounds/alarm.ogg"
];

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE).then(function (cache) {
      return Promise.all(CORE.map(function (url) {
        return fetch(url, { cache: "no-store" }).then(function (res) {
          if (res && res.ok) return cache.put(url, res.clone());
        }).catch(function () { /* item indisponível não bloqueia a instalação */ });
      }));
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        if (k.indexOf("maze-os-") === 0 && k !== CACHE) return caches.delete(k);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("message", function (event) {
  if (event.data && event.data.type === "SKIP_WAITING") self.skipWaiting();
  if (event.data && event.data.type === "CHECK_UPDATE") {
    self.registration.update();
  }
});

self.addEventListener("fetch", function (event) {
  var req = event.request;
  if (req.method !== "GET") return;
  var url = new URL(req.url);
  var isNav = req.mode === "navigate";
  var sameOrigin = url.origin === self.location.origin;
  if (!sameOrigin && !/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) return;

  if (isNav || sameOrigin) {
    /* Network-first: sempre tenta a versão publicada mais recente.
       Navegação para o Status é cacheada com a URL dela — nunca como
       index.html — e o fallback offline dela é o próprio Status. */
    var isStatusNav = isNav && url.pathname.indexOf("maze-status.html") !== -1;
    event.respondWith(
      fetch(req, { cache: "no-store" }).then(function (res) {
        if (res && res.ok) {
          var copy = res.clone();
          caches.open(CACHE).then(function (cache) {
            cache.put((isNav && !isStatusNav) ? PAGE + "index.html" : req, copy);
          });
        }
        return res;
      }).catch(function () {
        return caches.match(req).then(function (hit) {
          if (hit) return hit;
          if (isStatusNav) return caches.match("./maze-status.html");
          return caches.match(PAGE + "index.html");
        });
      })
    );
    return;
  }

  /* Fontes do Google: cache-first com revalidação em segundo plano. */
  event.respondWith(
    caches.match(req).then(function (hit) {
      var net = fetch(req).then(function (res) {
        if (res && (res.ok || res.type === "opaque")) {
          var copy = res.clone();
          caches.open(CACHE).then(function (cache) { cache.put(req, copy); });
        }
        return res;
      }).catch(function () { return hit; });
      return hit || net;
    })
  );
});
