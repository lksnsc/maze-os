# Kernel — Maze OS

Base: Linux LTS 6.12, `ARCH=arm64`.
Configuração: `configs/maze_defconfig`.

## Obter o kernel

```bash
git clone --depth 1 --branch v6.12 https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git kernel/linux
cp configs/maze_defconfig kernel/linux/arch/arm64/configs/maze_defconfig
cd kernel/linux
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- maze_defconfig
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- -j$(nproc) Image
```

O diretório `kernel/linux/` é fonte externa e não vai para o repositório
Maze na Fase 0 — só o defconfig e os patches Maze (quando existirem).
Patches Maze ficam em `kernel/patches/` com justificativa e teste.

## Fase 1 — kernel pre-compilado (decisão documentada)

O primeiro boot do emulador (2026-12-04, PASS — ver
`docs/EMULATOR_TEST.md`) usou o kernel **pre-compilado Debian trixie**
`linux-image-6.12.117+deb13-arm64` 6.12.117-1, extraído de
`http://deb.debian.org/debian/pool/main/l/linux-signed-arm64/linux-image-6.12.117+deb13-arm64_6.12.117-1_arm64.deb`
(SHA256 `73805585385c78e048e63fdfba66da36bab724c2cdebd96a3055a8a4f1ae287a`),
em `out/Image`. A compilação do Linux 6.12 com `maze_defconfig`
continua pendente e é o próximo passo da Fase 1.

## Regras

- Sem patch Android no núcleo.
- Sem módulo não assinado.
- Toda mudança de config precisa dizer por quê em `docs/`.
