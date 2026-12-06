# Maze — Listagem de componentes e recursos do firmware

> **Documento:** listagem completa de componentes e recursos para a
> formação de um firmware totalmente estável e funcional.
> **Data:** 2026-12-04. **Versão do firmware:** 0.3.0 (API 1) —
> `system/config/version` = `0.3.0`, `system/config/api` = `1`.
>
> **Escopo: smartphones Android em geral, NÃO IMPORTANDO O SoC.**
> O firmware é genérico: a HAL tem plugins por SoC (Qualcomm,
> Exynos, MediaTek, Kirin, UNISOC) + `virtio` para o emulador, mas
> o firmware não depende de um SoC específico e não tem um aparelho
> de referência único — aparelho de referência: **Moto G52 (Snapdragon 680, 4 GB RAM)**. Cada
> modelo real ganha um BSP próprio (ver `docs/SOC_SUPPORT.md`) e só
> entra na lista de "suportado" depois de boot + testes naquele
> hardware. O núcleo é virgem: o pacote recebe os dados personalizados por fabricante e modelo, sem que o núcleo seja construído para um aparelho específico (ordem do Lucas, 2026-12-05).
>
> **Meta: firmware utilizável no dia a dia** — interface completa,
> gerenciamento total do sistema (imagem, áudio, câmeras, redes,
> sensores), segurança, navegação, rede (protocolos, DNS, VPN,
> email), NFC, USB (leitura/escrita), atualizações e Maze Security
> acessível pelo usuário. Hoje o firmware roda no emulador; os
> módulos de hardware e de uso diário estão listados na seção
> "Uso diário" e os bloqueios na §12.
>
> **O que NÃO é componente do firmware (não listado como tal):**
> o proxy do Clima (Cloudflare Worker) é infra de desenvolvimento
> para o protótipo — não faz parte do SO. O SO não tem canal web:
> nada de PWA, GitHub, Chrome ou navegador como componente do
> sistema.
>
> **Como ler os status:** **presente** = implementado e testado no
> emulador com log; **parcial** = implementado com limitação
> conhecida ou só no nível de desenho/simulação; **ausente** = não
> existe ainda. Nada aqui é promessa — o que falta está na §12.

## Medida atual do firmware (2026-12-04)

Pacote OTA do **emulador** medido por zip real (`zip -9` sobre o
conteúdo do firmware): **26.184.907 bytes (~26 MB, ~25 MiB)**;
descompactado ~42 MB. Composição: kernel 12,3 MB + initramfs
14,1 MB + 13 apps 9,7 MB + componentes 6,2 MB + drivers 0,8 MB +
animações 0,01 MB. Sem blobs de aparelho real; no hardware real o
pacote pesa mais (firmwares de GPU, modem e câmera do BSP).
`/data`, `/cache`, `/vault` e `/user` são runtime/dados e não entram
no firmware. O formato do pacote OTA é `.mzf` (Maze Firmware,
`docs/MZF_FORMAT.md`) — o zip acima foi o veículo de medição
pré-`.mzf`; o pacote de atualização do Maze é `.mzf`, não zip.

---

## 1. Kernel

