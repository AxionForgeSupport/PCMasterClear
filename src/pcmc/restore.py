"""Módulo de RESTAURACIÓN: puntos de restauración del sistema."""
import ctypes
import json
import winreg
from datetime import datetime

from .util import powershell

SR_KEY = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\SystemRestore"


def list_points():
    """Devuelve [{seq, desc, date(datetime), type}] del más nuevo al más viejo."""
    code, out = powershell(
        "Get-CimInstance -Namespace root/default -ClassName SystemRestore -ErrorAction Stop | "
        "Select-Object SequenceNumber,Description,RestorePointType,"
        "@{n='Date';e={([Management.ManagementDateTimeConverter]::ToDateTime($_.CreationTime)).ToString('o')}} | "
        "ConvertTo-Json -Compress", timeout=120)
    if code != 0 or not out.strip():
        return []
    try:
        data = json.loads(out[out.find("["):] if out.lstrip().startswith("[") else out[out.find("{"):])
    except Exception:
        return []
    if isinstance(data, dict):
        data = [data]
    pts = []
    for d in data:
        try:
            dt = datetime.fromisoformat(str(d["Date"])[:19])
        except Exception:
            dt = None
        pts.append({"seq": int(d["SequenceNumber"]), "desc": d.get("Description") or "",
                    "date": dt, "type": d.get("RestorePointType")})
    pts.sort(key=lambda p: p["seq"], reverse=True)
    return pts


def protection_enabled(drive="C:\\") -> bool:
    """Revisa si la Protección del sistema está activa en C:."""
    code, out = powershell(
        "$k='HKLM:\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\SystemRestore';"
        "$v=(Get-ItemProperty $k -ErrorAction SilentlyContinue).RPSessionInterval;"
        "$s=(vssadmin list shadowstorage /for=C: 2>$null) -join ' ';"
        "Write-Output (\"RPS=$v;VSS=\" + ($s -match 'C:'))", timeout=60)
    return "RPS=1" in out


def enable_protection(drive="C:\\"):
    return powershell(f"Enable-ComputerRestore -Drive '{drive}' -ErrorAction Stop; "
                      f"vssadmin resize shadowstorage /for=C: /on=C: /maxsize=5% | Out-Null", timeout=120)


def _get_freq():
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, SR_KEY, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            return winreg.QueryValueEx(k, "SystemRestorePointCreationFrequency")[0]
    except OSError:
        return None


def _set_freq(value):
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, SR_KEY, 0, winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY) as k:
        if value is None:
            try:
                winreg.DeleteValue(k, "SystemRestorePointCreationFrequency")
            except OSError:
                pass
        else:
            winreg.SetValueEx(k, "SystemRestorePointCreationFrequency", 0, winreg.REG_DWORD, int(value))


def create_point(description="PC Master Clear - antes de limpiar"):
    """Crea un punto de restauración y verifica que exista. Devuelve (ok, mensaje, punto)."""
    before = list_points()
    last_seq = before[0]["seq"] if before else -1
    # Windows solo deja crear un punto cada 24 h; lo permitimos un momento y luego lo dejamos como estaba.
    old = _get_freq()
    changed = False
    try:
        _set_freq(0)
        changed = True
    except OSError:
        pass
    try:
        code, out = powershell(
            f"Checkpoint-Computer -Description '{description}' -RestorePointType 'MODIFY_SETTINGS' -ErrorAction Stop",
            timeout=900)
    finally:
        if changed:
            try:
                _set_freq(old)
            except OSError:
                pass
    after = list_points()
    if after and after[0]["seq"] > last_seq:
        return True, "Punto de restauración creado", after[0]
    return False, (out or "Windows no creó el punto de restauración"), None


def delete_point(seq: int) -> bool:
    """Borra un punto de restauración por número (API oficial SRRemoveRestorePoint)."""
    pts = list_points()
    if not pts:
        return False
    if seq == pts[0]["seq"]:
        return False  # el más reciente SIEMPRE se conserva
    try:
        rc = ctypes.windll.srclient.SRRemoveRestorePoint(ctypes.c_uint32(seq))
        return rc == 0
    except Exception:
        return False


def open_system_restore():
    import subprocess
    subprocess.Popen(["rstrui.exe"])
