"""Ventana principal de PC Master Clear."""
import os
import sys
import tkinter as tk
import webbrowser

import customtkinter as ctk

from . import ayudante, i18n, icons, instancia, updates
from .i18n import _
from .ui_clean import CleanPage
from .ui_common import (ACCENT, ACCENT_HOVER, BG, BORDER, CARD2, MUTED, SIDEBAR, TEXT, YELLOW, Coalescer, Worker, button, c, font,
                        info, setup_styles, solo_eventos_propios)
from .ui_manual import ManualPage
from .ui_pages import AppsPage, DiskPage, DupPage, HistoryPage, RestorePage, StartupPage
from .ui_settings import DONATE_URL, SettingsPage
from .ui_winapps import WinAppsPage
from .util import APP_NAME, APP_VERSION, is_admin, relaunch_as_admin, resource_path

# (clave, icono (ver icons.py), texto en español, pantalla)
PAGES = [
    ("clean", "clean", "Limpieza", CleanPage),
    ("disk", "disk", "Disco", DiskPage),
    ("dup", "dup", "Duplicados", DupPage),
    ("startup", "startup", "Inicio", StartupPage),
    ("apps", "apps", "Apps", AppsPage),
    ("winapps", "winapps", "Apps de Windows", WinAppsPage),
    ("restore", "restore", "Restauración", RestorePage),
    ("history", "history", "Historial", HistoryPage),
    ("manual", "manual", "Manual de usuario", ManualPage),
]
SETTINGS = ("settings", "settings", "Configuración", SettingsPage)


class _SideNav(ctk.CTkFrame):
    """Zona del menú lateral con desplazamiento. La barra solo aparece cuando el menú no cabe."""

    def __init__(self, parent):
        super().__init__(parent, fg_color=SIDEBAR, corner_radius=0)
        self.canvas = tk.Canvas(self, background=c(SIDEBAR), highlightthickness=0, bd=0, yscrollincrement=20)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = ctk.CTkFrame(self.canvas, fg_color=SIDEBAR, corner_radius=0)
        self._win = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.sb = ctk.CTkScrollbar(self, orientation="vertical", command=self.canvas.yview, button_color=BORDER)
        self.canvas.configure(yscrollcommand=self.sb.set)
        self._shown = False
        self._last = None  # último (ancho, alto, alto del menú) aplicado
        # Al arrastrar el borde, un solo ajuste cuando la ventana se queda quieta (ver Coalescer)
        self._sync_soon = Coalescer(self, self._sync)
        self.canvas.bind("<Configure>", self._sync_soon)
        self.inner.bind("<Configure>", self._sync_soon)
        self.add_wheel(self.canvas)
        self.add_wheel(self.inner)

    def add_wheel(self, widget):
        """La ruedita del ratón desplaza el menú aunque el puntero esté sobre un botón."""
        for target in (widget, getattr(widget, "_canvas", None)):
            if target is not None:
                tk.Misc.bind(target, "<MouseWheel>", self._wheel, "+")

    def _wheel(self, e):
        if self._shown:
            self.canvas.yview_scroll(-int(e.delta / 120) * 2, "units")
        return "break"

    def _sync(self, _e=None):
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        if cw <= 1 or ch <= 1:
            return
        need = self.inner.winfo_reqheight()
        if self._last == (cw, ch, need):  # nada cambió desde el último ajuste
            return
        self._last = (cw, ch, need)
        self.canvas.itemconfigure(self._win, width=cw)
        self.canvas.configure(scrollregion=(0, 0, cw, max(need, ch)))
        overflow = need > ch
        if overflow and not self._shown:
            self.sb.pack(side="right", fill="y", before=self.canvas)
            self._shown = True
        elif not overflow and self._shown:
            self.sb.pack_forget()
            self.canvas.yview_moveto(0)
            self._shown = False


def _set_icon(win):
    try:
        win.iconbitmap(resource_path("assets/icon.ico"))
    except Exception:
        pass


