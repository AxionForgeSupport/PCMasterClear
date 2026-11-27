"""Módulo de DUPLICADOS: busca archivos iguales por contenido (hash)."""
import hashlib
import os
from collections import defaultdict

from . import safety
from .i18n import _, num
from .util import send_to_recycle_bin

LOCAL = os.environ.get("LOCALAPPDATA", "")
ROAMING = os.environ.get("APPDATA", "")


def default_excluded():
    """Carpetas que se saltan salvo que el usuario las agregue él mismo."""
    ex = list(safety.SYSTEM_FOLDERS)
    ex += [os.path.dirname(LOCAL) if LOCAL else "", LOCAL, ROAMING]  # AppData
    home = os.path.expanduser("~")
    for fid, fb in (("FOLDERID_Documents", "Documents"), ("FOLDERID_Pictures", "Pictures")):
        p = safety._known_folder(fid) or os.path.join(home, fb)
        ex.append(p)
    ex.append(os.path.join(home, "OneDrive"))
    return [safety.norm(x) for x in ex if x]


def default_folders():
    home = os.path.expanduser("~")
    p = safety._known_folder("FOLDERID_Downloads") or os.path.join(home, "Downloads")
    return [p] if os.path.isdir(p) else []


def _hash(path, limit=None, chunk=1024 * 1024):
    h = hashlib.blake2b(digest_size=20)
    read = 0
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk if limit is None else min(chunk, limit - read))
            if not b:
                break
            h.update(b)
            read += len(b)
            if limit is not None and read >= limit:
                break
    return h.hexdigest()


def find(folders, min_size=1024, progress=None, cancelled=lambda: False):
    """Devuelve lista de grupos: [(tamaño, [rutas...])] con 2+ archivos idénticos."""
    excluded = [e for e in default_excluded()
                if not any(safety.is_within(f, e) for f in folders)]  # si el usuario la agregó, se incluye
    by_size = defaultdict(list)
    seen = set()
    count = 0
    for root in folders:
        stack = [root]
        while stack:
            if cancelled():
                return []
            d = stack.pop()
            if any(safety.is_within(d, e) for e in excluded):
                continue
            try:
                with os.scandir(d) as it:
                    for e in it:
                        try:
                            if safety.is_reparse(e):
                                continue
                            if e.is_dir(follow_symlinks=False):
                                stack.append(e.path)
                            elif e.is_file(follow_symlinks=False):
                                key = safety.norm(e.path)
                                if key in seen:
                                    continue
                                seen.add(key)
                                s = e.stat(follow_symlinks=False).st_size
                                if s >= min_size:
                                    by_size[s].append(e.path)
                                    count += 1
                                    if progress and count % 500 == 0:
                                        progress(_("Revisando archivos... {n}", n=num(count)))
                        except OSError:
                            continue
            except OSError:
                continue
    candidates = [(s, ps) for s, ps in by_size.items() if len(ps) > 1]
    groups = []
    total = len(candidates)
    for n, (size, paths) in enumerate(candidates):
        if cancelled():
            return []
        if progress and n % 20 == 0:
            progress(_("Comparando contenido... {n}/{total}", n=n, total=total))
        # Primero compara el inicio del archivo (rápido), luego todo el contenido
        partial = defaultdict(list)
        for p in paths:
            try:
                partial[_hash(p, limit=65536)].append(p)
            except OSError:
                continue
        for ps in partial.values():
            if len(ps) < 2:
                continue
            full = defaultdict(list)
            for p in ps:
                try:
                    full[_hash(p) if size > 65536 else "same"].append(p)
                except OSError:
                    continue
            for g in full.values():
                if len(g) > 1:
                    groups.append((size, sorted(g)))
    groups.sort(key=lambda g: g[0] * (len(g[1]) - 1), reverse=True)
    return groups


def delete_selected(group_paths, selected):
    """Borra (a la Papelera) los elegidos, pero NUNCA todas las copias del grupo."""
    remaining = [p for p in group_paths if p not in selected and os.path.exists(p)]
    if not remaining:
        raise ValueError(_("Debe quedar al menos una copia de cada archivo."))
    results = []
    for p in selected:
        if safety.is_system(p):
            results.append((p, False, _("carpeta del sistema")))
            continue
        ok, why = send_to_recycle_bin(p)
        results.append((p, ok, why))
    return results
