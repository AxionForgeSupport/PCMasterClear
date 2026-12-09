"""RESIDUOS en el REGISTRO de Windows (v1.0.57): claves huérfanas de una app que ya se desinstaló.

Reglas de seguridad (más estrictas que las de las carpetas, porque el registro NO tiene Papelera):
- Solo se mira dentro de  Software  (HKCU, y HKLM incluido WOW6432Node si el programa corre como administrador) y,
  para la entrada de desinstalación de esa misma app, dentro de  Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall.
  Nada más: ni Classes, ni Policies, ni servicios, ni ninguna otra parte.
- Solo se marca una clave si su nombre coincide CLARAMENTE con la app (leftovers.name_matches, la misma regla de las
  carpetas), o si es una subclave de la clave del editor con ese nombre (Software\\<Editor>\\<App>). Nunca la clave del
  editor entera (la comparten sus otros programas).
- Nunca claves genéricas o del sistema (Microsoft, Windows, Classes...), nunca una clave de un programa que SIGUE
  instalado (por nombre o editor), y nunca una clave que apunte a un archivo que todavía existe (el programa sigue ahí).
- La entrada de desinstalación solo cuenta si ya no tiene con qué desinstalar (su programa de desinstalación no
  existe): si no, la app sigue instalada.
- Antes de borrar CADA clave se exporta a un archivo .reg de respaldo (reg export). Si el respaldo falla, esa clave
  NO se borra. El registro no usa la Papelera: solo se recupera con ese .reg o con el punto de restauración.
- Borrado: primero las subclaves y luego la clave (winreg no borra recursivo). Si una clave no se deja borrar, se
  salta y se anota; no rompe la limpieza.
"""
import datetime
import os
import re
import subprocess
import winreg

from .i18n import _
from .util import CREATE_NO_WINDOW, data_dir

HKCU, HKLM = winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE
V64, V32 = winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY
SOFTWARE = "Software"
WOW = r"Software\WOW6432Node"
UNINSTALL = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
HIVE_NAMES = {HKCU: "HKEY_CURRENT_USER", HKLM: "HKEY_LOCAL_MACHINE"}
HIVE_SHORT = {HKCU: "HKCU", HKLM: "HKLM"}
MAX_SUBKEYS = 2000  # una clave con más subclaves que esto no es el resto de una app: se salta

# Claves de Software que NUNCA son residuo aunque algo coincida (sistema, compartidas o con muchos programas)
RESERVED = {
    "microsoft", "classes", "policies", "wow6432node", "clients", "registeredapplications", "odbc", "javasoft",
    "mozillaplugins", "partner", "volatile environment", "windows", "gnu", "python", "wow6432", "appdatalow",
    "intel", "nvidia corporation", "realtek", "google", "mozilla", "adobe", "oracle", "valve", "apple inc.",
    "setup", "install", "uninstall", "cryptography", "dolby", "ea", "wow", "sysinternals", "systems", "tools",
}


def full_path(hive, subkey):
    """Ruta completa legible, p. ej. HKEY_CURRENT_USER\\Software\\Zebrafoo."""
    return HIVE_NAMES.get(hive, "?") + "\\" + subkey


def _short_path(hive, subkey):
    return HIVE_SHORT.get(hive, "?") + "\\" + subkey


# ------------------------------------------------------------------ acceso al registro (reemplazable en pruebas)
class RegistroWin:
    """Lectura, exportación y borrado del registro real. Las pruebas pasan un reemplazo con la misma forma."""

    def subkeys(self, hive, sub, view):
        out = []
        try:
            with winreg.OpenKey(hive, sub, 0, winreg.KEY_READ | view) as k:
                i = 0
                while True:
                    try:
                        out.append(winreg.EnumKey(k, i))
                    except OSError:
                        break
                    i += 1
        except OSError:
            pass
        return out

    def values(self, hive, sub, view):
        """[(nombre, dato)] de la clave (vacío si no se puede leer)."""
        out = []
        try:
            with winreg.OpenKey(hive, sub, 0, winreg.KEY_READ | view) as k:
                i = 0
                while True:
                    try:
                        n, v, _t = winreg.EnumValue(k, i)
                    except OSError:
                        break
                    out.append((n, v))
                    i += 1
        except OSError:
            pass
        return out

    def exists(self, hive, sub, view):
        try:
            with winreg.OpenKey(hive, sub, 0, winreg.KEY_READ | view):
                return True
        except OSError:
            return False

    def export(self, hive, sub, view, dest):
        """reg export de la clave a `dest` (.reg). Devuelve True si el archivo quedó creado."""
        try:
            r = subprocess.run(["reg", "export", full_path(hive, sub), dest, "/y",
                                "/reg:32" if view == V32 else "/reg:64"], capture_output=True, timeout=120,
                               creationflags=CREATE_NO_WINDOW)
            return r.returncode == 0 and os.path.isfile(dest) and os.path.getsize(dest) > 0
        except Exception:  # noqa: BLE001
            return False

    def delete_tree(self, hive, sub, view, _depth=0):
        """Borra primero las subclaves y luego la clave. Devuelve (ok, motivo)."""
        if _depth > 40:
            return False, _("demasiado anidada")
        try:
            for child in self.subkeys(hive, sub, view):
                ok, why = self.delete_tree(hive, sub + "\\" + child, view, _depth + 1)
                if not ok:
                    return False, why
            winreg.DeleteKeyEx(hive, sub, view, 0)
            return True, ""
        except PermissionError:
            return False, _("sin permiso")
        except OSError as e:
            return False, str(e)


