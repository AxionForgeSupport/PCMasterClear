"""Módulo de INICIO: programas que arrancan con Windows.

Se activan/desactivan igual que en el Administrador de tareas (clave StartupApproved),
así que el cambio se puede deshacer en cualquier momento y no se borra nada.
"""
import os
import re
import struct
import time
import winreg
from dataclasses import dataclass

from .i18n import _

RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN32 = r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run"
APPROVED = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved"

KNOWN = {
    "onedrive": ("Sincroniza tus archivos con la nube de Microsoft OneDrive.", "alto"),
    "teams": ("Abre Microsoft Teams (chat y videollamadas) al encender.", "alto"),
    "msteams": ("Abre Microsoft Teams (chat y videollamadas) al encender.", "alto"),
    "discord": ("Abre Discord (chat de voz) al encender.", "alto"),
    "steam": ("Abre Steam (tienda de juegos) al encender.", "alto"),
    "epicgameslauncher": ("Abre Epic Games Launcher al encender.", "alto"),
    "spotify": ("Abre Spotify (música) al encender.", "medio"),
    "skype": ("Abre Skype al encender.", "medio"),
    "zoom": ("Abre Zoom al encender.", "medio"),
    "adobe": ("Herramientas de Adobe que buscan actualizaciones.", "medio"),
    "creative cloud": ("Adobe Creative Cloud: actualiza apps de Adobe.", "alto"),
    "securityhealth": ("Icono de Seguridad de Windows. Recomendado dejarlo activo.", "bajo"),
    "rtkaud": ("Panel de audio Realtek. Puede controlar el sonido.", "bajo"),
    "realtek": ("Panel de audio Realtek. Puede controlar el sonido.", "bajo"),
    "nvidia": ("Herramienta de la tarjeta gráfica NVIDIA.", "medio"),
    "amd": ("Herramienta de la tarjeta gráfica AMD.", "medio"),
    "radeon": ("Software AMD Radeon de la tarjeta gráfica.", "medio"),
    "edge": ("Precarga Microsoft Edge para que abra más rápido.", "medio"),
    "googledrive": ("Sincroniza archivos con Google Drive.", "alto"),
    "dropbox": ("Sincroniza archivos con Dropbox.", "alto"),
    "whatsapp": ("Abre WhatsApp al encender.", "medio"),
    "telegram": ("Abre Telegram al encender.", "medio"),
    "battle.net": ("Abre Battle.net (juegos de Blizzard).", "alto"),
    "eadesktop": ("Abre la app de EA (juegos).", "alto"),
    "ubisoft": ("Abre Ubisoft Connect (juegos).", "alto"),
    "riot": ("Abre el cliente de Riot Games.", "alto"),
    "logitech": ("Software de mouse/teclado Logitech.", "medio"),
    "razer": ("Software de periféricos Razer.", "medio"),
    "corsair": ("Software de periféricos Corsair (iCUE).", "alto"),
    "itunes": ("Ayudante de iTunes para iPhone.", "bajo"),
    "java": ("Busca actualizaciones de Java.", "bajo"),
    "ccleaner": ("Monitor de CCleaner.", "medio"),
    "opera": ("Precarga el navegador Opera.", "medio"),
    "chrome": ("Precarga Google Chrome.", "medio"),
    "brave": ("Precarga el navegador Brave.", "medio"),
}


@dataclass
class StartupItem:
    name: str
    command: str
    source: str  # texto para mostrar
    hive: object  # winreg.HKEY_* o None (carpeta)
    approved_key: str  # subclave en StartupApproved
    approved_name: str  # nombre del valor (para carpetas: nombre del archivo)
    enabled: bool
    exe: str = ""
    description: str = ""
    impact: str = "bajo"
    publisher: str = ""


def _exe_from_command(cmd: str) -> str:
    cmd = os.path.expandvars(cmd.strip())
    if cmd.startswith('"'):
        p = cmd[1:].split('"', 1)[0]
    else:
        m = re.match(r"(.+?\.(exe|bat|cmd|com|lnk|vbs))\b", cmd, re.I)
        p = m.group(1) if m else cmd.split(" ")[0]
    return p


def _version_info(path):
    try:
        import win32api
        lang, cp = win32api.GetFileVersionInfo(path, r"\VarFileInfo\Translation")[0]
        base = "\\StringFileInfo\\%04X%04X\\" % (lang, cp)
        desc = win32api.GetFileVersionInfo(path, base + "FileDescription") or ""
        comp = win32api.GetFileVersionInfo(path, base + "CompanyName") or ""
        return desc.strip(), comp.strip()
    except Exception:
        return "", ""


