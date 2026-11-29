"""Pantallas: DISCO, DUPLICADOS, INICIO, APPS, RESTAURACIÓN, HISTORIAL."""
import os
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

from . import apps as apps_mod
from . import disk, duplicates, history, leftovers, restore, startup, uninstall_flow
from . import i18n
from .i18n import _, num
from .ui_common import (TAB_SELECTED, TAB_SELECTED_HOVER, CheckTable, Loading, Toolbar, check_images, ACCENT, CARD, CARD2, GREEN, LOG_BG, MUTED, TEXT, PageHeader, Worker, ask, button, c, choose,
                        fit_wrap, font, info, make_tree, tk_text_safe)
from .ui_leftovers import LeftoversFlow, ask_app_name
from .util import fmt_size, open_in_explorer


def _toolbar(parent):
    return Toolbar(parent)  # se acomoda al ancho (si no cabe, pasa a otra línea)


def _log_action(kind, items, freed):
    """Anota en el historial y en un registro lo que el usuario borró a mano."""
    slog = history.SessionLog(kind.lower())
    for p, ok, why in items:
        slog.write((_("A LA PAPELERA") + "  " if ok else _("NO SE PUDO ({why})", why=why) + "  ") + p)
    slog.close()
    done = sum(1 for _p, ok, _w in items if ok)
    history.add_entry(kind, freed, [{"nombre": kind, "liberado": freed, "borrados": done,
                                     "saltados": len(items) - done}], done, len(items) - done, slog.path,
                      extra=_("Enviado a la Papelera de reciclaje (se puede recuperar)"))


def _tabview(parent):
    return ctk.CTkTabview(parent, fg_color=CARD, segmented_button_selected_color=TAB_SELECTED,
                          segmented_button_selected_hover_color=TAB_SELECTED_HOVER, segmented_button_fg_color=CARD2,
                          segmented_button_unselected_color=CARD2, text_color=TEXT)


# =================================================================== DISCO
class DiskPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.scan = None
        self._paths = {}
        PageHeader(self, _("Disco"), _("Mira qué carpetas y archivos ocupan más espacio. Puedes abrir su ubicación o "
                                       "borrar un archivo que tú elijas (se envía a la Papelera).")).pack(fill="x")
        tb = _toolbar(self)
        self.path = ctk.CTkEntry(tb, width=260, height=36, font=font(13), fg_color=CARD, text_color=TEXT)
        self.path.insert(0, "C:\\")
        tb.add(self.path, side="left")
        tb.add(button(tb, _("Elegir..."), self.choose_dir, "ghost", width=90), side="left", padx=6)
        self.btn = tb.add(button(tb, _("Analizar disco"), self.start, "primary", width=170, icon="search"),
                          side="left", padx=6)
        self.status = ctk.CTkLabel(tb, text="", font=font(12), text_color=MUTED)
        tb.add(self.status, side="left", padx=10)
        fit_wrap(self.status, tb, pad=20)
        tabs = _tabview(self)
        tabs.pack(fill="both", expand=True)
        self.tab_dirs = _("Carpetas más grandes")
        self.tab_files = _("100 archivos más grandes")
        t1 = tabs.add(self.tab_dirs)
        t2 = tabs.add(self.tab_files)
        self.tabs = tabs
        f1, self.tree = make_tree(t1, ("size", "pct", "files"), (_("Tamaño"), _("% del total"), _("Archivos")),
                                  (120, 100, 100, 520), show="tree headings", anchors=("e", "e", "e"))
        self.tree.heading("#0", text=_("Carpeta"))
        f1.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewOpen>>", self.on_open)
        f2, self.ftree = make_tree(t2, ("size", "path"), (_("Tamaño"), _("Archivo")), (120, 760),
                                   anchors=("e", "w"), stretch_col="path")
        f2.pack(fill="both", expand=True)
        row = _toolbar(self)
        row.add(button(row, _("Abrir ubicación"), self.open_loc, "ghost", width=170, icon="folder"), side="left")
        row.add(button(row, _("Borrar archivo seleccionado"), self.delete, "danger", width=240, icon="trash"),
                side="left", padx=8)
        note = ctk.CTkLabel(row, text=_("Los archivos de Windows y de programas instalados no se pueden borrar desde aquí."),
                            font=font(11), text_color=MUTED)
        row.add(note, side="left", padx=8)
        fit_wrap(note, row, pad=16)

    def choose_dir(self):
        d = filedialog.askdirectory(parent=self, initialdir=self.path.get())
        if d:
            self.path.delete(0, "end")
            self.path.insert(0, os.path.normpath(d))

    def start(self):
        root = self.path.get().strip() or "C:\\"
        if not os.path.isdir(root):
            info(self, _("Carpeta no válida"), _("Escribe o elige una carpeta que exista."))
            return
        self.btn.configure(state="disabled")
        self.tree.delete(*self.tree.get_children())
        self.ftree.delete(*self.ftree.get_children())
        self._paths = {}
        s = disk.DiskScan(root)

        def prog(n, d):
            self.worker.post(lambda: self.status.configure(text=_("Analizando... {n} archivos", n=num(n))))
        self.worker.start(lambda: (s.run(prog), s)[1], self.done)

    def done(self, s):
        self.scan = s
        self.btn.configure(state="normal")
        total = s.dir_size.get(s.root, 0) or 1
        txt = _("Listo: {n} archivos, {size}", n=num(s.files), size=fmt_size(total))
        if s.errors:
            txt += " " + _("({n} carpetas sin acceso)", n=s.errors)
        self.status.configure(text=txt)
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
        pct = f"{size * 100 / total:.1f} %"
        nid = self.tree.insert(parent, "end", text=tk_text_safe(name), values=(
            fmt_size(size), pct if i18n.LANG == "en" else pct.replace(".", ","), s.dir_files.get(d, 0)))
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
            for ch in self.scan.sorted_children(d)[:300]:
                self._insert(nid, ch)

    def on_open(self, _e=None):
        self._fill(self.tree.focus())

    def _on_files_tab(self):
        return self.tabs.get() == self.tab_files

    def _selected_path(self):
        if self._on_files_tab():
            sel = self.ftree.selection()
            return self.ftree.item(sel[0], "values")[1] if sel else None
        sel = self.tree.selection()
        return self._paths.get(sel[0]) if sel else None

    def open_loc(self):
        p = self._selected_path()
        if p:
            open_in_explorer(p)

    def delete(self):
        if not self._on_files_tab():
            info(self, _("Elige un archivo"), _("Para borrar, ve a «100 archivos más grandes» y elige UN archivo."))
            return
        sel = self.ftree.selection()
        if len(sel) != 1:
            info(self, _("Elige un archivo"), _("Selecciona un solo archivo de la lista."))
            return
        p = self.ftree.item(sel[0], "values")[1]
        ok, why = disk.can_delete(p)
        if not ok:
            info(self, _("No se puede borrar"), why)
            return
        size = os.path.getsize(p)
        if not ask(self, _("¿Borrar este archivo?"),
                   f"{p}\n\n" + _("Tamaño: {size}", size=fmt_size(size)) + "\n\n" +
                   _("Se enviará a la Papelera de reciclaje (podrás recuperarlo mientras no la vacíes). Si es "
                     "demasiado grande para la Papelera, se borrará directamente."),
                   yes=_("Borrar"), danger=True):
            return
        ok, why = disk.delete(p)
        _log_action("Disco", [(p, ok, why)], size if ok else 0)
        self.app.refresh_history()
        if ok:
            self.ftree.delete(sel[0])
            info(self, _("Archivo borrado"), _("Se envió a la Papelera:") + f"\n{p}")
        else:
            info(self, _("No se pudo borrar"), f"{p}\n\n" + _("{why} (puede estar en uso).", why=why))