| Item | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Linux 6.12.117 LTS, `ARCH=arm64` | **presente** | `out/Image-maze` (13.249.024 bytes, build **#21**, `#21 SMP Sun Dec  6 18:07:11 UTC 2026`, SHA256 `ab2502bc…`); build #19 preservada em `out/Image-maze-build19`, build #14 em `out/Image-maze-build14`, build #12 em `out/Image-maze-build12`, build #10 em `out/Image-maze-build10`, build #8 em `out/Image-maze-build8`, build #5 em `out/Image-maze-build5` | Nada — baseline **CONGELADA em 2026-12-06** (regressão + estabilidade + reprodutibilidade provadas sobre a build #21, ver §12.1) |
| Fonte Debian 6.12.117 assinada via apt | **presente** | `kernel/linux/` (com `debian/`, sem `.git`); tarball + `.dsc` preservados em `kernel/` | Nada — fonte fixada. A rota kernel.org está fechada por decisão do Lucas (clone descartado sem processar) |
| `maze_defconfig` | **presente** | `kernel/configs/maze_defconfig` — auditoria 2026-12-06: 84 opções, 0 divergências reais (step 0.5: `CONFIG_SWAP=y` + `CONFIG_PSI=y`); `CONFIG_DRM_MSM=n` removido (símbolo invisível sem o SoC correspondente); `CONFIG_LOCALVERSION_AUTO=n` adicionado | Nada no emulador. Drivers por SoC entram no defconfig do BSP daquele aparelho, não aqui |
| Namespaces (USER/PID/NET/UTS/IPC) | **presente** | `CONFIG_NAMESPACES`, `CONFIG_USER_NS`, `CONFIG_PID_NS`, `CONFIG_NET_NS`, `CONFIG_UTS_NS`, `CONFIG_IPC_NS` | Nada no kernel — o uso é do sandbox (§5) |
| Seccomp-bpf | **parcial** | `CONFIG_SECCOMP=y`, `CONFIG_SECCOMP_FILTER=y` no kernel | O sandbox ainda não instala filtros (ver §12.3) |
| SELinux (LSM) | **parcial** | `CONFIG_SECURITY_SELINUX=y` — o LSM inicializa no boot (`LSM: initializing lsm=capability,selinux`) | Nenhuma política carregada — SELinux inativo (ver §12.3) |
| Assinatura de módulos | **presente** | `CONFIG_MODULE_SIG=y`, `CONFIG_MODULE_SIG_ALL=y` (RSA/SHA-512); `CONFIG_CRYPTO_SHA256=y`; chave fixada (nunca vai para o repositório); `build/build-emulator-image.sh` (passo 3e) assina o `.ko` explicitamente com `scripts/sign-file` e falha o build se `modinfo` não mostrar a assinatura | `CONFIG_MODULE_SIG_FORCE` NÃO setado (decisão: módulo sem assinatura carrega com taint; a assinatura que vale é a do pacote `.mzp`, verificada antes do carregamento). Endurecer para `=y` é trabalho futuro (a assinatura Ed25519 dos pacotes está pronta desde o passo 1.3) |
| `CONFIG_MODULE_UNLOAD=y` | **presente** | defconfig (build #5 em diante) — `rmmod` funciona para carga em estágio e rollback de drivers | Nada |
| dm-verity / dm-crypt / FBE | **parcial** | `CONFIG_DM_VERITY=y`, `CONFIG_DM_CRYPT=y`, `CONFIG_FS_ENCRYPTION=y`, `CONFIG_KEYS=y` no kernel | Não implementados: no emulador não há dispositivo de bloco com partições (ver §12.2) |
| Netfilter (firewall por app) | **presente** | `CONFIG_NETFILTER=y`, `CONFIG_NF_TABLES=y` | O firewall atual é no nível do serviço; nftables por app é o caminho de produção (§5) |
| virtio (emulador) | **presente** | `CONFIG_VIRTIO`, `CONFIG_VIRTIO_PCI/BLK/NET/CONSOLE/INPUT`, `CONFIG_HW_RANDOM_VIRTIO`; `CONFIG_DRM` + `CONFIG_DRM_VIRTIO_GPU` | Nada no emulador; DRM por SoC (ex.: Panfrost) entra no BSP |
| Console serial + initramfs | **presente** | `CONFIG_SERIAL_AMBA_PL011` (+`_CONSOLE`), `CONFIG_BLK_DEV_INITRD=y`, `CONFIG_RD_GZIP=y`, `CONFIG_DEVTMPFS=y` | Nada |
| Filesystems | **presente** | `CONFIG_EXT4_FS` (+`_SECURITY`), `CONFIG_TMPFS` (+`_POSIX_ACL`), `CONFIG_OVERLAY_FS`, `CONFIG_SQUASHFS` | Nada |
| Rede | **presente** | `CONFIG_NET`, `CONFIG_INET`, `CONFIG_PACKET`, `CONFIG_UNIX` (transporte do Maze IPC) | Nada |
| Endurecimento | **presente** | `CONFIG_SECURITY=y`, `CONFIG_STRICT_DEVMEM=y`, `CONFIG_IO_STRICT_DEVMEM=y`, `CONFIG_DEBUG_KERNEL=n` | Nada |
| Toolchain | **presente** | gcc-aarch64 13.3.0, GNU ld 2.42, QEMU 8.2.2; `build/build.sh --check` valida a toolchain | Nada |

---

## 2. Cadeia de boot

| Item | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Bootloader do fabricante desbloqueado | **presente** (modelo) | A cadeia NÃO depende de bootloader travado. Não há como travar de volta com OS próprio (só aparelhos que permitem travar com chave própria, como Pixel, são exceção). A tela de segurança mostra o estado REAL ("Bootloader: Desbloqueado · Cadeia Maze: verificada") | Nada — o modelo é esse por decisão. Impedir fisicamente o flash só seria possível com hardware próprio (chaves NSC gravadas) |
| Bootloader Maze + Maze Recovery (verificação NSC) | **parcial** | `docs/RECOVERY.md` (desenho aprovado); implementação em `platform/recovery/` — **em andamento** pelo agente do kernel (ainda não existe no disco) | Implementar o Recovery (ver §8) e o estágio Maze de verificação; hoje a verificação de pacotes é feita pelo runtime/instalador, não por um bootloader próprio |
| Kernel → initramfs | **presente** | `out/Image-maze` + `out/initramfs.cpio.gz` (47.754.329 bytes em 2026-12-06; era 46.466.785 bytes; 14.142.523 bytes em 4 de dez); QEMU `-kernel` + `-initrd` | Nada no emulador; no hardware, partição `boot` dedicada com verified boot |
| maze-init (PID 1) v0.6.0 | **presente** | `platform/init/maze_init.c` — monta o layout completo de partições, verifica o sistema antes de subir serviços, sobe os serviços na ordem (crypto → HAL → permission manager → network → UI), supervisiona serviços (restart com limite, falha registrada e contida, nunca trava o boot) e é dono do estado de energia. Flags: `maze.boot`, `maze.failtest`, `maze.phase2`, `maze.phase3` | Nada no emulador |
| Verificação do sistema no boot | **parcial** | maze-init confere `/system` e `/vendor` como somente-leitura em `/proc/mounts` (se não estiverem `ro`, desliga em vez de mascarar a falha); pacotes `.mzp` verificados por hashes + assinatura | dm-verity de `/system` (plano de hardware); verified boot por hardware (sem chip de confiança) |
| Animação de boot `.mza` | **presente** | `out/boot.mza` (6.270 bytes), `animations/boot/` (8 frames SVG, 8 × 150 ms = 1200 ms); player `system/bin/maze-anim-player`; ferramenta `tools/mza.py`; frames gerados por `animations/build-anim.py`. Arte aprovada: **só o labirinto, nada mais** (espiral que se desenha + losango no centro) | Renderização real em framebuffer (no emulador o player imprime os frames; no hardware ele renderiza o SVG na tela) |
| Animação de shutdown `.mza` | **presente** | `out/shutdown.mza` (3.743 bytes), `animations/shutdown/` (4 frames × 200 ms = 800 ms, o labirinto desvanece e o losango encolhe) | Idem (framebuffer) |
| Recusa de pacote de animação adulterado/sem assinatura | **presente** | Player verifica hashes + assinatura ANTES de reproduzir (adulterado → saída 3; sem assinatura → saída 5); teste `maze.phase3=anim` → `out/emulator-phase3-anim.log` | Assinatura Ed25519 (Floor 1, passo 1.3, 2026-12-05) — placeholder SHA256 rejeitado |

---

## 3. Partições e layout

Especificação: `docs/PARTITIONS.md` v0.3. Implementação:
`platform/init/maze_init.c` (`mount_layout()` + `check_mount()` +
`secure_init()` + `user_init()`), `build/build-emulator-image.sh`,
`platform/runtime/maze-runtime.sh`.

| Partição | Ponto | Status | Backing emulador | Backing hardware (plano) | O que falta |
|---|---|---|---|---|---|
| boot | *(bootloader)* | **parcial** | QEMU `-kernel` / `-initrd` | Partição `boot` dedicada, verified boot | Partição real + verified boot (hardware) |
| root | `/` | **presente** | initramfs (`rootfs`, ramfs) | initramfs | Nada |
| system | `/system` | **presente** (ro de fato) | bind do initramfs, remontado `MS_RDONLY` | Partição dedicada (ext4/squashfs) + dm-verity | dm-verity (§12.2) |
| vendor | `/vendor` | **presente** (ro de fato) | bind do initramfs, remontado `MS_RDONLY` | Partição `vendor` por SoC | Nada além do BSP por modelo |
| data | `/data` | **parcial** | tmpfs 256M, 0755 (volátil) sem disco; disco persistente ext4 (/dev/vda, virtio-blk) quando o emulador anexa um (MAZE_DATA_DISK, passo 1.5); SQLite 3.54.1 como motor de banco de dados (`platform/db/`, `/data/db/`) | Partição dedicada (ext4/f2fs) + dm-crypt + FBE | dm-crypt + FBE (§12.2) |
| cache | `/cache` | **presente** | tmpfs 128M, 0755 | Partição `cache` | Nada |
| vault | `/vault` | **presente** | tmpfs 64M, 0700 | Área dedicada do Crypto Vault | Keystore de hardware (plano) |
| secure | `/secure` | **presente** | tmpfs 16M, 0700, root-only | Partição dedicada + dm-crypt | dm-crypt da partição (plano); templates biométricos reais |
| user | `/user` | **presente** | tmpfs 512M, 0755 (volátil) | Partição dedicada (ext4/f2fs) + dm-crypt + FBE | dm-crypt + FBE + persistência (§12.2) |
| essenciais | `/proc`, `/sys`, `/dev`, `/tmp` | **presente** | proc / sysfs / devtmpfs / tmpfs 1777 | idem | Nada |

**Árvore de firmware em `/system`** (verificada pelo teste do
instalador): `config/` (`version` 0.3.0, `api` 1, `system.conf`
locale pt-BR / fuso America/Sao_Paulo, `permissions.conf`
vocabulário de 12 permissões); `framework/manifest.txt`;
`hal/manifest.txt`; `media/audio/` (sons do sistema, ver §10);
`fonts/` (Space Grotesk + Inter, ver §10); `apps/` (pacotes `.mzp`
padrão); `bin/` (ferramentas); `services/`; `components/`
(`seed.txt` + `.mzp`); `animations/` (`.mza`); `drivers/` (`.mzp`).

**Árvore em `/vendor`:** `virtio.txt`, `soc.txt` (`virtio` no
emulador), `model.txt` (`virt` no emulador) — usados pelo
instalador de drivers para a checagem de compatibilidade.

**Árvore em `/user`:** `apps/` (usuário, uid 1201–1299),
`documents/`, `media/{photos,music,videos}/`, `downloads/`,
`updates/` (pacotes OTA — só o Update Manager vê), `backups/` (só
o serviço de backup vê), `tmp/` (1777). **`/user` é raiz própria:**
nada do sistema depende dela para o boot (se a montagem falhar, o
init avisa e o boot continua); reset de fábrica apaga `/user` sem
tocar em `/system`.

**Faixas de uid:** apps de sistema 1101–1199 (`/data/apps/`);
apps de usuário 1201–1299 (`/user/apps/`).

**Updates A/B:** **ausente** no emulador (slot único). Desenho:
dois slots (`system_a` / `system_b`) com `/data` compartilhado;
o Update Manager instala o update assinado no slot inativo e, se
o novo slot falhar no boot, o bootloader volta sozinho ao slot
anterior; anti-rollback proíbe voltar a versão com vulnerabilidade
conhecida. No hardware A-only (partições dinâmicas), o A/B precisa
de adaptação no layout Maze — decisão de desenho na Fase 4.

---

## 4. HAL e drivers

| Item | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Contrato HAL | **presente** | `platform/hal/include/maze_hal.h` — `display`, `audio`, `radio`, `sensors`, `gpu`, `camera`, `power`, `storage` | Nada |
| Plugin HAL por SoC | **parcial** | Diretórios `platform/hal/soc/{qualcomm,exynos,mediatek,kirin,unisoc}/` (estrutura); **só o `virtio` existe** (`platform/hal/virtio/maze_hal_virtio.c`, v1.0.0) | Construir os plugins por SoC, um por BSP (ver §12.7) |
| HAL virtio (emulador) | **presente** | Detecta dispositivos PCI virtio (vendor `0x1af4`) via sysfs; `get_info()` devolve `soc=virtio`; o que não existe é reportado como `NOT_SUPPORTED`, nunca inventado. Testado via IPC `maze.hal.v1` (`tests/phase1-ipc.sh`) | Nada no emulador |
| Regras da HAL | **presente** | Nenhum plugin acessa rede; nenhum executa código não assinado; falha de um plugin não derruba o sistema (o serviço marca o hardware como indisponível) | Nada |
| Modelo de driver (pacote `.mzp`) | **presente** | `docs/DRIVERS.md`; `system/bin/maze-driver-install`. Driver = pacote `.mzp` (`component_type: driver`) com `.ko` compilado para o kernel Maze exato (6.12.117, `maze_defconfig`), firmware, plugin HAL e manifesto (SoC + modelo + kernel + dependências + versão). Nada carrega de `/data` ou de app | Nada no modelo |
| Fluxo instalar → verificar → carregar → self-test → ativar → rollback | **presente** | Assinatura → compatibilidade (SoC/modelo/kernel contra `/vendor/soc.txt`, `/vendor/model.txt`, `uname -r`) → dependências (registro, semver) → carga em estágio (plugin: self-test `DRIVER-SELFTEST: PASS`; `.ko`: insmod → probe no dmesg → rmmod) → ativação (`/data/hal-plugins/`, insmod) → rollback para o conjunto anterior em qualquer falha. Teste `maze.phase3=drivers` → `out/emulator-phase3-drivers.log` | Nada no pipeline; o pipeline é provado no emulador com o plugin HAL virtio e o `maze-hello.ko` |
| Módulo de teste `maze-hello.ko` | **presente** | `drivers/maze-hello/`; `out/maze-hello.ko` (6.177 bytes); vermagic `6.12.117 SMP mod_unload aarch64`; assinado no build (passo 3e), carrega **sem taint** | Nada |
| Driver virtio-hal | **presente** | `drivers/virtio-hal/`; `out/virtio-hal.driver.mzp` (772.317 bytes); `out/hal-virtio.component.mzp` (772.006 bytes) | Nada |
| Drivers de aparelho real (GPU, modem, ISP, áudio, sensores) | **ausente** | — | BSP por modelo + blobs do fabricante verificados (ver §12.7). Drivers fechados só funcionam com o blob/firmware do fabricante; sem o blob, o driver não existe — e o sistema diz isso |
| Chaves de assinatura de drivers | **presente** | Em `/secure` (só o instalador do sistema as usa) | Assinatura Ed25519 dos pacotes pronta (passo 1.3); falta a chave dedicada de assinatura de módulos em `/secure` |

**Garantia do modelo:** um aparelho por vez, com BSP documentado
por modelo. Não há promessa genérica de "funciona em todos os
aparelhos".

---

## 5. Serviços de sistema

Todos rodam como usuários separados, com o mínimo de privilégio.
Nenhum serviço roda como root depois do boot, exceto o init.
maze-init v0.6.0 sobe e supervisiona os daemons.

| Serviço | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Permission Manager (`maze.permission.v1`: `check`/`grant`/`revoke`/`list`/`audit`) | **presente** | `platform/security/maze_permd.c`; política em `/data/permissions/grants/<app-id>` (uma permissão por linha; sem linha = NEGADO); grant/revoke só por uid 0; app só consulta a si mesmo (uid via SO_PEERCRED resolvido no registro `/data/apps/registry`); toda decisão auditada (`/data/permissions/audit.log`). Ferramenta `maze-permctl`. Vocabulário de 12 permissões (`platform/security/maze_permissions.h`, espelhado em `tools/mzp.py`): `camera`, `microphone`, `location_precise`, `location_approx`, `contacts`, `sms`, `phone`, `storage_shared`, `network`, `sensors`, `notifications`, `vault` | Nada no modelo. Permissão é temporária, por uso, com expiração; revogar mata o acesso na hora |
| Sandbox (`maze-sandbox`) | **parcial** | `platform/security/maze_sandbox.c` — user namespace (app = uid 0 dentro, uid próprio fora; o mapa é escrito pelo pai), mount namespace (coberturas vazias sobre `/vault`, `/data/permissions`, `/data/network`, `/secure` e apps alheios), network namespace (sem interfaces), IPC namespace, PID namespace (app = PID 1 dentro). Testado: leitura de `/vault` e de outro app bloqueadas, rede direta bloqueada, segredo da vítima intacto, violações auditadas. Sandbox v0.2 conhece as duas raízes (`/data/apps/` e `/user/apps/`); armazenamento compartilhado só com `storage_shared`; `/user/updates`, `/user/backups`, `/user/tmp` e `/data/logs` sempre cobertos | **Seccomp com lista mínima de syscalls e política LSM (SELinux) não instalados** — o bloqueio atual é DAC + namespaces (ver §12.3). `/proc` dentro do sandbox ainda mostra o namespace de PID do host (cosmético). `/tmp` continua visível como rascunho compartilhado |
| Crypto Vault (`maze.crypto.v1`: `seal`/`unseal`/`list`) | **presente** | `platform/security/maze_vaultd.c`; blob `/vault/<uid>/<nome>.blob` (0600): `"MZV1"` + salt(16) + iv(16) + hmac(32) + ciphertext; chave = PBKDF2(passphrase, salt, 4096, 32); cifra = AES-256-CTR; hmac = HMAC-SHA256 (encrypt-then-MAC). Frase errada → HMAC diverge → recusado. Primitivas em `platform/security/maze_crypto.c` (SHA-256, HMAC-SHA256, PBKDF2, AES-256-CTR), verificadas contra 7 vetores conhecidos no host (`tests/phase2-crypto-host.sh`) | Keystore de hardware e FBE por arquivo (o kernel tem `FS_ENCRYPTION=y`; a criptografia hoje é no nível do serviço) |
| Network + Firewall (`maze.network.v1`: `request`/`addrule`/`rules`/`status`) | **parcial** | `platform/network/maze_netd.c`; regras em `/data/network/rules` (`app-id|host|port`); `request` confere a regra e só então conecta (GET, timeout 5 s, até 2048 bytes); sem regra → `DENIED`, bloqueado e registrado. Ferramenta `maze-netctl` | Filtragem hoje é no nível do serviço (o daemon é o porteiro); o caminho de produção é netfilter/nftables por app (`CONFIG_NETFILTER=y` já está no kernel). Rede do guest é só slirp do QEMU, com DNS (passo 1.4) |
| Maze IPC v1 | **presente** | `platform/ipc/maze_ipc.c` / `maze_ipc.h` — Unix stream sockets, header + payload, autenticação do par com `SO_PEERCRED` (uid/pid preenchidos pelo kernel); sem chamada anônima; chamadas sensíveis auditadas. Serviço de teste `maze.hal.v1` (método `info`) e cliente/servidor de teste em `platform/ipc/test/`; teste no host + guest (`tests/phase1-ipc.sh`) | Nada |
| maze-init como supervisor | **presente** | `platform/init/maze_init.c` — `run_supervised_service`: restart com limite, falha registrada e contida; teste de falha de serviço (`maze.failtest=1`, `system/services/svc-failtest.sh`) com 3 falhas contidas e sistema continua | Nada |
| Runtime | **presente** | `platform/runtime/maze-runtime.sh` — verifica o launcher, roda os testes de fase (`maze.phase2=<secao|all>`, `maze.phase3=<secao|all>`); espera pelos sockets dos serviços antes de testar | Nada |
| Maze Security (módulo, `/system/security/`) | **parcial** | **Em implementação** pelo agente do kernel (fase 2 da estabilização). Peças já existentes: `maze-secure` + `/secure` (§9), rota de segurança do kernel (desenho; a decisão de elevação vive no kernel, com token/capability com expiração, auditado), níveis de autenticação, atraso de 1 h por locais confiáveis, quarentena de 7 dias. O que o módulo agrega: boot verificado (cadeia de hash, dm-verity onde existir), gerenciamento de chaves (derivação da chave-mestra a partir da senha-mestre, rotação, zeroização na trava), criptografia (AES-256-GCM/ChaCha20-Poly1305, HMAC-SHA256, Ed25519), monitoramento de integridade de `/system` e `/vendor`, log de auditoria append-only com hash encadeado em `/secure`, autodefesa (debug/ptrace/binário modificado → negar, limpar chaves da memória, auditar), exclusão segura (sobrescrever antes de desvincular) e verificação de update (Ed25519 + anti-rollback) | Implementação completa do módulo sobre a baseline congelada; honestidade registrada: sem chip de hardware não há raiz de confiança em hardware nem atestado — a garantia é software sobre `/secure` selado (ver §12.5) |
| Media Service / Location Service | **ausente** | Desenhados em `ARCHITECTURE.md` §7 (áudio/vídeo via HAL com permissão explícita; localização só com permissão ativa, modo aproximado por padrão) | Implementar (serviços futuros; hoje mídia e localização são exercidas só no protótipo de interface) |
| Update Manager / Store Service | **parcial** | Update Manager: desenho A/B (§8); o app "Atualização do sistema" prepara pacotes em `/user/updates/`; a instalação é só no Recovery. Store Service: o instalador verifica `.mzp` assinado; a Store é protótipo (§6) | Update Manager como serviço (hoje o fluxo é app + Recovery); Store com repositório assinado (futuro) |

---

## 6. Suíte nativa de apps (`.mzp`)

Especificação: `docs/NATIVE_APPS.md`. Cada app nativo em C tem
`main.c` + `maze.json` + `README.md` em `apps/<app>/`, liga
estaticamente o SDK v0.1, roda **headless no guest** (o SDK v0.1
não tem kit de UI/compositor — a interface vive no protótipo) e
expõe sua interface via IPC. Modos: `selftest` / `deny` /
`permcheck <perm>` + subcomandos próprios. Critério PASS por app:
instala + inicia sandboxed + comportamento central verificado em
log + negação sem permissão. Teste: `system/bin/maze-phase3-test`
+ `tests/phase3-<app>.sh`, gate `tests/phase3-all.sh`.

**13 apps atuais** (o Navegador foi **REMOVIDO** da suíte em
2026-12-04 — o SO não tem navegador nem canal web; o artefato
`out/browser.mzp` (783.511 bytes) permanece em `out/` como produto
de build da Fase 3, fora da suíte):

| App | id `.mzp` | Pacote em `out/` | Permissões | Status |
|---|---|---|---|---|
| Telefone | `studio.nsc.maze.phone` | `phone.mzp` (711.651 B) | `phone`, `contacts` | **presente** (discador + contatos completos; contatos vivem dentro do app — daemon de Contatos via IPC é futuro) |
| Mensagens | `studio.nsc.maze.messages` | `messages.mzp` (708.743 B) | `sms`, `contacts`, `network`* | **presente** (SMS/RCS com rádio real é futuro; hoje lógica local + IPC) |
| Câmera | `studio.nsc.maze.camera` | `camera.mzp` (710.531 B) | `camera`, `microphone`* | **presente** (captura real via HAL/ISP é futuro; hoje modos + pipeline de teste) |
| Calendário | `studio.nsc.maze.calendar` | `calendar.mzp` (780.177 B) | `notifications` | **presente** |
| Bloco de notas | `studio.nsc.maze.notes` | `notes.mzp` (709.833 B) | — | **presente** |
| Gravador de voz | `studio.nsc.maze.recorder` | `recorder.mzp` (787.237 B) | `microphone`, `storage_shared`* | **presente** (transcrição no aparelho é futura) |
| Arquivos | `studio.nsc.maze.files` | `files.mzp` (717.479 B) | `storage_shared` | **parcial** (ZIP ok; **RAR não extrai** — não há decodificador RAR livre no emulador; o app diz isso explicitamente) |
| Maze Store | `studio.nsc.maze.store` | `store.mzp` (710.971 B) | `network`* | **parcial** (protótipo: catálogo local, verificação de `.mzp`; repositório assinado é futuro; a instalação é um stub — o instalador exige root) |
| Música | `studio.nsc.maze.music` | `music.mzp` (781.608 B) | `storage_shared` | **presente** (equalizador especificado; 10 bandas no app, 5 bandas na suíte de sons) |
| Relógio | `studio.nsc.maze.clock` | `clock.mzp` (784.033 B) | `notifications` | **presente** |
| Email | `studio.nsc.maze.mail` | `mail.mzp` (782.455 B) | `network`, `contacts`* | **presente** (IMAP/SMTP real é futuro; hoje lógica local + IPC) |
| Calculadora | `studio.nsc.maze.calculator` | `calculator.mzp` (722.067 B) | **nenhuma** | **presente** |
| Configurações | `studio.nsc.maze.settings` | `settings.mzp` (783.289 B) | — (sistema) | **presente** |
| Launcher | `studio.nsc.maze.launcher` | `launcher.mzp` (1.743 B) | 0 permissões | **presente** (`apps/launcher/main.sh`; `MAZE LAUNCHER OK` no guest) |
| Atualização do sistema | `studio.nsc.maze.sysupdate` | — (sem `.mzp` ainda) | `network`, `storage_shared`* | **parcial** (especificado em `docs/NATIVE_APPS.md`; interface no protótipo v28 — launcher página 1 + dock, "Reiniciar para instalar"; pacote `.mzp` nativo pendente) |
| hello-sdk (exemplo, fora da suíte) | `studio.nsc.maze.hellosdk` | `hello-sdk.mzp` (713.546 B) | `network`, `vault` | **presente** (app de exemplo do SDK) |

\* só para a função marcada, com aviso, revogável.

**Apps só no protótipo de interface (sem `.mzp` nativo ainda):**
Galeria (`studio.nsc.maze.gallery`), Contatos
(`studio.nsc.maze.contacts`) e Clima (`studio.nsc.maze.weather`)
— especificados em `docs/NATIVE_APPS.md`, presentes na interface;
o pacote nativo é trabalho futuro. **Teclado nativo Maze** é
componente do sistema (QWERTY pt-BR, acentos por toque longo,
modo seguro em paleta neutra para senhas/dados criptografados).

**Regra de integração:** todo app fala com o sistema só via Maze
SDK, Maze IPC e serviços. Nenhum app acessa HAL, kernel ou outro
app diretamente.

---

## 7. Componentes (`.mzp`)

Especificação: `docs/COMPONENTS.md`. Gerenciadores:
`system/bin/maze-component` (extensões) e
`system/bin/maze-install-app` (apps). Registro:
`system/components/seed.txt` (componentes da imagem) +
`/data/components/registry` (instalados).

| Tipo | Instalação | Exemplos (pacote em `out/`) | Status |
|---|---|---|---|
| `app` | `maze-install-app` → `/data/apps/` (sistema) ou `/user/apps/` (usuário) | Launcher, 13 apps nativos, hello-sdk | **presente** |
| `extension` | `maze-component install` → `/data/components/<id>/` | `studio.nsc.maze.ext.adblock` (`out/browser-adblock.mzp`, 2.092 B; host: Navegador — **hospedeiro aposentado** com a remoção do Navegador; o mecanismo continua, sem hospedeiro ativo) | **parcial** (mecanismo ok, sem hospedeiro) |
| `service` | Só por atualização A/B assinada | permd (`permd.component.mzp`, 774.553 B), vaultd (`vaultd.component.mzp`, 775.683 B), netd (`netd.component.mzp`, 1.008.606 B) | **presente** |
| `tool` | Só por atualização A/B assinada | sandbox (776.512 B), permctl (637.628 B), netctl (637.609 B), maze-secure (778.775 B), maze-component (9.871 B), maze-anim-player (4.903 B), maze-driver-install (13.683 B) | **presente** |
| `hal-plugin` | Só por atualização A/B assinada (o ativo vive em `/data/hal-plugins/`) | hal-virtio (`hal-virtio.component.mzp`, 772.006 B; soc `virtio`, api 1, provê `net`, `display`) | **presente** (só virtio) |
| `driver` | `maze-driver-install` (carga em estágio + rollback) | virtio-hal (772.317 B), maze-hello (11.670 B) | **presente** (emulador) |
| `system` | Parte da imagem, não instalável | kernel 6.12.117, maze-init 0.6.0, runtime, SDK v0.1 | **presente** |
| `animation` | Só por atualização A/B assinada | anim.boot, anim.shutdown (formato `.mza`, §2) | **presente** |

**Validação** (`tools/mzp.py`, `validate_component()`):
`component_type` inválido → recusa; extensão sem `host_app` ou
sem `extension_points` → recusa; serviço sem `provides_service`,
ferramenta sem `tool_name`, plugin HAL sem `hal_api`/`soc` →
recusa; driver sem `soc`/`model`/`kernel`/`module_kind`/`module`/
`provides`/`signed_by` → recusa; dependências conferidas com
comparação semver; sem auto-dependência.

**Ordem de carga no boot:** kernel → init → runtime → hal-virtio
→ permd → vaultd → netd → sandbox → permctl/netctl → maze-secure
→ maze-component → maze-anim-player → maze-driver-install →
maze-sdk → launcher + hello-sdk + 13 apps → anim.boot/shutdown.

**Permissões:** componentes de sistema (serviços, ferramentas,
plugins HAL, drivers) rodam como root e **não pedem permissões** —
eles SÃO o sistema. Apps pedem permissões declaradas; extensões
não executam código (são só dados que o hospedeiro lê). Nenhuma
permissão concede acesso a `/secure`, `/system`, `/vendor` ou à
instalação de drivers.

---

## 8. Sistema de atualização

| Item | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Pacote OTA | **parcial** | Pacotes aguardam em `/user/updates/` (só o Update Manager vê; apps nunca veem). Formato: pacote de firmware assinado (kernel + initramfs + sistema), com manifesto de versão + anti-rollback por contador de versão | Padronizar o manifesto do pacote OTA e o versionamento (hoje o fluxo é exercido via protótipo/Recovery) |
| App "Atualização do sistema" | **parcial** | `studio.nsc.maze.sysupdate` — verifica o canal NSC, baixa e prepara o pacote em `/user/updates/`; **nunca** aplica sozinho, nunca reinicia sozinho, nunca instala pacote sem assinatura NSC válida | Pacote `.mzp` nativo (§6); canal de atualização NSC real (hoje o download é simulado no protótipo) |
| Maze Recovery — "Aplicar atualização" | **parcial** | `docs/RECOVERY.md` (desenho aprovado: full flat, 75%, esquerda); lista pacotes em `/user/updates/`; verificação Ed25519 + anti-rollback antes de aplicar; A/B com rollback automático | Implementação (`platform/recovery/` em andamento); A/B real no hardware (§3) |
| Maze Recovery (geral) | **parcial** | Ambiente mínimo assinado (kernel + initramfs próprios) que boota antes do sistema — menu principal, Segurança (central do Maze Security), Ajustes do kernel, Aplicar atualização, Restaurar padrões de fábrica, Backup e restauração, Diagnóstico, Desligar. **O único caminho de flash passa por ele** (só pacotes NSC assinados, Ed25519 + anti-rollback). Testes: `tests/recovery-all.sh` (boot em modo recovery no QEMU, menu, recusa de imagem sem assinatura, reset apagando `/user`, ajustes de kernel aplicados — tudo com log em `out/`) | Implementação em andamento; o Recovery é o plano de gerenciamento do sistema ("BIOS" do Maze) |
| Updates A/B | **ausente** | Desenho em `docs/PARTITIONS.md` (§3) e `docs/PRIVACY_SECURITY.md` §6 | Implementar no hardware (dois slots + volta automática ao slot anterior se o novo falhar; adaptação para hardware A-only) |
| Rollback / anti-rollback | **parcial** | Rollback de drivers implementado (`maze-driver-install rollback`, `/data/drivers/active.prev`); anti-rollback por contador de versão desenhado para OTA | Anti-rollback do OTA no Recovery; rollback de sistema (A/B) |
| Canal de atualização | **parcial** | Sem PWA, GitHub, Chrome ou navegador no caminho nem dentro do SO | Canal NSC real (servidor + assinatura + distribuição) |

---

## 9. Segurança

Modelo completo: `docs/PRIVACY_SECURITY.md`.

| Item | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Negado por padrão + revogação imediata | **presente** | Permission Manager (§5); 12 permissões; sem permissão "para sempre" na instalação | Nada |
| Sandbox por app | **parcial** | §5 — DAC + namespaces; seccomp/LSM pendentes (§12.3) | Filtros seccomp + política SELinux |
| Maze Security (módulo, `/system/security/`) | **parcial** | Em implementação (fase 2 da estabilização, sobre a baseline congelada). Componentes: boot verificado, gerenciamento de chaves, criptografia, monitoramento de integridade, motor da rota de segurança, auditoria append-only com hash encadeado, autodefesa, exclusão segura, verificação de update | Implementação completa; **honestidade: sem chip de hardware não há raiz de confiança em hardware nem atestado** — a garantia é: dados cifrados dentro de `/secure`, selado de apps/serviços/rede, chaves derivadas só da senha-mestre, tudo auditado; o limite honesto é acesso físico ilimitado sem hardware |
| `/secure` + acesso do desenvolvedor | **presente** | tmpfs 0700, root-only, montada só pelo init; `master.hash` (PBKDF2, a senha nunca é guardada), `vault.key.enc`, `<nome>.enc` (AES-256-CTR + HMAC-SHA256), `biometrics/`, `certs/`, `audit.log`, `.dev-unlock` (sessão 900 s, revogável). Ferramenta `platform/security/maze_secure.c` (`maze-secure`: setup/unlock/lock/status/write/read/audit). Nenhuma permissão concede acesso; o sandbox cobre qualquer tentativa (com auditoria). O desenvolvedor (Lucas) é a ÚNICA exceção — explícita, não permanente: desbloqueio explícito + senha-mestre (**NADA passa por cima dela** — nem PIN, nem digital, nem rosto, nem recuperação, nem "esqueci a senha", nem reset) + auditoria | dm-crypt/FBE real da partição no hardware; templates biométricos reais em `/secure/biometrics/` (hoje o diretório existe vazio); keystore de hardware no lugar do Vault em nível de serviço |
| Rota de segurança do kernel | **parcial** | Desenho: a janela do Controle Administrativo só coleta a senha-mestre; a CONCESSÃO vive no kernel (token/capability com expiração, auditado); nenhum app/serviço pode se auto-elevar. No protótipo de interface a rota é simulada (`__mazeSecRoute`) | Implementação da rota no kernel (fase 2 da estabilização) |
| Níveis de autenticação | **parcial** | Ajustes › Segurança: **Controle de acesso** (sempre exigir permissão para qualquer ajuste sensível), **Padrão** (pagamentos/compras, senhas, biometria, desenvolvimento — padrão do sistema), **Desativado** (nenhuma janela; habilitar exige cooldown de 10 s com aviso do risco; depois de ativo os outros dois ficam BLOQUEADOS — só a formatação do aparelho os reativa). Troca de nível exige o Controle Administrativo com a senha-mestre | Níveis como estado de segurança do kernel (o Desativado só volta via reset de fábrica, imposto pelo kernel) |
| Senha-mestre | **presente** (modelo) | Ajustes › Biometria; sem ela nada muda em Biometria; fluxo de 3 passos para TODA adição de senha (senha-mestre, PIN, alfanumérica): 1) escolher, 2) confirmar, 3) aviso obrigatório com cooldown de 5 s sobre o risco de perder o acesso; PIN 4 dígitos, alfanumérica mín. 4, senha-mestre mín. 6; demonstração PIN `1234` / senha `maze` até a troca. Primeiro desbloqueio após boot exige a senha alfanumérica antes de digital/rosto | Nada no modelo |
| Controle Administrativo (UAC Maze) | **parcial** | Janela única suspensa com o ambiente inteiro desfocado; confirmar a senha-mestre executa e fecha; cancelar aborta; senha errada mostra o erro sem fechar. Todas as portas de senha-mestre passam por ela (Biometria, Bloqueio de tela, desbloqueio de `/secure`, portão de pagamento). Se não há senha-mestre, a porta é a senha alfanumérica | A janela é interface; a decisão é do kernel (§ rota de segurança) |
| Permitir apps desconhecidos | **presente** (modelo) | Ajustes › Segurança, padrão DESLIGADO; ligar exige o Controle Administrativo; desligar é imediato | Nada no modelo |
| Locais confiáveis + atraso de 1 h | **parcial** | Ajustes › Segurança (lista casa/trabalho/outro; local atual em seletor). Fora de um local confiável, alteração sensível (contas, senhas, biometria, desenvolvimento, instalação de apps não reconhecidos) entra num **atraso de 1 hora** (pendente com contagem, confirmação só ao fim do prazo, cancelável antes); dentro de um local confiável não há atraso | Timer de 1 h mantido pelo kernel (não burlável matando o userspace) — hoje simulado na interface |
| Maze Store — assinatura NSC + quarentena | **parcial** | Todo app da Store exibe "Assinado pela NSC Studios" (assinatura de código obrigatória; só a NSC Studios concede, após aprovação do código-fonte pelas ferramentas de aprovação e diretrizes do Lucas). App sem assinatura: **quarentena de 7 dias** (contagem regressiva), dados em `/sandbox`, **zero privilégios**; ao expirar, app + dados do `/sandbox` são **DESTRUÍDOS, sem exceção**. **NÃO existe assinatura pelo sistema** (correção do Lucas, 2026-12-04) | Assinatura Ed25519 dos pacotes; o caminho de aprovação é do Lucas (ferramentas próprias — a interface só informa, não cria fluxo falso) |
| Assinaturas `.mzp` / `.mza` | **presente** | **Ed25519 (v1.0, Floor 1 passo 1.3, 2026-12-05)** — `SIGNATURE` = Ed25519 de `MANIFEST.sha256` (128 hex chars), chave NSC Studios (libsodium 1.0.20); privada em `.private/` (fora do repo), pública em `platform/security/mzp_signing_pubkey.hex` e no guest em `/system/security/`; placeholder SHA256 **rejeitado** em todos os verificadores (host e guest) | Pacotes assinados antes da migração precisam ser re-assinados. Assinatura de módulo passa a usar chave dedicada do Maze (em `/secure`) em vez da chave autogerada do build |
| Auditoria | **parcial** | `/data/permissions/audit.log` (decisões de permissão), `/secure/audit.log` (acessos a `/secure`), logs de chamadas sensíveis do IPC | Log append-only com hash encadeado em `/secure` (Maze Security); auditoria de negação DAC via LSM (hoje o kernel não registra negação DAC sem auditd) |
| Boot verificado / detecção + selamento | **parcial** | Cadeia verificada a partir do estágio Maze (bootloader Maze + Recovery verificam assinaturas NSC); se a cadeia quebrar, o Maze Security mantém o `/secure` selado, os dados não abrem e a adulteração fica auditada | dm-verity no hardware; atestado por hardware (sem chip, fora de escopo) |
| Sem telemetria / sem conta | **presente** | Zero envio de dados, zero ID de publicidade, zero analytics; sem conta obrigatória; logs no aparelho com rotação e apagamento pelo usuário | Nada |
| Indicador de câmera/microfone + modo privacidade | **parcial** | Indicador sempre visível quando câmera/microfone em uso; "modo privacidade" corta câmera, microfone e localização para todos os apps de uma vez (desenho) | Indicador como serviço do sistema (hoje no protótipo de interface) |

