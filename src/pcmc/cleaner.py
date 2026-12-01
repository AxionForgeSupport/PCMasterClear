"""Módulo de LIMPIEZA: categorías, análisis y borrado seguro."""
import fnmatch
import glob
import os
import shutil
import stat
import sys
import time
from dataclasses import dataclass, field

from . import safety
from .i18n import _, num
from .util import disk_free, powershell, run

SYSROOT = os.environ.get("SystemRoot", r"C:\Windows")
SYSDRIVE = os.environ.get("SystemDrive", "C:") + "\\"
LOCAL = os.environ.get("LOCALAPPDATA", os.path.expanduser(r"~\AppData\Local"))
ROAMING = os.environ.get("APPDATA", os.path.expanduser(r"~\AppData\Roaming"))
PROGRAMDATA = os.environ.get("ProgramData", r"C:\ProgramData")
LOCALLOW = os.path.join(os.path.dirname(LOCAL), "LocalLow")

# Carpeta interna del propio programa (cuando corre como .exe). Nunca se toca.
OWN_TEMP = getattr(sys, "_MEIPASS", None)

TEMP_MIN_AGE = 60 * 60  # se saltan temporales modificados en la última hora


@dataclass
class Item:
    path: str
    size: int
    kind: str = "file"  # file | tree | recycle | action
    label: str = ""  # texto a mostrar (si es distinto de la ruta)

    @property
    def display(self):
        return self.label or self.path


@dataclass
class CleanResult:
    freed: int = 0
    deleted: list = field(default_factory=list)  # (ruta, tamaño)
    skipped: list = field(default_factory=list)  # (ruta, motivo)
    notes: list = field(default_factory=list)


def _reason(e: OSError) -> str:
    w = getattr(e, "winerror", None)
    if w == 32 or w == 33:
        return _("en uso por otro programa")
    if w == 5 or isinstance(e, PermissionError):
        return _("acceso denegado (en uso o protegido)")
    if w == 2 or w == 3:
        return _("ya no existe")
    return str(e)


def walk_files(root, min_age=0, exclude_dirs=(), patterns=None):
    """Recorre archivos dentro de 'root' SIN seguir enlaces ni junctions."""
    now = time.time()
    if not os.path.isdir(root) or safety.is_reparse(root):
        return
    excl = [safety.norm(x) for x in exclude_dirs if x]
    stack = [root]
    n = 0
    while stack:
        d = stack.pop()
        n += 1
        if n % 20 == 0:
            time.sleep(0.002)  # cede el turno a la ventana para que nunca se trabe durante el análisis
        try:
            it = os.scandir(d)
        except OSError:
            continue
        with it:
            for e in it:
                try:
                    if safety.is_reparse(e):
                        continue
                    if e.is_dir(follow_symlinks=False):
                        nd = safety.norm(e.path)
                        if any(safety.is_within(nd, x) for x in excl):
                            continue
                        stack.append(e.path)
                    elif e.is_file(follow_symlinks=False):
                        if patterns and not any(fnmatch.fnmatch(e.name.lower(), p) for p in patterns):
                            continue
                        st = e.stat(follow_symlinks=False)
                        if min_age and now - st.st_mtime < min_age:
                            continue
                        yield e.path, st.st_size
                except OSError:
                    continue


def tree_size(root):
    total, count = 0, 0
    for _, s in walk_files(root):
        total += s
        count += 1
    return total, count


def _remove_empty_dirs(roots):
    """Quita carpetas vacías DENTRO de las rutas de limpieza (nunca la raíz)."""
    for root in roots:
        if not os.path.isdir(root) or safety.is_reparse(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root, topdown=False):
            if safety.norm(dirpath) == safety.norm(root):
                continue
            if OWN_TEMP and safety.is_within(dirpath, OWN_TEMP):
                continue
            if safety.is_reparse(dirpath) or safety.is_personal(dirpath):
                continue
            try:
                os.rmdir(dirpath)  # solo funciona si está vacía
            except OSError:
                pass


def delete_file(path) -> tuple[bool, str]:
    try:
        os.remove(path)
        return True, ""
    except PermissionError as e:
        # Puede ser de solo lectura: quitamos el atributo y reintentamos una vez
        try:
            os.chmod(path, stat.S_IWRITE)
            os.remove(path)
            return True, ""
        except OSError:
            return False, _reason(e)
    except FileNotFoundError:
        return True, _("ya no existía")
    except OSError as e:
        return False, _reason(e)