# =================================================================== DUPLICADOS
class DupPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.groups = []
        self.marked = set()
        self.node_path = {}
        PageHeader(self, _("Duplicados"), _("Busca archivos idénticos por su contenido (no solo por el nombre). Tú "
                                            "eliges cuáles borrar; siempre queda al menos una copia.")).pack(fill="x")
        top = ctk.CTkFrame(self, fg_color=CARD, corner_radius=12)
        top.pack(fill="x", pady=(10, 8))
        ctk.CTkLabel(top, text=_("Carpetas donde buscar:"), font=font(13, "bold"), text_color=TEXT).grid(
            row=0, column=0, sticky="w", padx=14, pady=(10, 2))
        self.folders_box = ctk.CTkTextbox(top, height=64, font=font(12), fg_color=LOG_BG, text_color=TEXT)
        self.folders_box.grid(row=1, column=0, rowspan=2, sticky="ew", padx=14, pady=(0, 10))
        top.grid_columnconfigure(0, weight=1)
        self.folders = duplicates.default_folders()
        self._show_folders()
        button(top, _("Agregar carpeta"), self.add, "ghost", width=150, height=30, icon="folder_plus").grid(row=1, column=1, padx=6)
        button(top, _("Quitar todas"), self.clear_folders, "ghost", width=150, height=30).grid(row=2, column=1, padx=6)
        self.btn = button(top, _("Buscar duplicados"), self.start, "primary", width=190, height=64, icon="search")
        self.btn.grid(row=1, column=2, rowspan=2, padx=(6, 14), pady=(0, 10))
        hint = ctk.CTkLabel(top, text=_("Por seguridad se saltan Windows, Archivos de programa, AppData, Documentos e "
                                        "Imágenes, salvo que agregues tú mismo esas carpetas. Se ignoran archivos de menos "
                                        "de 1 KB."),
                            font=font(11), text_color=MUTED, wraplength=800, justify="left")
        hint.grid(row=3, column=0, columnspan=3, sticky="w", padx=14, pady=(0, 10))
        fit_wrap(hint, top, pad=28, maxw=800)
        self.status = ctk.CTkLabel(self, text="", font=font(12), text_color=MUTED)
        self.status.pack(anchor="w")
        fit_wrap(self.status, self, pad=8)
        f, self.tree = make_tree(self, ("size", "date"), (_("Tamaño"), _("Modificado")), (110, 150, 640),
                                 show="tree headings", anchors=("e", "w"))
        self.tree.heading("#0", text=_("Grupo / archivo   (clic en la casilla para marcar)"), anchor="w")
        self.img_on, self.img_off = check_images(self, 18)
        f.pack(fill="both", expand=True)
        self.tree.bind("<Button-1>", self.on_click)
        row = _toolbar(self)
        row.add(button(row, _("Marcar copias extra"), self.mark_extra, "ghost", width=180), side="left")
        row.add(button(row, _("Desmarcar todo"), self.unmark, "ghost", width=140), side="left", padx=6)
        row.add(button(row, _("Abrir ubicación"), self.open_loc, "ghost", width=160, icon="folder"), side="left", padx=6)
        self.sel_lbl = ctk.CTkLabel(row, text="", font=font(12), text_color=MUTED)
        row.add(self.sel_lbl, side="left", padx=10)
        fit_wrap(self.sel_lbl, row, pad=20)
        row.add(button(row, _("Borrar marcados"), self.delete, "danger", width=180, icon="trash"), side="right")

    def _show_folders(self):
        self.folders_box.configure(state="normal")
        self.folders_box.delete("1.0", "end")
        self.folders_box.insert("end", "\n".join(self.folders) if self.folders
                                else _("(ninguna: agrega una carpeta)"))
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
            info(self, _("Agrega una carpeta"), _("Elige al menos una carpeta donde buscar."))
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
        self.status.configure(text=_("{n} grupos de duplicados · podrías liberar {size}", n=len(groups),
                                     size=fmt_size(waste)) if groups else _("No se encontraron duplicados."))
        for gi, (size, paths) in enumerate(groups[:2000]):
            gid = self.tree.insert("", "end", text=_("Grupo {g}: {n} copias de {name}", g=gi + 1, n=len(paths),
                                                     name=tk_text_safe(os.path.basename(paths[0]))),
                                   values=(fmt_size(size), ""), open=gi < 30)
            for p in paths:
                try:
                    dt = datetime.fromtimestamp(os.path.getmtime(p)).strftime("%d/%m/%Y %H:%M")
                except OSError:
                    dt = ""
                nid = self.tree.insert(gid, "end", text="  " + tk_text_safe(p), image=self.img_off,
                                       values=(fmt_size(size), dt))
                self.node_path[nid] = (gi, p)
        self._upd()

    def _render(self, nid):
        gi, p = self.node_path[nid]
        self.tree.item(nid, image=self.img_on if p in self.marked else self.img_off)

    def on_click(self, e):
        nid = self.tree.identify_row(e.y)
        if nid in self.node_path and self.tree.identify_column(e.x) == "#0":
            gi, p = self.node_path[nid]
            if p in self.marked:
                self.marked.discard(p)
            else:
                group = self.groups[gi][1]
                if all(x in self.marked for x in group if x != p):
                    info(self, _("Debe quedar una copia"),
                         _("No puedes marcar todas las copias: siempre queda al menos una."))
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
        self.sel_lbl.configure(text=_("{n} marcados · {size}", n=len(self.marked), size=fmt_size(size))
                               if self.marked else "")

    def open_loc(self):
        sel = self.tree.selection()
        if sel and sel[0] in self.node_path:
            open_in_explorer(self.node_path[sel[0]][1])

    def delete(self):
        if not self.marked:
            info(self, _("Nada marcado"), _("Marca con la casilla las copias que quieras borrar."))
            return
        lst = sorted(self.marked)
        preview = "\n".join(lst[:15]) + ("\n" + _("... y {n} más", n=len(lst) - 15) if len(lst) > 15 else "")
        if not ask(self, _("¿Borrar {n} archivos duplicados?", n=len(lst)),
                   preview + "\n\n" + _("Se enviarán a la Papelera (podrás recuperarlos). En cada grupo queda al "
                                        "menos una copia."),
                   yes=_("Borrar"), danger=True):
            return
        results, freed = [], 0
        for gi, (size, paths) in enumerate(self.groups):
            sel = [p for p in paths if p in self.marked]
            if not sel:
                continue
            try:
                r = duplicates.delete_selected(paths, sel)
            except ValueError:
                info(self, _("Debe quedar una copia"), _("Debe quedar al menos una copia de cada archivo."))
                continue
            results += r
            freed += size * sum(1 for _p, ok, _w in r if ok)
        _log_action("Duplicados", results, freed)
        self.app.refresh_history()
        bad = [p for p, ok, _w in results if not ok]
        msg = _("Se enviaron a la Papelera {n} archivos ({size}).", n=len(results) - len(bad), size=fmt_size(freed))
        if bad:
            msg += "\n" + _("{n} no se pudieron borrar (en uso).", n=len(bad))
        info(self, _("Listo"), msg)
        self.start()


