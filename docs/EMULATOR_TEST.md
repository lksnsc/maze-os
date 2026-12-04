# Maze OS — Teste do emulador (Fase 1, primeiro boot)

- **Data:** 2026-12-04
- **Resultado: PASS**
- **Log completo:** `out/emulator-boot.log` (270 linhas, 0 ocorrências de
  `error`/`fail`/`panic`/`warning`/`unable`)
- **Tempo:** kernel ate o power down em ~3,2 s; QEMU saiu com codigo 0
  em ~4,5 s de parede (sem precisar do timeout de 90 s)

## O que foi testado

Boot completo no QEMU ARM64 `virt`: kernel -> `/init` (maze-init, PID 1,
em C) -> Maze Runtime (shell) -> re-verificacao do `.mzp` dentro do
guest (busybox `sha256sum` + `unzip`) -> execucao do `main.sh` do
launcher -> power down limpo.

## Ambiente (host)

- Ubuntu 24.04.5 LTS, 4 CPUs, 7,7 GB RAM (~700 MB livres durante o teste)
- QEMU emulator version **8.2.2** (Debian 1:8.2.2+ds-0ubuntu1.20)
- aarch64-linux-gnu-gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) **13.3.0**
- GNU cpio 2.15, Python 3.12.3
- Instalacao via apt (`apt-get install qemu-system-aarch64
  gcc-aarch64-linux-gnu binutils-aarch64-linux-gnu cpio gzip unzip
  python3 curl file xz-utils dpkg-dev`). Aviso do apt: 1 indice do
  mirror secundario (`mirror.cogentco.com`, noble-security universe)
  falhou com `Connection failed` e foi ignorado; a instalacao usou o
  indice principal e concluiu com exito.

## Kernel — pre-compilado (decisao documentada)

- **Fonte:** pacote Debian trixie (stable)
  `http://deb.debian.org/debian/pool/main/l/linux-signed-arm64/linux-image-6.12.117+deb13-arm64_6.12.117-1_arm64.deb`
- **Pacote:** linux-image-6.12.117+deb13-arm64, versao **6.12.117-1**
- **SHA256 do .deb:** `73805585385c78e048e63fdfba66da36bab724c2cdebd96a3055a8a4f1ae287a`
  (conferido contra o indice `dists/trixie/main/binary-arm64/Packages.gz`)
- **Kernel extraido:** `out/Image`, 37.732.288 bytes,
  `Linux kernel ARM64 boot executable Image, little-endian, 4K pages`
- **SHA256 de out/Image:** `0c57da85c644612106cba32d3528151c73b752ad72eb0f20b898f677406e5e65`
- **Versao no boot:** `Linux version 6.12.117+deb13-arm64 #1 SMP Debian 6.12.117-1 (2026-11-12)`
- O kernel **nao** foi compilado do zero nesta tarefa, conforme o plano.
  A validacao do `maze_defconfig` (compilar o Linux 6.12 com a
  configuracao Maze) continua **pendente** — ver "O que NAO foi testado".

## Busybox — fonte alternativa

- **Tentativa 1 (falhou):** `https://busybox.net/downloads/binaries/1.35.0-aarch64-linux-musl/busybox`
  retornou **404 Not Found**. Uma fonte alternativa foi usada, conforme o plano.
- **Fonte usada:** pacote Debian trixie `busybox-static` 1:1.37.0-6+b9 arm64
  `http://deb.debian.org/debian/pool/main/b/busybox/busybox-static_1.37.0-6+b9_arm64.deb`
- **SHA256 do .deb:** `c833be48abfa16bc19c4966ec93e289ff1ce5d2f1476cad3a57bd105378cd15c` (conferido)
- **Binario:** `ELF 64-bit LSB executable, ARM aarch64, statically linked`,
  sem INTERP, 1.975.064 bytes
- **SHA256 do binario:** `7d93682be37cf6ed46699f6fff546b80bf133cf8ec342c2d04bc23387f78bc34`

## Initramfs

- **Build:** `./build/build-emulator-image.sh`
  (verifica `.mzp` no host -> compila maze-init estatico ->
  monta root -> empacota com `build/make_initramfs.py`)
- **Arquivo:** `out/initramfs.cpio.gz`, 1.302.343 bytes
- **SHA256:** `32c49d9955633e0337b8ccc105305209b490ac97953ea20c6387be2bf062bc0a`
- **Conteudo:** `/init` (maze-init estatico, BuildID
  `aa33c8f33b91765d8ed99de6a2ed7852db68903d`), `/bin/busybox` +
  symlinks dos applets usados, `/maze-runtime.sh`,
  `/apps/launcher.mzp`, `/dev/console` e `/dev/null` (nos de
  dispositivo criados pelo empacotador — o ambiente nao permite
  `mknod`, ver `build/make_initramfs.py`)
- Validado de forma independente: `zcat out/initramfs.cpio.gz | cpio -t`
  lista as 39 entradas.

## App `.mzp` — verificacao no host (antes do boot)

```
$ python3 tools/mzp.py verify out/launcher.mzp
OK VERIFICADO: out/launcher.mzp — studio.nsc.maze.launcher 0.1.0 (3 arquivos, entry=main.sh, permissoes=[])
SHA256: 545d7cff4ef1f0da8815654ea045199bb5330a14e1d815a92a2b70758b60965c
```

## Comando QEMU usado

```bash
timeout 90 ./emulator/qemu-run.sh > out/emulator-boot.log 2>&1
# = qemu-system-aarch64 -machine virt -cpu cortex-a76 -m 1024 -smp 2 \
#     -kernel out/Image -initrd out/initramfs.cpio.gz \
#     -append "console=ttyAMA0" -nographic
```

`-m 1024` (nao 2048) por causa da RAM livre baixa do host.
O script `emulator/qemu-run.sh` foi atualizado para este comando
(antes usava `-m 2048 -smp 4 -display gtk` + virtio-gpu/net, que o
teste v0.1 nao precisa).