class Category:
    id = ""
    name = ""
    desc = ""
    default = True
    warning = ""  # si tiene texto, se pide confirmación extra
    min_age = 0
    patterns = None

    def __init__(self):
        self.items: list[Item] = []
        self.note = ""
        self.scanned = False

    # Rutas raíz donde esta categoría tiene permiso de borrar
    def roots(self) -> list:
        return []

    def exclude_dirs(self):
        return [OWN_TEMP] if OWN_TEMP else []

    @property
    def size(self):
        return sum(i.size for i in self.items)

    def scan(self, seen: set):
        self.items = []
        self.note = ""
        for r in self.roots():
            if os.path.isfile(r):
                key = safety.norm(r)
                if key in seen or safety.is_reparse(r):
                    continue
                seen.add(key)
                try:
                    self.items.append(Item(r, os.path.getsize(r)))
                except OSError:
                    pass
                continue
            for p, s in walk_files(r, self.min_age, self.exclude_dirs(), self.patterns):
                key = safety.norm(p)
                if key in seen:
                    continue
                seen.add(key)
                self.items.append(Item(p, s))
        self.scanned = True

    def before_clean(self, log):
        pass

    def after_clean(self, log):
        pass

    def clean(self, log, progress, cancelled) -> CleanResult:
        res = CleanResult()
        roots = self.roots()
        self.before_clean(log)
        try:
            for n, it in enumerate(self.items):
                if cancelled():
                    res.notes.append(_("Cancelado por el usuario"))
                    break
                progress(n, len(self.items))
                p = it.path
                # Re-verificación de seguridad justo antes de borrar
                if not safety.safe_for_cleaning(p, roots) or (OWN_TEMP and safety.is_within(p, OWN_TEMP)):
                    res.skipped.append((p, _("fuera de las rutas permitidas (protegido)")))
                    continue
                if not os.path.lexists(p):
                    continue
                if safety.is_reparse(p):
                    res.skipped.append((p, _("es un enlace, no se toca")))
                    continue
                ok, why = delete_file(p)
                if ok:
                    res.freed += it.size
                    res.deleted.append((p, it.size))
                    log(_("Borrado: {p}", p=p))
                else:
                    res.skipped.append((p, why))
                    log(_("Saltado ({why}): {p}", why=why, p=p))
            _remove_empty_dirs([r for r in roots if os.path.isdir(r)])
        finally:
            self.after_clean(log)
        return res


# ---------------------------------------------------------------- categorías

class WinTemp(Category):
    id = "win_temp"
    name = "Archivos temporales de Windows"
    desc = r"C:\Windows\Temp y la carpeta temporal de tu usuario (%TEMP%)."
    min_age = TEMP_MIN_AGE

    def roots(self):
        r = [os.path.join(SYSROOT, "Temp")]
        t = os.path.abspath(os.environ.get("TEMP", ""))
        if t and safety.norm(t) != safety.norm(os.path.join(LOCAL, "Temp")):
            r.append(t)
        return r


class AppTemp(Category):
    id = "app_temp"
    name = "Archivos temporales de aplicaciones"
    desc = r"%LOCALAPPDATA%\Temp: restos que dejan los programas e instaladores."
    min_age = TEMP_MIN_AGE

    def roots(self):
        return [os.path.join(LOCAL, "Temp")]


class Prefetch(Category):
    id = "prefetch"
    name = "Prefetch"
    desc = "Datos de arranque rápido de programas. Windows los vuelve a crear; la primera vez algunos programas abren un poco más lento."
    default = False
    patterns = ["*.pf"]

    def roots(self):
        return [os.path.join(SYSROOT, "Prefetch")]


