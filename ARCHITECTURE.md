# Maze OS — Arquitetura v0.1.0-base

Data: 2026-12-04
Autor: NSC Studios / Lucas Nascimento
Status: Fase 0 — base aprovada para implementação

## 1. Visão

Criar um sistema operacional móvel completo, independente do Android/AOSP,
construído sobre kernel Linux ARM64, com plataforma própria de hardware,
suíte própria de aplicativos e compatibilidade própria.

O Maze OS não tenta ser “Android sem Google”. Ele tenta ser outra coisa:
um SO onde privacidade e segurança são propriedades da arquitetura,
não recursos adicionados depois.

## 2. Camadas

```
┌─────────────────────────────────────────────────┐
│  Apps Maze (.mzp)                           │
│  Launcher · Phone · Messages · Browser · Camera │
│  Files · Settings · Store                       │
├─────────────────────────────────────────────────┤
│  Maze SDK / Runtime                             │
│  UI Toolkit · App Lifecycle · Permissions API   │
├─────────────────────────────────────────────────┤
│  Serviços de Sistema                            │
│  Permission Manager · Sandbox · Crypto Vault    │
│  Network Firewall · Update Manager · Media      │
├─────────────────────────────────────────────────┤
│  Maze HAL                                       │
│  Display · Audio · Radio · Sensors · GPU        │
│  Camera · Storage · Power · NPU                 │
├─────────────────────────────────────────────────┤
│  Maze IPC + maze-init (PID 1)                   │
├─────────────────────────────────────────────────┤
│  Kernel Linux ARM64 — maze_defconfig            │
│  + Verified Boot + LSM + namespaces + seccomp   │
├─────────────────────────────────────────────────┤
│  Hardware                                       │
│  Qualcomm · Exynos · MediaTek · Kirin · UNISOC  │
└─────────────────────────────────────────────────┘
```

Regra de ouro: **uma camada só fala com a camada imediatamente abaixo,
através de uma interface definida. App nunca acessa kernel ou hardware direto.**

## 3. Kernel — Linux ARM64-mobile, original

- Base: Linux LTS **6.12** (a fixar na primeira compilação real), `ARCH=arm64`.
- Configuração: `kernel/configs/maze_defconfig`.
- Sem patches Android obrigatórios. Sem Binder, Ashmem ou Wakelocks do Android no núcleo.
  Se um dia for preciso um container de compatibilidade isolado, ele vive
  fora do núcleo, como processo comum, não como parte do SO.
- Habilitado por padrão:
  - `CONFIG_ARM64`, `CONFIG_SMP`, `CONFIG_KVM` (emulador)
  - Namespaces: PID, NET, MNT, UTS, IPC, USER, CGROUP
  - Seccomp + `CONFIG_SECCOMP_FILTER`
  - LSM: SELinux **ou** AppArmor — decisão na Fase 1. Recomendação inicial: SELinux em modo enforcing, política mínima Maze.
  - `CONFIG_DM_VERITY`, `CONFIG_DM_CRYPT`, `CONFIG_FSCRYPT`
  - `CONFIG_MODULE_SIG`, módulos assinados apenas
  - `CONFIG_VIRTIO`, `CONFIG_VIRTIO_GPU`, `CONFIG_VIRTIO_NET` (emulador)
  - `CONFIG_DRM`, `CONFIG_DRM_MSM` / `CONFIG_DRM_PANFROST` etc. só via HAL, por SoC
- Desabilitado por padrão: tudo que vaza informação, debug em produção,
  módulos não assinados, acesso direto a `/dev/mem` e similares.
- Device Tree por SoC/família, nunca um DT genérico para “todos os celulares”.
  Cada aparelho real precisa de um BSP próprio na Fase 4.

Boot:
```
Bootloader (U-Boot / UEFI) → Verified Boot → Kernel → initramfs → maze-init
```

## 4. maze-init (PID 1) — `platform/init/`

