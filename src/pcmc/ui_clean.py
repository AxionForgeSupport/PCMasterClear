"""Pantalla principal: LIMPIEZA."""
import os
from tkinter import filedialog

import customtkinter as ctk

from . import cleaner, history, icons, medicion, restore
from .i18n import _, num
from .ui_common import (ACCENT, BG, BORDER, CARD, CARD2, GREEN, LOG_BG, LOG_TEXT, MUTED, RED, TEXT, WARN_BG,
                        WARN_TEXT, YELLOW, Coalescer, Worker, ask, button, choose, confirm_risk, fit_wrap, icon_label, font, info, make_tree,
                        small_button, tk_text_safe)
from .util import disk_free, fmt_size, open_in_explorer, relaunch_as_admin


def nothing_text():
    return _("0 MB, nada que limpiar")


# v1.0.46: «Ordenar por» de las listas de «Ver lista». Se guarda aquí (no en cada ventana) para que la elección
# del encabezado de «Categorías» valga para todas las listas. Cambiarla solo reordena lo que se ve: qué categorías
# están marcadas para limpiar vive en CategoryRow.var y en cat.items, que esto nunca toca.
ORDEN = {"campo": "size", "asc": False}  # por defecto, lo de siempre: el más grande primero
CAMPOS_ORDEN = ("name", "size", "date")
NOMBRES_CAMPO = {"name": "Nombre", "size": "Tamaño", "date": "Fecha de modificación"}


def _fecha_de(item):
    """Fecha real de modificación del elemento (segundos). Lo que no es un archivo o carpeta (acciones, papelera)
    o ya no existe devuelve 0.0, o sea «sin fecha»."""
    if item.kind not in ("file", "tree"):
        return 0.0
    try:
        return os.path.getmtime(item.path)
    except (OSError, ValueError):
        return 0.0


def ordenar_items(items, campo="size", asc=False):
    """Lista nueva con los elementos ordenados (no modifica la original).
    name: sin distinguir mayúsculas; size: bytes reales; date: fecha real de modificación. Empates por nombre."""
    if campo == "name":
        clave = lambda i: i.display.casefold()
    elif campo == "date":
        fechas = {id(i): _fecha_de(i) for i in items}
        clave = lambda i: (fechas[id(i)], i.display.casefold())
    else:
        clave = lambda i: (i.size, i.display.casefold())
    return sorted(items, key=clave, reverse=not asc)


def fecha_de_categoria(cat):
    """Fecha de modificación más reciente entre los elementos de la categoría; 0.0 = sin ninguna."""
    return max((_fecha_de(i) for i in cat.items), default=0.0)


def ordenar_categorias(cats, campo="size", asc=False, fechas=None):
    """Orden de las tarjetas de la vista principal (v1.0.47). Lista nueva; no cambia nada de las categorías.
    size: cat.size (bytes ya medidos); name: nombre visible sin distinguir mayúsculas; date: la fecha más reciente
    de sus archivos (fechas = {cat.id: fecha}); las categorías sin fecha van siempre al final."""
    nombre = lambda c: _(c.name).casefold()
    if campo == "name":
        return sorted(cats, key=nombre, reverse=not asc)
    if campo == "date":
        fechas = fechas or {}
        con = [c for c in cats if fechas.get(c.id, 0.0) > 0]
        sin = sorted((c for c in cats if fechas.get(c.id, 0.0) <= 0), key=nombre)
        return sorted(con, key=lambda c: (fechas[c.id], nombre(c)), reverse=not asc) + sin
    return sorted(cats, key=lambda c: (c.size, nombre(c)), reverse=not asc)