class RecycleBin(Category):
    id = "recycle"
    name = "Papelera de reciclaje"
    desc = "Vacía la Papelera. Lo que está ahí ya no se podrá recuperar."

    def roots(self):
        out = []
        for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
            p = f"{letter}:\\$Recycle.Bin"
            if os.path.isdir(p):
                out.append(p)
        return out

    def scan(self, seen):
        self.items = []
        self.note = ""
        try:
            import pythoncom
            import win32com.client
            pythoncom.CoInitialize()
            sh = win32com.client.Dispatch("Shell.Application")
            folder = sh.NameSpace(10)
            for item in folder.Items():
                try:
                    path = item.Path
                    size = int(item.Size or 0)
                    if item.IsFolder:
                        size = tree_size(path)[0] if os.path.isdir(path) else size
                    origin = folder.GetDetailsOf(item, 1) or ""
                    label = os.path.join(origin, item.Name) if origin else item.Name
                    self.items.append(Item(path, size, "recycle", f"{label}   [{path}]"))
                    seen.add(safety.norm(path))
                except Exception:
                    continue
        except Exception as e:  # noqa: BLE001
            self.note = _("No se pudo leer la Papelera: {e}", e=e)
        self.scanned = True

    def clean(self, log, progress, cancelled):
        res = CleanResult()
        roots = self.roots()
        for n, it in enumerate(self.items):
            if cancelled():
                break
            progress(n, len(self.items))
            p = it.path
            if not safety.safe_for_cleaning(p, roots) or not os.path.lexists(p):
                continue
            try:
                if os.path.isdir(p) and not safety.is_reparse(p):
                    shutil.rmtree(p)
                else:
                    os.remove(p)
                # El archivo $I guarda el nombre original; se borra junto al $R
                base = os.path.basename(p)
                if base.upper().startswith("$R"):
                    info = os.path.join(os.path.dirname(p), "$I" + base[2:])
                    if os.path.isfile(info):
                        os.remove(info)
                res.freed += it.size
                res.deleted.append((it.display, it.size))
                log(_("Borrado de la Papelera: {p}", p=it.display))
            except OSError as e:
                res.skipped.append((it.display, _reason(e)))
                log(_("Saltado ({why}): {p}", why=_reason(e), p=it.display))
        return res


def _chromium_profiles(user_data):
    if not os.path.isdir(user_data):
        return []
    out = []
    for e in os.scandir(user_data):
        if e.is_dir(follow_symlinks=False) and os.path.isfile(os.path.join(e.path, "Preferences")):
            out.append(e.path)
    return out


CHROMIUM_CACHE_DIRS = ["Cache", "Code Cache", "GPUCache", "DawnCache", "DawnGraphiteCache",
                       "DawnWebGPUCache", r"Service Worker\CacheStorage", r"Service Worker\ScriptCache"]
CHROMIUM_ROOT_CACHE = ["ShaderCache", "GrShaderCache", "GraphiteDawnCache"]
BROWSERS = {
    "Chrome": os.path.join(LOCAL, r"Google\Chrome\User Data"),
    "Edge": os.path.join(LOCAL, r"Microsoft\Edge\User Data"),
}


def _running(names):
    try:
        import psutil
        found = set()
        for p in psutil.process_iter(["name"]):
            n = (p.info.get("name") or "").lower()
            if n in names:
                found.add(names[n])
        return sorted(found)
    except Exception:
        return []


BROWSER_EXES = {"chrome.exe": "Chrome", "msedge.exe": "Edge", "firefox.exe": "Firefox"}


class BrowserCache(Category):
    id = "browsers"
    name = "Caché de navegadores"
    desc = "Caché de Chrome, Edge y Firefox. NO toca cookies, contraseñas, historial ni marcadores."

    def roots(self):
        r = []
        for ud in BROWSERS.values():
            for prof in _chromium_profiles(ud):
                r += [os.path.join(prof, d) for d in CHROMIUM_CACHE_DIRS]
            r += [os.path.join(ud, d) for d in CHROMIUM_ROOT_CACHE]
        for prof in glob.glob(os.path.join(LOCAL, r"Mozilla\Firefox\Profiles\*")):
            r += [os.path.join(prof, d) for d in ("cache2", "startupCache", "thumbnails", "jumpListCache")]
        return [x for x in r if os.path.isdir(x)]

    def scan(self, seen):
        super().scan(seen)
        run_now = _running(BROWSER_EXES)
        if run_now:
            self.note = _("Abiertos: {apps}. Ciérralos para limpiar más.", apps=", ".join(run_now))


