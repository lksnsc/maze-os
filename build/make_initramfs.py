#!/usr/bin/env python3
"""Maze OS — empacota initramfs (cpio newc + gzip) sem precisar de mknod.
Uso: python3 build/make_initramfs.py <root-dir> <out.cpio.gz>
- Percorre root-dir em ordem fixa (reproduzivel), com mtime=0 e uid=gid=0.
- Arquivos regulares, diretorios e symlinks vao com o modo do disco.
- Nos de dispositivo sao adicionados a partir da lista DEVICES abaixo,
  porque este ambiente nao permite mknod (sem CAP_MKNOD): o kernel
  precisa de /dev/console no initramfs para abrir a saida do PID 1.
Formato newc: magic 070701 + 13 campos hex de 8 digitos + nome + dados,
tudo alinhado em 4 bytes, terminado por TRAILER!!!.
"""
import gzip
import os
import stat
import sys

# (caminho relativo, modo, rdev_major, rdev_minor)
DEVICES = [
    ("dev/console", 0o600 | stat.S_IFCHR, 5, 1),
    ("dev/null", 0o666 | stat.S_IFCHR, 1, 3),
]


def _pad4(n):
    return (4 - (n % 4)) % 4


def _entry(ino, mode, uid, gid, nlink, mtime, filesize,
           devmajor, devminor, rdevmajor, rdevminor, name, data=b""):
    name_b = name.encode() + b"\x00"
    hdr = "070701"
    for v in (ino, mode, uid, gid, nlink, mtime, filesize,
              devmajor, devminor, rdevmajor, rdevminor,
              len(name_b), 0):
        hdr += f"{v:08x}"
    out = bytearray(hdr.encode())
    out += name_b
    out += b"\x00" * _pad4(len(out))
    out += data
    out += b"\x00" * _pad4(len(data))
    return bytes(out)


def build(root, out_path):
    root = os.path.abspath(root)
    entries = []
    ino = 1
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        filenames.sort()
        for d in dirnames:
            p = os.path.join(dirpath, d)
            st = os.lstat(p)
            rel = os.path.relpath(p, root)
            entries.append((rel, st.st_mode, b""))
        for f in filenames:
            p = os.path.join(dirpath, f)
            st = os.lstat(p)
            rel = os.path.relpath(p, root)
            if stat.S_ISLNK(st.st_mode):
                entries.append((rel, st.st_mode, os.readlink(p).encode()))
            else:
                with open(p, "rb") as fh:
                    entries.append((rel, st.st_mode, fh.read()))
    entries.sort(key=lambda e: e[0])
    # diretorio raiz "." precisa existir como primeira entrada
    blob = bytearray()
    blob += _entry(ino, 0o40755, 0, 0, 2, 0, 0, 0, 0, 0, 0, ".")
    ino += 1
    for name, mode, data in entries:
        if stat.S_ISLNK(mode):
            blob += _entry(ino, mode, 0, 0, 1, 0, len(data),
                           0, 0, 0, 0, name, data)
        elif stat.S_ISDIR(mode):
            blob += _entry(ino, mode, 0, 0, 2, 0, 0,
                           0, 0, 0, 0, name)
        else:
            blob += _entry(ino, mode, 0, 0, 1, 0, len(data),
                           0, 0, 0, 0, name, data)
        ino += 1
    for path, mode, major, minor in DEVICES:
        blob += _entry(ino, mode, 0, 0, 1, 0, 0,
                       0, 0, major, minor, path)
        ino += 1
    blob += _entry(ino, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, "TRAILER!!!")
    with gzip.GzipFile(out_path, "wb", compresslevel=9, mtime=0) as gz:
        gz.write(bytes(blob))
    print(f"OK: {out_path} ({os.path.getsize(out_path)} bytes, "
          f"{len(entries) + len(DEVICES) + 1} entradas)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    build(sys.argv[1], sys.argv[2])
