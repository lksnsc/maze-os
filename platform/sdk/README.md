# Maze SDK v0.1 (Fase 2)

API para apps `.mzp`. O app nunca toca em socket, arquivo de
política ou `/vault` direto: tudo passa pelo SDK, que fala com os
serviços de sistema via Maze IPC v1. A identidade do app vem do
ambiente (`MAZE_APP_ID` / `MAZE_APP_HOME`, colocados pelo sandbox)
e do uid (SO_PEERCRED, conferido pelo daemon) — nunca do que o app
afirma ser.

## Uso

```c
#include "maze_sdk.h"

maze_sdk_init();                                  /* le o ambiente */
maze_sdk_perm_check("network");                   /* 1 = permitido, 0 = negado */
maze_sdk_vault_seal("chave", "frase", "segredo");
maze_sdk_vault_unseal("chave", "frase", buf, sizeof buf);
maze_sdk_net_request("10.0.2.2", 18080, "/x.txt", buf, sizeof buf);
```

## API

| Função | Retorno |
|---|---|
| `maze_sdk_init()` | 0 ou -1 (sem `MAZE_APP_ID`: o app não está sob o sandbox; as chamadas passam a responder como "app desconhecido" no daemon) |
| `maze_sdk_app_id()` / `maze_sdk_app_home()` | id e diretório do app (do ambiente). Nunca NULL após init. |
| `maze_sdk_ipc_call(service, method, payload, reply, reply_len)` | Chamada IPC genérica: serviço/método/payload de texto, resposta terminada em NUL. 0 ou -1. |
| `maze_sdk_perm_check(permission)` | Permissão declarada: 1 = permitida, 0 = negada, -1 = erro de IPC. |
| `maze_sdk_perm_audit(event)` | Registra um evento de auditoria no Permission Manager (ex.: tentativa de acesso bloqueada). 0 ou -1. |
| `maze_sdk_vault_seal(name, passphrase, plaintext)` | Grava segredo no Crypto Vault. 0 ou -1. O texto claro não pode conter `\|`, newline ou `\r`. |
| `maze_sdk_vault_unseal(name, passphrase, out, out_len)` | Lê segredo do Crypto Vault. 0 ou -1 (frase errada = -1, nunca devolve lixo). |
| `maze_sdk_net_request(host, port, path, out, out_len)` | Rede via firewall: 0 = permitido (corpo em `out`), 1 = negado pela regra, -1 = erro de IPC ou de busca. |

## Build

```sh
aarch64-linux-gnu-gcc -static -O2 -Wall \
  -Iplatform/ipc -Iplatform/security -Iplatform/sdk -Iplatform/network \
  -o meu-app main.c platform/sdk/maze_sdk.c platform/ipc/maze_ipc.c
```

Ou linke contra a biblioteca estática `out/libmaze_sdk.a`
(gerada por `build/build-emulator-image.sh`):

```sh
aarch64-linux-gnu-gcc -static -O2 -Wall \
  -Iplatform/sdk -o meu-app main.c out/libmaze_sdk.a
```

Depois empacote com `tools/mzp.py pack` (o manifesto declara as
permissões em `permissions_requested`; sem declarar, o acesso é
negado — ver `apps/hello-sdk/maze.json`).

## Exemplo

`apps/hello-sdk/` — `studio.nsc.maze.hellosdk` 0.1.0, entry nativo
`main`, permissões `network` e `vault`. Modos de teste:
`permissions`, `sandbox`, `vault`, `network`, `sdk`. Provas de
execução no guest em `docs/EMULATOR_TEST.md` ("Fase 2 — sistema
mínimo").

## Limites da v0.1

- Só as APIs acima existem. Não há kit de UI/compositor ainda —
  apps nativos hoje são binários de linha de comando rodados pelo
  sandbox; a interface gráfica é trabalho de fase posterior.
- Rede só por literais IP (sem DNS no guest) e só GET, até 2048
  bytes de corpo.
- O cofre não aceita `|`, newline ou `\r` no texto claro (limite do
  protocolo de texto do IPC v1).