class BrowserCookies(Category):
    id = "cookies"
    name = "Cookies de navegadores (opcional)"
    desc = "Borra las cookies de Chrome, Edge y Firefox: se cerrará tu sesión en las páginas web. Las contraseñas guardadas NO se tocan."
    default = False
    warning = ("Vas a borrar las COOKIES de tus navegadores.\n\nEsto cierra tu sesión en todas las páginas "
               "(correo, redes sociales, bancos...) y tendrás que volver a entrar.\n"
               "Tus contraseñas guardadas NO se borran.")

    def roots(self):
        r = []
        for ud in BROWSERS.values():
            for prof in _chromium_profiles(ud):
                for f in (r"Network\Cookies", r"Network\Cookies-journal", "Cookies", "Cookies-journal"):
                    r.append(os.path.join(prof, f))
        for prof in glob.glob(os.path.join(ROAMING, r"Mozilla\Firefox\Profiles\*")):
            for f in ("cookies.sqlite", "cookies.sqlite-wal", "cookies.sqlite-shm"):
                r.append(os.path.join(prof, f))
        return [x for x in r if os.path.isfile(x)]

    def scan(self, seen):
        super().scan(seen)
        run_now = _running(BROWSER_EXES)
        if run_now:
            self.note = _("Abiertos: {apps}. Ciérralos antes.", apps=", ".join(run_now))


def _service_running(name):
    try:
        import psutil
        return psutil.win_service_get(name).status() == "running"
    except Exception:
        return False


class WindowsUpdate(Category):
    id = "winupdate"
    name = "Restos de Windows Update"
    desc = r"Descargas ya instaladas en C:\Windows\SoftwareDistribution\Download. Se detiene el servicio de Windows Update mientras se limpia."

    def roots(self):
        return [os.path.join(SYSROOT, r"SoftwareDistribution\Download")]

    def before_clean(self, log):
        log(_("Deteniendo el servicio Windows Update (wuauserv)..."))
        run(["net", "stop", "wuauserv"], timeout=120)
        run(["net", "stop", "bits"], timeout=120)

    def after_clean(self, log):
        log(_("Arrancando de nuevo el servicio Windows Update..."))
        run(["net", "start", "bits"], timeout=120)
        code, _out = run(["net", "start", "wuauserv"], timeout=120)  # «_» es el traductor: no se pisa
        if _service_running("wuauserv"):
            log(_("Servicio Windows Update en marcha otra vez."))
        else:
            log(_("Aviso: no se pudo confirmar que Windows Update arrancó (código {code}). Windows lo inicia solo cuando lo necesita.", code=code))


class WinLogs(Category):
    id = "logs"
    name = "Archivos de registro (logs)"
    desc = r"Registros de Windows en C:\Windows\Logs, incluidos los registros CBS."
    min_age = 24 * 60 * 60

    def roots(self):
        return [os.path.join(SYSROOT, "Logs")]

    def exclude_dirs(self):
        return super().exclude_dirs() + [os.path.join(SYSROOT, r"Logs\MeasuredBoot")]


class MemoryDumps(Category):
    id = "dumps"
    name = "Volcados de memoria y minidumps"
    desc = r"Archivos que Windows guarda cuando hay una pantalla azul (C:\Windows\Minidump, MEMORY.DMP)."

    def roots(self):
        r = [os.path.join(SYSROOT, "Minidump"), os.path.join(SYSROOT, "MEMORY.DMP")]
        r += glob.glob(os.path.join(SYSROOT, "LiveKernelReports", "**", "*.dmp"), recursive=True)
        return [x for x in r if os.path.exists(x)]


class ThumbCache(Category):
    id = "thumbs"
    name = "Caché de miniaturas e iconos"
    desc = "Miniaturas de fotos y videos e IconCache.db. Windows las vuelve a crear. Algunas están en uso por el Explorador y se saltan."

    def roots(self):
        exp = os.path.join(LOCAL, r"Microsoft\Windows\Explorer")
        r = glob.glob(os.path.join(exp, "thumbcache_*.db")) + glob.glob(os.path.join(exp, "iconcache_*.db"))
        r.append(os.path.join(LOCAL, "IconCache.db"))
        return [x for x in r if os.path.isfile(x)]


class ShaderCache(Category):
    id = "shaders"
    name = "Caché de sombreadores DirectX"
    desc = "Caché de gráficos (DirectX, NVIDIA, AMD, Intel). Se vuelve a generar al jugar."

    def roots(self):
        r = [os.path.join(LOCAL, "D3DSCache"),
             os.path.join(LOCAL, r"NVIDIA\DXCache"), os.path.join(LOCAL, r"NVIDIA\GLCache"),
             os.path.join(LOCALLOW, r"NVIDIA\PerDriverVersion\DXCache"),
             os.path.join(LOCAL, r"AMD\DxCache"), os.path.join(LOCAL, r"AMD\DxcCache"),
             os.path.join(LOCAL, r"AMD\GLCache"), os.path.join(LOCAL, r"AMD\VkCache"),
             os.path.join(LOCALLOW, r"Intel\ShaderCache")]
        return [x for x in r if os.path.isdir(x)]