---

## 10. Recursos

| Recurso | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Fontes — Space Grotesk + Inter (OFL) | **presente** | Tipografia do sistema (Space Grotesk display, Inter UI). Arquivos woff2 no protótipo (`ui/homescreen/fonts/`); `/system/fonts/` na árvore de firmware | Upload dos woff2 para o repositório (binários — fora do push por snapshot; hoje no protótipo local) |
| Sons do sistema (WAV) | **presente** | Gerados no build por `tools/gen-system-sounds.py` (senoides determinísticas com envelope): toque 880 Hz/1,0 s, notificação 1320 Hz/0,3 s, alarme 660 Hz/0,8 s, toque de UI 1760 Hz/0,1 s — em `/system/media/audio/` (`ringtones/`, `notifications/`, `alarms/`, `ui/`); cópias geradas em `out/system-sounds/` | Nada |
| Sons do usuário (OGG Vorbis q5) | **presente** | `ui/sounds/`: `tile.ogg` (toque padrão, 30 s), `duotone.ogg` (notificação padrão, 2,4 s), `incoming.ogg` (1 s), `upscalling.ogg` (2 s), `alarm.ogg` (alarme padrão, 9,5 s) | Upload manual via web UI (binários — fora do push por snapshot); MP3s originais em `~/workspace/user/files/` |
| Animações `.mza` | **presente** | §2 (boot + shutdown) | Renderização em framebuffer no hardware |
| Ícones (apps + sistema) | **presente** | `ui/icons/apps/` (17 SVGs originais Maze: traço 2px, grade 24×24, sem preenchimento) + ícones de sistema (redes, Bluetooth, relógio, bateria, statusbar) | Nada |
| Design system | **presente** | `docs/DESIGN_SYSTEM.md` — flat total (zero bordas/sombras/relevo), tokens únicos, Space Grotesk + Inter, componentes `.mz-*`, movimento com física de mola, `prefers-reduced-motion` | Nada |

