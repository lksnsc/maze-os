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

1. **Kernel pre-compilado Debian**, nao o kernel Maze compilado com
   `maze_defconfig`. A config Maze continua sem validacao por compilacao.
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
6. **Sem verified boot / dm-verity:** nao ha `/system` separado no
   initramfs v0.1.

## Proximos passos

1. Compilar o Linux 6.12 com `maze_defconfig` (`-j2`) e repetir o
   boot com o kernel Maze — ai sim a Fase 1 fica completa.
2. Testar reinicio (`reboot`) e falha de servico sem travar o sistema.
3. HAL `virtio` + IPC v1 (Fase 1 restante).
4. Depois: Permission Manager + Sandbox (Fase 2).