# ------------------------------------------------------------------ reglas
def _blocked_name(name):
    from . import leftovers
    n = leftovers.norm(name)
    return (not n) or n in leftovers.GENERIC or name.lower() in RESERVED or n in RESERVED


def _exe_path(cmd):
    """Ruta del programa de una cadena de desinstalación (\"C:\\x\\u.exe\" /S, C:\\x\\u.exe -f ...)."""
    s = (cmd or "").strip()
    m = re.match(r'^"([^"]+)"', s) or re.match(r"^(\S+?\.(?:exe|bat|cmd|com))", s, re.I)
    return m.group(1) if m else ""


def _points_to_existing_file(values):
    """¿Alguna cadena de la clave apunta a un archivo que todavía existe? Entonces el programa sigue ahí."""
    for _n, v in values:
        items = v if isinstance(v, (list, tuple)) else [v]
        for s in items:
            if not isinstance(s, str) or len(s) < 6:
                continue
            p = os.path.expandvars(s.strip().strip('"'))
            p = re.split(r'"|\s+/|\s+-', p)[0].strip() if not os.path.exists(p) else p
            if re.match(r"^[A-Za-z]:\\", p) and p.lower().endswith((".exe", ".dll", ".msi", ".bat", ".cmd", ".lnk")) \
                    and os.path.isfile(p):
                return True
    return False


