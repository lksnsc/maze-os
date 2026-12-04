#!/bin/sh
# Maze Launcher v0.1.0 — entry shell (runtime Maze v0.1)
# 0 permissoes. So mostra o launcher e lista os apps instalados.
echo "MAZE LAUNCHER 0.1.0 — studio.nsc.maze.launcher"
echo "MAZE OK: launcher iniciado, 0 permissoes pedidas"
echo "apps instalados:"
ls /apps 2>/dev/null || echo "  (nenhum diretorio /apps — rodando fora do runtime)"
echo "MAZE LAUNCHER OK"
