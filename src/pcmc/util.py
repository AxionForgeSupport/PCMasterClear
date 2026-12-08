"""Utilidades generales de PC Master Clear."""
import ctypes
import os
import subprocess
import sys

APP_NAME = "PC Master Clear"
APP_VERSION = "1.0.50"

CREATE_NO_WINDOW = 0x08000000

FILE_ATTRIBUTE_REPARSE_POINT = 0x400


def fmt_size(n: int) -> str:
    """Convierte bytes a texto legible (KB, MB, GB)."""
    from . import i18n
    n = float(n or 0)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            if unit in ("B", "KB"):
                return f"{n:.0f} {unit}"
            txt = f"{n:.1f} {unit}"
            return txt if i18n.LANG == "en" else txt.replace(".", ",")
        n /= 1024
    return f"{n:.1f} TB"


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin(extra_args=None) -> bool:
    """Vuelve a abrir el programa pidiendo permisos de administrador (UAC)."""
    if getattr(sys, "frozen", False):
        exe = sys.executable
        args = list(sys.argv[1:])
    else:
        exe = sys.executable
        args = [os.path.abspath(sys.argv[0])] + list(sys.argv[1:])
    if extra_args:
        args += extra_args
    params = subprocess.list2cmdline(args)
    rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1)
    return rc > 32


def run(cmd, timeout=None, input_text=None):
    """Ejecuta un comando sin abrir ventana. Devuelve (codigo, salida)."""
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
            input=input_text.encode("utf-8") if input_text else None,
        )
        out = p.stdout + b"\n" + p.stderr
        for enc in ("utf-8", "cp850", "cp1252"):
            try:
                text = out.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            text = out.decode("utf-8", "replace")
        return p.returncode, text.strip()
    except subprocess.TimeoutExpired:
        return -1, "Tiempo de espera agotado"
    except Exception as e:  # noqa: BLE001
        return -1, str(e)


def powershell(script: str, timeout=None):
    """Ejecuta un script de Windows PowerShell 5.1 sin ventana."""
    exe = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                       r"System32\WindowsPowerShell\v1.0\powershell.exe")
    full = "[Console]::OutputEncoding=[Text.Encoding]::UTF8;$ProgressPreference='SilentlyContinue';" + script
    return run([exe, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", full],
               timeout=timeout)


def data_dir() -> str:
    """Carpeta donde se guardan historial y registros."""
    base = os.environ.get("ProgramData", r"C:\ProgramData")
    d = os.path.join(base, "PCMasterClear")
    try:
        os.makedirs(os.path.join(d, "registros"), exist_ok=True)
        return d
    except OSError:
        d = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "PCMasterClear")
        os.makedirs(os.path.join(d, "registros"), exist_ok=True)
        return d


def disk_free(path="C:\\") -> int:
    free = ctypes.c_ulonglong(0)
    ctypes.windll.kernel32.GetDiskFreeSpaceExW(ctypes.c_wchar_p(path), None, None, ctypes.byref(free))
    return free.value


def open_in_explorer(path: str):
    if os.path.isdir(path):
        subprocess.Popen(["explorer", path])
    else:
        subprocess.Popen(f'explorer /select,"{path}"')


def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    return os.path.join(base, rel)


def send_to_recycle_bin(path: str) -> tuple[bool, str]:
    """Envía un archivo a la Papelera (se puede recuperar)."""
    try:
        from win32com.shell import shell, shellcon
        flags = (shellcon.FOF_ALLOWUNDO | shellcon.FOF_NOCONFIRMATION |
                 shellcon.FOF_SILENT | shellcon.FOF_NOERRORUI)
        res, aborted = shell.SHFileOperation((0, shellcon.FO_DELETE, path, None, flags, None, None))
        if res == 0 and not aborted and not os.path.exists(path):
            return True, ""
        return False, f"código {res}"
    except Exception as e:  # noqa: BLE001
        return False, str(e)