Responsabilidades, e só elas:
1. Montar filesystems essenciais (`/proc`, `/sys`, `/dev`, `/system` read-only, `/data` criptografado).
2. Verificar assinatura do sistema antes de subir serviços.
3. Subir serviços na ordem: crypto → HAL → permission manager → network → UI.
4. Supervisionar serviços (restart com limite, sem loop infinito).
5. Desligar/reiniciar de forma limpa.

Não é systemd, não é init Android. É um init mínimo, em C, auditável,
com menos de 2.000 linhas na v0.1. O esqueleto está em `platform/init/maze_init.c`.

**Implementado (Fase 1, 2026-12-04):** maze-init v0.3.0 monta o layout
completo de partições (`docs/PARTITIONS.md`), supervisiona serviços
(`run_supervised_service`: restart com limite, falha registrada e
contida, nunca trava o boot) e é dono do estado de energia — o runtime
termina com status e o init decide desligar ou reiniciar. Flags de
teste via linha de comando do kernel: `maze.boot=1` (reinicia após o
runtime OK), `maze.failtest=1` (roda o serviço de teste de falha
antes do runtime). Testes: `tests/phase1-reboot.sh`,
`tests/phase1-failtest.sh` — ver `docs/EMULATOR_TEST.md`.

## 5. Maze IPC — `platform/ipc/`

- Transporte: Unix sockets + memória compartilhada, com autenticação por UID do chamador.
- Toda chamada carrega: quem chama, qual serviço, qual operação, qual permissão.
- Sem chamada anônima. Sem broadcast irrestrito.
- Serviços expõem uma interface versionada, ex.: `maze.permission.v1`, `maze.camera.v1`.
- O IPC registra chamadas sensíveis em log local auditável, sem enviar para fora.

**Implementado na Fase 1 (2026-12-04):** transporte Unix stream socket
em `platform/ipc/maze_ipc.c` (header `maze_ipc_header_t` + payload, leitura
e escrita exatas; ordem de bytes do host, mesma máquina). O servidor
confere a identidade do par com `SO_PEERCRED` (uid/pid preenchidos pelo
kernel, não pelo chamador). Serviço de teste `maze.hal.v1` (método `info`)
e cliente de teste em `platform/ipc/test/`; teste no host + guest em
`tests/phase1-ipc.sh`. Requer `CONFIG_UNIX=y` no kernel (adicionado ao
`maze_defconfig` na build 4 — sem ele, `socket(AF_UNIX)` falha e o IPC
não funciona; ver `docs/EMULATOR_TEST.md`).

## 6. Maze HAL — `platform/hal/`

A HAL é o contrato entre sistema e hardware. É o que permite o mesmo Maze OS
rodar em SoCs diferentes sem virar um port.

Interface em `platform/hal/include/maze_hal.h`:

```c
maze_hal_display_t   // modo, brilho, vsync, composição
maze_hal_audio_t     // entrada/saída, rota, volume
maze_hal_radio_t     // celular, Wi-Fi, Bluetooth — sempre via serviço, nunca direto
maze_hal_sensors_t   // acelerômetro, giroscópio, luz, proximidade
maze_hal_gpu_t       // contexto gráfico, via DRM/Mesa
maze_hal_camera_t    // captura, via ISP do SoC
maze_hal_power_t     // bateria, carga, estados de energia
maze_hal_storage_t   // criptografia, TRIM, saúde
```

Cada SoC implementa a HAL como plugin:
```
platform/hal/soc/qualcomm/
platform/hal/soc/exynos/
platform/hal/soc/mediatek/
platform/hal/soc/kirin/
platform/hal/soc/unisoc/
```

Regras:
- Nenhum plugin HAL acessa rede.
- Nenhum plugin HAL executa código não assinado.
- Falha de um plugin não derruba o sistema — o serviço marca o hardware como indisponível.
- No emulador, a HAL é `virtio`: `virtio-gpu`, `virtio-net`, `virtio-blk`, sem SoC real.

