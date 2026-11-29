"""Reglas de seguridad: qué carpetas NUNCA se tocan."""
import ntpath
import os
import re
import stat

from .util import FILE_ATTRIBUTE_REPARSE_POINT


def _known_folder(fid_name: str):
    try:
        from win32com.shell import shell
        import pythoncom  # noqa: F401
        fid = getattr(shell, fid_name)
        return shell.SHGetKnownFolderPath(fid, 0, None)
    except Exception:
        return None


def norm(p: str) -> str:
    return os.path.normcase(os.path.normpath(os.path.abspath(p)))


def is_within(path: str, root: str) -> bool:
    try:
        p, r = norm(path), norm(root)
        return p == r or p.startswith(r.rstrip("\\") + "\\")
    except Exception:
        return False


def _personal_folders():
    home = os.path.expanduser("~")
    names = {
        "FOLDERID_Documents": "Documents",
        "FOLDERID_Desktop": "Desktop",
        "FOLDERID_Pictures": "Pictures",
        "FOLDERID_Videos": "Videos",
        "FOLDERID_Music": "Music",
        "FOLDERID_Downloads": "Downloads",
    }
    out = set()
    for fid, fallback in names.items():
        p = _known_folder(fid)
        if p:
            out.add(p)
        out.add(os.path.join(home, fallback))
    # Carpetas personales comunes / OneDrive
    for extra in ("OneDrive", "Favorites", "Contacts", "Saved Games", "Searches", "Links"):
        out.add(os.path.join(home, extra))
    public = os.environ.get("PUBLIC", r"C:\Users\Public")
    for sub in ("Documents", "Desktop", "Pictures", "Videos", "Music", "Downloads"):
        out.add(os.path.join(public, sub))
    return sorted(norm(p) for p in out)


PERSONAL_FOLDERS = _personal_folders()
USER_HOME = norm(os.path.expanduser("~"))

_sysroot = os.environ.get("SystemRoot", r"C:\Windows")
SYSTEM_FOLDERS = [norm(p) for p in (
    _sysroot,
    os.environ.get("ProgramFiles", r"C:\Program Files"),
    os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
    os.environ.get("ProgramData", r"C:\ProgramData"),
    r"C:\System Volume Information",
    r"C:\Recovery",
    r"C:\$Recycle.Bin",
    r"C:\Boot",
    r"C:\EFI",
)]

SYSTEM_FILES = {norm(p) for p in (
    r"C:\pagefile.sys", r"C:\hiberfil.sys", r"C:\swapfile.sys", r"C:\DumpStack.log.tmp",
    r"C:\bootmgr", r"C:\BOOTNXT",
)}


def is_personal(path: str) -> bool:
    """True si la ruta está en Documentos, Escritorio, Imágenes, etc."""
    p = norm(path)
    if any(is_within(p, f) for f in PERSONAL_FOLDERS):
        return True
    # Archivos sueltos directamente en la carpeta del usuario
    if os.path.dirname(p) == USER_HOME:
        return True
    return False


def is_system(path: str) -> bool:
    p = norm(path)
    if p in SYSTEM_FILES:
        return True
    return any(is_within(p, f) for f in SYSTEM_FOLDERS)


def is_reparse(entry_or_path) -> bool:
    """True si es un enlace/junction (nunca lo seguimos ni lo borramos por dentro)."""
    try:
        if isinstance(entry_or_path, os.DirEntry):
            st = entry_or_path.stat(follow_symlinks=False)
        else:
            st = os.lstat(entry_or_path)
        return bool(getattr(st, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT) or stat.S_ISLNK(st.st_mode)
    except OSError:
        return True


def safe_for_cleaning(path: str, roots) -> bool:
    """Una ruta solo se puede limpiar si está dentro de una ruta de limpieza
    permitida y NO está en una carpeta personal."""
    if is_personal(path):
        return False
    return any(is_within(path, r) for r in roots)


# ------------------------------------------------------------------ forzar desinstalación (v1.0.22)
def _w(p: str) -> str:
    """Ruta de Windows normalizada (minúsculas, sin «..», sin «\\» final). Usa ntpath a propósito: así la
    regla da el mismo resultado en Windows y en las pruebas hechas en otro sistema."""
    return ntpath.normcase(ntpath.normpath(p)).rstrip("\\")


def _inside(p: str, root: str) -> bool:
    return p == root or p.startswith(root + "\\")


def forceable_location(path, *, home=None, users_root=None, roots=None, forbidden_trees=None, personal=None) -> bool:
    """¿Se puede borrar esta carpeta de instalación al «Forzar desinstalación»? Falso ante la duda.
    - Nunca una ruta que no sea absoluta con letra de unidad (ni UNC, ni relativa).
    - Nunca la raíz de una unidad, ni la carpeta del perfil (ni sus padres: C:\\Users, C:\\Users\\nombre).
    - Nunca otra carpeta de usuario (C:\\Users\\otro...), ni los hijos directos del perfil.
    - Nunca las raíces de Archivos de programa, ProgramData, AppData y Programs (sí sus subcarpetas).
    - Nunca Windows ni las carpetas del sistema (System Volume Information, Recovery, $Recycle.Bin...).
    - Nunca Documentos, Escritorio, Imágenes, Videos, Música, Descargas y sus subcarpetas.
    Los parámetros son para las pruebas; en el programa se usan los valores reales del equipo."""
    if not path or not ntpath.isabs(path):
        return False
    p = _w(path)
    if not re.fullmatch(r"[a-z]:\\[^\\].*", p):  # debe empezar por unidad y tener algo después: nada de «C:\»
        return False
    if home is None or users_root is None or roots is None or forbidden_trees is None or personal is None:
        d = _default_force_rules()
        home = d["home"] if home is None else home
        users_root = d["users_root"] if users_root is None else users_root
        roots = d["roots"] if roots is None else roots
        forbidden_trees = d["forbidden_trees"] if forbidden_trees is None else forbidden_trees
        personal = d["personal"] if personal is None else personal
    h = _w(home)
    if _inside(h, p):  # la raíz del perfil o uno de sus padres (C:\Users, C:\Users\nombre)
        return False
    if _inside(p, _w(users_root)) and not _inside(p, h):  # perfil de otro usuario
        return False
    if ntpath.dirname(p) == h:  # hijo directo del perfil
        return False
    if any(p == _w(r) for r in roots):  # raíz de una carpeta compartida (Archivos de programa, AppData...)
        return False
    if any(_inside(p, _w(t)) for t in forbidden_trees):
        return False
    if any(_inside(p, _w(t)) for t in personal):
        return False
    return True


def _default_force_rules():
    home = USER_HOME
    users_root = ntpath.dirname(_w(home))
    local = os.environ.get("LOCALAPPDATA", os.path.join(home, r"AppData\Local"))
    roaming = os.environ.get("APPDATA", os.path.join(home, r"AppData\Roaming"))
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    pd = os.environ.get("ProgramData", r"C:\ProgramData")
    roots = [pf, pf86, pd, local, os.path.join(local, "Programs"), roaming, os.path.join(home, "AppData")]
    forbidden = [_sysroot, r"C:\System Volume Information", r"C:\Recovery", r"C:\$Recycle.Bin", r"C:\Boot",
                 r"C:\EFI"]
    return {"home": home, "users_root": users_root, "roots": roots, "forbidden_trees": forbidden,
            "personal": PERSONAL_FOLDERS}