class CategoryRow(ctk.CTkFrame):
    def __init__(self, parent, cat, on_view, on_change):
        super().__init__(parent, fg_color=CARD, corner_radius=10)
        self.cat = cat
        self.var = ctk.BooleanVar(value=cat.default)
        self.grid_columnconfigure(1, weight=1)
        self.chk = ctk.CTkCheckBox(self, text="", variable=self.var, width=24, checkbox_width=22, checkbox_height=22,
                                   fg_color=ACCENT, hover_color=ACCENT, border_color=BORDER,
                                   command=on_change)
        self.chk.grid(row=0, column=0, rowspan=2, padx=(12, 4), pady=10)
        title = _(cat.name) + ("  " if cat.warning else "")
        self.title_lbl = ctk.CTkLabel(self, text=title, font=font(14, "bold"), text_color=TEXT, anchor="w",
                                      justify="left", wraplength=220,
                                      image=icons.icon("warning", 16, "warn") if cat.warning else None,
                                      compound="right")
        self.title_lbl.grid(
            row=0, column=1, sticky="w", pady=(8, 0))
        self.desc = ctk.CTkLabel(self, text=_(cat.desc), font=font(11), text_color=MUTED, anchor="w", justify="left",
                                 wraplength=300)
        self.desc.grid(row=1, column=1, sticky="w", pady=(0, 8))
        self.size = ctk.CTkLabel(self, text="—", font=font(14, "bold"), text_color=MUTED, width=150, anchor="e")
        self.size.grid(row=0, column=2, padx=(6, 6), pady=(8, 0), sticky="e")
        self.view = small_button(self, _("Ver lista"), lambda: on_view(cat))
        self.view.grid(row=1, column=2, padx=(6, 12), pady=(0, 8), sticky="e")
        self._wrap = 0
        # Los eventos de tamaño se agrupan: al arrastrar el borde, un solo ajuste al soltar (ver Coalescer)
        self._fit_soon = Coalescer(self, self._fit_text)
        self.bind("<Configure>", self._fit_soon)

    def _fit_text(self, event=None):
        """Ajusta el ancho del texto al espacio real de la fila (así nada queda cortado).
        Solo depende del ANCHO de la fila: así cambiar un texto no provoca una cadena de redibujos."""
        width = self.winfo_width()
        if abs(width - self._wrap) <= 4:
            return
        self._wrap = width
        w = max(140, width - 150 - 76)  # 150 = columna del tamaño (ancho fijo)
        self.title_lbl.configure(wraplength=w - 24)
        self.desc.configure(wraplength=w)

    def refresh(self):
        c = self.cat
        if not c.scanned:
            self.size.configure(text="—", text_color=MUTED)
            self.desc.configure(text=_(c.desc))
            return
        if c.id == "dism":
            self.size.configure(text=_("Se mide al limpiar"), text_color=YELLOW)
        elif c.size == 0 and not c.items:
            self.size.configure(text=nothing_text(), text_color=MUTED)
        else:
            self.size.configure(text=fmt_size(c.size), text_color=GREEN)
        d = _(c.desc) + (f"\n{c.note}" if c.note and c.id != "dism" else "")
        self.desc.configure(text=d)


def show_item_list(parent, title, groups, warnings=None, confirm_text=None, confirm_icon=None):
    """Ventana con la lista EXACTA de lo que se va a borrar.
    groups = [(nombre, [Item])]. Si confirm_text, muestra botón de confirmar y devuelve True/False."""
    dlg = ctk.CTkToplevel(parent)
    dlg.title(title)
    dlg.configure(fg_color=BG)
    dlg.geometry("980x640")
    dlg.transient(parent.winfo_toplevel())
    res = {"v": False}
    total = sum(sum(i.size for i in items) for _n, items in groups)
    count = sum(len(items) for _n, items in groups)
    ctk.CTkLabel(dlg, text=title, font=font(19, "bold"), text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 2))
    resumen = ctk.CTkLabel(dlg, text=_("{n} elementos", n=num(count)) + f" · {fmt_size(total)}   " +
                           _("(haz doble clic en una categoría para ver cada archivo)"),
                           font=font(12), text_color=MUTED)
    resumen.pack(anchor="w", padx=20)
    fit_wrap(resumen, dlg, pad=40)
    frame, tree = make_tree(dlg, ("size",), (_("Tamaño"),), (120, 760), show="tree headings", anchors=("e",))
    tree.heading("#0", text=_("Qué se borra"))
    lazy = {}
    for name, items in groups:
        nid = tree.insert("", "end", text=f"{name}  (" + _("{n} elementos", n=num(len(items))) + ")",
                          values=(fmt_size(sum(i.size for i in items)),))
        if items:
            tree.insert(nid, "end", text=_("cargando..."))
            lazy[nid] = items

    def on_open(_e=None):
        nid = tree.focus()
        if nid in lazy:
            items = lazy.pop(nid)
            tree.delete(*tree.get_children(nid))
            for it in ordenar_items(items, ORDEN["campo"], ORDEN["asc"]):
                tree.insert(nid, "end", text=tk_text_safe(it.display), values=(fmt_size(it.size),))
    tree.bind("<<TreeviewOpen>>", on_open)

    agree = ctk.BooleanVar(value=not warnings)
    bottom = ctk.CTkFrame(dlg, fg_color="transparent")
    bottom.pack(side="bottom", fill="x", padx=20, pady=(0, 16))
    if warnings:
        wbox = ctk.CTkFrame(dlg, fg_color=WARN_BG, corner_radius=10)
        wbox.pack(side="bottom", fill="x", padx=20, pady=(0, 10))
        for w in warnings:
            aviso = icon_label(wbox, w, "warning", 18, "danger", font=font(12), text_color=WARN_TEXT, justify="left",
                               wraplength=900, anchor="w")
            aviso.pack(anchor="w", padx=14, pady=(8, 0))
            fit_wrap(aviso, wbox, pad=40, maxw=900)
        ctk.CTkCheckBox(wbox, text=_("Entiendo lo anterior y quiero continuar"), variable=agree,
                        font=font(12, "bold"), text_color=TEXT, fg_color=RED, hover_color=RED,
                        command=lambda: upd()).pack(anchor="w", padx=14, pady=10)
    # La tabla va al final: es la que se achica, para que los avisos y los botones nunca queden cortados.
    frame.pack(fill="both", expand=True, padx=20, pady=10)

    def export():
        p = filedialog.asksaveasfilename(parent=dlg, defaultextension=".txt",
                                         initialfile=_("lista_a_borrar") + ".txt",
                                         filetypes=[(_("Texto"), "*.txt")])
        if not p:
            return
        with open(p, "w", encoding="utf-8") as f:
            for name, items in groups:
                f.write(f"== {name} (" + _("{n} elementos", n=len(items)) +
                        f", {fmt_size(sum(i.size for i in items))})\n")
                for it in items:
                    f.write(f"{fmt_size(it.size):>10}  {it.display}\n")
        info(dlg, _("Lista guardada"), p)

    def done(v):
        res["v"] = v
        dlg.grab_release()
        dlg.destroy()

    button(bottom, _("Guardar lista en archivo"), export, "ghost", width=200).pack(side="left")
    if confirm_text:
        btn = button(bottom, confirm_text, lambda: done(True), "green", width=220, height=42, big=True,
                     icon=confirm_icon)
        btn.pack(side="right")
        button(bottom, _("Cancelar"), lambda: done(False), "ghost", width=120, height=42).pack(side="right", padx=10)

        def upd():
            btn.configure(state="normal" if agree.get() else "disabled")
        upd()
    else:
        def upd():
            pass
        button(bottom, _("Cerrar"), lambda: done(False), "ghost", width=120).pack(side="right")
    dlg.protocol("WM_DELETE_WINDOW", lambda: done(False))
    dlg.after(80, dlg.grab_set)
    dlg.after(90, dlg.focus_force)
    parent.wait_window(dlg)
    return res["v"]


class CleanPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.cats = cleaner.all_categories()
        self.busy = False
        self._cancel = False

        # --- Encabezado: espacio total + botones grandes
        top = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14)
        top.pack(fill="x", pady=(0, 12))
        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", padx=20, pady=14)
        ctk.CTkLabel(left, text=_("Tamaño total encontrado (estimación)"), font=font(13), text_color=MUTED).pack(anchor="w")
        self.total = ctk.CTkLabel(left, text=_("Presiona «Analizar»"), font=font(30, "bold"), text_color=TEXT)
        self.total.pack(anchor="w")
        self.free_lbl = ctk.CTkLabel(left, text=self._free_text(disk_free()), font=font(12), text_color=MUTED)
        self.free_lbl.pack(anchor="w")
        self.btn_clean = button(top, _("Limpiar"), self.on_clean, "green", width=190, height=56, big=True, icon="broom")
        self.btn_clean.pack(side="right", padx=(8, 20), pady=14)
        self.btn_scan = button(top, _("Analizar"), self.on_scan, "primary", width=190, height=56, big=True, icon="search")
        self.btn_scan.pack(side="right", padx=8, pady=14)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True)
        # "uniform": el ancho de las columnas depende solo de la proporción 3:2, no del texto que muestran.
        # Antes, cada cambio del estado ("Analizando: …") movía las columnas y redibujaba las 25 categorías.
        body.grid_columnconfigure(0, weight=3, uniform="cuerpo")
        body.grid_columnconfigure(1, weight=2, uniform="cuerpo")
        body.grid_rowconfigure(0, weight=1)

        # --- Izquierda: categorías
        lw = ctk.CTkFrame(body, fg_color="transparent")
        lw.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        sel = ctk.CTkFrame(lw, fg_color="transparent")
        sel.pack(fill="x", pady=(0, 6))
        self.fila_sel = ctk.CTkFrame(sel, fg_color="transparent")
        self.fila_sel.pack(side="top", fill="x")
        self.lbl_cat = ctk.CTkLabel(self.fila_sel, text=_("Categorías"), font=font(15, "bold"), text_color=TEXT)
        self.lbl_cat.pack(side="left")
        self.btn_ninguna = small_button(self.fila_sel, _("Ninguna"), lambda: self.select_all(False), width=70)
        self.btn_reco = small_button(self.fila_sel, _("Recomendadas"), self.select_default, width=100)
        # v1.0.46: «Ordenar por» a la derecha de «Ninguna», en la misma fila
        self.caja_orden = ctk.CTkFrame(sel, fg_color="transparent")
        self.btn_sentido = small_button(self.caja_orden, "", self._cambiar_sentido, width=30)
        self.btn_sentido.pack(side="right")
        self.menu_orden = ctk.CTkOptionMenu(
            self.caja_orden, values=[_(NOMBRES_CAMPO[c]) for c in CAMPOS_ORDEN], width=150, height=24, font=font(11),
            dropdown_font=font(11), fg_color=CARD2, button_color=BORDER, button_hover_color=ACCENT,
            text_color=TEXT, dropdown_fg_color=CARD, dropdown_text_color=TEXT, dropdown_hover_color=CARD2,
            command=self._cambiar_campo)
        self.menu_orden.pack(side="right", padx=(4, 4))
        self.lbl_orden = ctk.CTkLabel(self.caja_orden, text=_("Ordenar por"), font=font(11), text_color=MUTED)
        self.lbl_orden.pack(side="right", padx=(10, 0))
        self._mostrar_orden()
        self._orden_junto = None
        self._acomodar_orden_soon = Coalescer(self, self._acomodar_orden)
        sel.bind("<Configure>", self._acomodar_orden_soon)
        self._sel = sel
        self._acomodar_orden(force=True)
        self.scroll = ctk.CTkScrollableFrame(lw, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True)
        self.rows = []
        for cat in self.cats:
            r = CategoryRow(self.scroll, cat, self.on_view, self.update_total)
            r.pack(fill="x", pady=4, padx=(0, 6))
            self.rows.append(r)
        self._filas_dibujadas = list(self.rows)
        self._fechas = None  # fechas por categoría (solo para «Fecha de modificación»); se vacía al analizar
        self._leyendo_fechas = False

        # --- Derecha: progreso y registro en vivo
        rw = ctk.CTkFrame(body, fg_color=CARD, corner_radius=14)
        rw.grid(row=0, column=1, sticky="nsew")
        self.status = ctk.CTkLabel(rw, text=_("Listo"), font=font(15, "bold"), text_color=TEXT, anchor="w",
                                   justify="left", wraplength=380)
        self.status.pack(fill="x", padx=16, pady=(14, 4))
        fit_wrap(self.status, rw, pad=32, maxw=380)
        self.progress = ctk.CTkProgressBar(rw, progress_color=GREEN, fg_color=CARD2, height=12)
        self.progress.set(0)
        self.progress.pack(fill="x", padx=16, pady=(0, 8))
        ctk.CTkLabel(rw, text=_("Registro en vivo"), font=font(12), text_color=MUTED).pack(anchor="w", padx=16)
        self.log_box = ctk.CTkTextbox(rw, fg_color=LOG_BG, text_color=LOG_TEXT, font=ctk.CTkFont("Consolas", 11),
                                      wrap="none")
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(4, 8))
        self.log_box.configure(state="disabled")
        brow = ctk.CTkFrame(rw, fg_color="transparent")
        brow.pack(fill="x", padx=12, pady=(0, 12))
        self.btn_cancel = button(brow, _("Detener"), self.on_cancel, "danger", width=100, height=30)
        self.btn_logs = button(brow, _("Ver registros guardados"), lambda: open_in_explorer(history.LOG_DIR), "ghost",
                               width=180, height=30)
        self.btn_logs.pack(side="right")
        self.log(_("Bienvenido. Presiona «Analizar» para ver cuánto espacio puedes liberar."))
        self.log(_("Nada se borra hasta que revises la lista y presiones «Limpiar»."))

    # ------------------------------------------------------------ ordenar (v1.0.46)
    def _mostrar_orden(self):
        self.menu_orden.set(_(NOMBRES_CAMPO[ORDEN["campo"]]))
        self.btn_sentido.configure(text="▲" if ORDEN["asc"] else "▼")

    def _acomodar_orden(self, event=None, force=False):
        """Con espacio, «Ordenar por» va en la fila de «Categorías», a la derecha de «Ninguna». Si la ventana es tan
        angosta que apretaría los botones, baja a su propia línea justo debajo (así nada queda cortado)."""
        sel = self._sel
        necesario = (self.lbl_cat.winfo_reqwidth() + 100 + 70 + 12 + self.caja_orden.winfo_reqwidth() + 24)
        junto = sel.winfo_width() >= necesario if sel.winfo_width() > 1 else True
        if junto == self._orden_junto and not force:
            return
        self._orden_junto = junto
        for w in (self.caja_orden, self.btn_ninguna, self.btn_reco):
            w.pack_forget()
        if junto:
            self.caja_orden.pack(in_=self.fila_sel, side="right")
        else:
            self.caja_orden.pack(in_=sel, side="top", anchor="e", pady=(6, 0))
        self.btn_ninguna.pack(in_=self.fila_sel, side="right", padx=(6, 0) if junto else 0)
        self.btn_reco.pack(in_=self.fila_sel, side="right", padx=6)

    def _cambiar_campo(self, valor):
        for c in CAMPOS_ORDEN:
            if _(NOMBRES_CAMPO[c]) == valor:
                ORDEN["campo"] = c
        self._mostrar_orden()
        self._reordenar_tarjetas()

    def _cambiar_sentido(self):
        ORDEN["asc"] = not ORDEN["asc"]
        self._mostrar_orden()
        self._reordenar_tarjetas()

    def _reordenar_tarjetas(self):
        """v1.0.47: reordena de inmediato las tarjetas de la vista principal, sin volver a analizar. Es solo visual:
        self.rows, las casillas (var), cat.items y los tamaños no se tocan; solo cambia el orden en que se dibujan.
        Antes del primer análisis (o tras limpiar) no hay tamaños y quedan en su orden de siempre."""
        if not any(c.scanned for c in self.cats):
            orden = list(self.cats)
        elif ORDEN["campo"] == "date":
            if not self._fechas_listas():
                return  # se leen en segundo plano y, al terminar, vuelve a llamar aquí
            orden = ordenar_categorias(self.cats, "date", ORDEN["asc"], self._fechas)
        else:
            orden = ordenar_categorias(self.cats, ORDEN["campo"], ORDEN["asc"])
        filas = [self.rows[self.cats.index(c)] for c in orden]
        if filas == self._filas_dibujadas:
            return
        for r in self.rows:
            r.pack_forget()
        for r in filas:
            r.pack(fill="x", pady=4, padx=(0, 6))
        self._filas_dibujadas = filas

    def _fechas_listas(self):
        """True si ya están leídas las fechas de las categorías analizadas. Si no, las lee en un hilo (una
        categoría puede tener miles de archivos) sin congelar la ventana y reordena al terminar."""
        if self._fechas is not None:
            return True
        if self._leyendo_fechas:
            return False
        self._leyendo_fechas = True
        cats = [c for c in self.cats if c.scanned]

        def work():
            return {c.id: fecha_de_categoria(c) for c in cats}

        def listo(res):
            self._leyendo_fechas = False
            if self.busy:
                return  # empezó otro análisis: esas fechas ya no sirven; el análisis reordena al terminar
            if self._fechas is None:
                self._fechas = res
            self._reordenar_tarjetas()

        def falla(_e):
            self._leyendo_fechas = False
        self.worker.start(work, listo, falla)
        return False

    # ------------------------------------------------------------ utilidades
    @staticmethod
    def _free_text(free):
        return _("Libre ahora en C: {size}", size=fmt_size(free))

    def _set_status(self, text):
        self.status.configure(text=text)

    def log(self, line):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", tk_text_safe(line) + "\n")
        lines = int(self.log_box.index("end-1c").split(".")[0])
        if lines > 4000:
            self.log_box.delete("1.0", f"{lines - 3000}.0")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def selected(self):
        return [r.cat for r in self.rows if r.var.get()]

    def select_all(self, v):
        for r in self.rows:
            r.var.set(v)
        self.update_total()

    def select_default(self):
        for r in self.rows:
            r.var.set(r.cat.default)
        self.update_total()

    def update_total(self):
        if not any(cat.scanned for cat in self.cats):
            return
        total = sum(cat.size for cat in self.selected())
        self.total.configure(text=fmt_size(total) if total else "0 MB")

    def set_busy(self, b):
        self.busy = b
        st = "disabled" if b else "normal"
        self.btn_scan.configure(state=st)
        self.btn_clean.configure(state=st if self.app.admin else "disabled")
        for r in self.rows:
            r.chk.configure(state=st)
        if b:
            self.btn_cancel.pack(side="left")
        else:
            self.btn_cancel.pack_forget()

    def on_cancel(self):
        self._cancel = True
        self.status.configure(text=_("Deteniendo..."))

    # ------------------------------------------------------------ analizar
    def on_scan(self):
        if self.busy:
            return
        self.set_busy(True)
        self._cancel = False
        self._fechas = None
        self.progress.set(0)
        self.log("— " + _("Analizando") + " —")
        cats = list(self.cats)

        def work():
            seen = set()
            for n, cat in enumerate(cats):
                if self._cancel:
                    break
                self.worker.post(self._set_status, _("Analizando: {name}...", name=_(cat.name)))
                try:
                    cat.scan(seen)
                except Exception as e:  # noqa: BLE001
                    cat.items, cat.scanned, cat.note = [], True, _("Error al analizar: {e}", e=e)
                self.worker.post(self._scan_step, n + 1, len(cats), cat)

        self.worker.start(work, lambda _r: self._scan_done(), lambda e: self._scan_done(str(e)))

    def _scan_step(self, n, total, cat):
        self.progress.set(n / total)
        self.rows[self.cats.index(cat)].refresh()
        if cat.id == "dism":
            self.log(_("{name}: se medirá al limpiar", name=_(cat.name)))
        else:
            self.log(f"{_(cat.name)}: " + (fmt_size(cat.size) if cat.items else nothing_text()))
        self.update_total()

    def _scan_done(self, err=None):
        self.set_busy(False)
        self.free_lbl.configure(text=self._free_text(disk_free()))
        self.status.configure(text=_("Análisis terminado. Revisa las categorías y presiona «Limpiar».") if not err
                              else _("Error: {e}", e=err))
        self.log(_("Análisis terminado."))
        self._reordenar_tarjetas()  # el orden elegido (por defecto Tamaño ▼) se aplica al terminar, no solo al tocar el menú

    def on_view(self, cat):
        if not cat.scanned:
            info(self, _("Primero analiza"), _("Presiona «Analizar» para ver qué hay en esta categoría."))
            return
        show_item_list(self, _(cat.name), [(_(cat.name), cat.items)])

    # ------------------------------------------------------------ limpiar
    def on_clean(self):
        if self.busy:
            return
        if not self.app.admin:
            if ask(self, _("Se necesita administrador"),
                   _("Para limpiar, PC Master Clear necesita permisos de administrador (para crear el punto de "
                     "restauración y limpiar carpetas de Windows).") + "\n\n" +
                   _("¿Quieres abrirlo de nuevo como administrador? Windows te mostrará su aviso: elige «Sí»."),
                   yes=_("Abrir como administrador")):
                if relaunch_as_admin():
                    self.app.destroy()
                else:
                    info(self, _("Se necesita administrador"), _("No se dieron los permisos. Puedes intentarlo otra "
                                                                 "vez cuando quieras."))
            return
        cats = [cat for cat in self.selected() if cat.scanned and cat.items]
        if not any(cat.scanned for cat in self.cats):
            info(self, _("Primero analiza"), _("Presiona «Analizar» antes de limpiar."))
            return
        if not cats:
            info(self, _("Nada que limpiar"), _("Las categorías elegidas no tienen nada que limpiar."))
            return
        warnings = [_(cat.warning).replace("\n\n", " ").replace("\n", " ") for cat in cats if cat.warning]
        ok = show_item_list(self, _("Esto es exactamente lo que se va a borrar"),
                            [(_(cat.name), cat.items) for cat in cats], warnings=warnings,
                            confirm_text=_("Limpiar ahora"), confirm_icon="broom")
        if not ok:
            self.log(_("Limpieza cancelada. No se borró nada."))
            return
        self.start_clean(cats)

    def start_clean(self, cats, mode="normal"):
        """mode: 'normal' (crea punto), 'enable' (activa la Protección y crea punto),
        'no_point' (el usuario confirmó limpiar SIN punto de restauración)."""
        self.set_busy(True)
        self._cancel = False
        self.progress.set(0)
        self._pending_cats = cats

        def work():
            # 1) Punto de restauración SIEMPRE antes de limpiar (salvo confirmación explícita)
            if mode == "no_point":
                pdesc = _("Ninguno: el usuario confirmó limpiar sin punto de restauración")
                self.worker.post(self.log, _("Aviso: limpiando SIN punto de restauración (confirmado por el usuario)."))
            else:
                if mode == "enable":
                    self.worker.post(self._set_status, _("Activando la Protección del sistema..."))
                    self.worker.post(self.log, _("Activando la Protección del sistema en C:..."))
                    ok, msg = restore.enable_protection()
                    if not ok:
                        return ("enable_failed", msg)
                    self.worker.post(self.log, msg)
                elif not restore.protection_enabled("C"):
                    return ("protection_off", "")
                self.worker.post(self._set_status, _("Creando punto de restauración..."))
                self.worker.post(self.log, _("Creando punto de restauración del sistema (puede tardar 1-2 minutos)..."))
                ok, kind, msg, point, raw = restore.create_point()
                if not ok:
                    return ("protection_off" if kind == "disabled" else "restore_error", msg, raw)
                pdesc = (f"#{point['seq']} {point['desc']} ({point['date']:%d/%m/%Y %H:%M})"
                         if point.get("date") else str(point["seq"]))
                self.worker.post(self.log, _("Punto de restauración creado: {p}", p=pdesc))
            # 2) Limpiar cada categoría
            free_before = disk_free()  # ya con el punto de restauración creado: lo que él ocupa no es limpieza
            slog = history.SessionLog("limpieza")
            slog.write(_("Punto de restauración: {p}", p=pdesc))
            slog.write(_("Espacio libre antes: {size}", size=fmt_size(free_before)))
            summary = []
            total_items = sum(len(cat.items) for cat in cats) or 1
            done_items = 0
            all_deleted, all_skipped = 0, 0
            for cat in cats:
                if self._cancel:
                    break
                name = _(cat.name)
                self.worker.post(self._set_status, _("Limpiando: {name}...", name=name))
                self.worker.post(self.log, f"— {name} —")
                slog.write(f"\n### {name}")
                base = done_items
                n_items = len(cat.items)

                def prog(i, n, base=base):
                    if i % 25 == 0:
                        self.worker.post(self.progress.set, min(1.0, (base + i) / total_items))

                def lg(line):
                    self.worker.post(self.log, line)

                try:
                    r = cat.clean(lg, prog, lambda: self._cancel)
                except Exception as e:  # noqa: BLE001
                    r = cleaner.CleanResult()
                    r.skipped.append((name, f"error: {e}"))
                    self.worker.post(self.log, _("Error en {name}: {e}", name=name, e=e))
                for p, s in r.deleted:
                    slog.write(_("BORRADO") + f"  {fmt_size(s):>10}  {p}")
                for p, why in r.skipped:
                    slog.write(_("SALTADO") + f"  ({why})  {p}")
                done_items = base + n_items
                all_deleted += len(r.deleted)
                all_skipped += len(r.skipped)
                summary.append({"nombre": cat.name, "liberado": r.freed, "borrados": len(r.deleted),
                                "saltados": len(r.skipped)})
            free_after = disk_free()
            m = medicion.medir(free_before, free_after, summary)
            nota = medicion.nota_lleno(m)
            slog.write("\n" + _("Espacio libre después: {size}", size=fmt_size(free_after)))
            slog.write(_("Total liberado: {size} · {d} borrados · {s} saltados", size=fmt_size(m.liberado),
                         d=all_deleted, s=all_skipped))
            slog.write(medicion.texto_liberado(m))
            slog.write(medicion.texto_suma(m))
            if nota:
                slog.write(nota)
            slog.close()
            extra = _("Libre antes {a}, después {b}", a=fmt_size(free_before), b=fmt_size(free_after))
            extra += " · " + medicion.texto_suma(m)
            if nota:
                extra += " · " + nota
            if self._cancel:
                extra += " · " + _("Detenida por el usuario")
            history.add_entry("Limpieza", m.liberado, summary, all_deleted, all_skipped, slog.path, pdesc, extra=extra)
            return ("ok", summary, m, free_before, free_after, slog.path, pdesc)

        self.worker.start(work, self._clean_done, lambda e: self._clean_failed(str(e)))

    def _clean_failed(self, err):
        self.set_busy(False)
        self.status.configure(text=_("Error: {e}", e=err))
        self.log(_("Error: {e}", e=err))

    def _clean_done(self, r):
        self.set_busy(False)
        if r[0] in ("protection_off", "restore_error", "enable_failed"):
            self._handle_no_restore(r)
            return
        _ok, summary, m, fb, fa, logpath, pdesc = r
        nota = medicion.nota_lleno(m)
        self.progress.set(1)
        self.status.configure(text=medicion.texto_liberado(m))
        self.log(_("=== Limpieza terminada: {size} liberados ===", size=fmt_size(m.liberado)))
        self.log(medicion.texto_suma(m))
        if nota:
            self.log(nota)
        self.free_lbl.configure(text=self._free_text(fa))
        self.app.refresh_history()
        SummaryDialog(self, summary, m, fb, fa, logpath, pdesc)
        # Volver a analizar para que los números queden al día
        for cat in self.cats:
            cat.scanned = False
            cat.items = []
        for row in self.rows:
            row.refresh()
        self._fechas = None
        self._reordenar_tarjetas()
        self.total.configure(text=_("Presiona «Analizar»"))

    def _handle_no_restore(self, r):
        cats = getattr(self, "_pending_cats", [])
        self.status.configure(text=_("No se limpió nada: falta el punto de restauración."))
        self.log(_("No se creó el punto de restauración. NO se borró nada."))
        no_point = ("no_point", _("Limpiar sin punto de restauración..."))
        if r[0] == "protection_off" and not restore.blocked_by_policy():
            choice = choose(self, _("Protección del sistema apagada"),
                            _("La Protección del sistema está apagada en tu disco C:, por eso Windows no puede crear "
                              "el punto de restauración.") + "\n\n" +
                            _("Si la activas, Windows guardará los puntos de restauración usando hasta el 5% del "
                              "disco, y la limpieza continuará."),
                            [("enable", _("Activar la Protección del sistema"), "primary"),
                             ("cancel", _("Cancelar"), "ghost")],
                            extra=no_point)
        else:
            if r[0] == "protection_off":
                msg = _("La Protección del sistema está apagada en tu disco C: y una directiva de este equipo "
                        "(por ejemplo, de tu empresa o escuela) no permite activarla.")
            else:
                msg = r[1]
            if len(r) > 2 and r[2]:
                self.log(_("Detalle técnico guardado en el registro de errores."))
                try:
                    slog = history.SessionLog("error_punto_restauracion")
                    slog.write(r[2])
                    slog.close()
                except Exception:
                    pass
            choice = choose(self, _("No se pudo crear el punto de restauración"),
                            msg + "\n\n" + _("Por seguridad no se borró nada."),
                            [("cancel", _("Aceptar"), "primary")],
                            extra=no_point)
        if choice == "enable":
            self.start_clean(cats, mode="enable")
        elif choice == "no_point":
            if confirm_risk(self):
                self.start_clean(cats, mode="no_point")
            else:
                self.log(_("Limpieza cancelada. No se borró nada."))
        else:
            self.log(_("Limpieza cancelada. No se borró nada."))
            self.status.configure(text=_("Limpieza cancelada. No se borró nada."))


