"""DESINSTALACIÓN ROBUSTA para «Apps» (v1.0.22).

- Decisiones (cuántos reintentos, cuándo se ofrece «Forzar», qué botones tiene el diálogo): funciones puras,
  probadas con mocks en tests/test_desinstalacion.py.
- Antes de abrir el desinstalador: se comprueba que su .exe exista y se buscan procesos del programa abiertos
  (por su carpeta de instalación y por su desinstalador). Si el usuario acepta, se cierran amablemente y, si no
  se cierran, a la fuerza.
- «Forzar desinstalación» (solo si el normal falló 2 veces): borra SOLO la clave exacta de ese programa en el
  registro (la que leyó list_apps), su carpeta de instalación (a la Papelera) y sus accesos directos que apuntan
  a esa carpeta. Solo si la carpeta pasa el chequeo de seguridad de safety.py. Nunca toca otra cosa.
"""
import ntpath
import os
import re

from . import leftovers, safety, util

UNINSTALL = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"  # igual que apps.UNINSTALL
MAX_ATTEMPTS = 3            # intentos en total con el desinstalador normal (por programa)
FORCE_AFTER_FAILS = 2       # «Forzar» solo se ofrece tras tantos fallos del desinstalador normal
REGISTRY_WAIT_SECONDS = 180  # cuánto se espera a que el programa salga del registro tras el desinstalador
FRIENDLY_CLOSE_SECONDS = 5   # cuánto espera el cierre amable antes de cerrar a la fuerza


# ------------------------------------------------------------------ decisiones (puras)
def can_retry(attempts: int) -> bool:
    """¿Se puede volver a lanzar el desinstalador? `attempts` = intentos ya hechos."""
    return attempts < MAX_ATTEMPTS


def can_force(failures: int, forceable: bool) -> bool:
    """¿Se ofrece «Forzar desinstalación»? Solo tras 2 fallos y solo si la ubicación es segura."""
    return failures >= FORCE_AFTER_FAILS and bool(forceable)


def dialog_options(attempts: int, failures: int, forceable: bool) -> list:
    """Botones del diálogo de fallo, en orden: «retry», «force» (si aplica) y siempre «cancel»."""
    out = []
    if can_retry(attempts):
        out.append("retry")
    if can_force(failures, forceable):
        out.append("force")
    out.append("cancel")
    return out


def uninstaller_exe(cmd: str) -> str:
    """Ruta del .exe del desinstalador: lo que se comprueba antes de lanzarlo.
    Devuelve «» cuando no hay un archivo concreto que comprobar: MSI (msiexec /X ...), comandos del sistema
    (cmd /c ..., MsiExec.exe sin carpeta) o cualquier cosa que no sea un .exe con su ruta."""
    cmd = (cmd or "").strip()
    if not cmd or re.search(r"msiexec(\.exe)?\s+/[IX]", cmd, re.I):
        return ""
    if cmd.startswith('"'):
        end = cmd.find('"', 1)
        path = cmd[1:end] if end > 0 else cmd[1:]
    else:
        m = re.match(r"(.+?\.exe)(\s|$)", cmd, re.I)
        if not m:
            return ""  # p. ej. «cmd /c ...»: no es un .exe concreto
        path = m.group(1)
    path = os.path.expandvars(path.strip())
    if not ntpath.dirname(path):  # nombre suelto (cmd.exe, MsiExec.exe): Windows lo busca en el PATH
        return ""
    return path


def app_location(app) -> str:
    return (app.location or "").strip().strip('"')


def name_blocked(loc: str) -> bool:
    """La última carpeta tiene un nombre genérico o compartido (Microsoft, Common Files, Local...)."""
    base = ntpath.basename((loc or "").rstrip("\\/"))
    return bool(base) and leftovers.norm(base) in leftovers.GENERIC


def location_ok(loc: str) -> bool:
    """Chequeo de seguridad de la carpeta de instalación para poder forzar (safety + nombre genérico)."""
    return bool(loc) and not name_blocked(loc) and safety.forceable_location(loc)


def force_allowed(app) -> bool:
    """¿Se ofrece «Forzar»? Sin carpeta de instalación solo se quitaría la entrada del registro; con carpeta,
    la carpeta tiene que pasar el chequeo y no puede ser un enlace/junction."""
    loc = app_location(app)
    if not loc:
        return True
    if os.path.lexists(loc) and safety.is_reparse(loc):
        return False
    return location_ok(loc)


