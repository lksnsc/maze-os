#!/bin/bash
# Maze OS — build reproduzível (Fase 0: validação + esqueleto)
# ./build/build.sh --check            valida toolchain, não compila nada
# ./build/build.sh --emulator-image   TODO Fase 1: compila kernel + initramfs
set -e
case "$1" in
  --check)
    echo "Maze OS — check de ambiente"
    for t in aarch64-linux-gnu-gcc qemu-system-aarch64 make git; do
      if command -v "$t" >/dev/null 2>&1; then echo "  OK $t"; else echo "  FALTA $t"; fi
    done
    echo "Check concluido. Nada foi compilado — Fase 0 é arquitetura."
    ;;
  --emulator-image)
    # Fase 1: build real da imagem do emulador (kernel + initramfs).
    exec "$(dirname "$0")/build-emulator-image.sh"
    ;;
  *)
    echo "Uso: $0 --check | --emulator-image"
    exit 1
    ;;
esac
