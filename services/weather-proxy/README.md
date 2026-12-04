# Maze OS — Weather proxy (Cloudflare Worker)

Proxy do OpenWeatherMap para o app de Clima. A chave da API vive como
segredo do Worker (`OWM_API_KEY`) e **nunca** aparece no código do cliente
(PWA/artefato), que é público.

## Rotas (espelham o OpenWeatherMap — o cliente só troca a base da URL)

- `GET /data/2.5/weather?lat=..&lon=..&units=metric&lang=pt_br`
- `GET /data/2.5/forecast?lat=..&lon=..&units=metric&lang=pt_br`

Respostas em cache por 10 min por coordenada (protege a cota da API).
Qualquer `appid` enviado pelo cliente é ignorado; só o segredo vale.

## Deploy (na máquina com Wrangler)

```sh
cd services/weather-proxy
wrangler login
wrangler secret put OWM_API_KEY   # colar a chave NOVA do OpenWeatherMap
wrangler deploy
```

A URL fica em algo como `https://maze-weather-proxy.<subdomínio>.workers.dev`.
Depois do deploy, aponte o cliente para ela (veja abaixo).

## Uso no cliente

No `index.html` (e no artefato), o Clima usa uma base configurável:

```js
var OWM_PROXY = "https://maze-weather-proxy.<subdomínio>.workers.dev";
```

- Com `OWM_PROXY` definido: `wxFetchReal` busca
  `OWM_PROXY + "/data/2.5/weather?lat=..&lon=..&units=metric&lang=pt_br"`
  (e o `/forecast`) — sem `appid` no cliente.
- Com `OWM_PROXY` vazio: demonstração local, sem chamada de rede.

## Chave

Use **sempre uma chave nova**: a chave anterior foi exposta numa build
intermediária e no chat — gere outra no painel do OpenWeatherMap e apague
a antiga. Nunca escreva a chave em código, docs ou README.