# =================================================================== INICIO
class StartupPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.items = []
        PageHeader(self, _("Inicio"), _("Programas que se abren solos al encender la PC. Desactivar los que no usas "
                                        "hace que Windows arranque más rápido. No se borra nada: puedes volver a "
                                        "activarlos.")).pack(fill="x")
        tb = _toolbar(self)
        tb.add(button(tb, _("Activar"), lambda: self.set(True), "green", width=120, icon="check"), side="left")
        tb.add(button(tb, _("Desactivar"), lambda: self.set(False), "danger", width=130, icon="x"), side="left", padx=6)
        tb.add(button(tb, _("Actualizar"), self.load, "ghost", width=120, icon="refresh"), side="left", padx=6)
        impact = ctk.CTkLabel(tb, text=_("Impacto: estimación según el programa y su tamaño."), font=font(11),
                              text_color=MUTED)
        tb.add(impact, side="left", padx=10)
        fit_wrap(impact, tb, pad=20)
        f, self.tree = make_tree(self, ("state", "name", "impact", "desc", "src"),
                                 (_("Estado"), _("Programa"), _("Impacto"), _("Qué hace"), _("Origen")),
                                 (120, 200, 80, 420, 190), stretch_col="desc")
        f.pack(fill="both", expand=True)
        self.tree.tag_configure("off", foreground=c(MUTED))
        self.tree.bind("<Double-1>", lambda e: self.toggle())
        self._spinner = Loading(self, _("Cargando programas de inicio…"))
        self.loaded = False

    def theme_changed(self):
        self.tree.tag_configure("off", foreground=c(MUTED))

    def on_show(self):
        if not self.loaded:
            self.load()

    def load(self):
        self.loaded = True
        self.tree.delete(*self.tree.get_children())
        self._spinner.show(self.tree)
        self.worker.start(startup.list_items, self.fill, lambda e: self._spinner.hide())

    def fill(self, items):
        self._spinner.hide()
        self.items = items
        self.tree.delete(*self.tree.get_children())
        for i, it in enumerate(items):
            self.tree.insert("", "end", iid=str(i), tags=() if it.enabled else ("off",), values=(
                "● " + _("Activo") if it.enabled else "○ " + _("Desactivado"), tk_text_safe(it.name),
                _(it.impact.capitalize()), tk_text_safe(it.description), _(it.source)))

    def toggle(self):
        sel = self.tree.selection()
        if sel:
            self.set(not self.items[int(sel[0])].enabled)

    def set(self, enabled):
        sel = self.tree.selection()
        if not sel:
            info(self, _("Elige un programa"), _("Selecciona un programa de la lista."))
            return
        errs = []
        for s in sel:
            it = self.items[int(s)]
            if "SecurityHealth" in it.name and not enabled:
                if not ask(self, _("¿Desactivar Seguridad de Windows?"),
                           _("Es el icono del antivirus de Windows. Se recomienda dejarlo activo. ¿Desactivarlo igual?"),
                           yes=_("Desactivar"), danger=True):
                    continue
            try:
                startup.set_enabled(it, enabled)
            except OSError as e:
                errs.append(f"{it.name}: " + (_("se necesita administrador") if getattr(e, "winerror", 0) == 5
                                              else str(e)))
        self.fill(self.items)
        if errs:
            info(self, _("Algunos no se cambiaron"), "\n".join(errs))