## Trechos relevantes do log

```
[    0.000000] Linux version 6.12.117+deb13-arm64 (debian-kernel@lists.debian.org) (aarch64-linux-gnu-gcc-14 (Debian 14.2.0-19) 14.2.0, GNU ld (GNU Binutils for Debian) 2.44) #1 SMP Debian 6.12.117-1 (2026-11-12)
[    0.000000] Machine model: linux,dummy-virt
[    0.000000] Kernel command line: console=ttyAMA0
[    0.264807] Memory: 918180K/1048576K available (15744K kernel code, 3822K rwdata, 13988K rodata, 3136K init, 938K bss, 61616K reserved, 65536K cma-reserved)
[    2.340443] Run /init as init process
[maze-init] Maze OS v0.1.0 — iniciando (PID 1, emulador)
[maze-init] pacote presente: /apps/launcher.mzp
[maze-init] verificacao completa do .mzp: delegada ao runtime (busybox sha256sum+unzip)
[maze-init] subindo Maze Runtime: /maze-runtime.sh
[maze-runtime] Maze Runtime v0.1 — instalando /apps/launcher.mzp
[maze-runtime] extraindo pacote...
[maze-runtime] conferindo hashes (MANIFEST.sha256)...
README.md: OK
main.sh: OK
maze.json: OK
[maze-runtime] conferindo assinatura (SIGNATURE = sha256 de MANIFEST.sha256)...
[maze-runtime] conferindo manifesto maze.json...
[maze-runtime] OK VERIFICADO (guest): studio.nsc.maze.launcher 0.1.0 (3 arquivos, entry=main.sh, permissoes=[])
[maze-runtime] executando entry main.sh...
MAZE LAUNCHER 0.1.0 — studio.nsc.maze.launcher
MAZE OK: launcher iniciado, 0 permissoes pedidas
apps instalados:
launcher.mzp              studio.nsc.maze.launcher
MAZE LAUNCHER OK
[maze-runtime] launcher terminou — desligando
[    3.163122] reboot: Power down
```

Criterio de sucesso atingido: kernel deu boot, init rodou, `.mzp`
re-verificado no guest, `main.sh` rodou e imprimiu **MAZE LAUNCHER OK**.

## O que e o PID 1 de verdade (sem exagero)

- **PID 1 e o `maze-init` em C** (`platform/init/maze_init.c`,
  compilado estatico para aarch64). Ele monta `/proc`, `/sys`, `/dev`,
  `/tmp`, checa a presenca do `.mzp`, sobe o runtime como filho com
  `fork`/`waitpid` e desliga a maquina quando o runtime termina.
- O runtime (`platform/runtime/maze-runtime.sh`, shell via busybox)
  faz a re-verificacao do `.mzp` e executa o launcher. Ele NAO e o
  PID 1 e NAO e o maze-init — isso esta documentado no proprio codigo.
- Adaptacao honesta: o esqueleto original do maze-init tentava subir
  os servicos crypto/HAL/permission/network/UI, que ainda nao existem
  como binarios. Essas chamadas foram removidas; os servicos entram
  nas Fases 2-3.

## Limitacoes conhecidas (nao escondidas)

1. ~~Kernel pre-compilado Debian, nao o kernel Maze compilado com
   `maze_defconfig`. A config Maze continua sem validacao por
   compilacao.~~ — **Resolvido em 2026-12-04:** o kernel Maze foi
   compilado da fonte Debian 6.12.117 com `maze_defconfig` e deu boot
   com ALL PASS (ver seção "Boot com o kernel Maze" abaixo). O boot
   com o kernel Debian pré-compilado continua registrado acima como
   referência.
2. **Verificacao no guest e parcial:** busybox confere hashes,
   assinatura v0.1 e campos basicos do manifesto via grep. A
   verificacao completa (`tools/mzp.py verify`, com validacao de
   manifesto/permissoes/JSON) so existe no host — nao ha Python no
   initramfs.
3. **Assinatura v0.1 e placeholder:** `SIGNATURE` = sha256 de
   `MANIFEST.sha256`, nao Ed25519. Ed25519 e v0.2.
4. **Sem servicos de sistema ainda:** nao ha crypto, HAL, Permission
   Manager, rede ou UI de verdade. O launcher e um script shell.
5. **Sem virtio-gpu/net/blk neste teste:** o teste v0.1 so precisa de
   console serial. GPU/rede entram nas proximas fases.
6. **Sem verified boot / dm-verity (ainda):** desde a v0.2 existe um
   `/system` de fato somente-leitura (bind + `MS_RDONLY`, conferido em
   `/proc/mounts`) e um `/vendor` idem — ver `docs/PARTITIONS.md` — mas
   a verificação de integridade continua sendo a do `.mzp` (hashes +
   assinatura v0.1), não dm-verity, e não há verified boot da cadeia
   bootloader → kernel → system.

## Proximos passos

1. ~~Compilar o Linux 6.12 com `maze_defconfig` (`-j2`) e repetir o
   boot com o kernel Maze~~ — **FEITO em 2026-12-04: ver seção "Boot com
   o kernel Maze" abaixo (ALL PASS: kernel + init + launcher +
   montagens).**
2. Testar reinicio (`reboot`) e falha de servico sem travar o sistema.
3. HAL `virtio` + IPC v1 (Fase 1 restante).
4. Depois: Permission Manager + Sandbox (Fase 2).

---

# Boot com o kernel Maze (compilado da fonte Debian) — 2026-12-04

- **Data:** 2026-12-04
- **Resultado: ALL PASS** — kernel, init, launcher e montagens, cada um
  com seu próprio critério (tabela abaixo)
- **Log completo:** `out/emulator-boot-maze-kernel.log` (217 linhas,
  0 ocorrências de `error`/`panic`/`fail`, QEMU exit 0, ~3,5 s de parede
  — o guest desliga sozinho, sem precisar do timeout de 90 s)
