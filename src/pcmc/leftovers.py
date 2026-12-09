"""RESIDUOS tras desinstalar (estilo Revo Uninstaller): carpetas, archivos, accesos directos y claves del registro huérfanos.

Reglas de seguridad:
- Solo se marca algo si su nombre coincide CLARAMENTE con el nombre de la app o del editor.
- Nunca carpetas genéricas o compartidas (Microsoft, Windows, Common Files, Google, NVIDIA...).
- Nunca una carpeta que use otro programa que sigue instalado (por nombre, editor o ubicación).
- Nunca se sigue un enlace/junction.
- Lo borrado se envía a la Papelera de reciclaje (se puede recuperar).
- v1.0.57: también claves huérfanas del registro, solo dentro de Software y de la entrada de desinstalación de esa
  misma app, con las mismas reglas de nombre y otras más estrictas (ver leftovers_registry.py). El registro no tiene
  Papelera: antes de borrar cada clave se guarda un respaldo .reg, y también cuenta el punto de restauración.
"""
import os
import re
import time
from dataclasses import dataclass

from . import safety
from .i18n import _
from .util import send_to_recycle_bin

# Carpetas que NUNCA son residuo, aunque el nombre coincida (compartidas por muchos programas)
GENERIC = {
    "microsoft", "windows", "windowsapps", "common files", "archivos comunes", "microsoft shared",
    "microsoft.net", "dotnet", "internet explorer", "windows defender", "windows mail", "windows media player",
    "windows nt", "windows photo viewer", "windows portable devices", "windows security", "windowspowershell",
    "modifiableswindowsapps", "reference assemblies", "msbuild", "package cache", "packages", "installer",
    "google", "nvidia", "nvidia corporation", "amd", "ati technologies", "intel", "intel corporation", "realtek",
    "adobe", "apple", "apple computer", "mozilla", "oracle", "java", "valve", "steam", "epic games",
    "electronic arts", "ea games", "ubisoft", "programs", "temp", "tmp", "cache", "caches", "crashdumps",
    "comms", "connecteddevicesplatform", "d3dscache", "fontcache", "history", "logs", "virtualstore",
    "publishers", "users", "public", "default", "desktop", "documents", "downloads", "music", "pictures",
    "videos", "favorites", "links", "saved games", "searches", "contacts", "onedrive", "start menu",
    "startup", "templates", "application data", "local settings", "my documents", "regid.1991-06.com.microsoft",
    "ssh", "git", "python", "node", "npm", "nuget", "pip", "packagemanagement", "squirreltemp", "updates",
    "update", "uninstall information", "windows kits", "windows sidebar", "microsoft sdks", "iis", "iis express",
    "vs", "visual studio", "msi", "setup", "installshield", "installshield installation information",
    "downloaded installations", "sun", "llc", "inc", "software", "systems", "games", "tools", "app", "apps",
    "data", "local", "roaming", "locallow", "shared", "common", "corporation", "company", "user data",
}
# Palabras que se quitan al comparar nombres (versiones, sufijos de empresa, etc.)
_NOISE = {"version", "x64", "x86", "64-bit", "32-bit", "64bit", "32bit", "inc", "inc.", "llc", "ltd", "ltd.",
          "gmbh", "corp", "corp.", "corporation", "co", "co.", "s.a.", "sa", "s.l.", "srl", "limited", "bv",
          "b.v.", "the", "ag", "plc", "pty", "(x64)", "(x86)", "(64-bit)", "(32-bit)", "edition", "ver"}


def norm(name: str) -> str:
    """Nombre en minúsculas, sin versiones, sin sufijos de empresa ni símbolos."""
    s = (name or "").lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[\u00ae\u2122\u00a9]", " ", s)  # ® ™ ©
    words = re.split(r"[\s_\-\.,]+", s)
    keep = []
    for w in words:
        w = w.strip()
        if not w or w in _NOISE:
            continue
        if re.fullmatch(r"v?\d+([\.\d]*)?[a-z]?", w):  # 1.2.3, v5, 2024
            continue
        keep.append(w)
    return " ".join(keep).strip()



