"""Pantallas: DISCO, DUPLICADOS, INICIO, APPS, RESTAURACIÓN, HISTORIAL."""
import os
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

from . import apps as apps_mod
from . import disk, duplicates, history, restore, startup
from .ui_common import (BORDER, CARD, CARD2, choose, GREEN, MUTED, RED, TEXT, YELLOW, PageHeader, Worker, ask, button, font,
                        info, make_tree, tk_text_safe)
from .util import fmt_size, open_in_explorer


def _toolbar(parent):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    f.pack(fill="x", pady=(10, 8))
    return f


def _log_action(kind, items, freed):
    """Anota en el historial y en un registro lo que el usuario borró a mano."""
    slog = history.SessionLog(kind.lower())
    for p, ok, why in items:
        slog.write(("A LA PAPELERA  " if ok else f"NO SE PUDO ({why})  ") + p)
    slog.close()
    done = sum(1 for _, ok, _ in items if ok)
    history.add_entry(kind, freed, [{"nombre": kind, "liberado": freed, "borrados": done,
                                     "saltados": len(items) - done}], done, len(items) - done, slog.path,
                      extra="Enviado a la Papelera de reciclaje (se puede recuperar)")


# =================================================================== DISCO
class DiskPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.scan = None
        self.cancel = False
        self._paths = {}
        PageHeader(self, "Disco", "Mira qué carpetas y archivos ocupan más espacio. Puedes abrir su ubicación o "
                                  "borrar un archivo que tú elijas (se envía a la Papelera).").pack(fill="x")
        tb = _toolbar(self)
        self.path = ctk.CTkEntry(tb, width=260, height=36, font=font(13))
        self.path.insert(0, "C:\\")
        self.path.pack(side="left")
        button(tb, "Elegir...", self.choose, "ghost", width=90).pack(side="left", padx=6)
        self.btn = button(tb, "🔍 Analizar disco", self.start, "primary", width=170)
        self.btn.pack(side="left", padx=6)
        self.status = ctk.CTkLabel(tb, text="", font=font(12), text_color=MUTED)
        self.status.pack(side="left", padx=10)
        tabs = ctk.CTkTabview(self, fg_color=CARD, segmented_button_selected_color="#7c5cff",
                              segmented_button_fg_color=CARD2, segmented_button_unselected_color=CARD2)
        tabs.pack(fill="both", expand=True)
        t1 = tabs.add("Carpetas más grandes")
        t2 = tabs.add("100 archivos más grandes")
        self.tabs = tabs
        f1, self.tree = make_tree(t1, ("size", "pct", "files"), ("Tamaño", "% del total", "Archivos"),
                                  (120, 100, 100, 520), show="tree headings", anchors=("e", "e", "e"))
        self.tree.heading("#0", text="Carpeta")
        f1.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewOpen>>", self.on_open)
        f2, self.ftree = make_tree(t2, ("size", "path"), ("Tamaño", "Archivo"), (120, 760),
                                   anchors=("e", "w"), stretch_col="path")
        f2.pack(fill="both", expand=True)
        row = _toolbar(self)
        button(row, "📂 Abrir ubicación", self.open_loc, "ghost", width=170).pack(side="left")
        button(row, "🗑 Borrar archivo seleccionado", self.delete, "danger", width=240).pack(side="left", padx=8)
        ctk.CTkLabel(row, text="Los archivos de Windows y de programas instalados no se pueden borrar desde aquí.",
                     font=font(11), text_color=MUTED).pack(side="left", padx=8)

    def choose(self):
        d = filedialog.askdirectory(parent=self, initialdir=self.path.get())
        if d:
            self.path.delete(0, "end")
            self.path.insert(0, os.path.normpath(d))

    def start(self):
        root = self.path.get().strip() or "C:\\"
        if not os.path.isdir(root):
            info(self, "Carpeta no válida", "Escribe o elige una carpeta que exista.")
            return
        self.btn.configure(state="disabled")
        self.tree.delete(*self.tree.get_children())
        self.ftree.delete(*self.ftree.get_children())
        self._paths = {}
        s = disk.DiskScan(root)

        def prog(n, d):
            self.worker.post(lambda: self.status.configure(
                text=f"Analizando... {n:,} archivos".replace(",", ".")))
        self.worker.start(lambda: (s.run(prog), s)[1], self.done)

    def done(self, s):
        self.scan = s
        self.btn.configure(state="normal")
        total = s.dir_size.get(s.root, 0) or 1
        self.status.configure(text=f"Listo: {s.files:,} archivos, {fmt_size(total)}".replace(",", ".") +
                                   (f" ({s.errors} carpetas sin acceso)" if s.errors else ""))
        nid = self._insert("", s.root)
        self.tree.item(nid, open=True)
        self._fill(nid)
        for size, p in s.biggest_files():
            self.ftree.insert("", "end", values=(fmt_size(size), tk_text_safe(p)))

    def _insert(self, parent, d):
        s = self.scan
        total = s.dir_size.get(s.root, 0) or 1
        size = s.dir_size.get(d, 0)
        name = d if parent == "" else os.path.basename(d)
        nid = self.tree.insert(parent, "end", text=tk_text_safe(name), values=(
            fmt_size(size), f"{size * 100 / total:.1f} %".replace(".", ","), s.dir_files.get(d, 0)))
        self._paths[nid] = d
        if s.children.get(d):
            self.tree.insert(nid, "end", text="...")
        return nid

    def _fill(self, nid):
        d = self._paths.get(nid)
        if d is None:
            return
        kids = self.tree.get_children(nid)
        if len(kids) == 1 and self.tree.item(kids[0], "text") == "...":
            self.tree.delete(kids[0])
            for c in self.scan.sorted_children(d)[:300]:
                self._insert(nid, c)

    def on_open(self, _e=None):
        self._fill(self.tree.focus())

    def _selected_path(self):
        if self.tabs.get().startswith("100"):
            sel = self.ftree.selection()
            return self.ftree.item(sel[0], "values")[1] if sel else None
        sel = self.tree.selection()
        return self._paths.get(sel[0]) if sel else None

    def open_loc(self):
        p = self._selected_path()
        if p:
            open_in_explorer(p)

    def delete(self):
        if not self.tabs.get().startswith("100"):
            info(self, "Elige un archivo", "Para borrar, ve a «100 archivos más grandes» y elige UN archivo.")
            return
        sel = self.ftree.selection()
        if len(sel) != 1:
            info(self, "Elige un archivo", "Selecciona un solo archivo de la lista.")
            return
        p = self.ftree.item(sel[0], "values")[1]
        ok, why = disk.can_delete(p)
        if not ok:
            info(self, "No se puede borrar", why)
            return
        size = os.path.getsize(p)
        if not ask(self, "¿Borrar este archivo?",
                   f"{p}\n\nTamaño: {fmt_size(size)}\n\nSe enviará a la Papelera de reciclaje (podrás recuperarlo "
                   "mientras no la vacíes). Si es demasiado grande para la Papelera, se borrará directamente.",
                   yes="Borrar", danger=True):
            return
        ok, why = disk.delete(p)
        _log_action("Disco", [(p, ok, why)], size if ok else 0)
        self.app.refresh_history()
        if ok:
            self.ftree.delete(sel[0])
            info(self, "Archivo borrado", f"Se envió a la Papelera:\n{p}")
        else:
            info(self, "No se pudo borrar", f"{p}\n\n{why} (puede estar en uso).")


