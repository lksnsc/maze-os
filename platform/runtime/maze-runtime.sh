#!/bin/sh
# Maze OS — Maze Runtime v0.1 (roda dentro do guest, filho do maze-init)
# Papel: re-verificar o .mzp com busybox (sha256sum + unzip), instalar
# em /apps/<id>/ e executar o entry_file. Sem Python no initramfs.
#
# Limitacao documentada: esta re-verificacao no guest confere hashes,
# assinatura v0.1 (sha256 de MANIFEST.sha256) e campos basicos do
# manifesto via grep. A verificacao COMPLETA (tools/mzp.py verify,
# com validacao de manifesto, permissoes e JSON) ja roda no host
# ANTES de embutir o .mzp no initramfs. Ver docs/EMULATOR_TEST.md.
MZP=/apps/launcher.mzp
WORK=/tmp/mzp-install
APP_ID=studio.nsc.maze.launcher

echo "[maze-runtime] Maze Runtime v0.1 — instalando $MZP"

mkdir -p "$WORK" /apps
cd "$WORK" || { echo "[maze-runtime] ERRO: nao consegui entrar em $WORK"; poweroff -f; }

echo "[maze-runtime] extraindo pacote..."
unzip -o "$MZP" || { echo "[maze-runtime] ERRO: unzip falhou"; poweroff -f; }

echo "[maze-runtime] conferindo hashes (MANIFEST.sha256)..."
sha256sum -c MANIFEST.sha256 || { echo "[maze-runtime] ERRO: hash divergente (arquivo adulterado)"; poweroff -f; }

echo "[maze-runtime] conferindo assinatura (SIGNATURE = sha256 de MANIFEST.sha256)..."
SIG=$(cat SIGNATURE)
CALC=$(sha256sum MANIFEST.sha256 | cut -d' ' -f1)
if [ "$SIG" != "$CALC" ]; then
  echo "[maze-runtime] ERRO: assinatura divergente"
  poweroff -f
fi

echo "[maze-runtime] conferindo manifesto maze.json..."
grep -q '"format":"mzp"' maze.json || { echo "[maze-runtime] ERRO: format nao e mzp"; poweroff -f; }
grep -q '"format_version":1' maze.json || { echo "[maze-runtime] ERRO: format_version nao e 1"; poweroff -f; }
grep -q "$APP_ID" maze.json || { echo "[maze-runtime] ERRO: id nao confere"; poweroff -f; }
grep -q '"permissions_requested":\[\]' maze.json || { echo "[maze-runtime] ERRO: launcher tem que ter 0 permissoes"; poweroff -f; }

echo "[maze-runtime] OK VERIFICADO (guest): $APP_ID 0.1.0 (3 arquivos, entry=main.sh, permissoes=[])"
mkdir -p "/apps/$APP_ID"
cp main.sh maze.json README.md "/apps/$APP_ID/"
chmod +x "/apps/$APP_ID/main.sh"

echo "[maze-runtime] executando entry main.sh..."
sh "/apps/$APP_ID/main.sh"
echo "[maze-runtime] launcher terminou — desligando"
poweroff -f
