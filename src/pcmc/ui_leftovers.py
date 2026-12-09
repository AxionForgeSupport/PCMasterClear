"""Pantalla de RESIDUOS tras desinstalar (estilo Revo Uninstaller): carpetas, archivos, accesos directos y, desde la
v1.0.57, claves del registro (en su propia sección, con respaldo .reg)."""
import os

import customtkinter as ctk

from . import history, leftovers, restore
from .i18n import _, num
from .ui_common import (BG, LIST_STYLE, MUTED, TEXT, YELLOW, ask, button, check_images, choose, confirm_risk, fit_wrap,
                        font, icon_label, info, make_tree, tk_text_safe)
from .util import data_dir, fmt_size, relaunch_as_admin


def respaldo_dir():
    """Carpeta donde se guardan los respaldos .reg de las claves del registro que se borran."""
    return os.path.join(data_dir(), "respaldos_registro")


class LeftoversDialog(ctk.CTkToplevel):
    """Lista de residuos con casillas (todas marcadas al inicio). Devuelve los elegidos o None."""

    def __init__(self, parent, app_name, items):
        super().__init__(parent)
        self.items = items
        self.marked = set(range(len(items)))
        self.result = None
        self.title(_("Residuos de {name}", name=app_name))
        self.configure(fg_color=BG)
        self.geometry("1100x680")
        self.minsize(820, 480)
        self.transient(parent.winfo_toplevel())
        icon_label(self, _("Residuos de {name}", name=tk_text_safe(app_name)), "broom", 26, "accent",
                   font=font(22, "bold"), text_color=TEXT).pack(anchor="w", padx=26, pady=(22, 6))
        explica = ctk.CTkLabel(self, text=_("Estas carpetas y archivos quedaron en tu PC después de desinstalar. Desmarca lo que "
                                            "quieras conservar. Lo eliminado se envía a la Papelera de reciclaje."),
                               font=font(14), text_color=MUTED, wraplength=1040, justify="left")
        explica.pack(anchor="w", padx=26, pady=(0, 14))
        fit_wrap(explica, self, pad=52, maxw=1040)
        # v1.0.57: las claves del registro no van a la Papelera: se avisa claro y van en su propia sección
        self.n_reg = sum(1 for it in items if it.is_registry)
        if self.n_reg:
            aviso = ctk.CTkLabel(self, text=_("Las claves del registro de Windows NO van a la Papelera. Antes de borrar "
                                              "cada una se guarda un respaldo .reg (carpeta: {dir}); solo se pueden "
                                              "recuperar con ese .reg o con el punto de restauración.", dir=respaldo_dir()),
                                 font=font(13, "bold"), text_color=YELLOW, wraplength=1040, justify="left")
            aviso.pack(anchor="w", padx=26, pady=(0, 12))
            fit_wrap(aviso, self, pad=52, maxw=1040)
        self.img_on, self.img_off = check_images(self, 20)
        frame, self.tree = make_tree(self, ("size", "kind", "why"), (_("Tamaño"), _("Tipo"), _("Motivo")),
                                     (110, 150, 290, 520), show="tree headings", anchors=("e", "w", "w"),
                                     stretch_col="__ninguna__", style=LIST_STYLE)
        self.tree.heading("#0", text=_("Ruta   (clic en la casilla para desmarcar)"), anchor="w")
        frame.pack(fill="both", expand=True, padx=26, pady=(0, 16))
        header_puesto = False
        for i, it in enumerate(items):
            if it.is_registry and not header_puesto:  # sección aparte, después de carpetas y archivos
                header_puesto = True
                self.tree.insert("", "end", iid="reg_hdr", text=_("Registro de Windows (sin Papelera, con respaldo .reg)"),
                                 values=("", "", ""))
            self.tree.insert("", "end", iid=str(i), text="  " + tk_text_safe(it.path), image=self.img_on,
                             values=("—" if it.is_registry else fmt_size(it.size), it.kind, it.reason))
        self.tree.bind("<Button-1>", self._click)
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=26, pady=(0, 22))
        self.total = ctk.CTkLabel(bottom, text="", font=font(15, "bold"), text_color=TEXT)
        self.total.pack(side="left")
        self.btn = button(bottom, _("Eliminar seleccionados"), self._delete, "danger", width=220, height=42, icon="trash")
        self.btn.pack(side="right")
        button(bottom, _("Cancelar"), self._cancel, "ghost", width=120, height=42).pack(side="right", padx=10)
        self._upd()
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.after(80, self.grab_set)
        self.after(90, self.focus_force)

    def toggle(self, i):
        if i in self.marked:
            self.marked.discard(i)
        else:
            self.marked.add(i)
        self.tree.item(str(i), image=self.img_on if i in self.marked else self.img_off)
        self._upd()

    def _click(self, e):
        """Clic en la casilla o en cualquier parte de la fila: marca / desmarca."""
        if self.tree.identify_region(e.x, e.y) == "heading":
            return
        row = self.tree.identify_row(e.y)
        if row == "reg_hdr":
            return "break"  # el encabezado de la sección del registro no se marca
        if row:
            self.toggle(int(row))
            return "break"

    def selected(self):
        return [self.items[i] for i in sorted(self.marked)]

    def _upd(self):
        sel = self.selected()
        self.total.configure(text=_("Seleccionado: {n} elementos · {size}", n=num(len(sel)),
                                    size=fmt_size(sum(x.size for x in sel))))
        self.btn.configure(state="normal" if sel else "disabled")

    def _delete(self):
        sel = self.selected()
        if not sel:
            return
        n_reg = sum(1 for x in sel if x.is_registry)
        texto = _("Se eliminarán {n} elementos ({size}). Se enviarán a la Papelera de reciclaje y antes se creará "
                  "un punto de restauración.", n=num(len(sel) - n_reg), size=fmt_size(sum(x.size for x in sel)))
        if n_reg:
            texto += "\n\n" + _("Además se borrarán {k} claves del registro de Windows. Esas NO van a la Papelera: "
                                 "antes de borrar cada una se guarda un respaldo .reg en {dir}; solo se recuperan con "
                                 "ese .reg o con el punto de restauración.", k=num(n_reg), dir=respaldo_dir())
        if not ask(self, _("¿Eliminar los residuos?"), texto, yes=_("Eliminar"), danger=True):
            return
        self.result = sel
        self.grab_release()
        self.destroy()

    def _cancel(self):
        self.result = None
        self.grab_release()
        self.destroy()