# =================================================================== DUPLICADOS
class DupPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.groups = []
        self.marked = set()
        self.node_path = {}
        PageHeader(self, "Duplicados", "Busca archivos idénticos por su contenido (no solo por el nombre). Tú eliges "
                                       "cuáles borrar; siempre queda al menos una copia.").pack(fill="x")
        top = ctk.CTkFrame(self, fg_color=CARD, corner_radius=12)
        top.pack(fill="x", pady=(10, 8))
        ctk.CTkLabel(top, text="Carpetas donde buscar:", font=font(13, "bold"), text_color=TEXT).grid(
            row=0, column=0, sticky="w", padx=14, pady=(10, 2))
        self.folders_box = ctk.CTkTextbox(top, height=64, font=font(12), fg_color="#15161c")
        self.folders_box.grid(row=1, column=0, rowspan=2, sticky="ew", padx=14, pady=(0, 10))
        top.grid_columnconfigure(0, weight=1)
        self.folders = duplicates.default_folders()
        self._show_folders()
        button(top, "+ Agregar carpeta", self.add, "ghost", width=150, height=30).grid(row=1, column=1, padx=6)
        button(top, "Quitar todas", self.clear_folders, "ghost", width=150, height=30).grid(row=2, column=1, padx=6)
        self.btn = button(top, "🔍 Buscar duplicados", self.start, "primary", width=190, height=64)
        self.btn.grid(row=1, column=2, rowspan=2, padx=(6, 14), pady=(0, 10))
        ctk.CTkLabel(top, text="Por seguridad se saltan Windows, Archivos de programa, AppData, Documentos e Imágenes, "
                               "salvo que agregues tú mismo esas carpetas. Se ignoran archivos de menos de 1 KB.",
                     font=font(11), text_color=MUTED, wraplength=800, justify="left").grid(
            row=3, column=0, columnspan=3, sticky="w", padx=14, pady=(0, 10))
        self.status = ctk.CTkLabel(self, text="", font=font(12), text_color=MUTED)
        self.status.pack(anchor="w")
        f, self.tree = make_tree(self, ("size", "date"), ("Tamaño", "Modificado"), (110, 150, 640),
                                 show="tree headings", anchors=("e", "w"))
        self.tree.heading("#0", text="Grupo / archivo   (clic en ☐ para marcar)")
        f.pack(fill="both", expand=True)
        self.tree.bind("<Button-1>", self.on_click)
        row = _toolbar(self)
        button(row, "Marcar copias extra", self.mark_extra, "ghost", width=180).pack(side="left")
        button(row, "Desmarcar todo", self.unmark, "ghost", width=140).pack(side="left", padx=6)
        button(row, "📂 Abrir ubicación", self.open_loc, "ghost", width=160).pack(side="left", padx=6)
        self.sel_lbl = ctk.CTkLabel(row, text="", font=font(12), text_color=MUTED)
        self.sel_lbl.pack(side="left", padx=10)
        button(row, "🗑 Borrar marcados", self.delete, "danger", width=180).pack(side="right")

    def _show_folders(self):
        self.folders_box.configure(state="normal")
        self.folders_box.delete("1.0", "end")
        self.folders_box.insert("end", "\n".join(self.folders) if self.folders else "(ninguna: agrega una carpeta)")
        self.folders_box.configure(state="disabled")

    def add(self):
        d = filedialog.askdirectory(parent=self)
        if d:
            d = os.path.normpath(d)
            if d not in self.folders:
                self.folders.append(d)
            self._show_folders()

    def clear_folders(self):
        self.folders = []
        self._show_folders()

    def start(self):
        if not self.folders:
            info(self, "Agrega una carpeta", "Elige al menos una carpeta donde buscar.")
            return
        self.btn.configure(state="disabled")
        self.tree.delete(*self.tree.get_children())
        self.marked.clear()
        self.node_path.clear()
        folders = list(self.folders)
        self.worker.start(lambda: duplicates.find(folders, progress=lambda t: self.worker.post(
            lambda: self.status.configure(text=t))), self.done)

    def done(self, groups):
        self.btn.configure(state="normal")
        self.groups = groups
        waste = sum(s * (len(g) - 1) for s, g in groups)
        self.status.configure(text=f"{len(groups)} grupos de duplicados · podrías liberar {fmt_size(waste)}"
                              if groups else "No se encontraron duplicados.")
        for gi, (size, paths) in enumerate(groups[:2000]):
            gid = self.tree.insert("", "end", text=f"Grupo {gi + 1}: {len(paths)} copias de "
                                                   f"{tk_text_safe(os.path.basename(paths[0]))}",
                                   values=(fmt_size(size), ""), open=gi < 30)
            for p in paths:
                try:
                    dt = datetime.fromtimestamp(os.path.getmtime(p)).strftime("%d/%m/%Y %H:%M")
                except OSError:
                    dt = ""
                nid = self.tree.insert(gid, "end", text="☐  " + tk_text_safe(p), values=(fmt_size(size), dt))
                self.node_path[nid] = (gi, p)
        self._upd()

    def _render(self, nid):
        gi, p = self.node_path[nid]
        self.tree.item(nid, text=("☑  " if p in self.marked else "☐  ") + tk_text_safe(p))

    def on_click(self, e):
        nid = self.tree.identify_row(e.y)
        if nid in self.node_path and self.tree.identify_column(e.x) == "#0":
            gi, p = self.node_path[nid]
            if p in self.marked:
                self.marked.discard(p)
            else:
                group = self.groups[gi][1]
                if all(x in self.marked for x in group if x != p):
                    info(self, "Debe quedar una copia", "No puedes marcar todas las copias: siempre queda al menos una.")
                    return
                self.marked.add(p)
            self._render(nid)
            self._upd()

    def mark_extra(self):
        """Marca todas las copias menos la más antigua de cada grupo."""
        for size, paths in self.groups:
            keep = min(paths, key=lambda p: os.path.getmtime(p) if os.path.exists(p) else 1e18)
            for p in paths:
                if p != keep:
                    self.marked.add(p)
                else:
                    self.marked.discard(p)
        for nid in self.node_path:
            self._render(nid)
        self._upd()

    def unmark(self):
        self.marked.clear()
        for nid in self.node_path:
            self._render(nid)
        self._upd()

    def _upd(self):
        size = sum(self.groups[gi][0] for nid, (gi, p) in self.node_path.items() if p in self.marked)
        self.sel_lbl.configure(text=f"{len(self.marked)} marcados · {fmt_size(size)}" if self.marked else "")

    def open_loc(self):
        sel = self.tree.selection()
        if sel and sel[0] in self.node_path:
            open_in_explorer(self.node_path[sel[0]][1])

    def delete(self):
        if not self.marked:
            info(self, "Nada marcado", "Marca con ☐ las copias que quieras borrar.")
            return
        lst = sorted(self.marked)
        preview = "\n".join(lst[:15]) + (f"\n... y {len(lst) - 15} más" if len(lst) > 15 else "")
        if not ask(self, f"¿Borrar {len(lst)} archivos duplicados?",
                   preview + "\n\nSe enviarán a la Papelera (podrás recuperarlos). En cada grupo queda al menos una copia.",
                   yes="Borrar", danger=True):
            return
        results, freed = [], 0
        for gi, (size, paths) in enumerate(self.groups):
            sel = [p for p in paths if p in self.marked]
            if not sel:
                continue
            try:
                r = duplicates.delete_selected(paths, sel)
            except ValueError as e:
                info(self, "Debe quedar una copia", str(e))
                continue
            results += r
            freed += size * sum(1 for _, ok, _ in r if ok)
        _log_action("Duplicados", results, freed)
        self.app.refresh_history()
        bad = [p for p, ok, _ in results if not ok]
        info(self, "Listo", f"Se enviaron a la Papelera {len(results) - len(bad)} archivos ({fmt_size(freed)})." +
             (f"\n{len(bad)} no se pudieron borrar (en uso)." if bad else ""))
        self.start()