class SummaryDialog(ctk.CTkToplevel):
    def __init__(self, parent, summary, m, fb, fa, logpath, pdesc):
        super().__init__(parent)
        self.title(_("Resumen de la limpieza"))
        self.configure(fg_color=BG)
        self.geometry("720x560")
        self.minsize(720, 560)  # con este tamaño cabe todo; más chico, la tabla se aplastaría
        self.transient(parent.winfo_toplevel())
        icon_label(self, _("Limpieza terminada"), "sparkles", 26, "accent", font=font(22, "bold"),
                   text_color=TEXT).pack(
            anchor="w", padx=22, pady=(18, 2))
        ctk.CTkLabel(self, text=medicion.texto_liberado(m), font=font(24, "bold"),
                     text_color=GREEN).pack(anchor="w", padx=22)
        ctk.CTkLabel(self, text=medicion.texto_suma(m), font=font(12), text_color=MUTED).pack(anchor="w", padx=22)
        if m.se_lleno:
            lleno = ctk.CTkLabel(self, text=medicion.nota_lleno(m), font=font(12, "bold"), text_color=YELLOW,
                                 wraplength=660, justify="left")
            lleno.pack(anchor="w", padx=22)
            fit_wrap(lleno, self, pad=44, maxw=660)
        ctk.CTkLabel(self, text=_("Espacio libre en C:  antes {a}  →  ahora {b}", a=fmt_size(fb), b=fmt_size(fa)),
                     font=font(13), text_color=MUTED).pack(anchor="w", padx=22, pady=(2, 0))
        punto = ctk.CTkLabel(self, text=_("Punto de restauración creado antes de limpiar: {p}", p=pdesc), font=font(12),
                             text_color=MUTED, wraplength=660, justify="left")
        punto.pack(anchor="w", padx=22, pady=(2, 8))
        fit_wrap(punto, self, pad=44, maxw=660)
        # Primero los botones de abajo (tamaño fijo) y luego la tabla, que es la que se achica: así, con la
        # ventana chica, los botones nunca quedan cortados.
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(side="bottom", fill="x", padx=22, pady=14)
        button(row, _("Ver registro detallado"), lambda: os.startfile(logpath), "ghost", width=200).pack(side="left")
        button(row, _("Cerrar"), self.destroy, "primary", width=120).pack(side="right")
        nota = ctk.CTkLabel(self, text=_("Los archivos que estaban en uso se saltaron sin cerrar ningún programa. "
                                         "Todo quedó anotado en el registro."), font=font(12), text_color=MUTED,
                            wraplength=660, justify="left")
        nota.pack(side="bottom", anchor="w", padx=22, pady=(4, 0))
        fit_wrap(nota, self, pad=44, maxw=660)
        frame, tree = make_tree(self, ("cat", "freed", "del", "skip"),
                                (_("Categoría"), _("Tamaño borrado"), _("Borrados"), _("Saltados (en uso)")),
                                (300, 110, 90, 130), anchors=("w", "e", "e", "e"), stretch_col="cat")
        frame.pack(fill="both", expand=True, padx=22, pady=6)
        for s in summary:
            tree.insert("", "end", values=(_(s["nombre"]), fmt_size(s["liberado"]), s["borrados"], s["saltados"]))
        self.after(80, self.focus_force)