class LeftoversFlow:
    """Escanear → mostrar → (confirmar) → punto de restauración → eliminar → historial."""

    def __init__(self, page, worker, app_name, publisher="", location="", installed=(), extra=(), on_done=None):
        self.page = page
        self.worker = worker
        self.app_name = app_name
        # v1.0.15: on_done(seguir) se llama al terminar el flujo (para encadenar varias apps desinstaladas)
        self.on_done = on_done
        self.scanner = leftovers.Scanner(app_name, publisher, location, installed, extra=extra)

    def _finish(self, go_on=True):
        if self.on_done:
            cb, self.on_done = self.on_done, None
            cb(go_on)

    def set_status(self, text):
        try:
            self.page.status.configure(text=text)
        except Exception:
            pass

    # 1) Escaneo
    def start(self):
        self.set_status(_("Buscando residuos de {name}...", name=self.app_name))
        self.worker.start(self.scanner.scan, self._scanned,
                          lambda e: (self.set_status(_("Error: {e}", e=e)), self._finish()))

    def _scanned(self, items):
        if not items:
            self.set_status(_("No se encontraron residuos de {name}", name=self.app_name))
            info(self.page, _("Sin residuos"), _("No se encontraron residuos de {name}", name=self.app_name))
            self.page.load()
            self._finish()
            return
        self.set_status(_("Se encontraron {n} residuos de {name}", n=len(items), name=self.app_name))
        dlg = LeftoversDialog(self.page, self.app_name, items)
        self.page.wait_window(dlg)
        if not dlg.result:
            self.set_status(_("No se eliminó nada."))
            self.page.load()
            self._finish()
            return
        self.chosen = dlg.result
        if not self.page.app.admin:
            if ask(self.page, _("Se necesita administrador"),
                   _("Para eliminar residuos con seguridad, PC Master Clear crea antes un punto de restauración, y "
                     "para eso necesita permisos de administrador.") + "\n\n" +
                   _("¿Quieres abrirlo de nuevo como administrador? Windows te mostrará su aviso: elige «Sí»."),
                   yes=_("Abrir como administrador")):
                if relaunch_as_admin():
                    self.page.app.destroy()
                    return
            self.set_status(_("No se eliminó nada."))
            self._finish(False)  # sin administrador no se puede borrar ninguno: no seguir preguntando
            return
        self._restore_then_delete("normal")

    # 2) Punto de restauración (igual que la limpieza)
    def _restore_then_delete(self, mode):
        def work():
            if mode == "no_point":
                return ("ok", _("Ninguno: el usuario confirmó limpiar sin punto de restauración"))
            if mode == "enable":
                ok, msg = restore.enable_protection()
                if not ok:
                    return ("restore_error", msg)
            elif not restore.protection_enabled("C"):
                return ("protection_off", "")
            ok, kind, msg, point, raw = restore.create_point("PC Master Clear - antes de eliminar residuos")
            if not ok:
                return ("protection_off" if kind == "disabled" else "restore_error", msg)
            return ("ok", f"#{point['seq']} {point['desc']}")
        self.set_status(_("Creando punto de restauración..."))
        self.worker.start(work, self._restore_done, lambda e: self._restore_done(("restore_error", str(e))))

    def _restore_done(self, r):
        if r[0] == "ok":
            self._delete(r[1])
            return
        no_point = ("no_point", _("Limpiar sin punto de restauración..."))
        if r[0] == "protection_off" and not restore.blocked_by_policy():
            choice = choose(self.page, _("Protección del sistema apagada"),
                            _("La Protección del sistema está apagada en tu disco C:, por eso Windows no puede crear "
                              "el punto de restauración."),
                            [("enable", _("Activar la Protección del sistema"), "primary"),
                             ("cancel", _("Cancelar"), "ghost")], extra=no_point)
        else:
            choice = choose(self.page, _("No se pudo crear el punto de restauración"),
                            (r[1] or "") + "\n\n" + _("Por seguridad no se borró nada."),
                            [("cancel", _("Aceptar"), "primary")], extra=no_point)
        if choice == "enable":
            self._restore_then_delete("enable")
        elif choice == "no_point" and confirm_risk(self.page):
            self._restore_then_delete("no_point")
        else:
            self.set_status(_("No se eliminó nada."))
            self._finish()

    # 3) Eliminar y anotar
    def _delete(self, pdesc):
        chosen = list(self.chosen)

        def work():
            slog = history.SessionLog("residuos")
            slog.write(_("Residuos de {name}", name=self.app_name))
            slog.write(_("Punto de restauración: {p}", p=pdesc))
            done, failed, freed, keys = 0, 0, 0, 0
            for it in chosen:
                ok, why = leftovers.delete(it, self.scanner)
                if ok and it.is_registry:
                    keys += 1
                    slog.write(_("REGISTRO BORRADO (respaldo: {file})", file=why) + f"  {it.path}")
                elif ok:
                    done += 1
                    freed += it.size
                    slog.write(_("A LA PAPELERA") + f"  {fmt_size(it.size):>10}  {it.path}")
                else:
                    failed += 1
                    slog.write(_("NO SE PUDO ({why})", why=why) + f"  {it.path}")
            slog.close()
            history.add_entry("Residuos", freed, [{"nombre": self.app_name, "liberado": freed, "borrados": done + keys,
                                                   "saltados": failed}], done + keys, failed, slog.path, pdesc,
                              extra=_("Enviado a la Papelera de reciclaje (se puede recuperar)") +
                              ((" · " + _("{k} claves del registro borradas, con respaldo .reg", k=keys)) if keys else ""))
            return done, failed, freed, keys
        self.set_status(_("Eliminando residuos..."))
        self.worker.start(work, self._deleted,
                          lambda e: (self.set_status(_("Error: {e}", e=e)), self._finish()))

    def _deleted(self, r):
        done, failed, freed, keys = r
        self.page.app.refresh_history()
        msg = _("Se enviaron a la Papelera {n} archivos ({size}).", n=done, size=fmt_size(freed))
        if keys:
            msg += "\n" + _("Se borraron {k} claves del registro (respaldo .reg en {dir}).", k=keys, dir=respaldo_dir())
        if failed:
            msg += "\n" + _("{n} no se pudieron borrar (en uso).", n=failed)
        self.set_status(msg.replace("\n", " "))
        info(self.page, _("Residuos eliminados"), msg)
        self.page.load()
        self._finish()