class RegistryScanner:
    """Busca claves huérfanas de una app. `owner` = el Scanner de carpetas (da el nombre, el editor y lo que sigue
    instalado: así la coincidencia es exactamente la misma)."""

    def __init__(self, owner, registro=None, elevated=None):
        from .util import is_admin
        self.owner = owner
        self.reg = registro or RegistroWin()
        self.elevated = is_admin() if elevated is None else elevated

    def roots(self):
        """[(hive, subclave base, vista)] de Software donde se busca. HKLM solo si el programa corre elevado."""
        r = [(HKCU, SOFTWARE, 0)]
        if self.elevated:
            r += [(HKLM, SOFTWARE, V64), (HKLM, WOW, V64)]
        return r

    # -- ¿esta clave pertenece a otro programa que sigue instalado?
    def _used_by_other(self, name):
        from . import leftovers
        return any(leftovers.name_matches(name, n) for n in self.owner._inst_names)

    def _ok_name(self, name):
        """Reglas de nombre de una clave de primer nivel de Software (la app misma)."""
        from . import leftovers
        if _blocked_name(name) or leftovers.norm(name) in leftovers.GENERIC:
            return None
        if leftovers.name_matches(name, self.owner.app_name):
            return _("coincide con el nombre de la app")
        return None

    def _candidate_ok(self, hive, sub, view, name):
        """Revisión común: no es de otro programa instalado, no es enorme y no apunta a algo que todavía existe."""
        if self._used_by_other(name):
            return False
        if len(self.reg.subkeys(hive, sub, view)) > MAX_SUBKEYS:
            return False
        if _points_to_existing_file(self.reg.values(hive, sub, view)):
            return False
        return True

    def scan(self, add):
        """Llama add(hive, subclave, vista, motivo) por cada clave huérfana."""
        from . import leftovers
        o = self.owner
        for hive, base, view in self.roots():
            for name in self.reg.subkeys(hive, base, view):
                sub = base + "\\" + name
                reason = self._ok_name(name)
                if reason:
                    if self._candidate_ok(hive, sub, view, name):
                        add(hive, sub, view, reason)
                    continue
                # Clave del editor (compartida): solo se mira DENTRO la clave de la app (Software\Editor\App)
                if o.publisher_ok and not _blocked_name(name) and leftovers.norm(name) == leftovers.norm(o.publisher):
                    for child in self.reg.subkeys(hive, sub, view):
                        if not _blocked_name(child) and leftovers.name_matches(child, o.app_name):
                            csub = sub + "\\" + child
                            if self._candidate_ok(hive, csub, view, child):
                                add(hive, csub, view, _("coincide con el nombre de la app"))
        self._scan_uninstall_entries(add)

    def _scan_uninstall_entries(self, add):
        """La entrada de desinstalación de ESTA app que quedó sin programa de desinstalación."""
        from . import leftovers
        views = [(HKCU, 0)] + ([(HKLM, V64), (HKLM, V32)] if self.elevated else [])
        for hive, view in views:
            for sub in self.reg.subkeys(hive, UNINSTALL, view):
                ksub = UNINSTALL + "\\" + sub
                vals = dict((str(n), v) for n, v in self.reg.values(hive, ksub, view))
                disp = str(vals.get("DisplayName") or "")
                if not disp or leftovers.norm(disp) != leftovers.norm(self.owner.app_name):
                    continue  # solo la entrada de la MISMA app (no basta una coincidencia parcial)
                if _blocked_name(disp) or self._used_by_other_exact(disp):
                    continue
                un = str(vals.get("UninstallString") or vals.get("QuietUninstallString") or "")
                exe = _exe_path(un)
                if "msiexec" in un.lower():
                    continue  # un instalador de Windows se gestiona con su propio desinstalador: no se toca
                if exe and os.path.isfile(os.path.expandvars(exe)):
                    continue  # todavía tiene desinstalador: la app sigue instalada
                loc = str(vals.get("InstallLocation") or "").strip().strip('"')
                if loc and os.path.isdir(os.path.expandvars(loc)):
                    continue  # su carpeta sigue ahí
                add(hive, ksub, view, _("entrada de desinstalación sin programa"))

    def _used_by_other_exact(self, disp):
        """Otra app instalada con exactamente ese nombre (no la misma de la que se buscan residuos)."""
        from . import leftovers
        return any(leftovers.norm(n) == leftovers.norm(disp) for n in self.owner._inst_names)

    # -- revisión final, justo antes de borrar
    def safe_to_delete(self, item):
        from . import leftovers
        hive, sub, view = item.hive, item.subkey, item.view
        if hive not in (HKCU, HKLM) or not sub:
            return False
        if hive == HKLM and not self.elevated:
            return False
        parts = sub.split("\\")
        if parts[0].lower() != "software":
            return False
        if sub.lower().startswith(UNINSTALL.lower() + "\\"):
            rest = sub[len(UNINSTALL) + 1:]
            return "\\" not in rest and bool(rest) and self.reg.exists(hive, sub, view) and \
                self._uninstall_entry_orphan(hive, sub, view)
        # Software\X  |  Software\Editor\X  |  Software\WOW6432Node\X  |  Software\WOW6432Node\Editor\X
        i = 1
        if len(parts) > 1 and parts[1].lower() == "wow6432node":
            if hive != HKLM:
                return False
            i = 2
        names = parts[i:]
        if not 1 <= len(names) <= 2 or any(_blocked_name(n) for n in names[-1:]):
            return False
        if len(names) == 1:
            if not self._ok_name(names[0]):
                return False
        else:
            if not (self.owner.publisher_ok and leftovers.norm(names[0]) == leftovers.norm(self.owner.publisher)
                    and not _blocked_name(names[0]) and leftovers.name_matches(names[1], self.owner.app_name)):
                return False
        if not self.reg.exists(hive, sub, view):
            return False
        return self._candidate_ok(hive, sub, view, names[-1])

    def _uninstall_entry_orphan(self, hive, sub, view):
        vals = dict((str(n), v) for n, v in self.reg.values(hive, sub, view))
        from . import leftovers
        disp = str(vals.get("DisplayName") or "")
        if not disp or leftovers.norm(disp) != leftovers.norm(self.owner.app_name) or _blocked_name(disp):
            return False
        un = str(vals.get("UninstallString") or vals.get("QuietUninstallString") or "")
        exe = _exe_path(un)
        if "msiexec" in un.lower() or (exe and os.path.isfile(os.path.expandvars(exe))):
            return False
        loc = str(vals.get("InstallLocation") or "").strip().strip('"')
        return not (loc and os.path.isdir(os.path.expandvars(loc)))

    # -- borrado con respaldo
    def backup_dir(self):
        d = os.path.join(data_dir(), "respaldos_registro")
        os.makedirs(d, exist_ok=True)
        return d

    def backup_path(self, item):
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        base = re.sub(r"[^A-Za-z0-9._-]+", "_", item.subkey.split("\\")[-1])[:60] or "clave"
        n = 0
        while True:
            p = os.path.join(self.backup_dir(), f"{stamp}_{HIVE_SHORT[item.hive]}_{base}" + (f"_{n}" if n else "") + ".reg")
            if not os.path.exists(p):
                return p
            n += 1

    def delete(self, item):
        """(ok, motivo). Revisión final -> respaldo .reg -> borrado. Sin respaldo NO se borra."""
        if not self.safe_to_delete(item):
            return False, _("no pasó la revisión de seguridad")
        dest = self.backup_path(item)
        if not self.reg.export(item.hive, item.subkey, item.view, dest):
            return False, _("no se pudo guardar el respaldo .reg (no se borró)")
        item.backup = dest
        ok, why = self.reg.delete_tree(item.hive, item.subkey, item.view)
        if not ok:
            return False, _("no se pudo borrar: {why}", why=why)
        return True, dest
