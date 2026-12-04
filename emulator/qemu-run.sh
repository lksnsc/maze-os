#!/bin/bash
# Maze OS — boot no QEMU ARM64 virt (Fase 1, primeiro boot)
# Uso: ./emulator/qemu-run.sh [Image] [initramfs.cpio.gz]
#      timeout 90 ./emulator/qemu-run.sh   (o guest desliga sozinho no fim do teste)
# Requer: qemu-system-aarch64, out/Image (kernel ARM64) + out/initramfs.cpio.gz.
# -m 1024 (nao 2048): o host de build tem pouca RAM livre.
# -nographic: saida serial no terminal; o log vai para out/emulator-boot.log
# quando rodado com redirecionamento. Sem virtio-gpu/net nesta fase:
# o teste v0.1 so precisa de kernel + initramfs + console serial.
set -e
IMAGE="${1:-out/Image}"
INITRAMFS="${2:-out/initramfs.cpio.gz}"
if [ ! -f "$IMAGE" ]; then echo "ERRO: kernel nao encontrado: $IMAGE — rode ./build/build-emulator-image.sh primeiro"; exit 1; fi
if [ ! -f "$INITRAMFS" ]; then echo "ERRO: initramfs nao encontrado: $INITRAMFS"; exit 1; fi
exec qemu-system-aarch64 \
  -machine virt -cpu cortex-a76 -m 1024 -smp 2 \
  -kernel "$IMAGE" \
  -initrd "$INITRAMFS" \
  -append "console=ttyAMA0" \
  -nographic
