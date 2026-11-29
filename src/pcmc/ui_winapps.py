"""Pantalla APPS DE WINDOWS: apps de la Microsoft Store (UWP) del usuario actual."""
import customtkinter as ctk

from . import apps as apps_mod
from . import history, winapps
from .i18n import _
from .ui_common import (Loading, CARD, MUTED, TEXT, YELLOW, CheckTable, PageHeader, Toolbar, Worker, ask, button, c,
                        fit_wrap, font, info, tk_text_safe)
from .ui_leftovers import LeftoversFlow
from .util import fmt_size


class WinAppsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.worker = Worker(self)
        self.apps = []
        self.visible = []
        self.busy = False
        PageHeader(self, _("Apps de Windows"),
                   _("Aplicaciones de la Microsoft Store instaladas para tu usuario. Las apps importantes del sistema "
                     "no aparecen aquí. Marca con la casilla una o varias apps y desinstálalas todas a la vez. Si "
                     "desinstalas una, la puedes volver a instalar desde la Microsoft Store.")
                   ).pack(fill="x")
        tb = Toolbar(self)
        self.search = ctk.CTkEntry(tb, width=280, height=36, placeholder_text=_("Buscar app..."), font=font(13),
                                   fg_color=CARD, text_color=TEXT)
        tb.add(self.search, side="left")
        self.search.bind("<KeyRelease>", lambda e: self.fill())
        tb.add(button(tb, _("Actualizar"), self.load, "ghost", width=120, icon="refresh"), side="left", padx=6)
        self.status = ctk.CTkLabel(tb, text="", font=font(12), text_color=MUTED)
        tb.add(self.status, side="left", padx=10)
        fit_wrap(self.status, tb, pad=20)
        self.btn = tb.add(button(tb, _("Desinstalar seleccionados ({n})", n=0), self.uninstall, "danger", width=270,
                                 icon="trash"), side="right")
        tb.add(button(tb, _("Quitar selección"), lambda: self.table.select_none(), "ghost", width=160), side="right", padx=6)
        tb.add(button(tb, _("Seleccionar todo"), lambda: self.table.select_all(), "ghost", width=160), side="right", padx=6)
        self.table = CheckTable(self, ("pub", "ver", "size", "kind"),
                                (_("Editor"), _("Versión"), _("Tamaño"), _("Tipo")),
                                (230, 140, 100, 90, 340), ("w", "w", "e", "w"),
                                _("App   (marca la casilla para elegir)"), self._sel_changed)
        self.tree = self.table.tree
        self.table.frame.pack(fill="both", expand=True)
        self.tree.tag_configure("sys", foreground=c(YELLOW))
        self.tree.bind("<Double-1>", lambda e: self.uninstall())
        self._sel_changed()
        self._spinner = Loading(self, _("Cargando apps…"))
        note = ctk.CTkLabel(self, text=_("Las marcadas como «Sistema» son de Windows: piden una confirmación extra antes de "
                                         "desinstalarlas."), font=font(11), text_color=MUTED)
        note.pack(anchor="w", pady=6)
        fit_wrap(note, self, pad=8)
        self.loaded = False

    def theme_changed(self):
        self.tree.tag_configure("sys", foreground=c(YELLOW))

    def on_show(self):
        if not self.loaded:
            self.load()

    def load(self):
        self.loaded = True
        self.status.configure(text=_("Cargando..."))
        self._spinner.show(self.tree)
        self.worker.start(winapps.list_apps, self._loaded,
                          lambda e: (self._spinner.hide(), self.status.configure(text=_("Error: {e}", e=e))))

    def _loaded(self, apps):
        self._spinner.hide()
        self.apps = apps
        self.fill()
        self.status.configure(text=_("{n} apps", n=len(apps)) + " · " + _("calculando tamaños..."))

        def sizes():
            for a in apps:
                a.size = winapps.folder_size(a.location)
            return True
        self.worker.start(sizes, lambda _r: (self.fill(), self.status.configure(text=_("{n} apps", n=len(apps)))))

    def fill(self):
        q = self.search.get().strip().lower()
        self.table.clear()
        self.visible = []
        for a in self.apps:
            if q and q not in a.display.lower() and q not in a.name.lower():
                continue
            i = len(self.visible)
            self.visible.append(a)
            self.table.insert(str(i), tk_text_safe(a.display), (
                tk_text_safe(a.publisher), a.version, fmt_size(a.size) if a.size else "—",
                _("Sistema") if a.system else _("App")), tags=("sys",) if a.system else ())
        self.table.refresh()

    def _sel_changed(self):
        """Botón «Desinstalar seleccionados (n)»: el número va en vivo y se apaga si no hay ninguna."""
        n = len(self.table.selected())
        self.btn.configure(text=_("Desinstalar seleccionados ({n})", n=n),
                           state="normal" if n and not self.busy else "disabled")

    def uninstall(self):
        """v1.0.15: desinstala TODAS las apps marcadas (casilla, Ctrl+clic o Mayús+clic), una tras otra."""
        if self.busy:
            return
        sel = self.table.selected()
        if not sel:
            info(self, _("Elige una app"), _("Selecciona al menos una app."))
            return
        chosen = [self.visible[int(s)] for s in sel]
        # Nunca: la Store, el menú Inicio, Seguridad de Windows ni librerías (no aparecen en la lista, pero por si acaso)
        chosen = [a for a in chosen if not winapps.is_critical(a.name, a.signature)]
        if not chosen:
            info(self, _("No se puede desinstalar"), _("Las apps seleccionadas son partes protegidas de Windows."))
            return
        if len(chosen) == 1:
            a = chosen[0]
            title = _("¿Desinstalar {name}?", name=a.display)
            head = f"{a.display}\n{a.publisher}"
        else:
            title = _("¿Desinstalar {n} apps?", n=len(chosen))
            head = "\n".join("• " + a.display + ("  (" + _("Sistema") + ")" if a.system else "") for a in chosen)
        note = (_("Esta app se puede volver a instalar desde la Microsoft Store.") + "\n" +
                _("Se desinstala solo para tu usuario.")) if len(chosen) == 1 else \
            (_("Estas apps se pueden volver a instalar desde la Microsoft Store.") + "\n" +
             _("Se desinstalan solo para tu usuario."))
        if not ask(self, title, head + "\n\n" + note, yes=_("Desinstalar"), danger=True):
            return
        system = [a for a in chosen if a.system]
        if len(system) == 1 and not ask(self, _("Es una app de Windows"),
                                        _("«{name}» es parte de Windows. Algunas funciones podrían dejar de estar "
                                          "disponibles hasta que la vuelvas a instalar desde la Microsoft Store. "
                                          "¿Desinstalarla igual?", name=system[0].display),
                                        yes=_("Sí, desinstalar"), danger=True):
            return
        if len(system) > 1 and not ask(self, _("Son apps de Windows"),
                                       "\n".join("• " + a.display for a in system) + "\n\n" +
                                       _("Estas apps son parte de Windows. Algunas funciones podrían dejar de estar "
                                         "disponibles hasta que las vuelvas a instalar desde la Microsoft Store. "
                                         "¿Desinstalarlas igual?"), yes=_("Sí, desinstalar"), danger=True):
            return
        self.busy = True
        self._sel_changed()
        self._queue = chosen
        self._ok, self._failed = [], []
        self._next(0)

    def _next(self, i):
        if i >= len(self._queue):
            self._finished()
            return
        a, n = self._queue[i], len(self._queue)
        self.status.configure(text=_("Desinstalando {i} de {n}: {name}...", i=i + 1, n=n, name=a.display) if n > 1
                              else _("Desinstalando {name}...", name=a.display))

        def work():
            ok, detail = winapps.uninstall(a)
            slog = history.SessionLog("apps_de_windows")
            slog.write(_("Desinstalar app de Windows: {name}", name=a.display))
            slog.write(f"{a.full_name}  ({a.publisher})")
            slog.write((_("DESINSTALADA") if ok else _("NO SE PUDO ({why})", why=detail.strip()[:300])))
            slog.close()
            history.add_entry("Apps de Windows", 0, [{"nombre": a.display, "liberado": 0, "borrados": 1 if ok else 0,
                                                      "saltados": 0 if ok else 1}], 1 if ok else 0, 0 if ok else 1,
                              slog.path, None, extra=_("Desinstalada solo para el usuario actual (Remove-AppxPackage)"))
            return ok

        def done(ok):
            (self._ok if ok else self._failed).append(a)
            self._next(i + 1)
        self.worker.start(work, done, lambda e: done(False))

    def _finished(self):
        ok, failed, n = self._ok, self._failed, len(self._queue)
        self.app.refresh_history()
        if n == 1:
            a = self._queue[0]
            if failed:
                self.status.configure(text=_("No se pudo desinstalar {name}.", name=a.display))
                info(self, _("No se pudo desinstalar"),
                     _("Windows no pudo desinstalar «{name}». Puede que esté abierta o que sea necesaria para el "
                       "sistema. No se cambió nada.", name=a.display))
            else:
                self.status.configure(text=_("{name} se desinstaló.", name=a.display))
        else:
            self.status.configure(text=_("Listo: se desinstalaron {ok} de {n} apps.", ok=len(ok), n=n))
            parts = []
            if ok:
                parts.append(_("Se desinstalaron ({n}):", n=len(ok)) + "\n" + "\n".join("• " + a.display for a in ok))
            if failed:
                parts.append(_("No se pudieron desinstalar ({n}):", n=len(failed)) + "\n" +
                             "\n".join("• " + a.display for a in failed) + "\n" +
                             _("Puede que estén abiertas o que sean necesarias para el sistema."))
            if ok:
                parts.append(_("Ahora se buscarán los residuos de las apps que se desinstalaron."))
            info(self, _("Resumen de la desinstalación"), "\n\n".join(parts))
        if not ok:
            self._release()
            return
        self.load()  # actualizar la lista en segundo plano

        def classic():
            try:
                return apps_mod.list_apps()
            except Exception:
                return []
        # La lista de programas clásicos (para no tocar sus carpetas) se lee en segundo plano
        self.worker.start(classic, lambda inst: self._leftovers_chain(list(ok), inst, 0),
                          lambda e: self._leftovers_chain(list(ok), [], 0))

    def _leftovers_chain(self, removed, installed, k):
        if k >= len(removed):
            self._release()
            return
        a = removed[k]
        extra = []
        data = winapps.data_folder(a)
        if data:
            extra.append((data, _("datos de la app que quedaron")))
        LeftoversFlow(self, self.worker, a.display, a.publisher, "", installed, extra=extra,
                      on_done=lambda go_on: self._leftovers_chain(removed, installed,
                                                                  k + 1 if go_on else len(removed))).start()

    def _release(self):
        self.busy = False
        self._sel_changed()