- **Layout de partições/montagens:** `docs/PARTITIONS.md`

## Fonte — Debian 6.12.117 com patches Debian, NÃO vanilla

- **Fonte:** `apt-get source linux` (trixie `deb-src`, assinado pelo
  arquivo Debian), versão **6.12.117-1** — extraída em `kernel/linux/`
  (1,6 GB, patches Debian aplicados). **Não é o Linux vanilla do
  kernel.org:** o clone do kernel.org foi descartado sem processar por
  ordem do usuário (verificação de segurança automática o sinalizou) e
  a rota aprovada foi a fonte Debian.
- **Verificação da assinatura (honesta):** a assinatura GPG direta do
  `.dsc` não foi verificável aqui (chave do mantenedor
  `carnil@debian.org` fora do keyring do arquivo), mas a cadeia do apt
  foi verificada: `apt-get update` validou a assinatura do `InRelease`
  da trixie com a chave do arquivo Debian → o índice `Sources`
  assinado → os SHA256 das três peças baixadas (`.dsc`, orig tar,
  debian tar) conferem exatamente com o índice, e o `.dsc` interno
  confere com os dois tarballs (`dpkg-source` verificou na extração).
- **Kernel Debian pré-compilado preservado:** `out/Image`
  (SHA256 `0c57da85…e5e65`) e `out/Image-debian-6.12.117` não foram
  apagados; o registro do boot com ele continua acima, intacto.

## Build do kernel Maze

- **Defconfig:** `kernel/configs/maze_defconfig` → copiado para
  `arch/arm64/configs/maze_defconfig`; `make maze_defconfig` com
  **57 opções, 0 divergências reais**.
- **Correções de defconfig encontradas no caminho (cada uma custou um
  boot falho, documentadas no cabeçalho do defconfig):**
  1. `CONFIG_SERIAL_AMBA_PL011=y` + `CONFIG_SERIAL_AMBA_PL011_CONSOLE=y`
     — sem o driver da serial do QEMU virt, o primeiro boot do kernel
     Maze travou 90 s sem uma linha no log (boot cego).
  2. `CONFIG_BLK_DEV_INITRD=y` + `CONFIG_RD_GZIP=y` +
     `CONFIG_DEVTMPFS=y` — sem suporte a initramfs, o segundo boot
     chegou ao panic `VFS: Unable to mount root fs on unknown-block(0,0)`.
     **Correção de premissa:** o `emulator/qemu-run.sh` já passava o
     initramfs com `-initrd` (o mesmo comando que fez o boot Debian
     passar, trocando só o kernel) — a causa do panic era a falta de
     `BLK_DEV_INITRD` no kernel Maze, não a invocação do QEMU. Nenhum
     parâmetro foi inventado: o comando é o mesmo do boot Debian.
  3. 15 opções do defconfig original eram descartadas em silêncio pelo
     Kconfig (pais sem default) e 5 símbolos não existiam no 6.12
     (`MNT_NS`, `CGROUP_NS`, `VIRTIO_GPU`, `CRYPTO_FSCRYPT`,
     `KVM_ARM_HOST`) — corrigidos (ver cabeçalho do defconfig).
- **Build final (build 3):** `make ARCH=arm64
  CROSS_COMPILE=aarch64-linux-gnu- -j2 Image` — **exit 0 em ~23,7 min**
  (a mudança de initramfs invalidou grande parte do código central).
  Log: `/tmp/maze-kernel-build3.log`.
- **Image:** `out/Image-maze`, 12.239.360 bytes, SHA256
  `df16788d8c42d731e4b58844f373dfc63af31b225d4f1b0d3681a08845a80d2c`,
  `Linux kernel ARM64 boot executable Image, little-endian, 4K pages`.
- **Versão no boot:** `Linux version 6.12.117 (root@htch-runtime)
  (aarch64-linux-gnu-gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, GNU ld
  (GNU Binutils for Ubuntu) 2.42) #3 SMP Fri Dec  4 15:05:07 UTC 2026`

## Initramfs v0.2 (layout de partições)

- **Build:** `./build/build-emulator-image.sh` (verifica `.mzp` no host
  → compila maze-init v0.2.0 estático → monta root com o layout →
  empacota com `build/make_initramfs.py`).
- **Arquivo:** `out/initramfs.cpio.gz`, 1.339.670 bytes, SHA256
  `d9cc1c27854a873fb1376f1cb274933a77c69b83d12bd61e530c79391fdf7de9`,
  48 entradas (47 + `TRAILER!!!`).
- **maze-init v0.2.0:** `ELF 64-bit LSB executable, ARM aarch64,
  statically linked`, BuildID
  `581d506850729d1ea98597c5fd5b4c4cb100579f`, 772.336 bytes.
- **Mudança em relação à v0.1:** o pacote do launcher passa a viver em
  `/system/apps/launcher.mzp` (sistema, somente leitura) em vez de
  `/apps/launcher.mzp`; `/apps` fica como diretório de instalação.
  Layout completo em `docs/PARTITIONS.md`.

## Comando QEMU usado

```bash
timeout 90 ./emulator/qemu-run.sh out/Image-maze out/initramfs.cpio.gz > out/emulator-boot-maze-kernel.log 2>&1
# = qemu-system-aarch64 -machine virt -cpu cortex-a76 -m 1024 -smp 2 \
#     -kernel out/Image-maze -initrd out/initramfs.cpio.gz \
#     -append "console=ttyAMA0" -nographic
```

Idêntico ao comando do boot Debian — só o kernel foi trocado
(`out/Image` → `out/Image-maze`). Sem `root=`: com initramfs o kernel
usa o initramfs como raiz automaticamente.

## Resultado por componente