class DeliveryOpt(Category):
    id = "delivery"
    name = "Optimización de entrega"
    desc = "Archivos de actualizaciones que Windows comparte con otras PCs. Se pueden borrar sin problema."
    roots_list = [
        os.path.join(SYSROOT, r"ServiceProfiles\NetworkService\AppData\Local\Microsoft\Windows\DeliveryOptimization\Cache"),
        os.path.join(SYSROOT, r"SoftwareDistribution\DeliveryOptimization"),
    ]

    def roots(self):
        return [x for x in self.roots_list if os.path.isdir(x)]

    def _ask_windows(self, log):
        log(_("Pidiendo a Windows que borre la caché de Optimización de entrega..."))
        powershell("Delete-DeliveryOptimizationCache -Force -ErrorAction SilentlyContinue", timeout=300)

    def clean(self, log, progress, cancelled):
        self._ask_windows(log)
        res = CleanResult()
        # Lo que Windows ya borró cuenta como liberado; el resto lo borramos nosotros
        pending = []
        for it in self.items:
            if os.path.lexists(it.path):
                pending.append(it)
            else:
                res.freed += it.size
                res.deleted.append((it.path, it.size))
        self.items = pending
        sub = Category.clean(self, log, progress, cancelled)
        res.freed += sub.freed
        res.deleted += sub.deleted
        res.skipped += sub.skipped
        return res


class OldWindows(Category):
    id = "oldwin"
    name = "Instalaciones antiguas de Windows"
    desc = r"Windows.old, $Windows.~BT y $Windows.~WS. Si los borras ya no podrás volver a la versión anterior de Windows."
    default = False
    warning = ("Vas a borrar la instalación ANTERIOR de Windows (Windows.old y carpetas de actualización).\n\n"
               "Después ya NO podrás volver a la versión anterior de Windows desde Configuración.\n"
               "Tu Windows actual y tus archivos no se tocan.")
    folders = ["Windows.old", "$Windows.~BT", "$Windows.~WS"]

    def roots(self):
        return [os.path.join(SYSDRIVE, f) for f in self.folders if os.path.isdir(os.path.join(SYSDRIVE, f))]

    def scan(self, seen):
        self.items = []
        self.note = ""
        for r in self.roots():
            if safety.is_reparse(r):
                continue
            size, count = tree_size(r)
            self.items.append(Item(r, size, "tree", r + "   " + _("(carpeta completa: {n} archivos)", n=num(count))))
            seen.add(safety.norm(r))
        self.scanned = True

    def clean(self, log, progress, cancelled):
        res = CleanResult()
        for n, it in enumerate(self.items):
            if cancelled():
                break
            progress(n, len(self.items))
            p = it.path
            if safety.norm(os.path.dirname(p)) != safety.norm(SYSDRIVE) or \
                    os.path.basename(p) not in self.folders or safety.is_reparse(p):
                res.skipped.append((p, _("ruta no permitida")))
                continue
            before = disk_free(SYSDRIVE)
            # v1.0.24: NO se usa «icacls /T»: sigue los enlaces (junctions) y Windows.old los tiene hacia carpetas
            # vivas (Users, ProgramData), así que cambiaría permisos FUERA de la carpeta. Lo protegido se salta.
            log(_("Borrando {p}...", p=p))

            def onerr(func, path, exc):  # noqa: ARG001
                if safety.is_reparse(path):
                    res.skipped.append((path, _("es un enlace, no se toca")))
                    return
                try:
                    os.chmod(path, stat.S_IWRITE)
                    func(path)
                except OSError as e:
                    res.skipped.append((path, _reason(e)))

            shutil.rmtree(p, onexc=onerr)
            freed = max(0, disk_free(SYSDRIVE) - before)
            if not os.path.exists(p):
                res.freed += freed  # lo medido en el disco, no el tamaño escaneado
                res.deleted.append((p, it.size))
                log(_("Borrada la carpeta {p}", p=p))
            else:
                left, _count = tree_size(p)
                res.freed += max(0, it.size - left)
                res.deleted.append((p + " " + _("(parcial)"), max(0, it.size - left)))
                log(_("Borrada en parte: {p} (quedan archivos protegidos). Liberado medido: {freed} bytes", p=p, freed=freed))
        return res


