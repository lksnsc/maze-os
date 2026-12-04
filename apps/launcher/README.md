# Maze Launcher — app de exemplo `.mzp`

- id: `studio.nsc.maze.launcher`
- versão: 0.1.0
- permissões: **0**
- entry: `launcher.main` → `main.sh` (shell, runtime v0.1)

Empacotar:

```bash
python3 tools/mzp.py pack apps/launcher out/launcher.mzp
python3 tools/mzp.py verify out/launcher.mzp
```