# =================================================================== INICIO
class StartupPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.items = []
        PageHeader(self, "Inicio", "Programas que se abren solos al encender la PC. Desactivar los que no usas hace que "
                                   "Windows arranque más rápido. No se borra nada: puedes volver a activarlos.").pack(fill="x")
        tb = _toolbar(self)
        button(tb, "✔ Activar", lambda: self.set(True), "green", width=120).pack(side="left")
        button(tb, "✖ Desactivar", lambda: self.set(False), "danger", width=130).pack(side="left", padx=6)
        button(tb, "↻ Actualizar", self.load, "ghost", width=120).pack(side="left", padx=6)
        ctk.CTkLabel(tb, text="Impacto: estimación según el programa y su tamaño.", font=font(11),
                     text_color=MUTED).pack(side="left", padx=10)
        f, self.tree = make_tree(self, ("state", "name", "impact", "desc", "src"),
                                 ("Estado", "Programa", "Impacto", "Qué hace", "Origen"),
                                 (110, 200, 80, 430, 190), stretch_col="desc")
        f.pack(fill="both", expand=True)
        self.tree.tag_configure("off", foreground=MUTED)
        self.tree.bind("<Double-1>", lambda e: self.toggle())
        self.loaded = False

    def on_show(self):
        if not self.loaded:
            self.load()

    def load(self):
        self.loaded = True
        self.tree.delete(*self.tree.get_children())
        self.worker.start(startup.list_items, self.fill)

    def fill(self, items):
        self.items = items
        self.tree.delete(*self.tree.get_children())
        for i, it in enumerate(items):
            self.tree.insert("", "end", iid=str(i), tags=() if it.enabled else ("off",), values=(
                "● Activo" if it.enabled else "○ Desactivado", tk_text_safe(it.name), it.impact.capitalize(),
                tk_text_safe(it.description), it.source))

    def toggle(self):
        sel = self.tree.selection()
        if sel:
            self.set(not self.items[int(sel[0])].enabled)

    def set(self, enabled):
        sel = self.tree.selection()
        if not sel:
            info(self, "Elige un programa", "Selecciona un programa de la lista.")
            return
        errs = []
        for s in sel:
            it = self.items[int(s)]
            if "SecurityHealth" in it.name and not enabled:
                if not ask(self, "¿Desactivar Seguridad de Windows?", "Es el icono del antivirus de Windows. "
                           "Se recomienda dejarlo activo. ¿Desactivarlo igual?", yes="Desactivar", danger=True):
                    continue
            try:
                startup.set_enabled(it, enabled)
            except OSError as e:
                errs.append(f"{it.name}: {'se necesita administrador' if getattr(e, 'winerror', 0) == 5 else e}")
        self.fill(self.items)
        if errs:
            info(self, "Algunos no se cambiaron", "\n".join(errs))