---

## 11. SDK, tooling e testes

| Item | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Maze SDK v0.1 | **presente** | `platform/sdk/maze_sdk.h` + `maze_sdk.c` (+ `platform/sdk/README.md`): identidade do app pelo ambiente, chamada IPC, checagem e auditoria de permissão, cofre e rede por uma API só. Biblioteca estática `out/libmaze_sdk.a` | UI Toolkit + compositor (o SDK v0.1 não tem kit de UI — os apps rodam headless no guest) |
| `tools/mzp.py` | **presente** | `pack` / `verify` / `info` (só stdlib); vocabulário de permissões espelhado; validação de componentes (`validate_component()`) | Nada — assinatura Ed25519 (passo 1.3) |
| `tools/mza.py` | **presente** | `pack` / `verify` / `info` de animações `.mza` | Idem (Ed25519) |
| `tools/gen-system-sounds.py` | **presente** | Gera os WAVs do sistema no build | Nada |
| `tools/make-bad-pkg.py` | **presente** | Gera variantes de teste negativo (adulterado/sem assinatura) para `.mzp`/`.mza` | Nada |
| `tools/bc-shim.py` | **presente** | Substituto do `bc` (validado byte a byte contra o `bc` real) para o build de módulos | Nada |
| Build do kernel | **presente** | `build/build-kernel.sh` (build limpo; `--repro` faz dois builds com carimbo fixo e compara o SHA256); `build/build.sh --check` valida a toolchain | Nada — prova de reprodutibilidade feita sobre a build #14 em 2026-12-05 (re-run serializado), byte-identical (ver §12.1) |
| Build da imagem do emulador | **presente** | `build/build-emulator-image.sh` (userspace + initramfs; recompila e assina o `maze-hello.ko`); `build/make_initramfs.py` | Nada |
| Emulador | **presente** | QEMU 8.2.2 (`qemu-system-aarch64`, máquina `virt`, CPU `cortex-a76`/`max`); `emulator/qemu-run.sh`; `virtio-gpu`, `virtio-net`, `virtio-blk`, `virtio-input` | Nada (é o testbed; hardware real é Fase 4) |
| Testes Fase 1 | **presente** | `tests/phase1-{reboot,failtest,ipc,regression}.sh` + `tests/phase1-regression.sh`; logs `out/emulator-boot-maze-kernel.log`, `out/emulator-reboot-test.log`, `out/emulator-failtest.log`, `out/emulator-ipc-test.log` — 0 panic/error/fail, QEMU exit 0 | Nada |
| Testes Fase 2 | **presente** | `tests/phase2-{all,crypto-host,permissions,sandbox,vault,network,sdk}.sh`; logs `out/emulator-phase2-*.log` — 4 PASS por seção, 0 FAIL | Nada |
| Testes Fase 3 | **presente** | `tests/phase3-{all,all-apps,<app>×14,components,anim,secure,drivers,installer}.sh`; `system/bin/maze-phase3-test`; logs `out/emulator-phase3-*.log` — gate `tests/phase3-all.sh` com 19 `RESULTADO: … PASS`, 0 FALHOU | Re-testar a suíte sem o Navegador (o gate mantém o Navegador como fixture de regressão até lá) |
| Teste de estabilidade do kernel | **presente** | `tests/kernel-stability.sh` — 5 boots + 3× reboot + stress do instalador + varredura extra (BUG/WARNING/Call Trace/OOM/taint); logs `out/kernel-stability*.log` | Nada — rodado sobre a build #14 em 2026-12-05 (re-run serializado): PASS (5 boots + 3× reboot), varredura zerada, `docs/KERNEL_STABLE.md` §6 preenchido |
| Teste do Recovery | **parcial** | `tests/recovery-all.sh` (desenho em `docs/RECOVERY.md`) | Implementação do Recovery (§8) para o teste existir de fato |
| Teste do instalador | **presente** | `system/bin/maze-install-app` v0.2 + `tests/phase3-installer.sh` → `out/emulator-phase3-installer.log` (PASS=4) | Nada |