| Componente | Critério | Resultado | Prova no log |
|---|---|---|---|
| Kernel | Image-maze boota sem panic e inicializa (CPUs, memória, virtio, rede) | **PASS** | `Linux version 6.12.117 ... #3 SMP`; `Unpacking initramfs...`; `Freeing initrd memory: 1308K`; `smp: Brought up 1 node, 2 CPUs`; `Memory: 1008288K/1048576K available`; `pci-host-generic ... PCI host bridge to bus 0000:00`; `virtio-pci 0000:00:01.0: enabling device`; `NET: Registered PF_INET protocol family`; `device-mapper: ioctl: 4.48.0-ioctl ... initialised`; `SELinux: Initializing`; `Key type .fscrypt registered`; 0 ocorrências de `panic`/`error`/`fail` |
| Init | maze-init v0.2.0 roda como PID 1 e completa a inicialização | **PASS** | `Run /init as init process`; `[maze-init] Maze OS v0.2.0 — iniciando (PID 1, emulador)`; `[maze-init] subindo Maze Runtime: /maze-runtime.sh`; `[maze-init] runtime terminou (status=0) — desligando`; `reboot: Power down`; QEMU exit 0 |
| Launcher | launcher.mzp verificado (host + guest) e executado com `MAZE LAUNCHER OK`, 0 permissões | **PASS** | Host: `python3 tools/mzp.py verify out/launcher.mzp` OK antes do empacotamento; guest: `[maze-runtime] OK VERIFICADO (guest): studio.nsc.maze.launcher 0.1.0 (3 arquivos, entry=main.sh, permissoes=[])` (hashes `README.md: OK`, `main.sh: OK`, `maze.json: OK`, assinatura OK, manifesto OK); `MAZE LAUNCHER OK`; `MAZE OK: launcher iniciado, 0 permissoes pedidas` |
| Montagens | Raiz e partições padrão montadas com os flags certos | **PASS** | `[maze-init] montado: /system (bind) somente-leitura`; `[maze-init] montado: /vendor (bind) somente-leitura`; `[maze-init] montado: /data (tmpfs) leitura/escrita`; `[maze-init] montado: /cache (tmpfs) leitura/escrita`; `[maze-init] montado: /vault (tmpfs) leitura/escrita`; todos `conferido: ... montado` (inclusive `/system` e `/vendor` como somente-leitura); `/proc/mounts`: `rootfs /system rootfs ro,...`, `rootfs /vendor rootfs ro,...`, `tmpfs /data tmpfs rw,...,size=262144k,mode=755`, `tmpfs /cache tmpfs rw,...,size=131072k,mode=755`, `tmpfs /vault tmpfs rw,...,size=65536k,mode=700`; `[maze-init] /boot: fornecido pelo bootloader (QEMU -kernel/-initrd), sem dispositivo no emulador` |

## O que este check NÃO prova (sem exagero)

- **Fase 1 não está completa:** restam o teste de reinício (`reboot`) e
  de falha de serviço sem travar o sistema, e HAL `virtio` + IPC v1.
  Este ALL PASS cobre kernel + init + launcher + montagens no
  emulador — não o resto da Fase 1.
  **Atualização 2026-12-04:** os três itens acima foram executados e
  documentados nas seções seguintes (reinício, falha de serviço,
  HAL virtio + IPC v1, regressão). A declaração formal de Fase 1
  completa fica a cargo do responsável — este documento só registra
  os resultados.
- `kvm [1]: HYP mode not available` no log: esperado sob TCG (sem
  `/dev/kvm` no host de build); não é erro e não afeta o teste.
- dm-verity/dm-crypt/FBE e updates A/B continuam como plano
  documentado em `docs/PARTITIONS.md` — não implementados no emulador.
- Dados em `/data` não persistem entre boots (tmpfs = RAM).

---

# Fase 1 — testes restantes (2026-12-04)

Os três itens que faltavam depois do ALL PASS do boot foram executados
nesta ordem: reinício, falha de serviço, HAL virtio + IPC v1. Depois
deles, o boot completo foi rodado de novo como regressão. Todos os
testes usam o kernel Maze build #4 (ver seção "Kernel Maze — build #4").

## Kernel Maze — build #4 (`CONFIG_UNIX`)

- **Motivo:** a primeira tentativa do teste HAL/IPC falhou no guest
  porque o kernel build #3 foi compilado sem `CONFIG_UNIX`
  (`# CONFIG_UNIX is not set` no `.config`; o log de boot não
  registrava `PF_UNIX`, ao contrário do kernel de referência Debian).
  Sem sockets Unix, `socket(AF_UNIX)` falha no guest — o código IPC
  estava certo, faltava o suporte no kernel.
- **Correção:** `CONFIG_UNIX=y` adicionado a
  `kernel/configs/maze_defconfig` (seção Rede, com comentário
  documentando o achado). Nenhuma outra opção mudou.
- **Build #4:** `make -j2 Image`, exit 0, ~23 min. Image
  12.239.360 bytes, SHA256
  `204a94ee2045fffbf5d76f58ec3ce471dcf84f5bea8c8ce7d73a3398b17ae865`,
  `Linux version 6.12.117 ... #4 SMP Fri Dec  4 15:28:14 UTC 2026`.
  A build #3 foi preservada em `out/Image-maze-build3` (SHA256
  `df16788d8c42d731e4b58844f373dfc63af31b225d4f1b0d3681a08845a80d2c` —
  a mesma do ALL PASS original).
- `out/Image-maze` é agora a build #4.

## Teste de reinício — PASS

- **Driver:** `tests/phase1-reboot.sh`.
  O maze-init v0.3.0 lê flags da linha de comando do kernel:
  `maze.boot=1` = reiniciar após o runtime terminar com status 0;
  `maze.boot=2`/padrão = desligar. O `qemu-run.sh` aceita um 3º
  argumento (cmdline extra) e `MAZE_QEMU_NOREBOOT=1` (o reboot do
  guest faz o QEMU sair em vez de resetar a VM). O driver faz boot 1
  com `maze.boot=1` + `-no-reboot`, depois boot 2 com `maze.boot=2`.