# =================================================================== APPS
class AppsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.apps = []
        PageHeader(self, "Apps", "Programas instalados, de mayor a menor tamaño. Puedes desinstalar el que elijas con "
                                 "su desinstalador normal de Windows.").pack(fill="x")
        tb = _toolbar(self)
        self.search = ctk.CTkEntry(tb, width=280, height=36, placeholder_text="Buscar programa...", font=font(13))
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda e: self.fill())
        button(tb, "↻ Actualizar", self.load, "ghost", width=120).pack(side="left", padx=6)
        self.status = ctk.CTkLabel(tb, text="", font=font(12), text_color=MUTED)
        self.status.pack(side="left", padx=10)
        button(tb, "🗑 Desinstalar", self.uninstall, "danger", width=150).pack(side="right")
        f, self.tree = make_tree(self, ("name", "size", "pub", "ver"), ("Programa", "Tamaño", "Editor", "Versión"),
                                 (380, 110, 260, 140), anchors=("w", "e", "w", "w"), stretch_col="name")
        f.pack(fill="both", expand=True)
        self.loaded = False

    def on_show(self):
        if not self.loaded:
            self.load()

    def load(self):
        self.loaded = True
        self.status.configure(text="Cargando...")
        self.worker.start(apps_mod.list_apps, self._loaded)

    def _loaded(self, apps):
        self.apps = apps
        self.fill()
        missing = [a for a in apps if not a.size and a.location and os.path.isdir(a.location)]
        self.status.configure(text=f"{len(apps)} programas" + (" · calculando tamaños..." if missing else ""))

        def calc():
            for a in missing:
                a.size = apps_mod.folder_size(a.location)
            return True
        if missing:
            self.worker.start(calc, lambda _r: (self.apps.sort(key=lambda a: a.size, reverse=True), self.fill(),
                                                self.status.configure(text=f"{len(self.apps)} programas")))

    def fill(self):
        q = self.search.get().strip().lower()
        self.tree.delete(*self.tree.get_children())
        for i, a in enumerate(self.apps):
            if q and q not in a.name.lower() and q not in a.publisher.lower():
                continue
            self.tree.insert("", "end", iid=str(i), values=(tk_text_safe(a.name), fmt_size(a.size) if a.size else "—",
                                                            tk_text_safe(a.publisher), a.version))

    def uninstall(self):
        sel = self.tree.selection()
        if len(sel) != 1:
            info(self, "Elige un programa", "Selecciona un solo programa de la lista.")
            return
        a = self.apps[int(sel[0])]
        if not ask(self, "¿Desinstalar?", f"{a.name}\n{a.publisher}\n\nSe abrirá el desinstalador normal de este "
                   "programa. Sigue sus pasos para terminar.", yes="Abrir desinstalador", danger=True):
            return
        try:
            apps_mod.uninstall(a)
            self.status.configure(text=f"Se abrió el desinstalador de {a.name}. Al terminar, presiona «Actualizar».")
        except Exception as e:  # noqa: BLE001
            info(self, "No se pudo abrir el desinstalador", str(e))


