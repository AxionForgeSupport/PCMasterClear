"""Ayudante de actualización (v1.0.29): instala la versión nueva solo cuando la app vieja ya se cerró.

Hasta la v1.0.28 la app abría el instalador y DESPUÉS se cerraba: el instalador podía reemplazar el programa
mientras el proceso viejo (y su carpeta temporal _MEI) seguía vivo. Ahora:

1. La app copia su propio programa (v1.0.31: la carpeta con el .exe y «_internal») a
   %LOCALAPPDATA%\\PCMasterClear\\ayudante y lo abre en modo ayudante (`--ayudante-actualizacion`).
   Es una copia para que el programa instalado quede libre y el instalador lo pueda reemplazar.
2. La app se cierra. El ayudante espera a que sus procesos terminen (y unos 2 s más) y recién entonces corre el
   instalador (con su barra de progreso; Windows pide permiso si hace falta) y espera a que termine.
3. Abre la versión nueva y comprueba que su ventana aparece y que sigue abierta unos segundos. Si no, muestra un
   mensaje claro: reinstalar como administrador. Si el instalador no corrió, vuelve a abrir la versión de antes.

run() tiene toda la lógica y recibe el «sistema» (procesos, reloj, ventanas, mensajes) para poder probarla con
simulaciones. Windows() es el sistema real.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

from .i18n import _

FLAG = "--ayudante-actualizacion"
APP_ID = "{51AE9A5D-6D8C-4DB8-8D0A-B5A3FAB1B14F}_is1"  # AppId del instalador (PC Master Clear.iss)
EXE_NAME = "PC Master Clear.exe"
# Parámetros del instalador (Inno Setup): con barra de progreso, sin preguntas ni reinicio. Como corre en modo
# silencioso no abre la app al terminar (skipifsilent): la abre el ayudante para comprobar que funciona.
INSTALLER_ARGS = "/SILENT /SUPPRESSMSGBOXES /NORESTART /SP-"

WAIT_EXIT_S = 60    # máximo para que la app vieja termine de cerrarse
GRACE_S = 2         # margen después de que se cerró (Windows suelta los archivos)
OPEN_TIMEOUT_S = 30 # máximo para que aparezca la ventana de la versión nueva
STAY_S = 4          # la versión nueva tiene que seguir abierta estos segundos
REAPPEAR_S = 10     # si se reabrió como administrador, tiempo para que vuelva a aparecer su ventana
POLL_S = 0.25

OK, NO_CERRO, NO_INSTALADO, NO_ABRE = "ok", "no_cerro", "no_instalado", "no_abre"

TITLE = "Actualización de PC Master Clear"
MSG_NO_CERRO = ("PC Master Clear no terminó de cerrarse, así que no se instaló la actualización. "
                "Vuelve a abrir el programa e inténtalo de nuevo.")
MSG_NO_INSTALADO = ("No se instaló la actualización (se canceló o no se dio el permiso de Windows). Sigues con la "
                    "versión que tenías y puedes intentarlo de nuevo desde el botón de actualizar.")
MSG_NO_ABRE = ("La actualización se instaló, pero PC Master Clear no pudo abrirse.\n\n"
               "Vuelve a instalarlo como administrador: haz clic derecho en el instalador y elige "
               "«Ejecutar como administrador».\n\nEl instalador está en:\n{path}")

_TITULO = re.compile(r"^PC Master Clear( \d|$)")  # ventana principal («PC Master Clear 1.0.29») o aviso de permisos


# ------------------------------------------------------------ lógica (se prueba con un sistema simulado)
def _wait_until(so, cond, seconds):
    end = so.now() + seconds
    while True:
        if cond():
            return True
        if so.now() >= end:
            return False
        so.sleep(POLL_S)


def check_opens(cmd, so):
    """Abre la versión nueva y comprueba que funciona: aparece su ventana y sigue abierta unos segundos."""
    h = so.launch(cmd)
    if h is None:
        return False
    end = so.now() + OPEN_TIMEOUT_S
    while not so.window_open():
        if not so.handle_alive(h) or so.now() >= end:
            return False  # se cerró sin mostrar ventana, o se quedó colgada (por ejemplo, con un error de Windows)
        so.sleep(POLL_S)
    so.sleep(STAY_S)
    if so.handle_alive(h) or so.window_open():
        return True
    # Sin permisos, la app muestra el aviso y se reabre como administrador: su ventana vuelve a aparecer
    return _wait_until(so, so.window_open, REAPPEAR_S)


def run(pids, installer, app_cmd, so):
    """Todo el proceso. Devuelve OK, NO_CERRO, NO_INSTALADO o NO_ABRE (y en los tres últimos muestra un mensaje)."""
    # 1. El instalador NUNCA corre mientras la app vieja sigue viva
    if not _wait_until(so, lambda: not any(so.alive(p) for p in pids), WAIT_EXIT_S):
        so.message(_(TITLE), _(MSG_NO_CERRO), error=True)
        return NO_CERRO
    so.sleep(GRACE_S)
    # 2. Instalar y esperar a que termine
    code = so.run_installer(installer)
    if code != 0:
        # Se canceló, se rechazó el permiso o falló: se vuelve a abrir la versión que ya estaba
        so.launch(app_cmd)
        so.message(_(TITLE), _(MSG_NO_INSTALADO), error=False)
        return NO_INSTALADO
    # 3. Comprobar que la versión nueva abre
    if not check_opens(so.installed_cmd() or app_cmd, so):
        so.message(_(TITLE), _(MSG_NO_ABRE, path=installer), error=True)
        return NO_ABRE
    return OK


# ------------------------------------------------------------ lanzar el ayudante (desde la app)
def es_un_solo_archivo(frozen=None, meipass=None, executable=None):
    """True si el programa corre compilado en un solo archivo (--onefile, hasta la v1.0.30): se descomprime en
    %TEMP%\\_MEIxxxx. Desde la v1.0.31 se compila como carpeta (--onedir): sys._MEIPASS es la carpeta
    «_internal» que está junto al .exe."""
    frozen = getattr(sys, "frozen", False) if frozen is None else frozen
    meipass = getattr(sys, "_MEIPASS", None) if meipass is None else meipass
    executable = executable or sys.executable
    if not frozen or not meipass:
        return False
    junto_al_exe = os.path.dirname(os.path.abspath(executable))
    return os.path.normcase(os.path.dirname(os.path.abspath(meipass))) != os.path.normcase(junto_al_exe)


def _carpeta_ayudante():
    """Dónde va la copia del ayudante: %LOCALAPPDATA%\\PCMasterClear\\ayudante (fuera de %TEMP%)."""
    base = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
    return os.path.join(base, "PCMasterClear", "ayudante")


def helper_command(installer, pids, app_cmd, frozen=None, executable=None, main_script=None, copy_dir=None,
                   copy=shutil.copy2, copytree=shutil.copytree, onefile=None):
    """Comando para abrir el ayudante. Compilado: una copia del programa (el instalado queda libre para que el
    instalador lo reemplace). v1.0.31: el programa es una carpeta (el .exe y «_internal»), así que se copia la
    carpeta entera; un .exe solo no arrancaría. Sin compilar: python main.py."""
    frozen = getattr(sys, "frozen", False) if frozen is None else frozen
    executable = executable or sys.executable
    payload = json.dumps({"pids": list(pids), "instalador": installer, "app": list(app_cmd)})
    if frozen:
        onefile = es_un_solo_archivo(frozen, executable=executable) if onefile is None else onefile
        copy_dir = copy_dir or _carpeta_ayudante()
        os.makedirs(copy_dir, exist_ok=True)
        if onefile:  # versiones compiladas en un solo archivo: basta el .exe
            dest = os.path.join(copy_dir, "PCMasterClear-ayudante.exe")
            try:
                copy(executable, dest)
            except OSError:  # una copia anterior sigue abierta: otro nombre
                dest = os.path.join(copy_dir, f"PCMasterClear-ayudante-{os.getpid()}.exe")
                copy(executable, dest)
            return [dest, FLAG, payload]
        origen = os.path.dirname(os.path.abspath(executable))
        dest_dir = os.path.join(copy_dir, "app")
        shutil.rmtree(dest_dir, ignore_errors=True)  # copia de una actualización anterior
        if os.path.exists(dest_dir):  # sigue abierta: otra carpeta
            dest_dir = os.path.join(copy_dir, f"app-{os.getpid()}")
            shutil.rmtree(dest_dir, ignore_errors=True)
        copytree(origen, dest_dir)
        return [os.path.join(dest_dir, os.path.basename(executable)), FLAG, payload]
    main_script = main_script or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")
    return [executable, main_script, FLAG, payload]


def current_app():
    """(pids a esperar, comando para volver a abrir esta app). Compilado en un solo archivo (hasta la v1.0.30), el
    .exe arranca un proceso «cargador» que abre la app como proceso hijo: hay que esperar a los dos. Compilado
    como carpeta (v1.0.31) hay un solo proceso: esperar al padre sería esperar al Explorador."""
    if getattr(sys, "frozen", False):
        pids = [os.getpid()]
        if es_un_solo_archivo():
            pids.append(os.getppid())
        return pids, [sys.executable]
    return [os.getpid()], [sys.executable, os.path.abspath(sys.argv[0])]


def start_helper(installer, popen=subprocess.Popen):
    """Abre el ayudante, separado de la app. Lanza OSError si no se pudo abrir (la app entonces sigue abierta)."""
    pids, app_cmd = current_app()
    cmd = helper_command(installer, pids, app_cmd)
    flags = 0x00000008 | 0x00000200 | 0x08000000  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW
    return popen(cmd, close_fds=True, creationflags=flags if os.name == "nt" else 0)


# ------------------------------------------------------------ sistema real (Windows)
class Windows:
    def now(self):
        return time.monotonic()

    def sleep(self, s):
        time.sleep(s)

    def alive(self, pid):
        import ctypes
        k32 = ctypes.windll.kernel32
        k32.OpenProcess.restype = ctypes.c_void_p
        h = k32.OpenProcess(0x00100000 | 0x1000, False, int(pid))  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION
        if not h:
            return k32.GetLastError() == 5  # sin acceso: existe; cualquier otro error: ya no existe
        try:
            return k32.WaitForSingleObject(ctypes.c_void_p(h), 0) == 0x102  # WAIT_TIMEOUT: sigue vivo
        finally:
            k32.CloseHandle(ctypes.c_void_p(h))

    def run_installer(self, path):
        """Corre el instalador y espera a que termine. Devuelve su código de salida, o None si no se abrió
        (por ejemplo, se respondió «No» al permiso de Windows)."""
        import ctypes
        from ctypes import wintypes

        class SEI(ctypes.Structure):
            _fields_ = [("cbSize", wintypes.DWORD), ("fMask", ctypes.c_ulong), ("hwnd", wintypes.HWND),
                        ("lpVerb", wintypes.LPCWSTR), ("lpFile", wintypes.LPCWSTR),
                        ("lpParameters", wintypes.LPCWSTR), ("lpDirectory", wintypes.LPCWSTR),
                        ("nShow", ctypes.c_int), ("hInstApp", wintypes.HINSTANCE), ("lpIDList", ctypes.c_void_p),
                        ("lpClass", wintypes.LPCWSTR), ("hkeyClass", wintypes.HKEY), ("dwHotKey", wintypes.DWORD),
                        ("hIcon", wintypes.HANDLE), ("hProcess", wintypes.HANDLE)]
        sei = SEI()
        sei.cbSize = ctypes.sizeof(SEI)
        sei.fMask = 0x00000040 | 0x00000100  # SEE_MASK_NOCLOSEPROCESS | SEE_MASK_NOASYNC
        sei.lpVerb = "open"
        sei.lpFile = path
        sei.lpParameters = INSTALLER_ARGS
        sei.lpDirectory = os.path.dirname(path)
        sei.nShow = 1
        if not ctypes.windll.shell32.ShellExecuteExW(ctypes.byref(sei)) or not sei.hProcess:
            return None
        k32 = ctypes.windll.kernel32
        try:
            k32.WaitForSingleObject(sei.hProcess, 0xFFFFFFFF)
            code = wintypes.DWORD()
            if not k32.GetExitCodeProcess(sei.hProcess, ctypes.byref(code)):
                return None
            return code.value
        finally:
            k32.CloseHandle(sei.hProcess)

    def installed_cmd(self):
        """El .exe que dejó el instalador (según el registro de Windows), o None."""
        try:
            import winreg
        except ImportError:
            return None
        key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall" + "\\" + APP_ID
        for root, view in ((winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY),
                           (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_64KEY), (winreg.HKEY_CURRENT_USER, 0)):
            try:
                with winreg.OpenKey(root, key, 0, winreg.KEY_READ | view) as k:
                    loc = winreg.QueryValueEx(k, "InstallLocation")[0]
            except OSError:
                continue
            exe = os.path.join(str(loc), EXE_NAME)
            if os.path.isfile(exe):
                return [exe]
        return None

    def launch(self, cmd):
        try:
            return subprocess.Popen(cmd, close_fds=True, cwd=os.path.dirname(cmd[0]) or None)
        except OSError:
            return None

    def handle_alive(self, h):
        return h.poll() is None

    def window_open(self):
        """True si hay una ventana visible de PC Master Clear (la principal o el aviso de permisos)."""
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        found = []
        buf = ctypes.create_unicode_buffer(512)
        proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def each(hwnd, _lp):
            if not user32.IsWindowVisible(hwnd):
                return True
            user32.GetClassNameW(hwnd, buf, 512)
            if buf.value != "TkTopLevel":
                return True
            user32.GetWindowTextW(hwnd, buf, 512)
            if _TITULO.match(buf.value):
                found.append(hwnd)
                return False
            return True
        user32.EnumWindows(proto(each), 0)
        return bool(found)

    def message(self, title, text, error=True):
        import ctypes
        icon = 0x10 if error else 0x30  # MB_ICONERROR / MB_ICONWARNING
        ctypes.windll.user32.MessageBoxW(None, text, title, icon | 0x10000 | 0x40000)  # SETFOREGROUND | TOPMOST


def main_cli(argv):
    """Entrada del ayudante: `<exe> --ayudante-actualizacion <json>`. Nunca abre la ventana de la app."""
    try:
        data = json.loads(argv[argv.index(FLAG) + 1])
        pids = [int(p) for p in data["pids"]]
        installer, app_cmd = str(data["instalador"]), [str(x) for x in data["app"]]
    except (ValueError, IndexError, KeyError, TypeError):
        return 2
    try:
        from . import i18n
        i18n.load_settings()  # los mensajes salen en el idioma elegido
    except Exception:  # noqa: BLE001
        pass
    return 0 if run(pids, installer, app_cmd, Windows()) == OK else 1