- **Log:** `out/emulator-reboot-test.log` (438 linhas, ~4,8 s no total).
- **Prova (números de linha no log):**
  linha 4 kernel do boot 1 (`#3 SMP`, build vigente na época);
  linha 213 `MAZE LAUNCHER OK` (boot 1); linha 217 reboot solicitado;
  linha 218 `reboot: Restarting system`; linha 223 kernel do boot 2;
  linha 432 `MAZE LAUNCHER OK` (boot 2); linha 437
  `reboot: Power down`. Zero panic, QEMU exit 0 nos dois boots.
- **Resultado: PASS** — ciclo de reboot limpo, os dois boots com
  kernel + init + launcher OK.

## Teste de falha de serviço — PASS

- **Design:** supervisor no maze-init v0.3.0
  (`run_supervised_service()`): fork/exec via `/bin/sh`, registra
  cada término, reinicia até 2 vezes e depois desiste com a falha
  **contida** — o sistema continua, nunca trava o boot.
  Serviço de teste `system/services/svc-failtest.sh` (imprime
  marcador, dorme 1 s, sai com 42 sempre), executado só com
  `maze.failtest=1`, antes do runtime.
- **Driver:** `tests/phase1-failtest.sh`.
- **Log:** `out/emulator-failtest.log` (232 linhas).
- **Prova:** o serviço falhou 3 vezes (1 + 2 restarts), cada falha
  registrada (`servico svc-failtest FALHOU (status=42, tentativa
  1/3)`, `2/3`, `3/3` — "falha registrada, sistema continua");
  depois do limite, o sistema seguiu para o runtime, launcher OK
  (`MAZE LAUNCHER OK`) após a falha, desligamento limpo
  (`reboot: Power down`), zero panic, QEMU exit 0.
- **Resultado: PASS** — falha contida, sistema responsivo,
  desligamento limpo.

## HAL virtio + IPC v1 — PASS

- **Implementação:**
  - `platform/hal/virtio/maze_hal_virtio.c` + `.h` (v1.0.0): sonda
    dispositivos PCI virtio (vendor `0x1af4`) via sysfs;
    `maze_hal_init()` OK só com ≥1 dispositivo; `get_info()`
    retorna `soc=MAZE_SOC_VIRTIO`; display/áudio/power/storage
    retornam `NOT_SUPPORTED` quando o dispositivo não existe no
    guest — honesto, nada inventado.
  - `platform/ipc/maze_ipc.c` + `maze_ipc.h` (API de transporte):
    `maze_ipc_sock_path`, `maze_ipc_server_bind`,
    `maze_ipc_client_connect`, `maze_ipc_send_msg`,
    `maze_ipc_recv_msg`; socket Unix stream em
    `/tmp/maze-ipc/<servico>.sock`; loops exatos de leitura/escrita;
    `SO_PEERCRED` para identidade do chamador.
  - `platform/ipc/test/maze_ipc_server.c`: serve `maze.hal.v1`,
    método `info`, uma requisição e sai; resposta
    `pong|soc=...|virtio_pci_devices=N|hal_version=1.0.0|api=1|
    display=...|power=...`.
    `maze_ipc_client.c`: envia `ping`, sai 0 com `pong`;
    `--require-virtio` exige ≥1 dispositivo virtio.
  - `platform/runtime/maze-runtime.sh` v0.2: o runtime não desliga
    mais sozinho (o PID 1 é dono do estado de energia; o runtime
    sai com status); fase de teste IPC ligada por `maze.ipctest=1`
    (sobe o servidor em background, roda o cliente com
    `--require-virtio`, falha alto em erro).
  - `build/build-emulator-image.sh`: inclui os binários IPC em
    `/system/bin/` e o serviço de falha em `/system/services/`
    (initramfs reconstruído: 1.943.838 bytes, 52 entradas).
  - `ARCHITECTURE.md` §4/§5/§6 atualizado com o status implementado.
- **Primeira tentativa — FALHOU (causa raiz encontrada):** no guest,
  `bind()` do servidor falhou; o cliente não conectou; o runtime
  saiu 1; o maze-init desligou limpo (launcher OK e power down
  presentes no log). Causa: kernel build #3 sem `CONFIG_UNIX`
  (ver seção "Kernel Maze — build #4"). Não era bug do código IPC.
  No host, um bug separado do harness (servidor e cliente escrevendo
  no mesmo arquivo de log; o flush do servidor sobrescrevia a saída
  do cliente) foi corrigido em `tests/phase1-ipc.sh` com logs
  separados (`server.log` / `client.log`). O IPC em si já funcionava
  no host (resposta `pong|soc=virtio (QEMU virt)|
  virtio_pci_devices=8|...` — o host tem 8 dispositivos virtio PCI).
- **Driver:** `tests/phase1-ipc.sh` (host + guest).
- **Log:** `out/emulator-ipc-test.log` (231 linhas).
- **Prova (guest):** servidor ouvindo; chamador autenticado pelo
  kernel (`SO_PEERCRED`); resposta
  `pong|soc=virtio (QEMU virt)|virtio_pci_devices=1|
  hal_version=1.0.0|api=1|display=not-supported|power=not-supported`;
  cliente confirmou HAL virtio; round-trip IPC PASS; runtime marcou
  IPC PASS; launcher OK; power down limpo; zero panic; QEMU exit 0.
  Host: round-trip PASS com `virtio_pci_devices=8`.
- **Resultado: PASS** — round-trip IPC funciona no guest e o backend
  HAL virtio reporta o dispositivo presente (1 no QEMU virt).

## Regressão do boot completo (build #4) — PASS

- **Driver:** `tests/phase1-regression.sh` — boot padrão, sem flags,
  com o kernel Maze build #4, confirmando que kernel + init +
  launcher + montagens continuam passando após as mudanças da
  v0.3.0 (maze-init, runtime, HAL/IPC no initramfs).
- **Log:** `out/emulator-boot-regression-2026-12-04.log`
  (11.713 bytes). O log ALL PASS original
  (`out/emulator-boot-maze-kernel.log`) **não** foi sobrescrito.
