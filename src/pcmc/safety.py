"""Reglas de seguridad: qué carpetas NUNCA se tocan."""
import os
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
