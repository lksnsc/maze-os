#!/usr/bin/env python3
"""Maze OS — ferramenta .mzp (Maze Package) v1.
Uso:
  python3 tools/mzp.py pack <app-dir> <out.mzp>
  python3 tools/mzp.py verify <file.mzp>
  python3 tools/mzp.py info <file.mzp>
Sem dependências externas. Só biblioteca padrão.
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ALLOWED_PERMISSIONS = {
    "camera", "microphone", "location_precise", "location_approx",
    "contacts", "sms", "phone", "storage_shared", "network",
    "sensors", "notifications",
}
ID_RE = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
FIXED_DATE = (1980, 1, 1, 0, 0, 0)

REQUIRED = ["format", "format_version", "id", "name", "version",
            "author", "min_maze_api", "entry", "entry_file", "entry_type"]


def fail(msg):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(1)


def validate_manifest(m, app_dir):
    for f in REQUIRED:
        if f not in m:
            fail(f"manifesto sem campo obrigatorio: {f}")
    if m["format"] != "mzp":
        fail(f'format tem que ser "mzp", veio {m["format"]!r}')
    if m["format_version"] != 1:
        fail(f'format_version tem que ser 1, veio {m["format_version"]!r}')
    if not ID_RE.match(m["id"]):
        fail(f'id invalido: {m["id"]!r}')
    if not SEMVER_RE.match(m["version"]):
        fail(f'version tem que ser semver X.Y.Z, veio {m["version"]!r}')
    if m["entry_type"] not in ("shell", "native"):
        fail(f'entry_type invalido: {m["entry_type"]!r}')
    if not (app_dir / m["entry_file"]).is_file():
        fail(f'entry_file nao existe no app: {m["entry_file"]}')
    perms = m.get("permissions_requested", [])
    rationale = m.get("permissions_rationale", {})
    for p in perms:
        if p not in ALLOWED_PERMISSIONS:
            fail(f"permissao nao permitida: {p}")
        if not rationale.get(p):
            fail(f"permissao {p} sem justificativa em permissions_rationale")
    return m


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def cmd_pack(app_dir_s, out_s):
    app_dir = Path(app_dir_s)
    out = Path(out_s)
    manifest_path = app_dir / "maze.json"
    if not manifest_path.is_file():
        fail(f"sem maze.json em {app_dir}")
    try:
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        fail(f"maze.json invalido: {e}")
    validate_manifest(m, app_dir)

    files = sorted(
        (p for p in app_dir.rglob("*") if p.is_file()),
        key=lambda p: p.relative_to(app_dir).as_posix(),
    )
    hashes = {}
    for p in files:
        rel = p.relative_to(app_dir).as_posix()
        hashes[rel] = sha256(p.read_bytes())
    manifest_txt = "".join(f"{h}  {name}\n" for name, h in sorted(hashes.items()))
    signature = sha256(manifest_txt.encode()) + "\n"
    # v0.1: SIGNATURE = sha256(MANIFEST.sha256). v0.2: Ed25519.

    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            rel = p.relative_to(app_dir).as_posix()
            info = zipfile.ZipInfo(rel, date_time=FIXED_DATE)
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes())
        for name, data in (("MANIFEST.sha256", manifest_txt),
                           ("SIGNATURE", signature)):
            info = zipfile.ZipInfo(name, date_time=FIXED_DATE)
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    print(f"OK: {out} ({m['id']} {m['version']}, {len(files)} arquivos, "
          f"{len(m.get('permissions_requested', []))} permissoes)")


def read_pkg(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if "maze.json" not in names or "MANIFEST.sha256" not in names \
                or "SIGNATURE" not in names:
            fail("pacote incompleto: falta maze.json, MANIFEST.sha256 ou SIGNATURE")
        m = json.loads(z.read("maze.json").decode())
        manifest_txt = z.read("MANIFEST.sha256").decode()
        signature = z.read("SIGNATURE").decode().strip()
        blobs = {n: z.read(n) for n in names
                 if n not in ("MANIFEST.sha256", "SIGNATURE")}
        return m, manifest_txt, signature, blobs


def cmd_verify(path_s):
    path = Path(path_s)
    if not path.is_file():
        fail(f"arquivo nao existe: {path}")
    if path.suffix != ".mzp":
        fail("extensao tem que ser .mzp")
    m, manifest_txt, signature, blobs = read_pkg(path)
    # manifesto — valida sem app_dir; checa entry_file dentro do pacote
    tmp = m.copy()
    for f in REQUIRED:
        if f not in tmp:
            fail(f"manifesto sem campo obrigatorio: {f}")
    if tmp["format"] != "mzp" or tmp["format_version"] != 1:
        fail("formato invalido: esperado mzp v1")
    if tmp["entry_file"] not in blobs:
        fail(f"entry_file nao esta no pacote: {tmp['entry_file']}")
    expected = {}
    for line in manifest_txt.strip().splitlines():
        h, _, name = line.partition("  ")
        expected[name] = h
    if set(expected) != set(blobs):
        fail(f"MANIFEST.sha256 nao bate com os arquivos: "
             f"faltando={sorted(set(expected) - set(blobs))} "
             f"extras={sorted(set(blobs) - set(expected))}")
    for name, data in blobs.items():
        if sha256(data) != expected[name]:
            fail(f"hash divergente (arquivo adulterado): {name}")
    if sha256(manifest_txt.encode()) != signature:
        fail("assinatura divergente")
    print(f"OK VERIFICADO: {path} — {m['id']} {m['version']} "
          f"({len(blobs)} arquivos, entry={m['entry_file']}, "
          f"permissoes={m.get('permissions_requested', [])})")


def cmd_info(path_s):
    m, _, _, blobs = read_pkg(Path(path_s))
    print(json.dumps(m, indent=2, ensure_ascii=False))
    print(f"arquivos: {sorted(blobs)}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    cmd, *args = sys.argv[1:]
    if cmd == "pack" and len(args) == 2:
        cmd_pack(*args)
    elif cmd == "verify" and len(args) == 1:
        cmd_verify(*args)
    elif cmd == "info" and len(args) == 1:
        cmd_info(*args)
    else:
        print(__doc__)
        sys.exit(1)