- **Prova:** `Linux version 6.12.117 ... #4 SMP Fri Dec  4 15:28:14
  UTC 2026`; initramfs descompactado; init v0.3.0 como PID 1;
  montagens conferidas; `MAZE LAUNCHER OK`; 0 permissões pedidas;
  `reboot: Power down`; zero panic/error/fail; QEMU exit 0.
- **Nota:** a primeira rodada do script de regressão marcou FAIL
  falso — o padrão de verificação estava fixo em `#3 SMP` (build
  antiga). Corrigido para `#[0-9][0-9]* SMP` (regex BRE; o `+` não
  funciona em BRE do grep padrão), que aceita qualquer número de
  build. O boot em si nunca falhou: todos os outros checks já
  passavam na primeira rodada.
- **Resultado: PASS** — nenhum regresso em relação ao ALL PASS.

# Fase 2 — sistema mínimo (2026-12-04)

Os cinco itens da Fase 2 foram implementados sobre a base da Fase 1
(kernel Maze build #4, maze-init, runtime, HAL virtio + IPC v1) e
testados um por um no QEMU, com regressão completa no fim. Todos os
testes usam o mesmo kernel e o mesmo initramfs reconstruído
(`out/initramfs.cpio.gz`, 4.204.093 bytes, 76 entradas).

## Toolchain restaurada no host

A VM foi substituída entre a Fase 1 e a Fase 2: QEMU e o
cross-compiler tinham sumido. O cache apt local estava vazio
(`/var/cache/apt/archives/` só tinha `lock`/`partial`), então a
reinstalação via dpkg não era possível. Restaurado via apt com
fontes mínimas em `/tmp/maze-apt/minimal.sources` (Ubuntu noble,
`main` + `universe`, `noble` + `noble-updates` + `noble-security` —
o `noble` sozinho conflita com os pacotes já instalados do
`-updates`): `gcc-aarch64-linux-gnu` 13.3.0, `qemu-system-arm`
8.2.2 (as mesmas versões da Fase 1), `libc6-dev-arm64-cross`
(faltava e quebrava a compilação com `bits/wordsize.h` ausente) e
os ROMs do QEMU (`qemu-system-data`, `seabios`, `ipxe-qemu`,
`ipxe-qemu-256k-compat-efi-roms` — sem eles o QEMU aborta com
`failed to find romfile "efi-virtio.rom"`; os ROMs vivem em
`/usr/lib/ipxe/qemu/` e foram ligados por symlink em
`/usr/share/qemu/`). O `apt-get update` completo (dois mirrors +
traduções + todos os suites) trava por lentidão; o update mínimo
levou 7 s.

## maze-init v0.4.0 e runtime v0.3

- `platform/init/maze_init.c` v0.4.0: sobe os três daemons da Fase 2
  (`maze-permd`, `maze-vaultd`, `maze-netd`) em background,
  supervisionados com restart limitado (o supervisor roda num filho
  e o PID 1 volta na hora; o runtime só testa com eles no ar).
- `platform/runtime/maze-runtime.sh` v0.3: fluxo do launcher
  **inalterado**; com `maze.phase2=<secao|all>` na cmdline, espera
  pelos três sockets (até 10 s), instala o hello-sdk pelo
  instalador genérico, concede as permissões declaradas, planta a
  vítima do sandbox, abre a regra de rede e roda o
  `maze-phase2-test`. Falha no teste = exit 1 e o init desliga.
- `tools/mzp.py`: permissão `vault` adicionada ao vocabulário
  (espelha `platform/security/maze_permissions.h`).
- `build/build-emulator-image.sh`: compila os daemons, o sandbox,
  as ferramentas de administração, a `libmaze_sdk.a` e o hello-sdk;
  empacota `out/hello-sdk.mzp` (SHA256 `ebb10463…`, 713.546 bytes,
  4 arquivos, permissões `network`, `vault`); coloca os binários e
  os scripts do guest em `/system/bin/` e o `.mzp` em
  `/system/apps/`. Applets novos do busybox no initramfs: `ifconfig`,
  `route`, `wget`, `ping`, `date`, `unshare`, `hostname`, `stat`,
  `sort`, `tail`, `head`, `touch`, `chown`, `find`, `xargs`
  (conferido via `strings` no binário: `tr`, `wc`, `seq` e `od` NÃO
  existem — nenhum script do guest usa esses).

## Criptografia no host — PASS

- **Implementação:** `platform/security/maze_crypto.h` +
  `maze_crypto.c` — SHA-256 (FIPS 180-4), HMAC-SHA256 (RFC 2104),
  PBKDF2-HMAC-SHA256 (RFC 2898, 4096 iterações), AES-256-CTR
  (FIPS 197 / NIST SP 800-38A, S-box gerada em runtime a partir da
  matemática de GF(2^8), sem tabela copiada); `maze_random_bytes`
  de `/dev/urandom`.
- **Driver:** `tests/phase2-crypto-host.sh` — 7 vetores conhecidos.
- **Prova:** SHA-256("abc") `ba7816bf…`, SHA-256("") `e3b0c442…`,
  AES-256 FIPS-197 `8ea2b7ca…`, AES-256-CTR NIST F.5.5 `601ec313…`,
  HMAC-SHA256 RFC 4231 #2 `5bdcc146…`, PBKDF2 c=1 `120fb6cf…`,
  PBKDF2 c=4096 `c5e478d5…` (vetores conferidos de forma independente
  com Python `hashlib` e OpenSSL; os primeiros "fracassos" foram
  erros nos valores esperados do teste, não na implementação —
  o vetor AES-256 CTR correto é o F.5.5, não o F.5.1, que é AES-128).
- **Resultado: PASS** — `RESULTADO: TESTE CRYPTO HOST PASS`.

## Permission Manager — PASS

- **Implementação:** `platform/security/maze_permd.c` — serviço
  `maze.permission.v1`, métodos `check`/`grant`/`revoke`/`list`/
  `audit`. Política em `/data/permissions/grants/<app-id>` (uma
  permissão por linha); sem linha = NEGADO. Grant/revoke só por
  uid 0 (SO_PEERCRED); app só consulta a si mesmo (uid resolvido
  pelo registro). Toda decisão vai para o log serial e para
  `/data/permissions/audit.log`.
  `platform/security/maze_permctl.c` — ferramenta de administração
  (`grant`/`revoke`/`check`/`list`, uid 0 só para grant/revoke).
- **Driver:** `tests/phase2-permissions.sh` (boot com
  `maze.phase2=permissions`).
- **Log:** `out/emulator-phase2-permissions.log` (271 linhas).
- **Prova:** app sem permissão negado (`check … camera -> DENIED`,
  `permissao camera -> 0`); app com permissão declarada permitido
  (`check … network -> ALLOWED`, `permissao network -> 1`);
  revoke na hora (`check apos revoke: DENIED`); grant devolve o
  acesso (`check apos grant: ALLOWED`); `PHASE2 permissions: PASS`;
  launcher OK; `reboot: Power down`; zero panic; QEMU exit 0.
- **Resultado: PASS** — negado por padrão, concedido explicitamente,
  revogação funciona.

## Sandbox — PASS

- **Implementação:** `platform/security/maze_sandbox.c` — uso
  `maze-sandbox <app-id> <comando...>`. Confinamento: user
  namespace (o app roda como uid 0 dentro, mapeado para o uid
  próprio fora), mount namespace (diretório vazio montado por cima
  de `/vault`, `/data/permissions`, `/data/network` e do diretório
  de cada outro app), network namespace (sem interfaces), IPC
  namespace, PID namespace (o app é PID 1 dentro). Ambiente
  `MAZE_APP_ID`/`MAZE_APP_HOME`/`HOME` e chdir para o diretório
  do app.
- **Driver:** `tests/phase2-sandbox.sh` (boot com
  `maze.phase2=sandbox`).
- **Log:** `out/emulator-phase2-sandbox.log` (273 linhas).
- **Prova:** leitura de `/vault` bloqueada (ENOENT, 0 entradas
  visíveis); leitura de outro app bloqueada; escrita do app em
  `/vault` caiu na cobertura do sandbox (`/vault` real sem
  `evil.txt`); próprio diretório funciona (escrita + leitura);
  rede direta bloqueada (sem interfaces); segredo da vítima intacto
  (`SEGREDO-DA-VITIMA`); auditoria com os eventos bloqueados
  (`tentativa de leitura em /vault`, `tentativa de rede direta`);
  `PHASE2 sandbox: PASS`; launcher OK; power down limpo; zero
  panic; QEMU exit 0.
- **Resultado: PASS** — o app não lê/escreve fora do confinamento
  e a violação é registrada e bloqueada.
- **Achados de implementação (documentados no código):**
  - O supervisor do maze-init (`run_supervised_service()`) rodava
    todo serviço via `/bin/sh` (era feito para o script de failtest).
    Binários ELF eram interpretados como shell e morriam com
    `syntax error`. Corrigido: tenta `execl(path)` direto e só cai
    para `/bin/sh` com ENOEXEC (script).
  - O mapa de uid/gid do user namespace só funciona escrito pelo
    PAI (root) via `/proc/<pid>/uid_map`: depois do `unshare` o
    processo perde os privilégios no namespace pai e o kernel recusa
    o próprio mapa com EPERM — inclusive o mapa de uma linha com o
    próprio uid. O sandbox faz fork, o filho vira o usuário do app
    e cria o namespace, sinaliza "pronto" por pipe, o pai escreve
    `uid_map`/`gid_map` (`0 <uid> 1`, setgroups "deny" antes do
    gid_map) e sinaliza "vai" por outro pipe. Mapa de várias linhas
    também é recusado. Sem mapa o processo ficaria como 65534
    (nobody) sem acesso ao diretório 0700 do app.
  - O socket IPC era criado com modo 0755 (umask) e conectar num
    socket Unix exige escrita nele — só o root conectava e todo app
    tinha EACCES. Corrigido em `maze_ipc_server_bind()`: `chmod
    0666` no socket após o bind. A segurança não está no modo do
    arquivo: cada daemon autentica por SO_PEERCRED e só aceita
    métodos de administração de uid 0.

## Crypto Vault — PASS

- **Implementação:** `platform/security/maze_vaultd.c` — serviço
  `maze.crypto.v1`, métodos `seal`/`unseal`/`list`. Blob em
  `/vault/<uid>/<nome>.blob` (modo 0600): `"MZV1"` + salt(16) +
  iv(16) + hmac(32) + ciphertext; chave = PBKDF2(passphrase, salt,
  4096, 32); cifra = AES-256-CTR; hmac = HMAC-SHA256(chave,
  salt||iv||cifra) (encrypt-then-MAC). Frase errada → HMAC diverge
  → recusado com `ERR|chave-errada`, nunca devolve lixo. Segredos
  com namespace por uid (SO_PEERCRED).
- **Driver:** `tests/phase2-vault.sh` (boot com `maze.phase2=vault`).
- **Log:** `out/emulator-phase2-vault.log` (267 linhas).
- **Prova:** `seal segredo-teste -> 0`; `unseal com a frase certa
  -> 0 (SEGREDO-VAULT-123)`; `unseal com a frase errada -> -1`;
  blob existe em `/vault/1101/segredo-teste.blob` e NÃO contém o
  texto claro `SEGREDO-VAULT-123` (conferido do lado do sistema,
  como root, fora do sandbox); blob com modo 0600;
  `PHASE2 vault: PASS`; launcher OK; power down limpo; zero panic;
  QEMU exit 0.
- **Resultado: PASS** — segredo só legível com a chave certa; sem
  ela, o conteúdo é ininteligível.
- **Limitação documentada:** criptografia no nível do serviço com
  primitivas verificadas; ainda sem keystore com suporte de hardware
  e sem FBE por arquivo (o kernel tem `FS_ENCRYPTION=y` — caminho
  de produção).

## Network + Firewall — PASS

- **Implementação:** `platform/network/maze_netd.c` — serviço
  `maze.network.v1`, métodos `request`/`addrule`/`rules`/`status`.
  Regras em `/data/network/rules` (linhas `app-id|host|port`).
  `request` resolve o app pelo uid, confere a regra e só então
  conecta e busca (GET, timeout 5 s, até 2048 bytes, corpo
  sanitizado); sem regra → `DENIED|sem-regra`, bloqueado e
  registrado (auditoria + log serial). `addrule` só por uid 0.
  Contadores de permitidos/negados.
  `platform/network/maze_netctl.c` — ferramenta de administração.
- **Driver:** `tests/phase2-network.sh` (boot com
  `maze.phase2=network`; o driver sobe um listener HTTP no host em
  127.0.0.1:18080 servindo `maze-net-ok.txt` com `MAZE-NET-OK` e
  mata depois do boot).
- **Log:** `out/emulator-phase2-network.log` (267 linhas).
- **Prova:** eth0 `10.0.2.15/24` com rota via `10.0.2.2`;
  `net 10.0.2.2:18080 -> 0 corpo=MAZE-NET-OK`; `net 10.0.2.2:9999
  -> 1 (esperado 1 = negado)`; bloqueio sem-regra e acesso
  permitido registrados na auditoria; `PHASE2 network: PASS`;
  launcher OK; power down limpo; zero panic; QEMU exit 0.
- **Resultado: PASS** — app sem regra tem o tráfego bloqueado e
  registrado; app com regra acessa.
- **Limitação documentada:** filtragem no nível do serviço (o daemon
  é o porteiro); o caminho de produção é netfilter/nftables por app
  (`CONFIG_NETFILTER=y` já está no kernel). Rede do guest é só
  slirp do QEMU, literais IP (sem DNS).

## Maze SDK v0.1 — PASS

- **Implementação:** `platform/sdk/maze_sdk.h` + `maze_sdk.c` —
  `maze_sdk_init()` (lê `MAZE_APP_ID`/`MAZE_APP_HOME` do ambiente),
  `maze_sdk_app_id/home()`, `maze_sdk_ipc_call()`,
  `maze_sdk_perm_check()` (1/0/-1), `maze_sdk_perm_audit()`,
  `maze_sdk_vault_seal/unseal()`, `maze_sdk_net_request()` (0 =
  permitido com corpo, 1 = negado por regra, -1 = erro). Camada
  fina sobre o Maze IPC v1; o app nunca toca em arquivos de
  política, sockets diretos ou `/vault`. Biblioteca estática
  `out/libmaze_sdk.a` (12.942 bytes).
- **App de exemplo:** `apps/hello-sdk/` — `studio.nsc.maze.hellosdk`
  0.1.0, entry nativo `main`, permissões declaradas `network` e
  `vault` com justificativas. Modos: `permissions`, `sandbox`,
  `vault`, `network`, `sdk`. Empacotado como `out/hello-sdk.mzp`
  (4 arquivos, verificado no host e no guest).
- **Driver:** `tests/phase2-sdk.sh` (boot com `maze.phase2=sdk`;
  o driver sobe o mesmo listener HTTP do teste de rede).
- **Log:** `out/emulator-phase2-sdk.log` (270 linhas).
- **Prova:** `app_id=studio.nsc.maze.hellosdk
  home=/data/apps/studio.nsc.maze.hellosdk`; `check permissao
  declarada via SDK (network) OK`; `check cofre via SDK OK`;
  `check rede via SDK OK`; `PHASE2 sdk: PASS`; launcher OK; power
  down limpo; zero panic; QEMU exit 0.
- **Resultado: PASS** — app escrito com o SDK compila/empacota como
  `.mzp`, roda no guest e usa IPC + permissão declarada.
- **Documentação da API:** `platform/sdk/README.md`.

## Regressão completa da Fase 1 (com v0.4.0) — PASS

- **Driver:** `tests/phase2-all.sh` — teste de criptografia no host
  + as cinco seções da Fase 2 + regressão do boot + IPC (host e
  guest) + reinício + falha de serviço. Aborta no primeiro FAIL.
- **Logs:** `out/emulator-phase2-*.log` (267–273 linhas cada);
  `out/emulator-boot-regression-2026-12-04.log` (233 linhas);
  `out/emulator-ipc-test.log` (244 linhas);
  `out/emulator-reboot-test.log` (466 linhas);
  `out/emulator-failtest.log` (246 linhas).
- **Prova:** `RESULTADO: FASE 2 COMPLETA — TODOS OS TESTES PASS`.
  Regressão do boot: kernel Maze build #4, init v0.4.0 como PID 1,
  montagens conferidas, `MAZE LAUNCHER OK`, 0 permissões,
  `reboot: Power down`, zero panic/error/fail, QEMU exit 0. IPC:
  round-trip PASS no host (`virtio_pci_devices=8`) e no guest
  (`virtio_pci_devices=1`, `hal 1.0.0`, `api 1`). Reinício: kernel
  bootou 2 vezes, launcher OK 2 vezes, `reboot: Restarting system`
  e power down limpo, zero panic. Falha de serviço: 3 falhas
  contidas, sistema continuou, launcher OK depois da falha.
- **Notas:** os drivers `phase1-reboot.sh` e `phase2-*.sh` tinham
  padrões fixos na versão antiga do init (`v0.3.0`, `#3 SMP`) e na
  saída antiga do hello-sdk — corrigidos para `v0.4.0`,
  `#[0-9][0-9]* SMP` e para o texto real do app. Os boots em si
  nunca falharam; eram os padrões dos drivers.
- **Resultado: PASS** — o estado ALL PASS da Fase 1 continua
  valendo com o maze-init v0.4.0 e os serviços da Fase 2 no ar.