# =================================================================== RESTAURACIÓN
class RestorePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.points = []
        PageHeader(self, "Restauración", "Antes de cada limpieza se crea un punto de restauración: si algo sale mal, "
                                         "puedes regresar la PC a como estaba. Aquí ves y administras esos puntos.").pack(fill="x")
        tb = _toolbar(self)
        self.btn_new = button(tb, "+ Crear punto ahora", self.create, "green", width=180)
        self.btn_new.pack(side="left")
        button(tb, "🗑 Borrar seleccionado", self.delete, "danger", width=190).pack(side="left", padx=6)
        button(tb, "↻ Actualizar", self.load, "ghost", width=120).pack(side="left", padx=6)
        button(tb, "Abrir «Restaurar sistema» de Windows", restore.open_system_restore, "ghost",
               width=280).pack(side="right")
        self.status = ctk.CTkLabel(self, text="", font=font(12), text_color=MUTED)
        self.status.pack(anchor="w", pady=(0, 4))
        f, self.tree = make_tree(self, ("seq", "date", "desc"), ("N°", "Fecha", "Descripción"),
                                 (70, 170, 600), anchors=("e", "w", "w"), stretch_col="desc")
        f.pack(fill="both", expand=True)
        ctk.CTkLabel(self, text="El punto más reciente siempre se conserva y no se puede borrar desde aquí.",
                     font=font(11), text_color=MUTED).pack(anchor="w", pady=6)
        self.loaded = False

    def on_show(self):
        if not self.loaded:
            self.load()

    def load(self):
        self.loaded = True
        if not self.app.admin:
            self.status.configure(text="Se necesitan permisos de administrador para ver los puntos de restauración.")
            return
        self.status.configure(text="Cargando...")
        self.worker.start(lambda: (restore.list_points(), restore.protection_enabled()), self.fill)

    def fill(self, r):
        self.points, prot = r
        self.tree.delete(*self.tree.get_children())
        for i, p in enumerate(self.points):
            d = p["date"].strftime("%d/%m/%Y %H:%M") if p["date"] else ""
            self.tree.insert("", "end", iid=str(i), values=(p["seq"], d, tk_text_safe(p["desc"]) +
                                                            ("   (más reciente, se conserva)" if i == 0 else "")))
        self.status.configure(text=f"{len(self.points)} puntos de restauración · Protección del sistema en C: "
                                   + ("activada" if prot else "DESACTIVADA"))

    def create(self):
        if not self.app.admin:
            info(self, "Se necesita administrador", "Abre el programa como administrador para crear puntos.")
            return
        self.btn_new.configure(state="disabled")
        self.status.configure(text="Creando punto de restauración (1-2 minutos)...")

        def work():
            return restore.create_point("PC Master Clear - punto manual")

        def done(r):
            ok, kind, msg, _point, _raw = r
            self.btn_new.configure(state="normal")
            if kind == "disabled" and not restore.blocked_by_policy():
                if choose(self, "Protección del sistema apagada",
                          "La Protección del sistema está apagada en tu disco C:, por eso Windows no puede crear "
                          "el punto de restauración.",
                          [("enable", "Activar la Protección del sistema", "primary"),
                           ("cancel", "Cancelar", "ghost")]) == "enable":
                    self.status.configure(text="Activando la Protección del sistema...")
                    self.worker.start(restore.enable_protection,
                                      lambda r2: (info(self, "Listo" if r2[0] else "No se pudo activar", r2[1]),
                                                  self.create() if r2[0] else self.load()))
                    return
            else:
                info(self, "Punto creado" if ok else "No se pudo crear", msg)
            self.load()
        self.worker.start(work, done)

    def delete(self):
        sel = self.tree.selection()
        if len(sel) != 1:
            info(self, "Elige un punto", "Selecciona un punto de restauración.")
            return
        i = int(sel[0])
        if i == 0:
            info(self, "Se conserva", "El punto más reciente siempre se conserva.")
            return
        p = self.points[i]
        if not ask(self, "¿Borrar este punto de restauración?",
                   f"N° {p['seq']} - {p['desc']}\n\nYa no podrás regresar la PC a ese momento.", yes="Borrar",
                   danger=True):
            return
        ok = restore.delete_point(p["seq"])
        info(self, "Borrado" if ok else "No se pudo borrar",
             "Punto de restauración borrado." if ok else "Windows no permitió borrar ese punto.")
        self.load()