# Palabras comunes que por sí solas no identifican a ningún programa
COMMON_WORDS = {
    "internet", "visual", "game", "games", "studio", "update", "updater", "driver", "drivers", "audio", "video",
    "media", "player", "mobile", "cloud", "office", "system", "security", "manager", "launcher", "client",
    "service", "services", "runtime", "tools", "tool", "helper", "plugin", "plugins", "online", "desktop",
    "control", "center", "centre", "assistant", "browser", "download", "downloads", "remote", "connect",
    "share", "sync", "backup", "free", "pro", "professional", "home", "smart", "power", "web", "network",
    "graphics", "sound", "display", "device", "devices", "support", "settings", "config", "server", "viewer",
    "editor", "reader", "converter", "recorder", "creator", "maker", "monitor", "utility", "utilities", "suite",
    "package", "framework", "library", "redistributable", "microsoft", "windows", "google", "apple", "adobe",
    "nvidia", "intel", "amd", "realtek", "sdk", "kit", "camera", "chat", "music", "photo", "photos", "files",
    "file", "disk", "data", "local", "user", "users", "common", "shared", "program", "programs", "application",
}


def name_matches(folder_name: str, target: str) -> bool:
    """¿El nombre de la carpeta coincide CLARAMENTE con el nombre buscado?
    - Igual tras normalizar (sin versiones ni sufijos), o
    - uno EMPIEZA con el otro como palabras completas (p. ej. "Ollama" ↔ "Ollama version 0.40",
      "Zebrafoo" ↔ "Zebrafoo Data"), siempre que la parte común sea específica: al menos 4 letras,
      no genérica y no una palabra común suelta como "Internet" o "Visual".
    Ante la duda, NO coincide."""
    f, t = norm(folder_name), norm(target)
    if not f or not t or f in GENERIC:
        return False
    if f == t or f.replace(" ", "") == t.replace(" ", ""):
        return len(f.replace(" ", "")) >= 3 and f not in COMMON_WORDS
    fw, tw = f.split(), t.split()
    if len(fw) < len(tw) and tw[:len(fw)] == fw:
        # La carpeta es solo el comienzo del nombre ("Samsung" de "Samsung USB Driver"): suele ser la carpeta
        # compartida de una marca. Solo vale si tiene 2 palabras o más ("Raspberry Pi").
        if len(fw) < 2:
            return False
        common = fw
    elif len(tw) < len(fw) and fw[:len(tw)] == tw:
        common = tw  # la carpeta empieza con el nombre completo de la app ("Notion Updater")
    else:
        return False
    text = " ".join(common)
    if len(text.replace(" ", "")) < 4 or text in GENERIC:
        return False
    if len(common) == 1 and (common[0] in COMMON_WORDS or len(common[0]) < 5):
        return False
    return True


@dataclass
class Leftover:
    path: str
    size: int
    kind: str  # "carpeta" | "archivo" | "acceso directo" | "clave del registro"
    reason: str
    # v1.0.57: solo para las claves del registro (hive = HKEY_CURRENT_USER o HKEY_LOCAL_MACHINE; 0 = no es del registro)
    hive: int = 0
    subkey: str = ""
    view: int = 0
    backup: str = ""  # archivo .reg de respaldo, una vez borrada la clave

    @property
    def is_registry(self):
        return bool(self.hive)


def _bases():
    home = os.path.expanduser("~")
    docs = safety._known_folder("FOLDERID_Documents") or os.path.join(home, "Documents")
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    return {
        "program_files": [pf, pf86],
        "appdata": [os.environ.get("APPDATA", os.path.join(home, r"AppData\Roaming"))],
        "localappdata": [os.environ.get("LOCALAPPDATA", os.path.join(home, r"AppData\Local")),
                         os.path.join(os.environ.get("LOCALAPPDATA", os.path.join(home, r"AppData\Local")),
                                      "Programs")],
        "programdata": [os.environ.get("ProgramData", r"C:\ProgramData")],
        "documents": [docs],
    }


def _shortcut_dirs():
    home = os.path.expanduser("~")
    desk = safety._known_folder("FOLDERID_Desktop") or os.path.join(home, "Desktop")
    public = os.environ.get("PUBLIC", r"C:\Users\Public")
    return {
        "desktop": [desk, os.path.join(public, "Desktop")],
        "start_menu": [os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs"),
                       os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"),
                                    r"Microsoft\Windows\Start Menu\Programs")],
    }