---

## Uso diário — módulos obrigatórios para o dia a dia

Meta do firmware (ordem do Lucas, 2026-12-04): **smartphones
Android em geral, não importando o SoC, utilizável no dia a dia.**
Cada módulo abaixo é requisito para isso — com status honesto
levantado do projeto real. A maioria dos módulos de hardware ainda
é lacuna; os bloqueios estão priorizados na §12.

| Módulo | Status | Localização / arquivo | O que falta |
|---|---|---|---|
| Interface completa (UI/compositor) | **ausente** | SDK v0.1 sem UI Toolkit (`platform/sdk/`); interface vive só no protótipo (`ui/homescreen/index.html`, `index.html`); a base DRM/KMS + Mesa + EGL/GLES2 está provada no emulador (passo 2.3, 2026-12-05: `maze-drm-test` faz modeset e lê pixels de volta, `maze-egl-test` renderiza e confere pixels — `out/floor2-2.3-hal.log`) | UI Toolkit + compositor (passo 5.2); apps nativos com UI real. Hoje os 13 apps rodam headless no guest |
| Gerenciamento de imagem/display | **parcial** | Contrato HAL completo `platform/hal/include/maze_hal_display.h` (modo, taxa de atualização, HDR, AOD, brilho, DisplayPort alt mode, dobrável/capa — passo 2.1 + extensões, 30 contratos no total); renderização via DRM/KMS + Mesa provada no emulador (passo 2.3, 2026-12-05) | Gerenciamento de brilho/resolução/taxa de atualização por aparelho; DRM por SoC; compositor. Hoje a pilha de renderização funciona no emulador, mas não há compositor nem gerenciamento por aparelho |
| Gerenciamento de áudio | **parcial** | Contrato HAL `platform/hal/include/maze_hal_audio.h` (passo 2.1); roteamento via PipeWire 1.2.7 provado no emulador (passo 2.3, 2026-12-05: tom de 440 Hz por 2 s roteado ao null sink com links reais no grafo — `out/floor2-2.3-hal.log`); sons WAV (`tools/gen-system-sounds.py`) e OGG (`ui/sounds/`); equalizador especificado (app Música) | Serviço de áudio / Media Service (mixer, roteamento, captura); áudio real por HAL no hardware. Hoje o roteamento funciona no grafo, mas não há serviço de áudio nem hardware de som no guest (kernel sem drivers de som — null sink apenas) |
| Gerenciamento de câmeras | **ausente** | App Câmera headless (`apps/camera/`); contrato HAL `maze_hal_camera.h` existe (passo 2.1, 2026-12-05) com stub virtio que reporta ausência no emulador | Interface HAL de câmera (existe como contrato), ISP por SoC, captura real, gerenciamento (modos, foco, zoom). Hoje modos + pipeline de teste |
| Gerenciamento de redes | **parcial** | `platform/network/maze_netd.c` (nível de serviço, GET, com DNS desde o passo 1.4); permissão `network` | Gerenciamento de Wi-Fi, dados móveis e rádio; nftables por app; DoT/DoH (opção futura) |
| Gerenciamento de sensores | **ausente** | Contrato HAL `maze_hal_sensors.h` existe (passo 2.1 + extensão, 2026-12-05: 15 tipos); permissão `sensors` existe no vocabulário (`platform/security/maze_permissions.h`); stub virtio reporta ausência no emulador | Serviço de sensores (acelerômetro, giroscópio, proximidade, luz, bússola). Hoje nada lê sensor |
| Componentes de segurança para aparelhos compatíveis | **parcial** | Maze Security (§9, em implementação); `/secure`; biometria com diretórios vazios; sem keystore de hardware | Implementação do módulo; templates biométricos reais; keystore de hardware. "Compatível" = aparelho com BSP verificado; sem chip, sem raiz de confiança em hardware |
| Interface completa de navegação | **parcial** | Launcher, gestos, gaveta e Recentes no protótipo (`ui/homescreen/index.html`, `index.html`; `docs/GESTURES.md`, `docs/LAUNCHER.md`) | Interface de navegação nativa (compositor + UI Toolkit). Hoje a navegação só existe no protótipo |
| Rede — protocolos de internet | **parcial** | `platform/network/maze_netd.c`: GET, timeout 5 s, até 2048 bytes, com DNS (passo 1.4) | Protocolos completos (HTTP/HTTPS pleno, sockets); DoT/DoH (opção futura) |
| Rede — DNS | **presente** | `platform/network/maze_dns.c` + `maze_dns.h`: resolvedor próprio (UDP:53, /etc/hosts primeiro, CNAME até 3, cache 16 entradas TTL 30–300 s, fallback 10.0.2.3); `platform/network/maze_dhcp.c`: cliente DHCP one-shot (DISCOVER/OFFER/REQUEST/ACK com retransmissão, roda no boot pelo maze-init); método `resolve` no `maze_netd.c`; `maze-netctl resolve` | DoT/DoH como opção; DNS por app |
| Rede — VPN | **ausente** | Só política ("VPN permitida para qualquer app de VPN Maze", `docs/PRIVACY_SECURITY.md`) + slot de UI no protótipo | Serviço de VPN do sistema (tun, perfis, kill switch), API para apps de VPN |
| Rede — email e outros | **parcial** | App Email headless (`apps/mail/`); IMAP/SMTP real é futuro | IMAP/SMTP real, push, anexos |
| Interface NFC | **ausente** | Só ícone/slot na statusbar do protótipo (`i-nfc`, `sbExtras.nfc` sem toggle de UI, `docs/DESIGN_SYSTEM.md`); contrato HAL `maze_hal_nfc.h` existe (passo 2.1, 2026-12-05) com stub virtio que reporta ausência no emulador | Serviço de NFC, permissão, uso por aproximação. Hoje só o contrato existe |
| Interface de operação de leitura e escrita USB | **parcial** | Contrato HAL `maze_hal_usb.h` existe (passo 2.1) + backend libusb 1.0.30 (LGPL-2.1, biblioteca dinâmica separada); kernel #14 com subsistema USB (`CONFIG_USB` + xHCI + storage) — passo 2.4 CONCLUÍDO em 2026-12-05 (`tests/floor2-2.4-complete.sh`, exit 0): dispositivo USB enumerado no guest, GET_DESCRIPTOR + BOT INQUIRY funcionam, `/dev/sda` via usb-storage | Montagem, leitura/escrita via app Arquivos, MTP/PTP, OTG em hardware real |
| Atualizações de sistema, apps e recursos | **parcial** | §8 (pacote OTA, app Atualização do sistema, Recovery); Store protótipo (§6) | Update Manager como serviço; canal NSC real; atualização de apps via Store assinada; atualização de recursos (sons, fontes). Recovery implementado |
| Maze Security acessível pelo usuário | **parcial** | §9; acesso via Ajustes › Segurança + central de Segurança do Recovery (protótipo); rota do kernel simulada (`__mazeSecRoute`) | Módulo implementado; rota do kernel real; central no Recovery funcionando no aparelho |
| Apps com pacotes de descompactação, plugins e ferramentas em `.mzp` | **parcial** | 13 apps + launcher com `.mzp` em `out/`; Atualização do sistema, Galeria e Contatos sem `.mzp` nativo; extensões com mecanismo ok mas hospedeiro do adblock aposentado; ferramentas `.mzp` presentes (§7) | `.mzp` nativos de Atualização do sistema, Galeria e Contatos; hospedeiros ativos para extensões; verificação Ed25519 (§9) |

