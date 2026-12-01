"""LIMPIEZA PROGRAMADA.

- Crea, actualiza o borra la tarea de Windows «PC Master Clear - Limpieza programada» con schtasks.
- Modo silencioso (argumento --limpieza-programada): sin ventana ni preguntas. Limpia solo las
  categorías marcadas en Configuración, guarda el resultado en el Historial y se cierra.
"""
import os
import sys

from . import cleaner, history, i18n, medicion, restore
from .i18n import _
from .util import disk_free, fmt_size, is_admin, run

TASK_NAME = "PC Master Clear - Limpieza programada"
ARG = "--limpieza-programada"
HISTORY_TYPE = "Limpieza programada"

# Solo estas categorías se ofrecen y se ejecutan sin nadie delante. NUNCA: cookies, archivo de hibernación,
# instalación antigua de Windows, DISM, restos de Windows Update ni volcados de memoria.
SAFE_IDS = ("win_temp", "app_temp", "prefetch", "recycle", "browsers", "logs", "thumbs", "shaders",
            "delivery", "crash", "steam", "discord", "spotify", "zoom", "teams", "storecache", "onedrive",
            "inetcache", "office")

FREQS = ("diaria", "semanal", "mensual")
DAY_CODES = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")  # códigos de schtasks; índice = día de la semana
DAY_NAMES = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
MONTH_DAYS = tuple(range(1, 29))  # hasta el 28: existe en todos los meses
MINUTES = (0, 15, 30, 45)


def default_config():
    return {"activa": False, "frecuencia": "semanal", "dia": 0, "hora": 3, "minuto": 0,
            "categorias": [c.id for c in cleaner.all_categories() if c.id in SAFE_IDS and c.default]}


def normalize(raw) -> dict:
    """Valida lo guardado: cualquier valor raro vuelve al valor por defecto."""
    cfg = default_config()
    if not isinstance(raw, dict):
        return cfg
    cfg["activa"] = raw.get("activa") is True
    if raw.get("frecuencia") in FREQS:
        cfg["frecuencia"] = raw["frecuencia"]
    dia = raw.get("dia")
    if isinstance(dia, bool) or not isinstance(dia, int):
        dia = None
    if cfg["frecuencia"] == "semanal":
        cfg["dia"] = dia if dia is not None and 0 <= dia <= 6 else 0
    elif cfg["frecuencia"] == "mensual":
        cfg["dia"] = dia if dia is not None and dia in MONTH_DAYS else 1
    hora = raw.get("hora")
    if isinstance(hora, int) and not isinstance(hora, bool) and 0 <= hora <= 23:
        cfg["hora"] = hora
    minuto = raw.get("minuto")
    if isinstance(minuto, int) and not isinstance(minuto, bool) and minuto in MINUTES:
        cfg["minuto"] = minuto
    if isinstance(raw.get("categorias"), list):
        cfg["categorias"] = [x for x in SAFE_IDS if x in raw["categorias"]]
    return cfg


def selected_categories(cfg):
    ids = set(cfg["categorias"])
    return [c for c in cleaner.all_categories() if c.id in ids and c.id in SAFE_IDS]


# ------------------------------------------------------------- tarea de Windows
def _schedule_args(cfg):
    hora = f"{cfg['hora']:02d}:{cfg['minuto']:02d}"
    if cfg["frecuencia"] == "semanal":
        return ["/SC", "WEEKLY", "/D", DAY_CODES[cfg["dia"]], "/ST", hora]
    if cfg["frecuencia"] == "mensual":
        return ["/SC", "MONTHLY", "/D", str(cfg["dia"]), "/ST", hora]
    return ["/SC", "DAILY", "/ST", hora]