class CrashReports(Category):
    id = "crash"
    name = "Informes de errores y bloqueos"
    desc = "Informes que se guardan cuando un programa se cierra solo (Reporte de errores de Windows y CrashDumps)."

    def roots(self):
        wer = os.path.join(PROGRAMDATA, r"Microsoft\Windows\WER")
        r = [os.path.join(wer, d) for d in ("ReportArchive", "ReportQueue", "Temp")]
        lw = os.path.join(LOCAL, r"Microsoft\Windows\WER")
        r += [os.path.join(lw, d) for d in ("ReportArchive", "ReportQueue", "Temp")]
        r.append(os.path.join(LOCAL, "CrashDumps"))
        return [x for x in r if os.path.isdir(x)]


class ComponentStore(Category):
    id = "dism"
    name = "Limpieza del almacén de componentes (DISM)"
    desc = "Quita versiones viejas de componentes de Windows que ya fueron reemplazadas. Puede tardar de 5 a 30 minutos."
    default = False
    warning = ("Se ejecutará: DISM /Online /Cleanup-Image /StartComponentCleanup\n\n"
               "Es seguro y lo hace el propio Windows, pero puede tardar de 5 a 30 minutos. "
               "No apagues la PC mientras tanto.")

    def scan(self, seen):
        self.items = [Item("DISM /Online /Cleanup-Image /StartComponentCleanup", 0, "action",
                           _("Acción: DISM /Online /Cleanup-Image /StartComponentCleanup (el tamaño se mide al terminar)"))]
        self.note = _("El tamaño se mide al terminar")
        self.scanned = True

    def clean(self, log, progress, cancelled):
        res = CleanResult()
        progress(0, 1)
        before = disk_free(SYSDRIVE)
        log(_("Ejecutando DISM (puede tardar varios minutos, no cierres el programa)..."))
        exe = os.path.join(SYSROOT, r"System32\Dism.exe")
        code, out = run([exe, "/Online", "/Cleanup-Image", "/StartComponentCleanup"], timeout=3 * 3600)
        freed = max(0, disk_free(SYSDRIVE) - before)
        if code == 0:
            res.freed = freed
            res.deleted.append(("DISM StartComponentCleanup", freed))
            log(_("DISM terminó bien."))
        else:
            res.skipped.append(("DISM StartComponentCleanup", _("DISM devolvió el código {code}", code=code)))
            log(_("DISM terminó con código {code}: {out}", code=code, out=out[-300:]))
        return res


# ============================================================== v1.0.13: limpieza profunda de programas
# Cada categoría borra SOLO carpetas de caché/temporales conocidas. Nunca juegos, partidas guardadas,
# mensajes, cuentas, contraseñas, grabaciones ni música descargada para escuchar sin conexión.

def _existing(paths):
    return [x for x in paths if x and os.path.isdir(x)]


def _chromium_cache(base):
    """Subcarpetas de caché de una app hecha con Chromium/Electron (nunca Local Storage ni cookies)."""
    return [os.path.join(base, d) for d in ("Cache", "Code Cache", "GPUCache", "DawnCache", "DawnGraphiteCache",
                                            "DawnWebGPUCache", "GrShaderCache", "GraphiteDawnCache", "ShaderCache",
                                            r"Service Worker\CacheStorage", r"Service Worker\ScriptCache")]


class _AppCache(Category):
    """Caché de un programa: solo rutas de caché; avisa si el programa está abierto."""
    exes = {}

    def scan(self, seen):
        super().scan(seen)
        run_now = _running(self.exes)
        if run_now and self.items:
            self.note = _("Abiertos: {apps}. Ciérralos para limpiar más.", apps=", ".join(run_now))


def _steam_dir():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            return os.path.normpath(winreg.QueryValueEx(k, "SteamPath")[0])
    except OSError:
        pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
        d = os.path.join(pf86, "Steam")
        return d if os.path.isdir(d) else ""


