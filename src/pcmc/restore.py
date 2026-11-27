"""Módulo de RESTAURACIÓN: puntos de restauración del sistema."""
import ctypes
import json
import winreg
from datetime import datetime

from .i18n import _
from .util import powershell

SR_KEY = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\SystemRestore"
SPP_CLIENTS = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\SPP\Clients"
SR_POLICY = r"SOFTWARE\Policies\Microsoft\Windows NT\SystemRestore"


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


def _read_values(path):
    out = []
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            i = 0
            while True:
                try:
                    name, val, _ = winreg.EnumValue(k, i)
                except OSError:
                    break
                out.append((name, val))
                i += 1
    except OSError:
        pass
    return out


def protection_enabled(drive_letter="C") -> bool:
    """True si la Protección del sistema está activada en ese disco.
    Windows guarda los discos protegidos en SPP\\Clients como '...:(C%3A)'."""
    tag = f"({drive_letter.upper()}%3A)"
    for _, val in _read_values(SPP_CLIENTS):
        vals = val if isinstance(val, list) else [val]
        if any(isinstance(v, str) and tag in v.upper() for v in vals):
            return True
    return False


def blocked_by_policy() -> bool:
    """True si una directiva del equipo (empresa/escuela) prohíbe la Restauración del sistema."""
    return any(n in ("DisableSR", "DisableConfig") and v == 1 for n, v in _read_values(SR_POLICY))


def enable_protection(drive="C:\\"):
    """Activa la Protección del sistema. Devuelve (ok, mensaje_claro)."""
    if blocked_by_policy():
        return False, _("Una directiva de este equipo (por ejemplo, de tu empresa o escuela) no permite activar "
                         "la Protección del sistema.")
    powershell(f'Enable-ComputerRestore -Drive "{drive}" -ErrorAction Stop', timeout=180)
    if protection_enabled(drive[0]):
        # Reserva un espacio razonable para los puntos (5% del disco)
        powershell("vssadmin resize shadowstorage /for=C: /on=C: /maxsize=5% | Out-Null", timeout=120)
        return True, _("La Protección del sistema quedó activada en C:.")
    return False, _("Windows no pudo activar la Protección del sistema en C:. Puedes activarla a mano en "
                     "Panel de control > Sistema > Protección del sistema.")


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


def friendly_error(raw: str) -> tuple[str, str]:
    """Traduce el error de PowerShell a (código, mensaje claro). Nunca muestra el texto crudo."""
    r = (raw or "").lower()
    if "servicedisabled" in r or "service is disabled" in r or "protección del sistema" in r and "desactiv" in r:
        return "disabled", _("La Protección del sistema está apagada en tu disco C:.")
    if "access" in r and "denied" in r or "acceso denegado" in r:
        return "error", _("Windows no dio permiso para crear el punto de restauración. Abre el programa como administrador.")
    if "vss" in r or "shadow" in r or "0x8004" in r or "instantánea" in r:
        return "error", _("El servicio de copias de seguridad de Windows (Instantáneas de volumen) no respondió. "
                           "Reinicia la PC e inténtalo de nuevo.")
    if "space" in r or "espacio" in r:
        return "error", _("No hay espacio suficiente en C: para guardar el punto de restauración.")
    if "tiempo de espera" in r or "timeout" in r:
        return "error", _("Crear el punto de restauración tardó demasiado. Inténtalo de nuevo en unos minutos.")
    return "error", _("Windows no pudo crear el punto de restauración por un problema interno. Inténtalo de nuevo más tarde.")


def create_point(description="PC Master Clear - antes de limpiar"):
    """Crea un punto de restauración y verifica que exista.
    Devuelve (ok, codigo, mensaje_claro, punto, detalle_tecnico).
    codigo: 'ok' | 'disabled' (Protección apagada) | 'error' (otra causa)."""
    if not protection_enabled("C"):
        return False, "disabled", _("La Protección del sistema está apagada en tu disco C:."), None, ""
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
        return True, "ok", _("Punto de restauración creado"), after[0], ""
    kind, msg = friendly_error(out)
    return False, kind, msg, None, out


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