def _approved_state(hive, sub, name):
    try:
        with winreg.OpenKey(hive, APPROVED + "\\" + sub) as k:
            data, _ = winreg.QueryValueEx(k, name)
            if data and len(data) >= 1:
                return data[0] in (0x02, 0x06)  # 02/06 = activo, 03/01/07 = desactivado
    except OSError:
        pass
    return True


def _resolve_lnk(path):
    try:
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()
        sh = win32com.client.Dispatch("WScript.Shell")
        lnk = sh.CreateShortcut(path)
        return lnk.TargetPath, (lnk.TargetPath + " " + lnk.Arguments).strip()
    except Exception:
        return path, path


def _describe(item: StartupItem):
    exe = item.exe
    desc, comp = _version_info(exe) if exe and os.path.isfile(exe) else ("", "")
    item.publisher = comp
    key = (item.name + " " + os.path.basename(exe)).lower()
    known = None
    for k, v in KNOWN.items():
        if k in key:
            known = v
            break
    if known:
        item.description, item.impact = _(known[0]), known[1]
    else:
        item.description = (f"{desc}" + (f" ({comp})" if comp else "")) if desc else \
            (_("Programa de {comp}.", comp=comp) if comp else _("Programa que se abre solo al iniciar Windows."))
        # Estimación de impacto por tamaño del ejecutable
        try:
            size = os.path.getsize(exe)
            item.impact = "alto" if size > 40 * 1024 * 1024 else "medio" if size > 5 * 1024 * 1024 else "bajo"
        except OSError:
            item.impact = "bajo"


def list_items():
    items = []
    sources = [
        (winreg.HKEY_CURRENT_USER, RUN, "Run", "Registro (solo tu usuario)"),
        (winreg.HKEY_LOCAL_MACHINE, RUN, "Run", "Registro (todos los usuarios)"),
        (winreg.HKEY_LOCAL_MACHINE, RUN32, "Run32", "Registro (todos, 32 bits)"),
    ]
    for hive, path, appr, label in sources:
        try:
            flags = winreg.KEY_READ | (winreg.KEY_WOW64_64KEY if hive == winreg.HKEY_LOCAL_MACHINE else 0)
            with winreg.OpenKey(hive, path, 0, flags) as k:
                i = 0
                while True:
                    try:
                        name, val, _ = winreg.EnumValue(k, i)
                    except OSError:
                        break
                    i += 1
                    if not isinstance(val, str) or not val.strip():
                        continue
                    it = StartupItem(name, val, label, hive, appr, name, _approved_state(hive, appr, name))
                    it.exe = _exe_from_command(val)
                    items.append(it)
        except OSError:
            continue
    folders = [
        (winreg.HKEY_CURRENT_USER, os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup"),
         "Carpeta Inicio (tu usuario)"),
        (winreg.HKEY_LOCAL_MACHINE, os.path.join(os.environ.get("ProgramData", ""), r"Microsoft\Windows\Start Menu\Programs\StartUp"),
         "Carpeta Inicio (todos)"),
    ]
    for hive, folder, label in folders:
        if not os.path.isdir(folder):
            continue
        for f in os.listdir(folder):
            if f.lower() == "desktop.ini":
                continue
            full = os.path.join(folder, f)
            target, cmd = _resolve_lnk(full) if f.lower().endswith(".lnk") else (full, full)
            it = StartupItem(os.path.splitext(f)[0], cmd, label, hive, "StartupFolder", f,
                             _approved_state(hive, "StartupFolder", f))
            it.exe = target
            items.append(it)
    for it in items:
        _describe(it)
    items.sort(key=lambda x: ({"alto": 0, "medio": 1, "bajo": 2}[x.impact], x.name.lower()))
    return items


def set_enabled(item: StartupItem, enabled: bool):
    """Activa o desactiva sin borrar nada (igual que el Administrador de tareas)."""
    ft = int((time.time() + 11644473600) * 10_000_000)
    data = (bytes([0x02, 0, 0, 0]) + b"\x00" * 8) if enabled else (bytes([0x03, 0, 0, 0]) + struct.pack("<Q", ft))
    flags = winreg.KEY_SET_VALUE | (winreg.KEY_WOW64_64KEY if item.hive == winreg.HKEY_LOCAL_MACHINE else 0)
    k = winreg.CreateKeyEx(item.hive, APPROVED + "\\" + item.approved_key, 0, flags)
    with k:
        winreg.SetValueEx(k, item.approved_name, 0, winreg.REG_BINARY, data)
    item.enabled = enabled
