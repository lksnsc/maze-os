# Maze OS — Formato de app `.mzp` (Maze Package) v1

**Decisão do usuário (2026-12-04): o formato dos apps Maze é `.mzp`.**
O formato antigo `.mazeapp` foi abandonado e não existe mais no projeto.

## 1. O que é um `.mzp`

Um `.mzp` é um arquivo ZIP determinístico, com:

```
launcher.mzp
├── maze.json          # manifesto — obrigatório, primeiro arquivo
├── main.sh            # entry_file — obrigatório (v0.1: shell)
├── <outros arquivos do app>
├── MANIFEST.sha256    # sha256 de cada arquivo, exceto ele e SIGNATURE
└── SIGNATURE          # v0.1: sha256 de MANIFEST.sha256 (placeholder)
                       # v0.2: assinatura Ed25519 do MANIFEST.sha256
```

- ZIP com ordem fixa de arquivos e timestamp fixo (`1980-01-01`) — build reproduzível.
- Sem código executável fora do pacote. Sem download em tempo de instalação.
- Tamanho máximo v0.1: 100 MB.

## 2. Manifesto — `maze.json`

```json
{
  "format": "mzp",
  "format_version": 1,
  "id": "studio.nsc.maze.launcher",
  "name": "Maze Launcher",
  "version": "0.1.0",
  "author": "NSC Studios",
  "min_maze_api": 1,
  "entry": "launcher.main",
  "entry_file": "main.sh",
  "entry_type": "shell",
  "permissions_requested": [],
  "permissions_rationale": {}
}
```

Campos obrigatórios: `format`, `format_version`, `id`, `name`, `version`,
`author`, `min_maze_api`, `entry`, `entry_file`, `entry_type`.

Regras:
- `format` tem que ser exatamente `"mzp"`, `format_version` tem que ser `1`.
- `id` é reverse-domain, minúsculo: `^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$`
- `version` é semver: `X.Y.Z`
- `entry_type` v0.1: `"shell"` (script executado pelo runtime) ou `"native"` (binário ELF ARM64, estático).
- `permissions_requested` só aceita a lista permitida (ver `PRIVACY_SECURITY.md`). Qualquer outra é rejeitada no empacotamento.
- `permissions_rationale`: para cada permissão pedida, um texto em português claro explicando por quê. Sem texto, o empacotamento falha.

## 3. Empacotar e verificar

Ferramenta: `tools/mzp.py` (Python 3, sem dependências externas).

```bash
# Empacotar
python3 tools/mzp.py pack apps/launcher out/launcher.mzp

# Verificar (manifesto + hashes + assinatura v0.1)
python3 tools/mzp.py verify out/launcher.mzp

# Ver — só lista o conteúdo, sem instalar
python3 tools/mzp.py info out/launcher.mzp
```

O empacotador recusa:
- manifesto inválido ou com campo faltando
- `entry_file` inexistente
- permissão fora da lista
- permissão sem justificativa

O verificador recusa:
- hash divergente (arquivo adulterado)
- assinatura divergente
- manifesto inválido

## 4. Instalação (runtime)

1. Verificar o `.mzp` (hashes + assinatura + manifesto).
2. Rejeitar se qualquer checagem falhar — sem instalar parcial.
3. Extrair para `/apps/<id>/` com sandbox próprio.
4. Registrar permissões como **negadas por padrão**; o usuário concede por uso.
5. Executar `entry_file` via runtime Maze, nunca direto pelo shell do sistema.

## 5. App de exemplo

`apps/launcher/` — Maze Launcher v0.1.0, 0 permissões, entry shell.
É o app usado no teste do emulador da Fase 1.