**Leitura rápida:** de 17 linhas, **5 ausentes totais**
(interface/compositor, câmeras, sensores, VPN, NFC) e
12 parciais. Nenhum módulo de hardware de uso diário está presente
por completo.

---

## 12. Lacunas e bloqueios para "totalmente estável e funcional"

Ordem de trabalho (Lucas): kernel primeiro, depois segurança,
depois Recovery, depois hardware. Abaixo, os bloqueios para **uso
diário** em ordem de impacto — o que mais impede usar o aparelho
todo dia vem primeiro. Os módulos estão listados com status na
seção "Uso diário" acima; aqui está o que falta em cada um.

| # | Bloqueio para uso diário | Subseção |
|---|---|---|
| 1 | ~~Baseline do kernel não congelada (portão)~~ — **RESOLVIDA em 2026-12-05: baseline congelada na build #14** (USB + pstore; antes #12, passo 0.4) | 12.1 |
| 2 | Sem interface completa nem navegação nativa (compositor) | 12.8 |
| 3 | Sem gerenciamento de hardware (display, áudio, câmera, redes, sensores) | 12.14 |
| 4 | Rede incompleta: sem VPN, email local, protocolos mínimos (DNS resolvido no passo 1.4) | 12.13 |
| 5 | Sem NFC (USB resolvido no passo 2.4 — ver §12.12) | 12.12 |
| 6 | Segurança incompleta: SHA256, Maze Security e seccomp/SELinux | 12.4, 12.5, 12.3 |
| 7 | Sem dm-verity/FBE/A-B e sem persistência | 12.2, 12.9 |
| 8 | Sem Recovery e sem canal de atualização real | 12.6 |
| 9 | Apps `.mzp` incompletos (Atualização do sistema, Galeria, Contatos; RAR) | 12.8 |
| 10 | Nenhum BSP de aparelho real (qualquer SoC) | 12.7 |
| 11 | Itens administrativos e de distribuição | 12.10 |