def tree_size(path):
    if os.path.isfile(path):
        try:
            return os.path.getsize(path)
        except OSError:
            return 0
    total = 0
    stack = [path]
    while stack:
        d = stack.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    try:
                        if safety.is_reparse(e):
                            continue
                        if e.is_dir(follow_symlinks=False):
                            stack.append(e.path)
                        else:
                            total += e.stat(follow_symlinks=False).st_size
                    except OSError:
                        continue
        except OSError:
            continue
    return total


def _lnk_target(path):
    try:
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()
        sh = win32com.client.Dispatch("WScript.Shell")
        return sh.CreateShortcut(path).TargetPath or ""
    except Exception:
        return ""


class Scanner:
    """Busca residuos de una app. `installed` = apps que siguen instaladas (para no tocar lo suyo)."""

    def __init__(self, app_name, publisher="", install_location="", installed=(), bases=None, shortcut_dirs=None,
                 extra=(), registro=None, elevated=None):
        """registro: None = el registro real de Windows; False = no buscar en el registro; u otro objeto con la forma
        de leftovers_registry.RegistroWin (las pruebas). elevated: si el programa corre como administrador."""
        self.extra = list(extra)  # [(ruta, motivo)] residuos exactos ya conocidos (p. ej. datos de una app de la Tienda)
        self.app_name = app_name
        self.publisher = publisher or ""
        self.install_location = install_location or ""
        self.bases = bases or _bases()
        self.shortcut_dirs = shortcut_dirs or _shortcut_dirs()
        self.installed = [a for a in installed if norm(a.name) != norm(app_name)]
        # Nombres y ubicaciones de lo que SIGUE instalado
        self._inst_names = [a.name for a in self.installed]
        self._inst_pubs = [a.publisher for a in self.installed if a.publisher]
        self._inst_locs = [a.location for a in self.installed if a.location and len(a.location) > 3]
        pub = norm(self.publisher)
        # El editor solo sirve para buscar si no es genérico y ningún otro programa instalado es del mismo editor
        self.publisher_ok = bool(pub) and pub not in GENERIC and len(pub.replace(" ", "")) >= 4 and \
            not any(norm(p) == pub for p in self._inst_pubs)
        self._registry = None
        if registro is not False:
            from .leftovers_registry import RegistryScanner
            self._registry = RegistryScanner(self, registro, elevated)

    # --- ¿esta carpeta pertenece a otro programa que sigue instalado?
    def _used_by_other(self, path):
        base = os.path.basename(path)
        for loc in self._inst_locs:
            if safety.is_within(loc, path) or safety.is_within(path, loc):
                return True
        for n in self._inst_names:
            if name_matches(base, n):
                return True
        return False

    def _matches(self, base_name):
        if name_matches(base_name, self.app_name):
            return _("coincide con el nombre de la app")
        if self.publisher_ok and name_matches(base_name, self.publisher):
            return _("coincide con el editor")
        return None

    def _check(self, path, kind_folder=True):
        name = os.path.basename(path.rstrip("\\"))
        if norm(name) in GENERIC or safety.is_reparse(path):
            return None
        if safety.is_system(path) and not any(safety.is_within(path, b) for b in
                                              self.bases["program_files"] + self.bases["programdata"]):
            return None
        reason = self._matches(name)
        if not reason or self._used_by_other(path):
            return None
        return reason

    def scan(self, progress=None):
        found = []
        seen = set()

        def add(path, kind, reason):
            key = safety.norm(path)
            if key in seen:
                return
            # Nunca dentro de algo ya encontrado (evita duplicar)
            if any(safety.is_within(path, s) for s in seen):
                return
            seen.add(key)
            found.append(Leftover(path, tree_size(path), kind, reason))

        groups = ["program_files", "appdata", "localappdata", "programdata", "documents"]
        for g in groups:
            for base in self.bases.get(g, []):
                if not base or not os.path.isdir(base):
                    continue
                if progress:
                    progress(base)
                try:
                    entries = list(os.scandir(base))
                except OSError:
                    continue
                for e in entries:
                    try:
                        is_dir = e.is_dir(follow_symlinks=False)
                    except OSError:
                        continue
                    if g == "documents" and not is_dir:
                        continue  # en Documentos solo carpetas con el nombre de la app
                    reason = self._check(e.path)
                    if reason:
                        add(e.path, _("carpeta") if is_dir else _("archivo"), reason)
                        continue
                    # Carpeta del editor compartida: buscar dentro la carpeta de la app (2.º nivel)
                    if is_dir and g != "documents" and self.publisher and norm(e.name) == norm(self.publisher) \
                            and norm(e.name) not in GENERIC and not safety.is_reparse(e):
                        try:
                            for sub in os.scandir(e.path):
                                if sub.is_dir(follow_symlinks=False) and name_matches(sub.name, self.app_name) \
                                        and not self._used_by_other(sub.path) and not safety.is_reparse(sub):
                                    add(sub.path, _("carpeta"), _("coincide con el nombre de la app"))
                        except OSError:
                            pass
        # Ubicación de instalación que dejó el desinstalador
        loc = self.install_location.strip().strip('"')
        if loc and os.path.isdir(loc) and len(loc) > 3 and not safety.is_reparse(loc):
            name = os.path.basename(loc.rstrip("\\"))
            if norm(name) not in GENERIC and not self._used_by_other(loc) and \
                    (name_matches(name, self.app_name) or
                     (self.publisher_ok and name_matches(name, self.publisher))) and \
                    any(safety.is_within(loc, b) for bs in self.bases.values() for b in bs if b) and \
                    not any(safety.norm(loc) == safety.norm(b) for bs in self.bases.values() for b in bs if b):
                add(loc, _("carpeta"), _("carpeta de instalación del programa"))
        for p, reason in self.extra:
            if p and os.path.isdir(p) and not safety.is_reparse(p) and not self._used_by_other(p):
                add(p, _("carpeta"), reason)
        self._scan_shortcuts(add)
        self._scan_registry(found)
        found.sort(key=lambda x: (x.is_registry, -x.size))  # primero carpetas y archivos, al final las claves
        return found

    def _scan_registry(self, found):
        """Claves huérfanas del registro (v1.0.57). Un fallo aquí nunca impide devolver lo demás."""
        if self._registry is None:
            return
        from .leftovers_registry import full_path
        keys = []

        def add_key(hive, sub, view, reason):
            path = full_path(hive, sub)
            low = path.lower()
            if any(low == k or low.startswith(k + "\\") for k in keys):
                return  # ya está esa clave o una que la contiene
            keys.append(low)
            found.append(Leftover(path, 0, _("clave del registro"), reason, hive, sub, view))
        try:
            self._registry.scan(add_key)
        except Exception:  # noqa: BLE001
            pass

    def _shortcut_orphan(self, lnk):
        target = _lnk_target(lnk)
        name = os.path.splitext(os.path.basename(lnk))[0]
        if target and os.path.exists(target):
            return False  # apunta a algo que todavía existe
        if target:
            tname = os.path.splitext(os.path.basename(target))[0]
            loc = self.install_location
            return name_matches(name, self.app_name) or name_matches(tname, self.app_name) or \
                bool(loc and safety.is_within(target, loc))
        return name_matches(name, self.app_name)

    def _scan_shortcuts(self, add):
        for d in self.shortcut_dirs.get("desktop", []):
            if not os.path.isdir(d):
                continue
            for f in os.listdir(d):
                p = os.path.join(d, f)
                if f.lower().endswith(".lnk") and os.path.isfile(p) and self._shortcut_orphan(p):
                    add(p, _("acceso directo"), _("acceso directo huérfano"))
        for root in self.shortcut_dirs.get("start_menu", []):
            if not os.path.isdir(root):
                continue
            for dp, dn, fn in os.walk(root):
                # Carpeta del menú Inicio con el nombre de la app: solo si está vacía o tiene solo accesos huérfanos
                if safety.norm(dp) != safety.norm(root) and name_matches(os.path.basename(dp), self.app_name) \
                        and not self._used_by_other(dp):
                    files = [os.path.join(x, y) for x, _d, ys in os.walk(dp) for y in ys]
                    lnks_ok = all(y.lower().endswith((".lnk", ".url", ".ini")) for y in files)
                    orphans = all(self._shortcut_orphan(y) for y in files if y.lower().endswith(".lnk"))
                    if lnks_ok and orphans:
                        add(dp, _("carpeta"), _("carpeta del menú Inicio sin programa"))
                        dn[:] = []
                        continue
                for f in fn:
                    p = os.path.join(dp, f)
                    if f.lower().endswith(".lnk") and self._shortcut_orphan(p):
                        add(p, _("acceso directo"), _("acceso directo huérfano"))