**Implementado na Fase 1 (2026-12-04):** backend `virtio`
(`platform/hal/virtio/maze_hal_virtio.c`, v1.0.0) — detecta dispositivos
PCI virtio (vendor `0x1af4`) via sysfs; `maze_hal_init()` só retorna OK
se houver ao menos um; `get_info()` devolve `soc=MAZE_SOC_VIRTIO`.
Display/áudio/power/storage retornam `NOT_SUPPORTED` quando o dispositivo
não existe no guest (sem GPU/DRM, sem bateria, sem som, sem disco
virtio-blk no QEMU virt padrão) — o que não existe é reportado como
indisponível, nunca inventado. Testado via IPC `maze.hal.v1`
(`tests/phase1-ipc.sh`).

Detalhe por SoC em `docs/SOC_SUPPORT.md`.

## 7. Serviços de sistema — `system/`

| Serviço | Função |
|---|---|
| Permission Manager | Concede/nega/revoga. Permissão é temporária, por uso, com expiração. |
| Sandbox Manager | Cria namespaces + seccomp + política LSM por app. |
| Crypto Vault | Chaves no Keystore Maze, nunca em arquivo comum. |
| Network Service + Firewall | Todo tráfego passa por firewall. Bloqueio por app, por domínio, por padrão. Sem bypass. |
| Media Service | Áudio/vídeo via HAL, com permissão explícita. |
| Location Service | Localização só com permissão ativa, com modo aproximado por padrão. |
| Update Manager | Update A/B assinado, rollback automático se falhar. |
| Store Service | Instala `.mzp` só assinado e verificado. Sem instalação silenciosa. |

Todos rodam como usuários separados, com o mínimo de privilégio.
Nenhum serviço roda como root depois do boot, exceto o init.

## 8. Runtime e apps — formato `.mzp`

Especificação completa: `docs/APP_FORMAT_MZP.md`. Ferramenta: `tools/mzp.py` (`pack` / `verify` / `info`).
App de exemplo: `apps/launcher/` → `out/launcher.mzp`.

- App Maze = pacote assinado com manifesto declarativo.
- Manifesto (`runtime/sdk/maze_app_manifest.json` — exemplo):
  - id, nome, versão, autor, assinatura
  - permissões pedidas (e por quê, em texto legível)
  - sem permissão implícita, sem permissão permanente por padrão
- Ciclo de vida: instalado → verificado → sandbox criado → executado → morto sem deixar processo fantasma.
- Linguagens:
  - Sistema / HAL / serviços críticos: **C e Rust**
  - Apps / UI: **Kotlin** (linguagem principal do NSC) via SDK Maze, com UI Toolkit próprio
  - Kernel: **C**
- UI: compositor próprio sobre DRM/KMS + Mesa. Sem depender de SurfaceFlinger.
  Design system Maze: a definir na fase de apps, com base no visual aprovado pelo usuário.

Suíte v1.0 (especificação completa em `docs/NATIVE_APPS.md`):
Telefone (discador + Contatos), Mensagens (SMS, RCS, chat ao vivo),
Navegador (extensões, adblock + VPN), Câmera (foto, vídeo, retrato,
macro, Pro), Calendário, Bloco de notas, Gravador de voz, Arquivos
(ZIP/RAR), Maze Store (protótipo), Música (equalizador), Relógio
(alarme, cronômetro, temporizador, sono, hora mundial), Email,
Calculadora (0 permissões) e Configurações (setores com título, ícone
e subtítulo). Tudo nativo, tudo integrado via SDK/IPC/serviços —
nenhum app acessa outro app ou o hardware diretamente.

Fora do escopo da v1.0: compatibilidade com APK, conta em nuvem, assistente por voz com nuvem.

## 9. Segurança — resumo

Modelo completo em `docs/PRIVACY_SECURITY.md`. Resumo:

- Verified Boot em toda a cadeia.
- `/system` read-only + dm-verity. `/data` criptografado por padrão.
- Sandbox por app: namespaces + seccomp + LSM + filesystem privado.
- Permissões negadas por padrão, concedidas por uso, revogáveis a qualquer momento.
- Sem telemetria, sem analytics, sem ID de publicidade.
- Firewall no sistema, VPN sempre permitida, Tor como opção futura — não como dependência.
- Updates assinados, com rollback.
- Sem root para apps. Sem acesso a `/dev`, câmera, microfone, localização ou contatos sem permissão ativa na tela.

