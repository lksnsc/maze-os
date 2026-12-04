#!/bin/bash
# Maze OS — build da imagem do emulador (Fase 1)
# Uso: ./build/build-emulator-image.sh
# Passos:
#   1. verifica out/launcher.mzp no host (tools/mzp.py verify)
#   2. compila platform/init/maze_init.c estatico para aarch64 (PID 1)
#   3. monta o initramfs: /init + busybox estatico + /maze-runtime.sh + /apps/launcher.mzp
#   4. empacota out/initramfs.cpio.gz com build/make_initramfs.py
#      (cpio newc + gzip, sem mknod: este ambiente nao permite criar
#      nos de dispositivo, entao /dev/console e /dev/null sao
#      adicionados pelo empacotador — ver build/make_initramfs.py)
# Requer: out/Image (kernel ARM64, ver kernel/README.md),
#         out/dl/busybox (busybox estatico ARM64),
#         aarch64-linux-gnu-gcc, python3.
# Tudo e reproduzivel; nada aqui finge sucesso: qualquer falha aborta (set -e).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "=== [1/4] Verificando .mzp no host ==="
python3 tools/mzp.py verify out/launcher.mzp
sha256sum out/launcher.mzp

echo "=== [2/4] Compilando maze-init (estatico, aarch64) ==="
[ -f out/Image ] || { echo "ERRO: kernel nao encontrado: out/Image"; exit 1; }
[ -f out/dl/busybox ] || { echo "ERRO: busybox nao encontrado: out/dl/busybox"; exit 1; }
aarch64-linux-gnu-gcc -static -O2 -Wall -o out/maze-init platform/init/maze_init.c
file out/maze-init

echo "=== [3/4] Montando initramfs ==="
R="$ROOT/out/initramfs-root"
rm -rf "$R"
mkdir -p "$R"/{bin,proc,sys,dev,tmp,apps,sbin}
cp out/maze-init "$R/init"
chmod 755 "$R/init"
cp out/dl/busybox "$R/bin/busybox"
chmod +x "$R/bin/busybox"
# Applets do busybox usados pelo runtime / launcher (o resto nao entra).
for app in sh mount umount echo ls cat cp mkdir unzip sha256sum cut grep poweroff chmod rm sleep sync mknod dmesg ps kill reboot halt test; do
  ln -sf busybox "$R/bin/$app"
done
ln -sf busybox "$R/bin/["
cp platform/runtime/maze-runtime.sh "$R/maze-runtime.sh"
chmod +x "$R/maze-runtime.sh"
cp out/launcher.mzp "$R/apps/launcher.mzp"
ls -l "$R/init" "$R/bin/busybox" "$R/maze-runtime.sh" "$R/apps/launcher.mzp"

echo "=== [4/4] Empacotando initramfs ==="
python3 build/make_initramfs.py "$R" out/initramfs.cpio.gz
ls -l out/Image out/initramfs.cpio.gz
sha256sum out/Image out/initramfs.cpio.gz
echo "OK: imagem do emulador pronta — rode ./emulator/qemu-run.sh"