# =================================================================== APPS
class AppsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.apps = []
        self.busy = False
        PageHeader(self, _("Apps"), _("Programas instalados, de mayor a menor tamaño. Marca con la casilla uno o "
                                      "varios programas y desinstálalos todos a la vez. Cada desinstalador se abre "
                                      "con sus pasos normales de Windows.")).pack(fill="x")
        tb = _toolbar(self)
        self.search = ctk.CTkEntry(tb, width=280, height=36, placeholder_text=_("Buscar programa..."), font=font(13),
                                   fg_color=CARD, text_color=TEXT)
        tb.add(self.search, side="left")
        self.search.bind("<KeyRelease>", lambda e: self.fill())
        tb.add(button(tb, _("Actualizar"), self.load, "ghost", width=120, icon="refresh"), side="left", padx=6)
        self.status = ctk.CTkLabel(tb, text="", font=font(12), text_color=MUTED)
        tb.add(self.status, side="left", padx=10)
        fit_wrap(self.status, tb, pad=20)
        self.btn_uninstall = tb.add(button(tb, _("Desinstalar seleccionados ({n})", n=0), self.uninstall, "danger",
                                           width=270, icon="trash"), side="right")
        tb.add(button(tb, _("Quitar selección"), lambda: self.table.select_none(), "ghost", width=160), side="right", padx=6)
        tb.add(button(tb, _("Seleccionar todo"), lambda: self.table.select_all(), "ghost", width=160), side="right", padx=6)
        tb.add(button(tb, _("Buscar residuos"), self.find_leftovers, "ghost", width=170, icon="search_file"),
               side="right", padx=6)
        self.table = CheckTable(self, ("size", "pub", "ver"), (_("Tamaño"), _("Editor"), _("Versión")),
                                (110, 260, 140, 380), ("e", "w", "w"),
                                _("Programa   (marca la casilla para elegir)"), self._sel_changed)
        self.tree = self.table.tree
        self.table.frame.pack(fill="both", expand=True)
        self._spinner = Loading(self, _("Cargando apps…"))
        self.loaded = False
        self._sel_changed()

    def on_show(self):
        if not self.loaded:
            self.load()

    def load(self):
        """Lee los programas en segundo plano (la ventana nunca se congela). Queda en memoria: al volver a
        la página aparece al instante; solo «Actualizar» la vuelve a leer."""
        self.loaded = True
        self.status.configure(text=_("Cargando..."))
        self._spinner.show(self.tree)
        self.worker.start(apps_mod.list_apps, self._loaded,
                          lambda e: (self._spinner.hide(), self.status.configure(text=_("Error: {e}", e=e))))

    def _count_text(self):
        return _("{n} programas", n=len(self.apps))

    def _loaded(self, apps):
        self._spinner.hide()
        self.apps = apps
        self.fill()
        missing = [a for a in apps if not a.size and a.location and os.path.isdir(a.location)]
        self.status.configure(text=self._count_text() + (" · " + _("calculando tamaños...") if missing else ""))

        def calc():
            for a in missing:
                a.size = apps_mod.folder_size(a.location)
            return True
        if missing:
            self.worker.start(calc, lambda _r: (self.apps.sort(key=lambda a: a.size, reverse=True), self.fill(),
                                                self.status.configure(text=self._count_text())))

    def fill(self):
        q = self.search.get().strip().lower()
        self.table.clear()
        for i, a in enumerate(self.apps):
            if q and q not in a.name.lower() and q not in a.publisher.lower():
                continue
            self.table.insert(str(i), tk_text_safe(a.name), (fmt_size(a.size) if a.size else "—",
                                                             tk_text_safe(a.publisher), a.version))
        self.table.refresh()

    def _sel_changed(self):
        """Botón «Desinstalar seleccionados (n)»: el número va en vivo y se apaga si no hay ninguno."""
        n = len(self.table.selected())
        self.btn_uninstall.configure(text=_("Desinstalar seleccionados ({n})", n=n),
                                     state="normal" if n and not self.busy else "disabled")

    @staticmethod
    def _is_installed(a, installed):
        return any(x.key == a.key and x.name == a.name for x in installed)

    def uninstall(self):
        """Desinstala TODOS los programas marcados (casilla, Ctrl+clic o Mayús+clic), uno por uno."""
        if self.busy:
            return
        sel = self.table.selected()
        if not sel:
            info(self, _("Elige un programa"), _("Marca con la casilla al menos un programa."))
            return
        chosen = [self.apps[int(s)] for s in sel]
        if len(chosen) == 1:
            a = chosen[0]
            msg_title = _("¿Desinstalar?")
            msg = f"{a.name}\n{a.publisher}\n\n" + _("Se abrirá el desinstalador normal de este programa. Sigue sus "
                                                      "pasos para terminar.")
            yes = _("Abrir desinstalador")
        else:
            msg_title = _("¿Desinstalar {n} programas?", n=len(chosen))
            msg = "\n".join("• " + a.name for a in chosen) + "\n\n" + \
                _("Se abrirá el desinstalador normal de cada programa, uno por uno y en este orden. Sigue sus pasos "
                  "para terminar cada uno.")
            yes = _("Desinstalar todos")
        if not ask(self, msg_title, msg, yes=yes, danger=True):
            return
        self.busy = True
        self._sel_changed()
        self._queue = chosen
        self._removed, self._kept = [], []
        self._last_installed = self.apps
        self._uninstall_next(0)

    def _uninstall_next(self, i):
        """Pasa al programa i de la cola (o termina si ya no quedan)."""
        if i >= len(self._queue):
            self._uninstall_finished()
            return
        a = self._queue[i]
        if len(self._queue) > 1:
            self.status.configure(text=_("Desinstalando {i} de {n}: {name}...", i=i + 1, n=len(self._queue), name=a.name))
        self._attempt(i, a, 0, 0)

    # --- un programa: intento(s) con el desinstalador normal
    def _attempt(self, i, a, done, fails):
        """`done` = intentos ya hechos con el desinstalador normal; `fails` = fallos ya ocurridos."""
        exe = uninstall_flow.uninstaller_exe(a.uninstall)
        if exe and not os.path.isfile(exe):
            return self._ask_failure(i, a, done + 1, fails + 1, "missing", exe)

        def find():
            return uninstall_flow.running_processes(a, exe)
        self.worker.start(find, lambda procs: self._ask_close(i, a, done, fails, exe, procs),
                          lambda e: self._launch(i, a, done, fails, exe))

    def _ask_close(self, i, a, done, fails, exe, procs):
        if not procs or not ask(self, _("El programa sigue abierto"),
                                _("El programa sigue abierto, ¿lo cierro para desinstalarlo?") + "\n\n" + a.name,
                                yes=_("Sí, cerrarlo"), no=_("No, seguir igual")):
            return self._launch(i, a, done, fails, exe)
        self.status.configure(text=_("Cerrando {name}...", name=a.name))
        self.worker.start(lambda: uninstall_flow.close_processes(procs),
                          lambda _still: self._launch(i, a, done, fails, exe),
                          lambda e: self._launch(i, a, done, fails, exe))

    def _launch(self, i, a, done, fails, exe):
        try:
            proc = apps_mod.uninstall(a)
        except Exception as e:  # noqa: BLE001
            return self._ask_failure(i, a, done + 1, fails + 1, "launch", str(e))
        self.status.configure(text=_("Esperando a que termine el desinstalador de {name}...", name=a.name))

        def wait():
            leftovers.wait_for_uninstaller(
                proc, still_installed=lambda: self._is_installed(a, apps_mod.list_apps()),
                grace=uninstall_flow.REGISTRY_WAIT_SECONDS)
            return apps_mod.list_apps()

        def done_wait(now):
            self._last_installed = now
            self.apps = now
            self.fill()
            if self._is_installed(a, now):
                return self._ask_failure(i, a, done + 1, fails + 1, "registered", "")
            self._removed.append(a)
            self._uninstall_next(i + 1)

        def failed_wait(e):
            self._ask_failure(i, a, done + 1, fails + 1, "wait", str(e))
        self.worker.start(wait, done_wait, failed_wait)

    def _reason(self, kind, detail):
        """Motivo real, en una frase (sirve en el diálogo y en el resumen)."""
        if kind == "missing":
            return _("no se pudo abrir el desinstalador: no existe el archivo {p}", p=detail)
        if kind == "launch":
            return _("no se pudo abrir el desinstalador ({e})", e=detail)
        if kind == "registered":
            return _("el desinstalador terminó, pero el programa sigue registrado en Windows (se esperaron {n} minutos)",
                     n=uninstall_flow.REGISTRY_WAIT_SECONDS // 60)
        if kind == "wait":
            return _("no se pudo comprobar si el programa se quitó ({e})", e=detail)
        return _("no se pudo forzar la desinstalación ({e})", e=detail or _("error desconocido"))

    def _ask_failure(self, i, a, attempts, fails, kind, detail):
        """Un intento falló: muestra el motivo real con Reintentar / Forzar / Cancelar."""
        why = self._reason(kind, detail)
        forceable = uninstall_flow.force_allowed(a)
        opts = uninstall_flow.dialog_options(attempts, fails, forceable)
        labels = {"retry": (_("Reintentar"), "primary"), "force": (_("Forzar desinstalación"), "danger"),
                  "cancel": (_("Cancelar"), "ghost")}
        body = [_("Motivo: {why}.", why=why), _("Intento {n} de {max}.", n=attempts,
                                                 max=uninstall_flow.MAX_ATTEMPTS)]
        if "retry" not in opts:
            body.append(_("No se vuelve a lanzar el desinstalador."))
        if "force" in opts:
            body.append(_("«Forzar desinstalación» borra la entrada del programa en el registro de Windows y su "
                          "carpeta de instalación (la carpeta va a la Papelera). No ejecuta el desinstalador del "
                          "programa, así que sus archivos sueltos o configuraciones pueden quedar. Úsalo solo si el "
                          "desinstalador normal ya falló."))
        elif fails >= uninstall_flow.FORCE_AFTER_FAILS:
            body.append(_("No se ofrece «Forzar desinstalación»: la carpeta de instalación no es segura de borrar."))
        choice = choose(self, _("No se pudo desinstalar «{name}»", name=a.name), "\n\n".join(body),
                        [(k, labels[k][0], labels[k][1]) for k in opts])
        if choice == "retry":
            return self._attempt(i, a, attempts, fails)
        if choice == "force":
            return self._force(i, a, attempts, fails, kind, detail)
        self._kept.append((a, why))
        self._uninstall_next(i + 1)

    def _force(self, i, a, attempts, fails, kind, detail):
        """«Forzar desinstalación»: confirmación aparte; luego borra solo lo seguro y vuelve a listar."""
        if not ask(self, _("¿Forzar la desinstalación?"),
                   _("Se borrará la entrada de «{name}» en el registro de Windows y su carpeta de instalación. La "
                     "carpeta va a la Papelera; la entrada del registro no se puede recuperar desde el programa.",
                     name=a.name), yes=_("Forzar"), danger=True):
            return self._ask_failure(i, a, attempts, fails, kind, detail)
        self.status.configure(text=_("Forzando la desinstalación de {name}...", name=a.name))

        def work():
            res = uninstall_flow.force_remove(a)
            self._log_forced(a, res)
            return res, apps_mod.list_apps()

        def done_force(r):
            res, now = r
            self._last_installed = now
            self.apps = now
            self.fill()
            if self._is_installed(a, now):
                self._kept.append((a, self._reason("force", res.get("key_error", ""))))
            else:
                self._removed.append(a)
            self._uninstall_next(i + 1)

        def failed_force(e):
            self._kept.append((a, self._reason("force", str(e))))
            self._uninstall_next(i + 1)
        self.worker.start(work, done_force, failed_force)

    @staticmethod
    def _log_forced(a, res):
        """Anota en el historial y en un registro lo que hizo «Forzar desinstalación»."""
        import winreg
        hive = "HKCU" if a.hive == winreg.HKEY_CURRENT_USER else "HKLM"
        slog = history.SessionLog("desinstalacion_forzada")
        slog.write(_("Desinstalación FORZADA: {name}", name=a.name))
        slog.write(f"{hive}\\{uninstall_flow.UNINSTALL}\\{a.key}")
        slog.write((_("Entrada del registro borrada") if res["key_ok"] else
                    _("NO se pudo borrar la entrada del registro ({e})", e=res["key_error"])))
        if res["folder"] is None:
            slog.write(_("Sin carpeta de instalación"))
        elif res["folder"]:
            slog.write(_("A LA PAPELERA") + f"  {a.location}")
        else:
            slog.write(_("NO SE PUDO ({why})", why=res["folder_error"]) + f"  {a.location}")
        for lnk in res["shortcuts"]:
            slog.write(_("A LA PAPELERA") + f"  {lnk}")
        slog.close()
        ok = bool(res["key_ok"])
        history.add_entry("Desinstalación forzada", 0, [{"nombre": a.name, "liberado": 0, "borrados": 1 if ok else 0,
                                                       "saltados": 0 if ok else 1}], 1 if ok else 0,
                          0 if ok else 1, slog.path, None,
                          extra=_("Entrada del registro quitada a la fuerza, sin el desinstalador del programa"))

    def _uninstall_finished(self):
        """Resumen y luego búsqueda de residuos de los que SÍ se desinstalaron (uno tras otro)."""
        removed, kept, n = self._removed, self._kept, len(self._queue)
        if n == 1:
            if kept:
                self.status.configure(text=_("{name} sigue instalada: {why}. No se buscaron residuos.",
                                             name=kept[0][0].name, why=kept[0][1]))
        else:
            self.status.configure(text=_("Listo: se desinstalaron {ok} de {n} programas.", ok=len(removed), n=n))
            parts = []
            if removed:
                parts.append(_("Se desinstalaron ({n}):", n=len(removed)) + "\n" +
                             "\n".join("• " + a.name for a in removed))
            if kept:
                parts.append(_("Quedaron instalados ({n}):", n=len(kept)) + "\n" +
                             "\n".join(f"• {a.name}: {why}" for a, why in kept))
            if removed:
                parts.append(_("Ahora se buscarán los residuos de los programas que se desinstalaron."))
            info(self, _("Resumen de la desinstalación"), "\n\n".join(parts))
        self._leftovers_chain(removed, self._last_installed, 0)

    def _leftovers_chain(self, removed, installed, k):
        if k >= len(removed):
            self.busy = False
            self._sel_changed()
            return
        a = removed[k]
        LeftoversFlow(self, self.worker, a.name, a.publisher, a.location, installed,
                      on_done=lambda go_on: self._leftovers_chain(removed, installed,
                                                                  k + 1 if go_on else len(removed))).start()

    def find_leftovers(self):
        """Buscar residuos de una app que ya se desinstaló antes (sin usar este programa)."""
        name = ask_app_name(self)
        if not name:
            return
        if self.apps:
            self._find_leftovers_with(name, self.apps)
        else:  # la lista todavía no se leyó: se lee en segundo plano
            self.status.configure(text=_("Cargando..."))
            self.worker.start(apps_mod.list_apps, lambda inst: self._find_leftovers_with(name, inst))

    def _find_leftovers_with(self, name, installed):
        same = [x for x in installed if leftovers.name_matches(x.name, name) or leftovers.norm(x.name) ==
                leftovers.norm(name)]
        if same:
            info(self, _("Esa app sigue instalada"),
                 _("«{name}» todavía está instalada. Desinstálala primero con el botón «Desinstalar»; al terminar se "
                   "buscarán sus residuos automáticamente.", name=same[0].name))
            return
        LeftoversFlow(self, self.worker, name, "", "", installed).start()


# =================================================================== RESTAURACIÓN
class RestorePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.points = []
        PageHeader(self, _("Restauración"), _("Antes de cada limpieza se crea un punto de restauración: si algo sale "
                                              "mal, puedes regresar la PC a como estaba. Aquí ves y administras esos "
                                              "puntos.")).pack(fill="x")
        tb = _toolbar(self)
        self.btn_new = tb.add(button(tb, _("Crear punto ahora"), self.create, "green", width=190, icon="clock_plus"),
                              side="left")
        tb.add(button(tb, _("Borrar seleccionado"), self.delete, "danger", width=190, icon="trash"), side="left", padx=6)
        tb.add(button(tb, _("Actualizar"), self.load, "ghost", width=120, icon="refresh"), side="left", padx=6)
        tb.add(button(tb, _("Abrir «Restaurar sistema» de Windows"), restore.open_system_restore, "ghost",
                      width=280), side="right")
        self.status = ctk.CTkLabel(self, text="", font=font(12), text_color=MUTED)
        self.status.pack(anchor="w", pady=(0, 4))
        fit_wrap(self.status, self, pad=8)
        f, self.tree = make_tree(self, ("seq", "date", "desc"), (_("N°"), _("Fecha"), _("Descripción")),
                                 (70, 170, 600), anchors=("e", "w", "w"), stretch_col="desc")
        f.pack(fill="both", expand=True)
        note = ctk.CTkLabel(self, text=_("El punto más reciente siempre se conserva y no se puede borrar desde aquí."),
                            font=font(11), text_color=MUTED)
        note.pack(anchor="w", pady=6)
        fit_wrap(note, self, pad=8)
        self.loaded = False

    def on_show(self):
        if not self.loaded:
            self.load()

    def load(self):
        self.loaded = True
        if not self.app.admin:
            self.status.configure(text=_("Se necesitan permisos de administrador para ver los puntos de "
                                         "restauración."))
            return
        self.status.configure(text=_("Cargando..."))
        self.worker.start(lambda: (restore.list_points(), restore.protection_enabled()), self.fill)

    def fill(self, r):
        self.points, prot = r
        self.tree.delete(*self.tree.get_children())
        for i, p in enumerate(self.points):
            d = p["date"].strftime("%d/%m/%Y %H:%M") if p["date"] else ""
            self.tree.insert("", "end", iid=str(i), values=(
                p["seq"], d, tk_text_safe(p["desc"]) + ("   " + _("(más reciente, se conserva)") if i == 0 else "")))
        self.status.configure(text=_("{n} puntos de restauración · Protección del sistema en C: {state}",
                                     n=len(self.points), state=_("activada") if prot else _("DESACTIVADA")))

    def create(self):
        if not self.app.admin:
            info(self, _("Se necesita administrador"), _("Abre el programa como administrador para crear puntos."))
            return
        self.btn_new.configure(state="disabled")
        self.status.configure(text=_("Creando punto de restauración (1-2 minutos)..."))

        def work():
            return restore.create_point("PC Master Clear - punto manual")

        def done(r):
            ok, kind, msg, _pt, _raw = r
            self.btn_new.configure(state="normal")
            if kind == "disabled" and not restore.blocked_by_policy():
                if choose(self, _("Protección del sistema apagada"),
                          _("La Protección del sistema está apagada en tu disco C:, por eso Windows no puede crear "
                            "el punto de restauración."),
                          [("enable", _("Activar la Protección del sistema"), "primary"),
                           ("cancel", _("Cancelar"), "ghost")]) == "enable":
                    self.status.configure(text=_("Activando la Protección del sistema..."))
                    self.worker.start(restore.enable_protection,
                                      lambda r2: (info(self, _("Listo") if r2[0] else _("No se pudo activar"), r2[1]),
                                                  self.create() if r2[0] else self.load()))
                    return
            else:
                info(self, _("Punto creado") if ok else _("No se pudo crear"), msg)
            self.load()
        self.worker.start(work, done)

    def delete(self):
        sel = self.tree.selection()
        if len(sel) != 1:
            info(self, _("Elige un punto"), _("Selecciona un punto de restauración."))
            return
        i = int(sel[0])
        if i == 0:
            info(self, _("Se conserva"), _("El punto más reciente siempre se conserva."))
            return
        p = self.points[i]
        if not ask(self, _("¿Borrar este punto de restauración?"),
                   _("N° {seq} - {desc}", seq=p["seq"], desc=p["desc"]) + "\n\n" +
                   _("Ya no podrás regresar la PC a ese momento."), yes=_("Borrar"), danger=True):
            return
        ok = restore.delete_point(p["seq"])
        info(self, _("Borrado") if ok else _("No se pudo borrar"),
             _("Punto de restauración borrado.") if ok else _("Windows no permitió borrar ese punto."))
        self.load()


# =================================================================== HISTORIAL
class HistoryPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.entries = []
        PageHeader(self, _("Historial"), _("Cada limpieza queda anotada: cuándo fue, qué se borró y cuánto espacio "
                                           "se liberó.")).pack(fill="x")
        tb = _toolbar(self)
        tb.add(button(tb, _("Ver registro de esta limpieza"), self.open_log, "primary", width=230), side="left")
        tb.add(button(tb, _("Carpeta de registros"), lambda: open_in_explorer(history.LOG_DIR), "ghost",
                      width=190, icon="folder"), side="left", padx=6)
        self.total = ctk.CTkLabel(tb, text="", font=font(13, "bold"), text_color=GREEN)
        tb.add(self.total, side="right")
        f, self.tree = make_tree(self, ("date", "kind", "freed", "del", "skip"),
                                 (_("Fecha"), _("Tipo"), _("Liberado"), _("Borrados"), _("Saltados")),
                                 (170, 120, 120, 100, 100), anchors=("w", "w", "e", "e", "e"))
        f.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_sel)
        self.detail = ctk.CTkTextbox(self, height=150, font=ctk.CTkFont("Consolas", 12), fg_color=CARD,
                                     text_color=TEXT)
        self.detail.pack(fill="x", pady=(8, 0))
        self.refresh()

    def on_show(self):
        self.refresh()

    def refresh(self):
        self.entries = history.load()
        self.tree.delete(*self.tree.get_children())
        for i, e in enumerate(self.entries):
            self.tree.insert("", "end", iid=str(i), values=(e["fecha"], _(e["tipo"]), fmt_size(e["liberado"]),
                                                            e["borrados"], e["saltados"]))
        tot = sum(e["liberado"] for e in self.entries)
        self.total.configure(text=_("Total liberado con PC Master Clear: {size}", size=fmt_size(tot))
                             if self.entries else _("Todavía no hay limpiezas."))

    def on_sel(self, _e=None):
        sel = self.tree.selection()
        if not sel:
            return
        e = self.entries[int(sel[0])]
        lines = [f"{e['fecha']} · {_(e['tipo'])} · " + _("Liberado: {size}", size=fmt_size(e["liberado"]))]
        if e.get("punto_restauracion"):
            lines.append(_("Punto de restauración: {p}", p=e["punto_restauracion"]))
        if e.get("extra"):
            lines.append(e["extra"])
        for cat in e.get("categorias", []):
            lines.append(f"  {_(cat['nombre']):<48} {fmt_size(cat['liberado']):>10}   " +
                         _("{d} borrados, {s} saltados", d=cat["borrados"], s=cat["saltados"]))
        self.detail.delete("1.0", "end")
        self.detail.insert("end", tk_text_safe("\n".join(lines)))

    def open_log(self):
        sel = self.tree.selection()
        if not sel:
            info(self, _("Elige una limpieza"), _("Selecciona una fila del historial."))
            return
        p = self.entries[int(sel[0])].get("registro")
        if p and os.path.exists(p):
            os.startfile(p)
        else:
            info(self, _("Registro no encontrado"), str(p))