Ameaças assumidas: app malicioso, rede hostil, aparelho roubado, update adulterado.
Ameaças fora do escopo inicial: ataque físico com laboratório, backdoor de hardware do SoC.

## 10. Ambiente de testes — emulador

Alvo da Fase 1:
- QEMU `qemu-system-aarch64`, máquina `virt`, CPU `cortex-a76` ou `max`.
- Kernel Maze + initramfs mínimo + rootfs Maze.
- `virtio-gpu`, `virtio-net`, `virtio-blk`, `virtio-input`.
- Critério de sucesso da Fase 1: **boot até o launcher Maze no emulador, com 0 permissões pedidas no boot.**

Scripts em `emulator/qemu-run.sh`. Nada de hardware real antes de passar no emulador.

## 11. Build — `build/`

- Cross-compile: `aarch64-linux-gnu-`.
- Build reproduzível: mesma entrada, mesma saída, com hash registrado.
- `build/build.sh --check` valida toolchain sem compilar nada de mentira.
- Artefatos da Fase 1: `Image`, `initramfs.cpio.gz`, `rootfs.img`, `maze-emulator.img`.
- Nada é publicado sem assinatura.

## 12. O que NÃO fazer

- Não copiar código do AOSP para “acelerar”.
- Não incluir blob fechado sem isolar, documentar e marcar como risco.
- Não adicionar permissão permanente “só para testar”.
- Não criar conta, nuvem ou telemetria “temporária”.
- Não prometer suporte a um modelo de celular sem BSP e testes naquele modelo.

## 13. Próximos passos (Fase 1)

1. Fixar Linux 6.12 LTS e validar `maze_defconfig` no QEMU. — **feito
   2026-12-04** (fonte Debian 6.12.117; kernel Maze build #4,
   `out/Image-maze`; ALL PASS + regressão em
   `docs/EMULATOR_TEST.md`).
2. Completar `maze-init` até subir serviços mínimos. — **feito
   2026-12-04** (maze-init v0.3.0 como PID 1, supervisor de serviços
   com falha contida, flags `maze.boot`/`maze.failtest`/
   `maze.ipctest`; testes em `docs/EMULATOR_TEST.md`).
3. Implementar HAL `virtio` + IPC v1. — **feito 2026-12-04**
   (backend virtio v1.0.0 + IPC v1 com round-trip no guest;
   `docs/EMULATOR_TEST.md`).
4. Boot até shell Maze no emulador. — **feito 2026-12-04** (boot
   completo com kernel + init + launcher + montagens; regressão
   PASS).
5. Depois: launcher mínimo + Permission Manager. — launcher mínimo
   **feito** (`out/launcher.mzp`, `MAZE LAUNCHER OK`, 0 permissões);
   Permission Manager é trabalho da Fase 2.

Ver `docs/ROADMAP.md`.

## 14. Fase 2 — sistema mínimo (2026-12-04)

Implementado e testado no emulador; provas em
`docs/EMULATOR_TEST.md` ("Fase 2 — sistema mínimo"). Orquestrador:
`tests/phase2-all.sh` (criptografia no host + 5 seções + regressão
da Fase 1). Todos PASS.

### 14.1 Permission Manager — `platform/security/maze_permd.c`

Serviço `maze.permission.v1` (métodos `check`/`grant`/`revoke`/
`list`/`audit`). Política em `/data/permissions/grants/<app-id>`
(uma permissão por linha); sem linha = NEGADO. Grant/revoke só por
uid 0; app só consulta a si mesmo (uid via SO_PEERCRED resolvido no
registro `/data/apps/registry`). Toda decisão é auditada
(`/data/permissions/audit.log` + log serial). Ferramenta:
`maze-permctl` (grant/revoke/check/list). Vocabulário de 12
permissões (`platform/security/maze_permissions.h`, espelhado em
`tools/mzp.py`): as 11 da Fase 1 + `vault`.

