"""Módulo de DISCO: analizador de espacio."""
import heapq
import os

from . import safety
from .i18n import _
from .util import send_to_recycle_bin


class DiskScan:
    def __init__(self, root="C:\\"):
        self.root = root
        self.dir_size = {}  # ruta -> tamaño total
        self.children = {}  # ruta -> [subcarpetas]
        self.dir_files = {}  # ruta -> nº de archivos (propios)
        self.top_files = []  # heap de (tamaño, ruta)
        self.files = 0
        self.errors = 0

    def run(self, progress=None, cancelled=lambda: False, top_n=100):
        own = {}
        order = []
        stack = [self.root]
        while stack:
            if cancelled():
                return False
            d = stack.pop()
            order.append(d)
            total = 0
            nfiles = 0
            subs = []
            try:
                with os.scandir(d) as it:
                    for e in it:
                        try:
                            if safety.is_reparse(e):
                                continue
                            if e.is_dir(follow_symlinks=False):
                                subs.append(e.path)
                            elif e.is_file(follow_symlinks=False):
                                s = e.stat(follow_symlinks=False).st_size
                                total += s
                                nfiles += 1
                                if len(self.top_files) < top_n:
                                    heapq.heappush(self.top_files, (s, e.path))
                                elif s > self.top_files[0][0]:
                                    heapq.heapreplace(self.top_files, (s, e.path))
                        except OSError:
                            self.errors += 1
            except OSError:
                self.errors += 1
            own[d] = total
            self.dir_files[d] = nfiles
            self.children[d] = subs
            stack.extend(subs)
            self.files += nfiles
            if progress and len(order) % 300 == 0:
                progress(self.files, d)
        # Sumar tamaños de abajo hacia arriba
        for d in reversed(order):
            self.dir_size[d] = own.get(d, 0) + sum(self.dir_size.get(c, 0) for c in self.children.get(d, []))
        return True

    def sorted_children(self, d):
        return sorted(self.children.get(d, []), key=lambda c: self.dir_size.get(c, 0), reverse=True)

    def biggest_files(self):
        return sorted(self.top_files, reverse=True)


def can_delete(path: str) -> tuple[bool, str]:
    """En DISCO el usuario elige un archivo concreto. Bloqueamos solo el sistema."""
    if not os.path.isfile(path):
        return False, _("Solo se pueden borrar archivos, de uno en uno.")
    if safety.is_system(path):
        return False, _("Este archivo es parte de Windows o de un programa instalado. No se puede borrar desde aquí.")
    if safety.is_reparse(path):
        return False, _("Es un enlace; no se toca.")
    return True, ""


def delete(path: str):
    ok, why = can_delete(path)
    if not ok:
        return False, why
    return send_to_recycle_bin(path)