# =================================================================== HISTORIAL
class HistoryPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.entries = []
        PageHeader(self, "Historial", "Cada limpieza queda anotada: cuándo fue, qué se borró y cuánto espacio se "
                                      "liberó.").pack(fill="x")
        tb = _toolbar(self)
        button(tb, "Ver registro de esta limpieza", self.open_log, "primary", width=230).pack(side="left")
        button(tb, "📂 Carpeta de registros", lambda: open_in_explorer(history.LOG_DIR), "ghost",
               width=190).pack(side="left", padx=6)
        self.total = ctk.CTkLabel(tb, text="", font=font(13, "bold"), text_color=GREEN)
        self.total.pack(side="right")
        f, self.tree = make_tree(self, ("date", "kind", "freed", "del", "skip"),
                                 ("Fecha", "Tipo", "Liberado", "Borrados", "Saltados"),
                                 (170, 120, 120, 100, 100), anchors=("w", "w", "e", "e", "e"))
        f.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_sel)
        self.detail = ctk.CTkTextbox(self, height=150, font=ctk.CTkFont("Consolas", 12), fg_color=CARD)
        self.detail.pack(fill="x", pady=(8, 0))
        self.refresh()

    def on_show(self):
        self.refresh()

    def refresh(self):
        self.entries = history.load()
        self.tree.delete(*self.tree.get_children())
        for i, e in enumerate(self.entries):
            self.tree.insert("", "end", iid=str(i), values=(e["fecha"], e["tipo"], e["liberado_txt"],
                                                            e["borrados"], e["saltados"]))
        tot = sum(e["liberado"] for e in self.entries)
        self.total.configure(text=f"Total liberado con PC Master Clear: {fmt_size(tot)}" if self.entries else
                             "Todavía no hay limpiezas.")

    def on_sel(self, _e=None):
        sel = self.tree.selection()
        if not sel:
            return
        e = self.entries[int(sel[0])]
        lines = [f"{e['fecha']} · {e['tipo']} · Liberado: {e['liberado_txt']}"]
        if e.get("punto_restauracion"):
            lines.append(f"Punto de restauración: {e['punto_restauracion']}")
        if e.get("extra"):
            lines.append(e["extra"])
        for c in e.get("categorias", []):
            lines.append(f"  {c['nombre']:<48} {fmt_size(c['liberado']):>10}   {c['borrados']} borrados, "
                         f"{c['saltados']} saltados")
        self.detail.delete("1.0", "end")
        self.detail.insert("end", tk_text_safe("\n".join(lines)))

    def open_log(self):
        sel = self.tree.selection()
        if not sel:
            info(self, "Elige una limpieza", "Selecciona una fila del historial.")
            return
        p = self.entries[int(sel[0])].get("registro")
        if p and os.path.exists(p):
            os.startfile(p)
        else:
            info(self, "Registro no encontrado", str(p))
