"""Módulo de APPS: aplicaciones instaladas y desinstalación normal de Windows (la lógica de reintentos y
forzado está en uninstall_flow.py)."""
import os
import re
import subprocess
import winreg
from dataclasses import dataclass

UNINSTALL = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"


@dataclass
class App:
    name: str
    publisher: str
    version: str
    size: int  # bytes (0 = desconocido)
    uninstall: str
    location: str
    key: str                # nombre de la subclave dentro de UNINSTALL
    hive: int = 0           # v1.0.22: HKEY_LOCAL_MACHINE o HKEY_CURRENT_USER donde está la entrada
    view: int = 0           # v1.0.22: KEY_WOW64_64KEY, KEY_WOW64_32KEY o 0 (la vista que la leyó)


def _q(k, n):
    try:
        return winreg.QueryValueEx(k, n)[0]
    except OSError:
        return None


def list_apps():
    seen = {}
    views = [
        (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_64KEY),
        (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY),
        (winreg.HKEY_CURRENT_USER, 0),
    ]
    for hive, view in views:
        try:
            root = winreg.OpenKey(hive, UNINSTALL, 0, winreg.KEY_READ | view)
        except OSError:
            continue
        with root:
            i = 0
            while True:
                try:
                    sub = winreg.EnumKey(root, i)
                except OSError:
                    break
                i += 1
                try:
                    with winreg.OpenKey(root, sub) as k:
                        name = _q(k, "DisplayName")
                        un = _q(k, "UninstallString")
                        if not name or not un:
                            continue
                        if _q(k, "SystemComponent") == 1 or _q(k, "ParentKeyName") or _q(k, "ReleaseType") in ("Update", "Hotfix", "Security Update"):
                            continue
                        size_kb = _q(k, "EstimatedSize") or 0
                        app = App(str(name).strip(), str(_q(k, "Publisher") or ""), str(_q(k, "DisplayVersion") or ""),
                                  int(size_kb) * 1024 if isinstance(size_kb, int) else 0,
                                  str(un), str(_q(k, "InstallLocation") or ""), sub, hive, view)
                        key = app.name.lower()
                        if key not in seen or (app.size > seen[key].size):
                            seen[key] = app
                except OSError:
                    continue
    apps = list(seen.values())
    apps.sort(key=lambda a: a.size, reverse=True)
    return apps


def folder_size(path, limit_files=200_000):
    total, n = 0, 0
    for dp, dn, fn in os.walk(path):
        for f in fn:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
            n += 1
            if n > limit_files:
                return total
    return total


def uninstall(app: App):
    """Abre el desinstalador normal del programa (el usuario sigue sus pasos)."""
    cmd = app.uninstall.strip()
    m = re.search(r"msiexec(\.exe)?\s+/[IX]\s*(\{[0-9A-F-]+\})", cmd, re.I)
    if m:
        cmd = f"MsiExec.exe /X{m.group(2)}"
    return subprocess.Popen(cmd, shell=True)