def apply_appearance():
    ctk.set_appearance_mode("light" if i18n.THEME == "light" else "dark")


class App(ctk.CTk):
    def __init__(self, admin: bool):
        super().__init__()
        self.admin = admin
        self.geometry("1280x800")
        self.minsize(1100, 680)
        self.configure(fg_color=BG)
        setup_styles(self)
        _set_icon(self)
        self.after(300, lambda: _set_icon(self))
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        # v1.0.28: el manejador de tamaño de customtkinter solo con los eventos de la ventana (no de cada widget)
        solo_eventos_propios(self)
        self.side = None
        self.content = None
        # v1.0.25: actualizaciones desde la app
        self.worker = Worker(self)
        self.update_info = None      # updates.Update cuando hay una versión más nueva
        self.update_busy = False     # descargando el instalador
        self._checking = False
        self.update_btn = None
        self._build()
        self.show("clean")
        # Revisión automática en segundo plano, cuando la ventana ya se ve (nunca retrasa la apertura).
        # PCMC_NO_UPDATE_CHECK=1 la apaga (lo usan las pruebas).
        if not os.environ.get("PCMC_NO_UPDATE_CHECK"):
            self.after(1500, self.check_updates)

    # ------------------------------------------------------------ armado
    def _build(self):
        self.title(f"{APP_NAME} {APP_VERSION}" + ("" if self.admin else "  " + _("(sin permisos de administrador)")))
        side = ctk.CTkFrame(self, fg_color=SIDEBAR, corner_radius=0, width=230)
        side.grid(row=0, column=0, sticky="ns")
        side.grid_propagate(False)
        side.pack_propagate(False)
        self.side = side
        ctk.CTkLabel(side, text="", image=icons.icon("sparkles", 40, "accent")).pack(pady=(10, 2))
        ctk.CTkLabel(side, text="PC Master Clear", font=font(19, "bold"), text_color=TEXT).pack()
        self.version_label = ctk.CTkLabel(side, text=_("versión {v}", v=APP_VERSION), font=font(11), text_color=MUTED)
        self.version_label.pack(pady=(0, 6))
        self.update_btn = None  # «Actualizar a la X.Y.Z»: solo existe si hay una versión más nueva

        # Abajo del todo (siempre visible): Configuración, Donar y los avisos. Se empaqueta antes que el menú
        # para que, con la ventana chica, lo que se achica sea el menú (que tiene barra de desplazamiento).
        foot = ctk.CTkFrame(side, fg_color=SIDEBAR, corner_radius=0)
        foot.pack(side="bottom", fill="x")
        key, icon, label, _cls = SETTINGS
        self.nav = {}
        self.nav[key] = self._nav_button(foot, key, icon, label)
        self.nav[key].pack(side="bottom", fill="x", padx=12, pady=(3, 14))
        # Donar: no es una pantalla (no va en self.nav), solo abre el enlace en el navegador
        self.donate_btn = self._nav_button(foot, "donate", "heart", "Donar para el cafecito")
        self.donate_btn.configure(command=lambda: webbrowser.open(DONATE_URL))
        self.donate_btn.pack(side="bottom", fill="x", padx=12, pady=(4, 3))
        ctk.CTkFrame(foot, height=2, fg_color=("#c3c7d6", "#363a4b")).pack(side="bottom", fill="x", padx=16,
                                                                           pady=(6, 4))
        ctk.CTkLabel(foot, text=_("100% local · sin anuncios\nsin telemetría"),
                     font=font(11), text_color=MUTED, justify="center").pack(side="bottom", pady=(8, 2))
        if not self.admin:
            ctk.CTkLabel(foot, text=_("Sin administrador:\nsolo puedes ver, no limpiar"),
                         image=icons.icon("warning", 18, "warn"), compound="top",
                         font=font(11, "bold"), text_color=YELLOW, justify="center").pack(side="bottom", pady=4)

        # Menú: ocupa lo que queda; si la ventana es bajita, se desplaza (sin dejar nada cortado)
        navbox = self.navbox = _SideNav(side)
        navbox.pack(side="top", fill="both", expand=True)
        for key, icon, label, _cls in PAGES:
            self.nav[key] = self._nav_button(navbox.inner, key, icon, label)
            self.nav[key].pack(fill="x", padx=12, pady=3)
            navbox.add_wheel(self.nav[key])

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=22, pady=18)
        self.pages = {}
        self.current = None
        if self.update_info:  # al cambiar de idioma se rearma todo: el aviso vuelve a aparecer
            self._show_update_button()

    def _nav_button(self, parent, key, icon, label):
        b = ctk.CTkButton(parent, text="  " + _(label), anchor="w", height=42, corner_radius=10,
                          font=font(14), fg_color="transparent", hover_color=CARD2, text_color=TEXT,
                          image=icons.icon(icon, 20, "text"), compound="left", command=lambda k=key: self.show(k))
        b._pcmc_icon = icon
        return b

    def rebuild(self, page="clean"):
        """Vuelve a armar toda la ventana (al cambiar de idioma)."""
        for w in (self.side, self.content):
            if w is not None:
                w.destroy()
        self._build()
        self.show(page)

    def apply_theme(self):
        """Cambia entre modo claro y oscuro al instante."""
        apply_appearance()
        setup_styles(self)
        self.navbox.canvas.configure(background=c(SIDEBAR))
        for p in self.pages.values():
            if hasattr(p, "theme_changed"):
                p.theme_changed()
        self.show(self.current or "clean")

    # ------------------------------------------------------------ navegación
    def page(self, key):
        if key not in self.pages:
            cls = next(cl for k, _i, _l, cl in PAGES + [SETTINGS] if k == key)
            self.pages[key] = cls(self.content, self)
        return self.pages[key]

    def show(self, key):
        if self.current and self.current in self.pages:
            self.pages[self.current].pack_forget()
        p = self.page(key)
        p.pack(fill="both", expand=True)
        self.current = key
        for k, b in self.nav.items():
            # Seleccionado: al pasar el puntero solo se oscurece un poco el morado (antes se volvía gris y
            # el texto blanco casi desaparecía). No seleccionados: el resaltado gris de siempre.
            b.configure(fg_color=ACCENT if k == key else "transparent",
                        hover_color=ACCENT_HOVER if k == key else CARD2,
                        text_color="#ffffff" if k == key else TEXT,
                        image=icons.icon(b._pcmc_icon, 20, "white" if k == key else "text"))
        if hasattr(p, "on_show"):
            p.on_show()

    def refresh_history(self):
        if "history" in self.pages:
            self.pages["history"].refresh()

    # ------------------------------------------------------------ actualizaciones (v1.0.25)
    def update_text(self):
        if self.update_busy:
            return _("Descargando…")
        return _("Actualizar a la {v}", v=self.update_info.version) if self.update_info else ""

    def check_updates(self, on_done=None):
        """Revisa GitHub en segundo plano. on_done(estado, update) con estado "new" / "latest" / "error".
        Sin on_done (revisión al abrir) un error no muestra nada: la app sigue normal."""
        if self._checking:
            if on_done:
                on_done("busy", None)
            return
        self._checking = True

        def work():
            try:
                return ("ok", updates.check())
            except Exception:  # noqa: BLE001  sin internet, GitHub no responde, respuesta mal formada
                return ("error", None)

        def done(r):
            self._checking = False
            kind, upd = r
            if kind == "ok":
                if not self.update_busy:
                    self.update_info = upd
                    self._show_update_button() if upd else self._hide_update_button()
                    self._settings_refresh()
                kind = "new" if upd else "latest"
            if on_done:
                on_done(kind, self.update_info if kind == "new" else None)
        self.worker.start(work, done, lambda e: done(("error", None)))

    def _show_update_button(self):
        try:
            if self.update_btn is not None and self.update_btn.winfo_exists():
                self.update_btn.configure(text=self.update_text(),
                                          state="disabled" if self.update_busy else "normal")
                return
        except tk.TclError:
            pass
        # v1.0.26: último elemento del menú, debajo de «Manual de usuario» (se desplaza junto con el menú)
        self.update_btn = button(self.navbox.inner, self.update_text(), self.start_update, "green", width=200,
                                 height=34, icon="refresh")
        self.update_btn.pack(after=self.nav["manual"], fill="x", padx=12, pady=(6, 3))
        self.navbox.add_wheel(self.update_btn)
        if self.update_busy:
            self.update_btn.configure(state="disabled")

    def _hide_update_button(self):
        try:
            if self.update_btn is not None and self.update_btn.winfo_exists():
                self.update_btn.destroy()
        except tk.TclError:
            pass
        self.update_btn = None

    def _settings_refresh(self):
        p = self.pages.get("settings")
        if p is not None and hasattr(p, "refresh_update"):
            try:
                p.refresh_update()
            except tk.TclError:
                pass

    def _set_update_state(self, text=None):
        """Aplica el estado (texto y habilitado) al botón de la barra lateral y al de Configuración."""
        if self.update_info:
            self._show_update_button()
            if text and self.update_btn is not None:
                self.update_btn.configure(text=text)
        self._settings_refresh()
        p = self.pages.get("settings")
        if text and p is not None and getattr(p, "update_btn", None) is not None:
            try:
                p.update_btn.configure(text=text)
            except tk.TclError:
                pass

    def start_update(self):
        """Descarga el instalador de la versión nueva a la carpeta temporal y lo verifica (tamaño y, si la release
        lo trae, SHA-256). v1.0.29: la app se cierra y un ayudante aparte instala cuando ya está cerrada."""
        u = self.update_info
        if not u or self.update_busy:
            return
        clean = self.pages.get("clean")
        if clean is not None and getattr(clean, "busy", False):
            info(self, _("Espera un momento"), _("Hay una limpieza o un análisis en curso. Actualiza cuando termine."))
            return
        self.update_busy = True
        self._set_update_state()
        last = {"p": -1}

        def progress(got, total):
            pct = int(got * 100 / total) if total else 0
            if pct != last["p"]:
                last["p"] = pct
                self.worker.post(self._set_update_state, _("Descargando… {p}%", p=pct))

        def work():
            try:
                return updates.download(u, progress)
            except updates.HashMismatch:  # el archivo ya se borró
                return "hash"
            except Exception:  # noqa: BLE001  tamaño distinto, sin internet, etc. (el archivo ya se borró)
                return None
        self.worker.start(work, self._update_downloaded, lambda e: self._update_downloaded(None))

    def _update_failed(self, text):
        self.update_busy = False
        self._set_update_state()
        info(self, _("No se pudo actualizar"), text)

    def _update_downloaded(self, path):
        if path == "hash":
            self._update_failed(_("El instalador descargado no coincide con el publicado (falló la verificación "
                                  "SHA-256). Se borró y no se instaló nada. Inténtalo de nuevo más tarde."))
            return
        if not path:
            self._update_failed(_("La descarga falló, inténtalo de nuevo."))
            return
        try:
            # v1.0.29: el ayudante espera a que la app se cierre del todo y recién entonces corre el instalador
            ayudante.start_helper(path)
        except OSError:
            self._update_failed(_("El instalador se descargó, pero no se pudo iniciar la actualización. "
                                  "Inténtalo de nuevo."))
            return
        self.after(300, self.destroy)


