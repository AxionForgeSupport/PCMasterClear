"""Toma la versión de src/pcmc/util.py (única fuente), la copia a version_info.txt y al .iss, y la imprime."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def edit(name, rules):
    path = os.path.join(ROOT, name)
    with open(path, encoding="utf-8", newline="") as f:
        old = s = f.read()
    for pat, rep in rules:
        s, n = re.subn(pat, lambda m, rep=rep: rep, s)
        if not n:
            raise SystemExit(f"No encontré {pat!r} en {name}")
    if s != old:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(s)


with open(os.path.join(ROOT, "src", "pcmc", "util.py"), encoding="utf-8") as f:
    m = re.search(r'^APP_VERSION = "(\d+\.\d+\.\d+)"', f.read(), re.M)
if not m:
    raise SystemExit("No encontré APP_VERSION en src/pcmc/util.py")
v = m.group(1)
t = ",".join(v.split(".") + ["0"])
edit("version_info.txt", [
    (r"filevers=\([\d,]+\)", f"filevers=({t})"), (r"prodvers=\([\d,]+\)", f"prodvers=({t})"),
    (r"'FileVersion', '[^']*'", f"'FileVersion', '{v}'"), (r"'ProductVersion', '[^']*'", f"'ProductVersion', '{v}'"),
    (r"'OriginalFilename', '[^']*'", f"'OriginalFilename', 'PC Master Clear {v}.exe'")])
edit("PC Master Clear.iss", [(r'#define MyAppVersion "[^"]*"', f'#define MyAppVersion "{v}"')])
print(v)