def safe_to_delete(item: Leftover, scanner: Scanner) -> bool:
    """Revisión final justo antes de borrar."""
    if item.is_registry:
        return scanner._registry is not None and scanner._registry.safe_to_delete(item)
    p = item.path
    if not os.path.lexists(p) or safety.is_reparse(p):
        return False
    name = os.path.basename(p.rstrip("\\"))
    if norm(name) in GENERIC:
        return False
    allowed_roots = [b for bs in scanner.bases.values() for b in bs if b] + \
        [b for bs in scanner.shortcut_dirs.values() for b in bs if b]
    inside = [b for b in allowed_roots if safety.is_within(p, b)]
    if not inside:
        return False
    if any(safety.norm(p) == safety.norm(b) for b in allowed_roots):
        return False  # nunca una carpeta base entera
    if scanner._used_by_other(p):
        return False
    # Escritorio: solo accesos directos (.lnk). Documentos: solo carpetas con el nombre de la app.
    if any(safety.is_within(p, d) for d in scanner.shortcut_dirs.get("desktop", []) if d) \
            and not p.lower().endswith(".lnk"):
        return False
    if any(safety.is_within(p, d) for d in scanner.shortcut_dirs.get("start_menu", []) if d) \
            and not (p.lower().endswith(".lnk") or os.path.isdir(p)):
        return False
    if any(safety.is_within(p, d) for d in scanner.bases.get("documents", []) if d) and not os.path.isdir(p):
        return False
    return True