def ask_app_name(parent):
    """Pide el nombre de una app ya desinstalada."""
    dlg = ctk.CTkToplevel(parent)
    dlg.title(_("Buscar residuos"))
    dlg.configure(fg_color=BG)
    dlg.resizable(False, False)
    dlg.transient(parent.winfo_toplevel())
    res = {"v": None}
    ctk.CTkLabel(dlg, text=_("Buscar residuos"), font=font(18, "bold"), text_color=TEXT).pack(anchor="w", padx=24,
                                                                                            pady=(20, 4))
    ctk.CTkLabel(dlg, text=_("Escribe el nombre de una app que ya desinstalaste (por ejemplo: «Zoom» o «Spotify»). "
                             "Se buscarán las carpetas y accesos directos que dejó."),
                 font=font(12), text_color=MUTED, wraplength=440, justify="left").pack(anchor="w", padx=24)
    entry = ctk.CTkEntry(dlg, width=440, height=38, font=font(14), text_color=TEXT,
                         placeholder_text=_("Nombre de la app"))
    entry.pack(padx=24, pady=12)
    warn = ctk.CTkLabel(dlg, text="", font=font(11), text_color=YELLOW)
    warn.pack(anchor="w", padx=24)
    row = ctk.CTkFrame(dlg, fg_color="transparent")
    row.pack(fill="x", padx=24, pady=(6, 20))

    def done(v):
        if v is not None:
            v = v.strip()
            if len(leftovers.norm(v).replace(" ", "")) < 3:
                warn.configure(text=_("Escribe un nombre más largo (al menos 3 letras)."))
                return
        res["v"] = v
        dlg.grab_release()
        dlg.destroy()
    button(row, _("Buscar"), lambda: done(entry.get()), "primary", width=130).pack(side="right")
    button(row, _("Cancelar"), lambda: done(None), "ghost", width=120).pack(side="right", padx=8)
    entry.bind("<Return>", lambda e: done(entry.get()))
    dlg.protocol("WM_DELETE_WINDOW", lambda: done(None))
    dlg.update_idletasks()
    top = parent.winfo_toplevel()
    dlg.geometry(f"+{top.winfo_rootx() + 300}+{top.winfo_rooty() + 200}")
    dlg.after(50, dlg.grab_set)
    dlg.after(80, entry.focus_force)
    parent.wait_window(dlg)
    return res["v"]


__all__ = ["LeftoversDialog", "LeftoversFlow", "ask_app_name", "os"]