### 12.1 Baseline do kernel — CONGELADA (bloqueio nº 1 RESOLVIDO em 2026-12-05)

**Resolvido.** A baseline está congelada na **build #14**
(`out/Image-maze`, 13.246.976 bytes, `#14 SMP Sat Dec  5 20:35:00 UTC
2026`, SHA256 `b1b8ac52…`; build #12 preservada em
`out/Image-maze-build12`, build #10 em `out/Image-maze-build10`).
Build #14 (2026-12-05): USB + pstore habilitados no defconfig (10
opções; auditoria: 80 opções, 0 divergências reais). Provas com log,
todas em 2026-12-05 (re-run serializado, após duas tentativas
fracassadas por causas externas ao kernel — erro de link no
harness do host e uma corrida de rebuild da imagem do emulador;
ver `docs/KERNEL_STABLE.md` §2): regressão completa
(`tests/phase3-all.sh`,
`out/phase3-gate-2026-12-05-14-rerun.log` — "FASE 3 COMPLETA — TODOS
OS TESTES PASS", 19 RESULTADO lines, 0 panic/error/fail, QEMU exit
0); estabilidade (`tests/kernel-stability.sh`,
`out/kernel-stability-2026-12-05-14.log` — 5/5 boots, 3/3 reboots,
varredura extra zerada: 0 BUG / 0 WARNING / 0 Call Trace / 0 OOM /
0 taint de assinatura / 0 panic); reprodutibilidade
(`build/build-kernel.sh --repro-only`,
`out/kernel-repro-2026-12-05-14.log` — dois builds byte-identical,
mesmo SHA256 `43b105e0…`). `docs/KERNEL_STABLE.md` §2/§6 atualizados
com os resultados reais da build #14; a baseline anterior (#12) foi
congelada em 2026-12-05, passo 0.4 (Landlock + IMA/EVM).
**O portão está aberto: o Andar 3 pode começar (somente por ordem).**
Ressalvas registradas em `docs/KERNEL_STABLE.md`: o módulo
`maze-hello.ko` carrega com assinatura válida, mas o kernel ainda
imprime o aviso de módulo out-of-tree (a flag 'O' vale para qualquer
módulo fora da árvore, assinado ou não); a build #14 é 669.696 bytes
maior que a #12 (os novos subsistemas USB + pstore); a build #12 é
335.872 bytes maior que a #10 (os novos subsistemas de segurança);
a build #10 era 63.488 bytes menor que a #8 com o mesmo defconfig e
toolchain (causa não investigada, impacto zero nos testes); o backup
da chave de assinatura do módulo foi salvo no MEGA do usuário em
2026-12-05 (pasta "Maze", `maze-signing-key-backup.zip`) — a chave
original segue em `kernel/linux/certs/`, fora do repo.

**Atualização 2026-12-06 — baseline movida para a build #21** (step 0.5,
`CONFIG_SWAP=y` + `CONFIG_PSI=y` no defconfig, `docs/ERAM.md` §13;
a build #19 ficou preservada em `out/Image-maze-build19`). Build #21
(`out/Image-maze`, 13.249.024 bytes, `#21 SMP Sun Dec  6 18:07:11 UTC
2026`, SHA256 `ab2502bc…`): regressão completa 19 PASS
(`out/phase3-gate-21.log`), segurança C1 23 checks PASS + C3 re-gate
55/55 + host PASS + C4 re-gate 26/26 + host PASS, estabilidade 5/5
boots + 3/3 reboots + instalador (`out/kernel-stability.log`),
reprodutibilidade byte-identical SHA256 `f08683a3…`
(`out/kernel-repro21.log`), auditoria do defconfig 84 opções /
0 divergências (`out/defconfig-audit-2026-12-06-swap-psi21.log`).
Detalhes em `docs/KERNEL_STABLE.md` §2/§6.

### 12.2 dm-verity / dm-crypt / FBE e A/B não implementados

O kernel tem as opções (`DM_VERITY`, `DM_CRYPT`,
`FS_ENCRYPTION`), mas no emulador `/data`, `/cache`, `/vault`,
`/secure` e `/user` são tmpfs voláteis (nada persiste entre
boots) e o sistema tem slot único. Verificação de integridade do
sistema hoje é a do `.mzp` (hashes + assinatura v0.1). Implementar
no hardware: dm-verity em `/system`, dm-crypt + FBE em `/data`,
`/secure` e `/user`, dois slots A/B com volta automática, e a
adaptação do A/B para hardware A-only (partições dinâmicas).

### 12.3 Seccomp sem filtros e SELinux sem política

O kernel oferece seccomp-bpf e SELinux, mas o sandbox Maze
(userspace) ainda não instala filtros seccomp nem carrega política
SELinux — o bloqueio é DAC + namespaces. É gap de plataforma, não
do kernel. Também falta remontar o `/proc` por app (hoje mostra o
namespace de PID do host — cosmético) e isolar o `/tmp`
compartilhado.

### 12.4 Assinaturas SHA256 placeholder → Ed25519

`.mzp` e `.mza` usam `SIGNATURE` = Ed25519 de `MANIFEST.sha256`
(v1.0) desde o Floor 1, passo 1.3 (2026-12-05): libsodium 1.0.20,
chave NSC Studios (privada em `.private/`, fora do repo; pública
em `platform/security/mzp_signing_pubkey.hex` e no guest em
`/system/security/`). O placeholder SHA256 (v0.1) é rejeitado por
todos os verificadores — pacotes antigos precisam ser
re-assinados. A verificação Ed25519 + anti-rollback é o que o
Recovery exige antes de aplicar um update. Falta: chave dedicada
do Maze para assinatura de módulos (em `/secure`) e endurecer
`MODULE_SIG_FORCE=y` (recusar módulos não assinados).

### 12.5 Maze Security e rota de segurança do kernel

O módulo (`/system/security/`) está em implementação sobre a
baseline congelada; a rota de segurança (decisão de elevação no
kernel, níveis como estado do kernel, timer de 1 h mantido pelo
kernel) hoje existe só como desenho + simulação na interface.
Limite honesto permanente: sem chip de hardware não há raiz de
confiança em hardware nem atestado — a garantia é software sobre
`/secure` selado.

### 12.6 Maze Recovery em implementação

Desenho aprovado (full flat, 75%, esquerda) e `docs/RECOVERY.md`
escrito, mas `platform/recovery/` ainda não existe no disco e
`tests/recovery-all.sh` é desenho de teste. Sem o Recovery não há
instalação de firmware (o único caminho de flash passa por ele),
nem central de segurança fora do sistema, nem ajustes de kernel
gerenciados.

### 12.7 Nenhum BSP de aparelho real; HAL por SoC só virtio

Nenhum modelo real tem BSP. Aparelho de referência: **Moto G52 (Snapdragon 680, 4 GB RAM), codinome `rhode`** — decidido em 2026-12-05; BSP ainda não iniciado.
GPU/modem/ISP de câmera/áudio/sensores dependem de blobs fechados
do fabricante; sem o blob verificado no aparelho de referência, o
driver não existe. O BSP v1 honesto de qualquer modelo é boot +
tela + toque + armazenamento + USB + GPU + Wi-Fi/BT + bateria —
sem modem, sem câmera, sem áudio até haver caminho. O kernel do
BSP é versionado à parte da baseline do emulador e nunca misturado
com ela sem regressão.

### 12.8 Apps nativos sem UI real no emulador

