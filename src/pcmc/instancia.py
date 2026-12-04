"""Una sola copia abierta a la vez (v1.0.27).

Al arrancar, la app toma un bloqueo sobre C:\\ProgramData\\PCMasterClear\\instancia.lock (msvcrt.locking).
Windows lo suelta solo cuando el proceso se cierra, también si se cierra de golpe: nunca queda bloqueada.
Si el bloqueo ya está tomado, hay otra copia abierta: se trae su ventana al frente y esta copia no abre nada.

Solo se usa desde app.main(): importar este módulo no bloquea nada (así las pruebas no se estorban).
"""
import os
import re

LOCK_NAME = "instancia.lock"
OCUPADO = "ocupado"  # adquirir() lo devuelve cuando otra copia ya tiene el bloqueo

# Título de la ventana principal: «PC Master Clear 1.0.27» (más el aviso de «sin permisos», si lo hay)
_TITULO = re.compile(r"^PC Master Clear \d")


def lock_path():
    return os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), "PCMasterClear", LOCK_NAME)


class Bloqueo:
    """Bloqueo tomado por esta copia. Se suelta con soltar() o, si el proceso muere, lo suelta Windows."""

    def __init__(self, fh):
        self.fh = fh

    def soltar(self):
        import msvcrt
        if self.fh is None:
            return
        try:
            self.fh.seek(0)
            msvcrt.locking(self.fh.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        try:
            self.fh.close()
        except OSError:
            pass
        self.fh = None


def _abrir(path):
    """Abre (o crea) el archivo de bloqueo. Si lo creó la copia de administrador y esta no puede escribirlo,
    basta con abrirlo para leer: el bloqueo funciona igual."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
    except OSError:
        pass
    try:
        return open(path, "a+b")  # noqa: SIM115  (queda abierto mientras la app vive)
    except OSError:
        return open(path, "rb")  # noqa: SIM115


def adquirir(path=None):
    """Bloqueo (libre: esta es la única copia), OCUPADO (ya hay otra copia abierta) o None (no se pudo usar el
    archivo de bloqueo: la app se abre normal, como antes de la 1.0.27, para no impedir nunca que se abra)."""
    try:
        import msvcrt
    except ImportError:  # fuera de Windows
        return None
    path = path or lock_path()
    try:
        fh = _abrir(path)
    except OSError:
        return None
    try:
        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)  # sin esperar: si está tomado falla al momento
    except OSError:
        fh.close()
        return OCUPADO
    return Bloqueo(fh)


def soltar(bloqueo):
    if isinstance(bloqueo, Bloqueo):
        bloqueo.soltar()


def _ventana_principal():
    """HWND de la ventana principal de la otra copia (0 si no se encuentra)."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    from .util import APP_NAME, APP_VERSION
    # Primero el título exacto de esta versión (FindWindowW); si no, cualquier «PC Master Clear <versión>»
    # (por ejemplo con el aviso «sin permisos de administrador», que cambia con el idioma)
    hwnd = user32.FindWindowW("TkTopLevel", f"{APP_NAME} {APP_VERSION}")
    if hwnd:
        return hwnd
    encontrada = []
    buf = ctypes.create_unicode_buffer(512)
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def cada(hwnd, _lp):
        user32.GetClassNameW(hwnd, buf, 512)
        if buf.value != "TkTopLevel":
            return True
        user32.GetWindowTextW(hwnd, buf, 512)
        if _TITULO.match(buf.value):
            encontrada.append(hwnd)
            return False
        return True
    user32.EnumWindows(proto(cada), 0)
    return encontrada[0] if encontrada else 0


def traer_al_frente():
    """Muestra la ventana de la copia que ya está abierta (la restaura si estaba minimizada). True si la encontró."""
    try:
        import ctypes
        user32 = ctypes.windll.user32
        hwnd = _ventana_principal()
        if not hwnd:
            return False
        SW_RESTORE, SW_SHOW = 9, 5
        user32.ShowWindow(hwnd, SW_RESTORE if user32.IsIconic(hwnd) else SW_SHOW)
        user32.SetForegroundWindow(hwnd)
        return True
    except Exception:  # noqa: BLE001  nunca debe romper el arranque
        return False
