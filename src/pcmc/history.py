"""Módulo de HISTORIAL y registro (log) de todo lo borrado."""
import json
import os
from datetime import datetime

from .util import APP_VERSION, data_dir, fmt_size

HIST_FILE = os.path.join(data_dir(), "historial.json")
LOG_DIR = os.path.join(data_dir(), "registros")


def load():
    try:
        with open(HIST_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save(entries):
    tmp = HIST_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=1)
    os.replace(tmp, HIST_FILE)


class SessionLog:
    """Archivo de texto con cada archivo borrado o saltado en una acción."""

    def __init__(self, kind: str):
        self.kind = kind
        self.start = datetime.now()
        name = f"{self.start:%Y-%m-%d_%H-%M-%S}_{kind}.log"
        self.path = os.path.join(LOG_DIR, name)
        self._f = open(self.path, "w", encoding="utf-8")
        self.write(f"PC Master Clear {APP_VERSION} - {kind} - {self.start:%d/%m/%Y %H:%M:%S}")
        self.write("=" * 70)

    def write(self, line: str):
        self._f.write(line + "\n")
        self._f.flush()

    def close(self):
        try:
            self._f.close()
        except Exception:
            pass


def add_entry(kind, freed, categories, deleted_count, skipped_count, log_path, restore_point=None, extra=None):
    entries = load()
    entries.insert(0, {
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "tipo": kind,
        "liberado": int(freed),
        "liberado_txt": fmt_size(freed),
        "categorias": categories,  # [{nombre, liberado, borrados, saltados}]
        "borrados": deleted_count,
        "saltados": skipped_count,
        "registro": log_path,
        "punto_restauracion": restore_point,
        "extra": extra or "",
    })
    _save(entries[:500])