Os 13 apps rodam headless no guest (o SDK v0.1 não tem kit de UI
nem compositor — DRM/KMS + Mesa é o caminho desenhado). Faltam
os pacotes `.mzp` nativos de Atualização do sistema, Galeria e
Contatos (hoje só interface); SMS/RCS com rádio real, SMTP real,
captura real de câmera HAL, extração RAR e transcrição no aparelho
são trabalho futuro. A suíte precisa ser re-testada sem o
Navegador. A interface de navegação (launcher, gestos, gaveta,
Recentes) também só existe no protótipo; a navegação nativa
depende do mesmo compositor + UI Toolkit.

### 12.9 Persistência e dados

No emulador, `/data`, `/cache`, `/vault`, `/secure` e `/user` são
RAM (tmpfs) — nada persiste entre boots. Persistência real exige
disco (partições + dm-crypt/FBE, §12.2). Backup/restauração do
usuário é função do Recovery (§8).

### 12.10 Itens administrativos e de distribuição

- **Licença da plataforma Maze: a definir** (o README diz "a
  definir" — sem licença, ninguém pode legalmente usar o código
  do repositório público; decisão do Lucas).
- **Binários fora do repositório:** 5 OGGs, 4 PNGs de ícone,
  fontes woff2, kernel Images, `launcher.mzp`/`hello-sdk.mzp` —
  upload manual via web UI (não passam no push por snapshot).
- **Chave nova do OpenWeatherMap:** a antiga foi comprometida e
  deve ser apagada; a nova vai só como segredo `OWM_API_KEY` do
  Worker (nunca em chat, código, docs ou memória). O Clima fica em
  demonstração local até lá — e o proxy é infra de
  desenvolvimento, não componente do firmware.
- **Canal de atualização NSC real:** servidor + assinatura +
  distribuição (hoje o download é simulado no protótipo).

### 12.12 NFC — ausente total; USB — HAL/kernel presente, integração de arquivos pendente

**NFC:** não existe nada — nem contrato HAL, nem serviço, nem
permissão, nem stack. O único traço no projeto é o ícone/slot na
statusbar do protótipo (`i-nfc`, `sbExtras.nfc` sem toggle de UI).
Falta: interface HAL de NFC, serviço, permissão, uso por
aproximação (pagamento, pareamento, etiquetas).

**USB (leitura/escrita):** passo 2.4 CONCLUÍDO em 2026-12-05
(`tests/floor2-2.4-complete.sh`, exit 0, sobre o kernel congelado
#14): dispositivo USB enumerado no emulador, controle
GET_DESCRIPTOR + bulk BOT INQUIRY funcionam, `/dev/sda` presente
via usb-storage do kernel. Falta: montagem, leitura/escrita via app
Arquivos, MTP/PTP, OTG em hardware real. (O "USB" que aparece no
escopo do BSP, §12.7, é conectividade do aparelho, não a interface
de arquivos.)

### 12.13 Rede completa: DNS, VPN, email e protocolos

**DNS: presente desde o passo 1.4 (2026-12-05).** Resolvedor
próprio em `platform/network/maze_dns.c` (UDP:53, /etc/hosts
primeiro, CNAME até 3, cache 16 entradas TTL 30–300 s, fallback
10.0.2.3) + cliente DHCP one-shot em `platform/network/maze_dhcp.c`
(roda no boot pelo maze-init, com retransmissão). Falta DoT/DoH
como opção e DNS por app. Nota de ambiente: no sandbox do host o
UDP de saída é bloqueado, então o DNS do slirp (10.0.2.3) não
responde neste ambiente — o teste usa o stub local
`maze_dns_stub.c` (loopback) e o slirp é best-effort.

**VPN: ausente.** Existe só a política ("VPN permitida para
qualquer app de VPN Maze") e o slot de UI no protótipo. Falta o
serviço de VPN do sistema (tun, perfis, kill switch) e a API para
apps de VPN.

**Protocolos de internet: parciais.** O `netd` faz GET com timeout
de 5 s e até 2048 bytes. Falta HTTP/HTTPS pleno e sockets para os
apps.

**Email: parcial.** O app Email roda headless; IMAP/SMTP real,
push e anexos são trabalho futuro.

### 12.14 Gerenciamento de hardware: display, áudio, câmera, sensores

**Display: parcial.** O contrato HAL completo existe
(`maze_hal_display.h`: modo, taxa de atualização, HDR, AOD,
brilho, DisplayPort alt mode, dobrável/capa) e a pilha de
renderização DRM/KMS + Mesa + EGL/GLES2 está provada no emulador
(passo 2.3, 2026-12-05). Falta gerenciar brilho/resolução/taxa de
atualização por aparelho, DRM por SoC e o compositor (ver 12.8).

**Áudio: parcial.** O contrato HAL existe (`maze_hal_audio.h`) e
o roteamento via PipeWire 1.2.7 está provado no emulador (passo
2.3, 2026-12-05: tom de 440 Hz roteado ao null sink com links
reais no grafo). Falta o serviço de áudio (mixer, roteamento,
captura) e o áudio real por HAL no hardware — o kernel congelado
não tem drivers de som, então o guest só prova o grafo.

**Câmera: ausente.** O contrato HAL existe (`maze_hal_camera.h`,
passo 2.1, 2026-12-05); o app Câmera é headless e o stub virtio
reporta ausência no emulador. Falta ISP por SoC e captura real.

**Sensores: ausente.** O contrato HAL existe
(`maze_hal_sensors.h`, passo 2.1 + extensão, 2026-12-05: 15
tipos); a permissão `sensors` existe no vocabulário, mas nenhum
serviço lê sensor. Falta o serviço (acelerômetro, giroscópio,
proximidade, luz, bússola).

**Redes (gerenciamento): parcial.** O `netd` existe no nível do
serviço; falta gerenciar Wi-Fi, dados móveis e rádio, e o
firewall por app via nftables.

### 12.15 O que o firmware NÃO promete (para não virar dívida)

- Compatibilidade com APK (só como container isolado, se um dia
  existir — fora da v1.0).
- Conta em nuvem, backup em nuvem, assistente com nuvem.
- "Funciona em todos os smartphones" — um modelo por vez, com BSP
  documentado e testado.
- Proteção contra ataque físico com laboratório/extração de chip
  ou backdoor intencional de hardware do SoC (fora do escopo da
  v1.0).
- Travar o bootloader de volta com OS próprio (não há como; a
  proteção real é detecção + selamento — ver §2).

---

## Anexo — mapa de arquivos (onde cada coisa mora)

| Área | Caminhos |
|---|---|
| Kernel | `kernel/configs/maze_defconfig`, `kernel/linux/` (fonte Debian 6.12.117), `kernel/README.md`, `out/Image-maze`, `out/Image-maze-build5` |
| Boot / init / runtime | `platform/init/maze_init.c`, `platform/runtime/maze-runtime.sh`, `build/make_initramfs.py`, `out/initramfs.cpio.gz`, `emulator/qemu-run.sh` |
| IPC | `platform/ipc/maze_ipc.{c,h}`, `platform/ipc/test/` |
| HAL | `platform/hal/include/maze_hal.h`, `platform/hal/virtio/`, `platform/hal/soc/{qualcomm,exynos,mediatek,kirin,unisoc}/` |
| Segurança | `platform/security/{maze_permd,maze_sandbox,maze_vaultd,maze_crypto,maze_secure,maze_secure_probe,maze_permctl,maze_sysutil}.c`, `platform/security/maze_permissions.h`, `platform/security/test_crypto.c` |
| Rede | `platform/network/maze_netd.c`, `platform/network/maze_netctl.c` |
| SDK | `platform/sdk/maze_sdk.{c,h}`, `platform/sdk/README.md`, `out/libmaze_sdk.a` |
| Apps | `apps/{launcher,phone,messages,camera,calendar,notes,recorder,files,store,music,clock,mail,calculator,settings,hello-sdk}/` (+ `apps/browser/` — removido da suíte) |
| Componentes | `system/components/` (12 componentes + `seed.txt`), `system/bin/{maze-component,maze-install-app,maze-driver-install,maze-anim-player,maze-phase3-test,…}` |
| Drivers | `drivers/{virtio-hal,maze-hello,broken-plugin,virtio-hal-missingdep,virtio-hal-wrongsoc}/`, `docs/DRIVERS.md` |
| Animações | `animations/{boot,shutdown}/`, `animations/build-anim.py`, `out/{boot,shutdown}.mza` |
| Sistema | `system/{bin,components,config,framework,hal,media,services}/` |
| Recovery | `docs/RECOVERY.md`; `platform/recovery/` (em implementação) |
| Build | `build/{build.sh,build-kernel.sh,build-emulator-image.sh,make_initramfs.py}` |
| Ferramentas | `tools/{mzp,mza,gen-system-sounds,make-bad-pkg,bc-shim}.py` |
| Testes | `tests/phase{1,2,3}-*.sh`, `tests/kernel-stability.sh`, `tests/recovery-all.sh` (desenho) |
| Docs | `docs/{ARCHITECTURE,PRIVACY_SECURITY,PARTITIONS,DRIVERS,NATIVE_APPS,COMPONENTS,ANIMATION_FORMAT,KERNEL_STABLE,EMULATOR_TEST,ROADMAP,PHASE4,SOC_SUPPORT,RECOVERY,DESIGN_SYSTEM,GESTURES,LOCKSCREEN,LAUNCHER,VERIFICATION,POWER}.md` |
| Artefatos | `out/` (Image, initramfs, `.mzp`, `.mza`, logs `out/emulator-*.log`) |