class SteamCache(_AppCache):
    id = "steam"
    name = "Caché de Steam"
    desc = "Caché web y temporales del cliente de Steam, registros y volcados de errores. Nunca toca los juegos instalados ni las partidas guardadas."
    exes = {"steam.exe": "Steam", "steamwebhelper.exe": "Steam"}

    def roots(self):
        st = _steam_dir()
        r = []
        if st:
            # Nunca steamapps (juegos) ni userdata (partidas y ajustes)
            r += [os.path.join(st, r"appcache\httpcache"), os.path.join(st, "logs"), os.path.join(st, "dumps")]
        hc = os.path.join(LOCAL, r"Steam\htmlcache")
        r += _chromium_cache(hc) + _chromium_cache(os.path.join(hc, "Default"))
        return _existing(r)


class DiscordCache(_AppCache):
    id = "discord"
    name = "Caché de Discord"
    desc = "Imágenes, archivos temporales y datos en caché de Discord. Nunca toca los mensajes ni la cuenta (no se cierra la sesión)."
    exes = {"discord.exe": "Discord", "discordptb.exe": "Discord PTB", "discordcanary.exe": "Discord Canary"}

    def roots(self):
        r = []
        for app in ("discord", "discordptb", "discordcanary"):
            r += _chromium_cache(os.path.join(ROAMING, app))
        return _existing(r)


class SpotifyCache(_AppCache):
    id = "spotify"
    name = "Caché de Spotify"
    desc = "Música y datos temporales que Spotify guarda al reproducir. Nunca toca la música descargada para escuchar sin conexión ni la cuenta."
    exes = {"spotify.exe": "Spotify"}

    def roots(self):
        bases = [os.path.join(LOCAL, "Spotify")]
        bases += glob.glob(os.path.join(LOCAL, "Packages", "SpotifyAB.SpotifyMusic_*", "LocalCache", "Spotify"))
        r = []
        for b in bases:
            # "Data" es la caché de reproducción; las descargas sin conexión van en "Storage" y no se tocan
            r.append(os.path.join(b, "Data"))
            r += _chromium_cache(os.path.join(b, "Browser"))
            r += _chromium_cache(os.path.join(b, "Default"))
        return _existing(r)


class ZoomCache(_AppCache):
    id = "zoom"
    name = "Caché de Zoom"
    desc = "Archivos temporales y registros de Zoom. Nunca toca las grabaciones guardadas."
    exes = {"zoom.exe": "Zoom"}

    def roots(self):
        z = os.path.join(ROAMING, "Zoom")
        r = [os.path.join(z, "logs"), os.path.join(z, "Temp"), os.path.join(z, r"data\WebviewCache"),
             os.path.join(z, r"data\WebviewCacheX86"), os.path.join(z, r"data\WebviewCacheX64")]
        return _existing(r)


class TeamsCache(_AppCache):
    id = "teams"
    name = "Caché de Microsoft Teams"
    desc = "Archivos temporales y datos en caché de Teams (clásico y nuevo). Nunca toca los archivos ni los chats."
    exes = {"teams.exe": "Teams", "ms-teams.exe": "Teams"}

    def roots(self):
        old = os.path.join(ROAMING, r"Microsoft\Teams")
        r = _chromium_cache(old) + [os.path.join(old, "tmp")]
        for pkg in glob.glob(os.path.join(LOCAL, "Packages", "MSTeams_*")):
            web = os.path.join(pkg, r"LocalCache\Microsoft\MSTeams\EBWebView")
            r += _chromium_cache(web) + _chromium_cache(os.path.join(web, "Default"))
        return _existing(r)


class Hibernation(Category):
    id = "hiberfil"
    name = "Archivo de hibernación"
    desc = r"C:\hiberfil.sys: el archivo que Windows usa para hibernar. Al borrarlo se DESACTIVA la hibernación."
    default = False
    warning = ("Vas a borrar el archivo de hibernación (hiberfil.sys).\n\nPara eso se DESACTIVA la hibernación de "
               "Windows: el equipo ya no podrá hibernar (y el «Inicio rápido» también se apaga). Puedes volver a "
               "activarla con el comando «powercfg /hibernate on».")
    path = os.path.join(SYSDRIVE, "hiberfil.sys")

    def roots(self):
        return [self.path]

    def scan(self, seen):
        self.items = []
        self.note = ""
        size = 0
        try:
            for e in os.scandir(SYSDRIVE):
                if e.name.lower() == "hiberfil.sys":
                    size = e.stat(follow_symlinks=False).st_size
                    self.items.append(Item(e.path, size, "file", e.path + "   " + _("(se desactiva la hibernación)")))
                    break
        except OSError:
            pass
        self.scanned = True

    def clean(self, log, progress, cancelled):
        res = CleanResult()
        if not self.items:
            return res
        progress(0, 1)
        log(_("Desactivando la hibernación (powercfg /hibernate off)..."))
        exe = os.path.join(SYSROOT, r"System32\powercfg.exe")
        code, out = run([exe, "/hibernate", "off"], timeout=120)
        gone = not any(e.name.lower() == "hiberfil.sys" for e in os.scandir(SYSDRIVE))
        it = self.items[0]
        if gone:
            res.freed = it.size
            res.deleted.append((it.path, it.size))
            log(_("Hibernación desactivada y archivo borrado: {p}", p=it.path))
        else:
            res.skipped.append((it.path, _("Windows no quitó el archivo (código {code})", code=code)))
            log(_("No se pudo desactivar la hibernación (código {code}).", code=code))
        return res