def _task_run():
    """Lo que ejecuta la tarea: este mismo programa, con el argumento (sin ventana)."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" {ARG}'
    return f'"{sys.executable}" "{os.path.abspath(sys.argv[0])}" {ARG}'


def apply(cfg) -> tuple[bool, str]:
    """Crea o actualiza la tarea (si está activa) o la borra. Devuelve (ok, detalle).
    /F reemplaza la tarea con el mismo nombre: así nunca se duplica."""
    if not cfg["activa"]:
        return _remove_task()
    args = (["schtasks", "/create", "/F", "/TN", TASK_NAME, "/TR", _task_run(),
             "/RL", "HIGHEST",   # privilegios más altos, para poder limpiar como administrador
             "/IT"]              # solo con la sesión iniciada: sin contraseña y sin ventana
            + _schedule_args(cfg))
    rc, out = run(args)
    return rc == 0, out


def _remove_task():
    rc, _out = run(["schtasks", "/query", "/TN", TASK_NAME])
    if rc != 0:
        return True, ""  # no existe: nada que borrar
    rc, out = run(["schtasks", "/delete", "/TN", TASK_NAME, "/F"])
    return rc == 0, out


# ------------------------------------------------------------- modo silencioso
def _end(slog, summary, freed, deleted, skipped, extra, pdesc=None, rc=1):
    slog.write(extra)
    slog.close()
    history.add_entry(HISTORY_TYPE, freed, summary, deleted, skipped, slog.path, pdesc, extra=extra)
    return rc


def run_silent() -> int:
    """Limpia sin mostrar nada. Devuelve el código de salida."""
    i18n.load_settings()
    cfg = normalize(i18n.PROG)
    slog = history.SessionLog("limpieza_programada")
    try:
        return _clean_silently(cfg, slog)
    except Exception as e:  # noqa: BLE001
        return _end(slog, [], 0, 0, 0, _("Error inesperado: {e}. No se terminó la limpieza.", e=e))


def _clean_silently(cfg, slog):
    cats = selected_categories(cfg)
    if not cats:
        return _end(slog, [], 0, 0, 0, _("No hay categorías marcadas para la limpieza programada."), rc=0)
    if not is_admin():
        return _end(slog, [], 0, 0, 0, _("Sin permisos de administrador: no se limpió nada."))

    # 1) Punto de restauración antes de borrar, igual que la limpieza normal. Si no se puede, no se borra nada.
    ok, _kind, msg, point, raw = restore.create_point()
    if not ok:
        if raw:
            slog.write(raw)
        return _end(slog, [], 0, 0, 0, _("No se creó el punto de restauración ({m}). No se borró nada.", m=msg))
    pdesc = (f"#{point['seq']} {point['desc']} ({point['date']:%d/%m/%Y %H:%M})"
             if point.get("date") else str(point["seq"]))
    slog.write(_("Punto de restauración: {p}", p=pdesc))

    # 2) Limpiar las categorías elegidas. Si un navegador está abierto, se salta su caché (en silencio).
    free_before = disk_free()
    slog.write(_("Espacio libre antes: {size}", size=fmt_size(free_before)))
    running = cleaner._running(cleaner.BROWSER_EXES)
    skipped_note = []
    seen, summary = set(), []
    all_deleted = all_skipped = 0
    for cat in cats:
        name = _(cat.name)
        if isinstance(cat, cleaner.BrowserCache) and running:
            skipped_note.append(name)
            slog.write(f"\n### {name}")
            slog.write(_("SALTADO  (navegador abierto: {apps})", apps=", ".join(running)))
            continue
        try:
            cat.scan(seen)
            if not cat.items:
                continue
            slog.write(f"\n### {name}")
            r = cat.clean(lambda _l: None, lambda _i, _n: None, lambda: False)
        except Exception as e:  # noqa: BLE001
            slog.write(_("ERROR ({e})", e=e))
            continue
        for p, s in r.deleted:
            slog.write(_("BORRADO") + f"  {fmt_size(s):>10}  {p}")
        for p, why in r.skipped:
            slog.write(_("SALTADO") + f"  ({why})  {p}")
        summary.append({"nombre": cat.name, "liberado": r.freed, "borrados": len(r.deleted),
                        "saltados": len(r.skipped)})
        all_deleted += len(r.deleted)
        all_skipped += len(r.skipped)

    free_after = disk_free()
    m = medicion.medir(free_before, free_after, summary)
    nota = medicion.nota_lleno(m)
    slog.write("\n" + _("Espacio libre después: {size}", size=fmt_size(free_after)))
    slog.write(_("Total liberado: {size} · {d} borrados · {s} saltados", size=fmt_size(m.liberado),
                 d=all_deleted, s=all_skipped))
    slog.write(medicion.texto_liberado(m))
    extra = _("Automática · libre antes {a}, después {b}", a=fmt_size(free_before), b=fmt_size(free_after))
    extra += " · " + medicion.texto_suma(m)
    if nota:
        extra += " · " + nota
    if skipped_note:
        extra += " · " + _("Navegador abierto, se saltó su caché: {apps}", apps=", ".join(skipped_note))
    return _end(slog, summary, m.liberado, all_deleted, all_skipped, extra, pdesc, rc=0)