def delete(item: Leftover, scanner: Scanner):
    """Envía el residuo a la Papelera de reciclaje. Devuelve (ok, motivo).
    v1.0.57: una clave del registro no va a la Papelera: se guarda su respaldo .reg y se borra (motivo = la ruta del
    respaldo)."""
    if item.is_registry:
        if scanner._registry is None:
            return False, _("no pasó la revisión de seguridad")
        return scanner._registry.delete(item)
    if not safe_to_delete(item, scanner):
        return False, _("no pasó la revisión de seguridad")
    return send_to_recycle_bin(item.path)


def wait_while(still_true, seconds, poll=2, clock=time.monotonic, sleep=time.sleep):
    """Consulta still_true() cada `poll` segundos durante como mucho `seconds`.
    Devuelve True si dejó de ser verdadero (el programa salió del registro) y False si se agotó el tiempo."""
    end = clock() + seconds
    while True:
        if not still_true():
            return True
        if clock() >= end:
            return False
        sleep(poll)


def wait_for_uninstaller(proc, still_installed=None, timeout=4 * 3600, poll=0.25, grace=180, grace_poll=2):
    """Espera a que termine el desinstalador y TODOS los procesos que lance (muchos se copian a Temp y
    se relanzan). Después, si la app sigue registrada, sigue consultando el registro hasta `grace` segundos
    (v1.0.22: 3 minutos; algunos desinstaladores quitan la entrada en un proceso aparte, con retraso)."""
    try:
        import psutil
    except Exception:
        psutil = None
    tracked = {}
    start = time.time()
    if psutil:
        try:
            tracked[proc.pid] = psutil.Process(proc.pid)
        except psutil.Error:
            pass
    while time.time() - start < timeout:
        if psutil:
            for p in list(tracked.values()):
                try:
                    for ch in p.children(recursive=True):
                        tracked.setdefault(ch.pid, ch)
                except psutil.Error:
                    pass
            for pid, p in list(tracked.items()):
                if not _alive(p):
                    tracked.pop(pid, None)
        if proc.poll() is not None and not tracked:
            break
        time.sleep(poll)
    if still_installed is None:
        return
    wait_while(still_installed, grace, poll=grace_poll)


def _alive(p):
    try:
        import psutil
        return p.is_running() and p.status() != psutil.STATUS_ZOMBIE
    except Exception:
        return False