class StoreCache(Category):
    id = "storecache"
    name = "Caché de la Tienda de Windows"
    desc = "Caché de la Microsoft Store (lo mismo que hace WSReset). Nunca toca las apps instaladas."

    def roots(self):
        r = []
        for pkg in glob.glob(os.path.join(LOCAL, "Packages", "Microsoft.WindowsStore_*")):
            r += [os.path.join(pkg, "LocalCache"), os.path.join(pkg, r"AC\INetCache"), os.path.join(pkg, "TempState")]
        return _existing(r)


class OneDriveCache(Category):
    id = "onedrive"
    name = "Caché de OneDrive"
    desc = "Registros y archivos temporales de la app de OneDrive. Nunca toca tus archivos (siguen en la nube y en tu carpeta OneDrive)."

    def roots(self):
        od = os.path.join(LOCAL, r"Microsoft\OneDrive")
        r = [os.path.join(od, "logs"), os.path.join(od, r"setup\logs")]
        r += _chromium_cache(os.path.join(od, r"EBWebView\Default"))
        return _existing(r)


class InternetTemp(Category):
    id = "inetcache"
    name = "Archivos temporales de internet"
    desc = r"Caché de internet de Windows (INetCache). Nunca toca contraseñas, cookies ni favoritos."

    def roots(self):
        return _existing([os.path.join(LOCAL, r"Microsoft\Windows\INetCache")])


class OfficeCache(Category):
    id = "office"
    name = "Caché de Office"
    desc = "Caché de complementos, servicios web y registros de Microsoft Office. Nunca toca tus documentos (por seguridad tampoco la caché de documentos en la nube con cambios sin subir)."

    def _webviews(self):
        off = os.path.join(LOCAL, r"Microsoft\Office")
        return glob.glob(os.path.join(off, "1*.0", "Wef", "webview2"))

    def roots(self):
        off = os.path.join(LOCAL, r"Microsoft\Office")
        r = []
        for ver in glob.glob(os.path.join(off, "1*.0")):
            # Wef: todo menos "webview2", que guarda la sesión de los complementos (Login Data, cookies)
            wef = os.path.join(ver, "Wef")
            if os.path.isdir(wef):
                r += [e.path for e in os.scandir(wef) if e.name.lower() != "webview2"]
            r += [os.path.join(ver, "WebServiceCache"), os.path.join(ver, "Floodgate")]
        # De los perfiles web de los complementos, solo sus carpetas de caché
        for wv in self._webviews():
            for prof in glob.glob(os.path.join(wv, "*", "*", "EBWebView")):
                r += _chromium_cache(prof) + _chromium_cache(os.path.join(prof, "Default"))
        r += [os.path.join(off, "OTele"), os.path.join(off, "SolutionPackages")]
        r.append(os.path.join(LOCAL, r"Microsoft\Windows\INetCache\Content.MSO"))
        return [x for x in r if x and os.path.exists(x)]


def all_categories():
    return [WinTemp(), AppTemp(), InternetTemp(), Prefetch(), RecycleBin(), BrowserCache(), BrowserCookies(),
            SteamCache(), DiscordCache(), SpotifyCache(), ZoomCache(), TeamsCache(), OfficeCache(), OneDriveCache(),
            StoreCache(), WindowsUpdate(), WinLogs(), MemoryDumps(), ThumbCache(), ShaderCache(), DeliveryOpt(),
            Hibernation(), OldWindows(), CrashReports(), ComponentStore()]
