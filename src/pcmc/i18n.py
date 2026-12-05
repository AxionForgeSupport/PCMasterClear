"""Idioma de la interfaz (español / inglés) y ajustes guardados (idioma y tema)."""
import json
import os

LANG = "es"
THEME = "dark"
# v1.0.32: cinco temas (colores y menú propios). Un valor guardado que no sea uno de estos vuelve a "dark".
THEMES = ("dark", "light", "glass", "medianoche", "atardecer")
SHOW_ADMIN_NOTICE = True  # mostrar el aviso de permisos de administrador al abrir
VIDRIO = True  # v1.0.42: desenfoque real de Windows en el tema Glass (se puede apagar en Configuración)
PROG = {}  # ajustes de la limpieza programada (los valida programada.normalize)
MISSING = set()  # textos sin traducción (para las pruebas)


def _(text: str, **kw) -> str:
    """Traduce un texto en español al idioma elegido. Acepta {variables}."""
    if LANG == "en" and text:
        from .i18n_en import EN
        tr = EN.get(text)
        if tr is None:
            MISSING.add(text)
            tr = text
        text = tr
    return text.format(**kw) if kw else text


def num(n: int) -> str:
    """Número con separador de miles según el idioma (1.234 / 1,234)."""
    s = f"{int(n):,}"
    return s if LANG == "en" else s.replace(",", ".")


# ------------------------------------------------------------- ajustes guardados
def _dirs():
    pd = os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), "PCMasterClear")
    la = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "PCMasterClear")
    return [pd, la]


def _paths():
    return [os.path.join(d, "configuracion.json") for d in _dirs()]


def load_settings():
    """Carga idioma y tema. Si hay dos archivos (admin y sin admin), usa el más reciente."""
    global LANG, THEME, SHOW_ADMIN_NOTICE, PROG, VIDRIO
    best, best_t = None, -1
    for p in _paths():
        try:
            t = os.path.getmtime(p)
            if t > best_t:
                with open(p, encoding="utf-8") as f:
                    best = json.load(f)
                best_t = t
        except (OSError, ValueError):
            continue
    if best:
        LANG = best.get("idioma") if best.get("idioma") in ("es", "en") else "es"
        THEME = best.get("tema") if best.get("tema") in THEMES else "dark"
        SHOW_ADMIN_NOTICE = best.get("aviso_admin", True) is not False
        VIDRIO = best.get("vidrio", True) is not False
        prog = best.get("limpieza_programada")
        PROG = dict(prog) if isinstance(prog, dict) else {}
    return LANG, THEME


def save_settings(lang=None, theme=None, show_admin_notice=None, prog=None, vidrio=None):
    """Guarda en C:\\ProgramData\\PCMasterClear, o en %LOCALAPPDATA%\\PCMasterClear si no se puede."""
    global LANG, THEME, SHOW_ADMIN_NOTICE, PROG, VIDRIO
    if vidrio is not None:
        VIDRIO = bool(vidrio)
    if show_admin_notice is not None:
        SHOW_ADMIN_NOTICE = bool(show_admin_notice)
    if lang:
        LANG = lang
    if theme:
        THEME = theme
    if prog is not None:
        PROG = dict(prog)
    data = {"idioma": LANG, "tema": THEME, "aviso_admin": SHOW_ADMIN_NOTICE, "limpieza_programada": PROG,
            "vidrio": VIDRIO}
    for p in _paths():
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            os.replace(tmp, p)
            return p
        except OSError:
            continue
    return None