### 14.2 Sandbox — `platform/security/maze_sandbox.c`

`maze-sandbox <app-id> <comando...>`. User namespace (app = uid 0
dentro, mapeado para o uid próprio fora; o mapa é escrito pelo pai
via `/proc/<pid>/uid_map` — ver o comentário no código), mount
namespace (coberturas vazias sobre `/vault`, `/data/permissions`,
`/data/network` e apps alheios), network namespace (sem interfaces),
IPC namespace, PID namespace (app = PID 1 dentro). O bloqueio é DAC
+ namespaces: mesmo desmontando a cobertura, `/vault` é 0700 do
root. Violações são registradas pelo app via `permd/audit` (o kernel
não registra negação DAC sem auditd; LSM com auditoria é o caminho
documentado para o hardware). `/proc` dentro do sandbox ainda mostra
o namespace de PID do host (cosmético; remontar `/proc` por app é
passo futuro); `/tmp` continua visível como rascunho compartilhado
(não é lugar de segredo).

### 14.3 Crypto Vault — `platform/security/maze_vaultd.c`

Serviço `maze.crypto.v1` (métodos `seal`/`unseal`/`list`). Blob
`/vault/<uid>/<nome>.blob` (0600): `"MZV1"` + salt(16) + iv(16) +
hmac(32) + ciphertext; chave = PBKDF2(passphrase, salt, 4096, 32);
cifra = AES-256-CTR; hmac = HMAC-SHA256(chave, salt||iv||cifra)
(encrypt-then-MAC). Frase errada → HMAC diverge → recusado, nunca
devolve lixo. Primitivas em `platform/security/maze_crypto.c`
(SHA-256, HMAC-SHA256, PBKDF2, AES-256-CTR com S-box gerada em
runtime), verificadas contra 7 vetores conhecidos no host
(`tests/phase2-crypto-host.sh`). Limitação: criptografia no nível do
serviço, sem keystore de hardware e sem FBE por arquivo (o kernel
tem `FS_ENCRYPTION=y` — caminho de produção).

### 14.4 Network + Firewall — `platform/network/maze_netd.c`

Serviço `maze.network.v1` (métodos `request`/`addrule`/`rules`/
`status`). Regras em `/data/network/rules` (`app-id|host|port`).
`request` confere a regra e só então conecta e busca (GET, timeout
5 s, até 2048 bytes); sem regra → `DENIED|sem-regra`, bloqueado e
registrado. `addrule` só por uid 0. Ferramenta: `maze-netctl`.
Limitação: filtragem no nível do serviço (o daemon é o porteiro);
o caminho de produção é netfilter/nftables por app
(`CONFIG_NETFILTER=y` já está no kernel). Rede do guest é só slirp
do QEMU, literais IP (sem DNS).

### 14.5 Maze SDK v0.1 — `platform/sdk/`

`maze_sdk.h` + `maze_sdk.c` (+ `platform/sdk/README.md`): identidade
do app pelo ambiente, chamada IPC, checagem e auditoria de
permissão, cofre e rede. Biblioteca estática `out/libmaze_sdk.a`.
App de exemplo `apps/hello-sdk/` (`studio.nsc.maze.hellosdk` 0.1.0,
permissões `network` e `vault`), empacotado como
`out/hello-sdk.mzp` e instalado no guest pelo instalador genérico
`system/bin/maze-install-app` (verifica hashes/assinatura/manifesto,
atribui o próximo uid a partir de 1101, registra em
`/data/apps/registry`, diretório do app 0700 no uid dele).

### 14.6 Serviços no boot

maze-init v0.4.0 sobe `maze-permd`, `maze-vaultd` e `maze-netd` em
background, supervisionados com restart limitado. O runtime v0.3
espera pelos três sockets antes de testar (`maze.phase2=<secao|all>`
na cmdline). O socket IPC é criado com modo 0666
(`maze_ipc_server_bind()`): qualquer app precisa conseguir conectar;
a segurança está no daemon (SO_PEERCRED + métodos de administração
só para uid 0), não no modo do arquivo.