# ------------------------------------------------------------------ procesos del programa
def running_processes(app, uninst_exe: str = "") -> list:
    """Procesos abiertos del programa: los que corren desde su carpeta de instalación o desde la carpeta de su
    desinstalador, y los que tienen el mismo nombre que el desinstalador (si su ruta coincide o no se puede leer).
    Necesita psutil; sin psutil devuelve lista vacía."""
    try:
        import psutil
    except ImportError:
        return []
    folders = []
    loc = app_location(app)
    if loc and os.path.isdir(loc):
        folders.append(loc)
    udir = os.path.dirname(uninst_exe) if uninst_exe else ""
    if udir and os.path.isdir(udir) and location_ok(udir):
        folders.append(udir)
    uname = os.path.basename(uninst_exe).lower() if uninst_exe else ""
    me = os.getpid()
    found = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            if p.info["pid"] == me:
                continue
            try:
                exe = p.exe() or ""
            except psutil.Error:
                exe = ""
            inside = bool(exe) and any(safety.is_within(exe, d) for d in folders)
            same_name = bool(uname) and (p.info["name"] or "").lower() == uname and \
                (not exe or safety.norm(exe) == safety.norm(uninst_exe))
            if inside or same_name:
                found.append(p)
        except psutil.Error:
            continue
    return found


def close_processes(procs, friendly_seconds=FRIENDLY_CLOSE_SECONDS) -> list:
    """Cierre amable (como el botón X: taskkill sin /F) y, si siguen abiertos, a la fuerza.
    Devuelve los procesos que no se pudieron cerrar."""
    import psutil
    for p in procs:
        util.run(["taskkill", "/PID", str(p.pid)], timeout=10)
    _gone, alive = psutil.wait_procs(procs, timeout=friendly_seconds)
    for p in alive:
        try:
            p.kill()
        except psutil.Error:
            pass
    _gone, still = psutil.wait_procs(alive, timeout=5)
    return still


# ------------------------------------------------------------------ forzar
def _q(winreg, k, name):
    try:
        return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


def _delete_tree(winreg, hive, path, view, depth=0):
    """Borra una clave y sus subclaves (las entradas de Uninstall casi nunca tienen subclaves)."""
    if depth > 8:
        raise OSError("demasiadas subclaves")
    subs = []
    with winreg.OpenKey(hive, path, 0, winreg.KEY_READ | view) as k:
        i = 0
        while True:
            try:
                subs.append(winreg.EnumKey(k, i))
            except OSError:
                break
            i += 1
    for s in subs:
        _delete_tree(winreg, hive, path + "\\" + s, view, depth + 1)
    winreg.DeleteKeyEx(hive, path, view, 0)


def _shortcut_roots():
    return [d for dirs in leftovers._shortcut_dirs().values() for d in dirs if d]


def force_remove(app, check_location=None, to_bin=None, shortcut_dirs=None, lnk_target=None) -> dict:
    """Forzar la desinstalación de `app`. Orden: 1) la clave exacta del registro (hive y vista que la leyeron);
    si eso falla, no se toca nada más. 2) La carpeta de instalación, si pasa el chequeo, a la Papelera.
    3) Los .lnk de Escritorio y menú Inicio que apuntan a esa carpeta, a la Papelera.
    Los parámetros opcionales son para las pruebas. Devuelve un dict con el resultado de cada paso."""
    import winreg
    res = {"key_ok": False, "key_error": "", "folder": None, "folder_error": "", "shortcuts": [],
           "shortcut_errors": 0}
    key = (app.key or "").strip()
    if not key or "\\" in key or key in (".", ".."):
        res["key_error"] = "clave no válida"
        return res
    path = UNINSTALL + "\\" + key
    try:
        with winreg.OpenKey(app.hive, path, 0, winreg.KEY_READ | app.view) as k:
            current = str(_q(winreg, k, "DisplayName") or "").strip()
        if current != (app.name or "").strip():
            res["key_error"] = "la entrada cambió de nombre; no se borró nada"
            return res
        _delete_tree(winreg, app.hive, path, app.view)
        res["key_ok"] = True
    except OSError as e:
        res["key_error"] = str(e)
        return res

    loc = app_location(app)
    if not loc:
        return res
    check = check_location or location_ok
    remove = to_bin or util.send_to_recycle_bin
    if os.path.isdir(loc) and not safety.is_reparse(loc):
        if not check(loc):
            res["folder"] = False
            res["folder_error"] = "ubicación no permitida"
        else:
            ok, why = remove(loc)
            res["folder"] = bool(ok)
            res["folder_error"] = "" if ok else str(why)

    roots = shortcut_dirs if shortcut_dirs is not None else _shortcut_roots()
    target_of = lnk_target or leftovers._lnk_target
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dp, _dn, fn in os.walk(root):
            for f in fn:
                if not f.lower().endswith(".lnk"):
                    continue
                lnk = os.path.join(dp, f)
                if safety.is_reparse(lnk):
                    continue
                tgt = target_of(lnk)
                if tgt and safety.is_within(tgt, loc):
                    ok, _why = remove(lnk)
                    if ok:
                        res["shortcuts"].append(lnk)
                    else:
                        res["shortcut_errors"] += 1
    return res