def admin_gate() -> bool | None:
    """Explica por qué se piden permisos y lanza el aviso de Windows (UAC).
    Devuelve None: el programa se reabre como administrador, o se cerró este aviso."""
    res = {"v": None}
    w = ctk.CTk()
    w.title(APP_NAME)
    w.configure(fg_color=BG)
    w.resizable(False, False)
    _set_icon(w)
    w.after(300, lambda: _set_icon(w))
    ctk.CTkLabel(w, text="  PC Master Clear", image=icons.icon("sparkles", 28, "accent"), compound="left",
                 font=font(22, "bold"), text_color=TEXT).pack(anchor="w", padx=26,
                                                                                           pady=(22, 4))
    ctk.CTkLabel(w, text=_("Se necesitan permisos de administrador"), font=font(15, "bold"), text_color=ACCENT).pack(
        anchor="w", padx=26)
    ctk.CTkLabel(w, text=_(
        "Varias limpiezas tocan carpetas de Windows (temporales del sistema, restos de Windows Update, "
        "registros, Prefetch) y antes de limpiar se crea un punto de restauración. Para todo eso Windows "
        "pide permiso de administrador.\n\n"
        "Al presionar «Continuar», Windows te mostrará un aviso: elige «Sí».\n"
        "Nada se borra sin que tú veas la lista y presiones «Limpiar»."),
        font=font(13), text_color=MUTED, justify="left", wraplength=480).pack(anchor="w", padx=26, pady=(8, 12))
    dont_show = ctk.BooleanVar(value=False)
    ctk.CTkCheckBox(w, text=_("No mostrar de nuevo"), variable=dont_show, font=font(12), text_color=MUTED,
                    fg_color=ACCENT, hover_color=ACCENT, border_color=BORDER, checkbox_width=20,
                    checkbox_height=20).pack(anchor="w", padx=26, pady=(0, 14))

    def remember():
        # Solo oculta este aviso informativo; la seguridad no cambia
        if dont_show.get():
            i18n.save_settings(show_admin_notice=False)
    row = ctk.CTkFrame(w, fg_color="transparent")
    row.pack(fill="x", padx=26, pady=(0, 10))
    msg = ctk.CTkLabel(w, text="", font=font(12), text_color=YELLOW, wraplength=480, justify="left")
    msg.pack(anchor="w", padx=26, pady=(0, 16))

    def go():
        remember()
        if relaunch_as_admin():
            res["v"] = None  # el programa se abre de nuevo como administrador
            w.destroy()
        else:
            msg.configure(text=_("No se dieron los permisos. Puedes intentarlo otra vez."))

    # v1.0.14: un solo botón, centrado (se quitó «Abrir solo para ver»)
    button(row, _("Continuar"), go, "primary", width=170, height=40).pack(anchor="center")
    w.update_idletasks()
    x = (w.winfo_screenwidth() - w.winfo_reqwidth()) // 2
    y = (w.winfo_screenheight() - w.winfo_reqheight()) // 3
    w.geometry(f"+{x}+{y}")
    w.mainloop()
    return res["v"]


def main():
    # v1.0.27: una sola copia. Si ya hay una abierta, se trae al frente y esta no abre nada.
    lock = instancia.adquirir()
    if lock == instancia.OCUPADO:
        instancia.traer_al_frente()
        return
    i18n.load_settings()
    apply_appearance()
    ctk.set_default_color_theme("dark-blue")
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PCMasterClear.App.1")
    except Exception:
        pass
    admin = is_admin()
    if not admin:
        # Se suelta antes de pedir permisos: la copia que se reabre como administrador tiene que poder tomarlo
        instancia.soltar(lock)
        if i18n.SHOW_ADMIN_NOTICE:
            r = admin_gate()
            if r is None:
                sys.exit(0)
        elif relaunch_as_admin():
            # Sin el aviso informativo: Windows pide el permiso (UAC) directamente
            sys.exit(0)
        # Si no se dio el permiso, se abre en modo "solo ver"
        lock = instancia.adquirir()
        if lock == instancia.OCUPADO:
            instancia.traer_al_frente()
            return
    try:
        App(admin).mainloop()
    finally:
        # Al cerrarse (también para dejar paso al instalador de una actualización) el bloqueo queda libre
        instancia.soltar(lock)

__all__ = ["App", "main", "c"]
