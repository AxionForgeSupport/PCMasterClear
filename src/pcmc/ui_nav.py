"""Navegaciones de la ventana principal (v1.0.32): cada tema tiene la suya.

- Oscuro ("dark"): barra lateral izquierda con iconos y texto (la de siempre, sin cambios).
- Claro ("light"): barra superior horizontal con las pantallas como pestañas; el pie a la derecha.
- Glass ("glass"): barra flotante de cristal en forma de píldora, plegable (solo iconos) y expandible (panel con
  buscador y secciones), como el video de referencia «Glassy SideBar V5». El efecto cristal es solo de colores:
  nada de transparencia real ni desenfoque de Windows.
- Medianoche ("medianoche"): riel vertical fijo de solo iconos; el nombre sale al pasar el mouse.
- Atardecer ("atardecer"): barra inferior horizontal con las pantallas (menú abajo, contenido arriba).

Todas tienen las mismas piezas, que la ventana usa igual en cualquier tema:
  app.nav[clave]   botón de cada pantalla (las de PAGES y Configuración)
  app.donate_btn   botón Donar
  app.notices      avisos [(widget, texto)]: «100% local…» y, sin administrador, «solo puedes ver»
  app.side         el marco de la navegación (se destruye al rearmar)
  app._place_update()  crea y coloca el botón «Actualizar a la X.Y.Z» en el sitio de esa navegación
"""
import tkinter as tk
import webbrowser

import customtkinter as ctk

from . import icons
from .i18n import _
from .ui_common import (ACCENT, ACCENT_HOVER, ACTIVE, BORDER, CARD2, LIQUID, MUTED, NAV_ACTIVE, RED, SEPARATOR,
                        SIDEBAR, TEXT, YELLOW, Coalescer, Toolbar, button, c, font)
from .util import APP_VERSION

LOCAL_TEXT = "100% local · sin anuncios\nsin telemetría"
LOCAL_TEXT_1L = "100% local · sin anuncios · sin telemetría"
ADMIN_TEXT = "Sin administrador:\nsolo puedes ver, no limpiar"
ADMIN_TEXT_1L = "Sin administrador: solo puedes ver, no limpiar"
DONATE_TEXT = "Donar para el cafecito"

# Secciones del menú Glass expandido (como MAIN / WORKSPACE del video)
GLASS_SECTIONS = [
    ("PRINCIPAL", ["clean", "disk", "dup"]),
    ("PROGRAMAS", ["startup", "apps", "winapps"]),
    ("SISTEMA", ["restore", "history"]),
    ("AYUDA", ["manual"]),
]

LOOK_DEFAULT = {"fg": ACCENT, "hover": ACCENT_HOVER, "text": "#ffffff", "icon": "white"}
# Glass: el ítem activo queda con un fondo «escarchado» (casi blanco) y el icono y el texto en azul
LOOK_GLASS = {"fg": NAV_ACTIVE, "hover": NAV_ACTIVE, "text": ACCENT, "icon": "accent"}
# Glass líquido (v1.0.33): fondo escarchado más marcado y texto blanco (sobre el vidrio solo se lee lo claro)
LOOK_GLASS_LIQUID = {"fg": NAV_ACTIVE, "hover": NAV_ACTIVE, "text": "#ffffff", "icon": "white"}


# ------------------------------------------------------------ piezas comunes
class Tip:
    """Nombre que aparece al pasar el mouse (para los botones de solo icono)."""

    def __init__(self, widget, text, side="right"):
        self.widget, self.text, self.side = widget, text, side
        self._win = None
        self._job = None
        widget.bind("<Enter>", self._enter, add="+")
        widget.bind("<Leave>", self._leave, add="+")
        widget.bind("<ButtonPress>", self._leave, add="+")
        widget._pcmc_tip = self

    def _enter(self, _e=None):
        self._cancel()
        self._job = self.widget.after(250, self._show)

    def _cancel(self):
        if self._job is not None:
            try:
                self.widget.after_cancel(self._job)
            except tk.TclError:
                pass
            self._job = None

    def _show(self):
        self._job = None
        if self._win is not None or not self.text:
            return
        try:
            w = self.widget
            win = tk.Toplevel(w)
            win.wm_overrideredirect(True)
            win.attributes("-topmost", True)
            lbl = tk.Label(win, text=self.text, bg=c(CARD2), fg=c(TEXT), font=("Segoe UI", 10), padx=8, pady=4,
                           justify="left", highlightthickness=1, highlightbackground=c(BORDER))
            lbl.pack()
            win.update_idletasks()
            if self.side == "right":
                x = w.winfo_rootx() + w.winfo_width() + 8
                y = w.winfo_rooty() + (w.winfo_height() - win.winfo_reqheight()) // 2
            elif self.side == "top":
                x = w.winfo_rootx() + (w.winfo_width() - win.winfo_reqwidth()) // 2
                y = w.winfo_rooty() - win.winfo_reqheight() - 6
            else:
                x = w.winfo_rootx() + (w.winfo_width() - win.winfo_reqwidth()) // 2
                y = w.winfo_rooty() + w.winfo_height() + 6
            win.geometry(f"+{max(0, x)}+{max(0, y)}")
            self._win = win
        except tk.TclError:
            self._win = None

    def _leave(self, _e=None):
        self._cancel()
        if self._win is not None:
            try:
                self._win.destroy()
            except tk.TclError:
                pass
            self._win = None

    def set_text(self, text):
        self.text = text


class ScrollNav(ctk.CTkFrame):
    """Zona del menú con desplazamiento. La barra solo aparece cuando el menú no cabe.
    (Es la de la barra lateral de siempre; v1.0.32: también la usan Glass y Medianoche.)"""

    def __init__(self, parent, bg=SIDEBAR):
        super().__init__(parent, fg_color=bg, corner_radius=0)
        self._bg = bg
        self.canvas = tk.Canvas(self, background=c(bg), highlightthickness=0, bd=0, yscrollincrement=20)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = ctk.CTkFrame(self.canvas, fg_color=bg, corner_radius=0)
        self._win = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.sb = ctk.CTkScrollbar(self, orientation="vertical", command=self.canvas.yview, button_color=BORDER,
                                   width=12)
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


def _text_button(app, parent, key, icon, label, height=42, size=20, fsize=14, command=None):
    b = ctk.CTkButton(parent, text="  " + _(label), anchor="w", height=height, corner_radius=10,
                      font=font(fsize), fg_color="transparent", hover_color=CARD2, text_color=TEXT,
                      image=icons.icon(icon, size, "text"), compound="left",
                      command=command or (lambda k=key: app.show(k)))
    b._pcmc_icon, b._pcmc_size, b._pcmc_label = icon, size, label
    return b


def _icon_button(app, parent, key, icon, label, size=20, box=42, tip="right", command=None):
    b = ctk.CTkButton(parent, text="", width=box, height=box, corner_radius=12, fg_color="transparent",
                      hover_color=CARD2, text_color=TEXT, image=icons.icon(icon, size, "text"),
                      command=command or (lambda k=key: app.show(k)))
    b._pcmc_icon, b._pcmc_size, b._pcmc_label = icon, size, label
    Tip(b, _(label), tip)
    return b


def _notice_icon(app, parent, icon, color, text, tip="right"):
    lbl = ctk.CTkLabel(parent, text="", image=icons.icon(icon, 18, color), width=36, height=30)
    Tip(lbl, _(text).replace("\n", " "), tip)
    app.notices.append((lbl, _(text)))
    return lbl


def _donate(app):
    webbrowser.open(_donate_url())


def _donate_url():
    from .ui_settings import DONATE_URL
    return DONATE_URL


def _logo(parent, size):
    return ctk.CTkLabel(parent, text="", image=icons.icon("sparkles", size, "accent"))


def _reset_grid(app):
    for i in range(3):
        app.grid_rowconfigure(i, weight=0)
        app.grid_columnconfigure(i, weight=0)
    app.grid_rowconfigure(1, weight=1)
    app.grid_columnconfigure(1, weight=1)


def _content(app, padx=22, pady=18):
    app.content = ctk.CTkFrame(app, fg_color="transparent")
    app.content.grid(row=1, column=1, sticky="nsew", padx=padx, pady=pady)


# ------------------------------------------------------------ Oscuro: la barra lateral de siempre
def build_lateral(app, pages, settings):
    side = ctk.CTkFrame(app, fg_color=SIDEBAR, corner_radius=0, width=230)
    side.grid(row=1, column=0, sticky="ns")
    side.grid_propagate(False)
    side.pack_propagate(False)
    app.side = side
    _logo(side, 40).pack(pady=(10, 2))
    ctk.CTkLabel(side, text="PC Master Clear", font=font(19, "bold"), text_color=TEXT).pack()
    app.version_label = ctk.CTkLabel(side, text=_("versión {v}", v=APP_VERSION), font=font(11), text_color=MUTED)
    app.version_label.pack(pady=(0, 6))

    # Abajo del todo (siempre visible): Configuración, Donar y los avisos. Se empaqueta antes que el menú
    # para que, con la ventana chica, lo que se achica sea el menú (que tiene barra de desplazamiento).
    foot = ctk.CTkFrame(side, fg_color=SIDEBAR, corner_radius=0)
    foot.pack(side="bottom", fill="x")
    key, icon, label, _cls = settings
    app.nav[key] = _text_button(app, foot, key, icon, label)
    app.nav[key].pack(side="bottom", fill="x", padx=12, pady=(3, 14))
    # Donar: no es una pantalla (no va en app.nav), solo abre el enlace en el navegador
    app.donate_btn = _text_button(app, foot, "donate", "heart", DONATE_TEXT, command=lambda: _donate(app))
    app.donate_btn.pack(side="bottom", fill="x", padx=12, pady=(4, 3))
    ctk.CTkFrame(foot, height=2, fg_color=SEPARATOR).pack(side="bottom", fill="x", padx=16, pady=(6, 4))
    local = ctk.CTkLabel(foot, text=_(LOCAL_TEXT), font=font(11), text_color=MUTED, justify="center")
    local.pack(side="bottom", pady=(8, 2))
    app.notices.append((local, _(LOCAL_TEXT)))
    if not app.admin:
        warn = ctk.CTkLabel(foot, text=_(ADMIN_TEXT), image=icons.icon("warning", 18, "warn"), compound="top",
                            font=font(11, "bold"), text_color=YELLOW, justify="center")
        warn.pack(side="bottom", pady=4)
        app.notices.append((warn, _(ADMIN_TEXT)))

    # Menú: ocupa lo que queda; si la ventana es bajita, se desplaza (sin dejar nada cortado)
    navbox = app.navbox = ScrollNav(side)
    navbox.pack(side="top", fill="both", expand=True)
    for key, icon, label, _cls in pages:
        app.nav[key] = _text_button(app, navbox.inner, key, icon, label)
        app.nav[key].pack(fill="x", padx=12, pady=3)
        navbox.add_wheel(app.nav[key])

    def place_update():
        # v1.0.26: último elemento del menú, debajo de «Manual de usuario» (se desplaza junto con el menú)
        b = button(navbox.inner, app.update_text(), app.start_update, "green", width=200, height=34, icon="refresh")
        b.pack(after=app.nav["manual"], fill="x", padx=12, pady=(6, 3))
        navbox.add_wheel(b)
        return b
    app._place_update = place_update
    _content(app)


# ------------------------------------------------------------ Claro y Atardecer: barra horizontal
def build_bar(app, pages, settings, where="top"):
    """Barra horizontal con las pantallas como pestañas (arriba en Claro, abajo en Atardecer).
    El pie (Configuración, Donar y avisos) queda a la derecha de la barra. Si las pestañas no caben en una línea,
    pasan a la siguiente (Toolbar), así nunca se corta ninguna."""
    row = 0 if where == "top" else 2
    side = ctk.CTkFrame(app, fg_color=SIDEBAR, corner_radius=0)
    side.grid(row=row, column=0, columnspan=2, sticky="ew")
    app.side = side
    app.navbox = None
    line = ctk.CTkFrame(app, height=1, fg_color=SEPARATOR, corner_radius=0)  # borde entre barra y contenido
    line.grid(row=row, column=0, columnspan=2, sticky="sew" if where == "top" else "new")
    side._pcmc_line = line
    tip = "bottom" if where == "top" else "top"

    left = ctk.CTkFrame(side, fg_color="transparent")
    left.pack(side="left", padx=(14, 6), pady=8, anchor="n" if where == "top" else "s")
    logo = _logo(left, 30)
    logo.pack(side="left")
    Tip(logo, "PC Master Clear · " + _("versión {v}", v=APP_VERSION), tip)
    app.version_label = logo

    right = ctk.CTkFrame(side, fg_color="transparent")
    right.pack(side="right", padx=(6, 12), pady=8, anchor="n" if where == "top" else "s")
    key, icon, label, _cls = settings
    app.nav[key] = _text_button(app, right, key, icon, label, height=36, size=18, fsize=13)
    app.nav[key].configure(width=20)
    app.nav[key].pack(side="right", padx=(4, 0))
    app.donate_btn = _icon_button(app, right, "donate", "heart", DONATE_TEXT, size=18, box=36, tip=tip,
                                  command=lambda: _donate(app))
    app.donate_btn.pack(side="right", padx=2)
    local = ctk.CTkLabel(right, text=_(LOCAL_TEXT), font=font(10), text_color=MUTED, justify="right")
    local.pack(side="right", padx=(6, 6))
    app.notices.append((local, _(LOCAL_TEXT)))
    if not app.admin:
        warn = _notice_icon(app, right, "warning", "warn", ADMIN_TEXT, tip)
        warn.pack(side="right")
    app._bar_right = right

    tabs = Toolbar(side, pady=(6, 6), padx=(6, 6))
    tabs.pack_configure(side="left", fill="x", expand=True)
    for key, icon, label, _cls in pages:
        app.nav[key] = _text_button(app, tabs, key, icon, label, height=34, size=18, fsize=13)
        app.nav[key].configure(text=" " + _(label), width=20)  # del ancho de su texto (no 140 px fijos)
        tabs.add(app.nav[key], padx=2, pady=2)

    def place_update():
        # Icono verde con su nombre al pasar el mouse: con texto ocuparía el sitio de una pestaña más
        b = button(right, "", app.start_update, "green", width=36, height=36, icon="refresh")
        b._pcmc_compact = True
        Tip(b, app.update_text(), tip)
        b.pack(side="right", padx=(6, 6))
        return b
    app._place_update = place_update
    # Con la barra horizontal queda menos alto para el contenido: un poco menos de margen arriba y abajo
    _content(app, pady=(14, 12))


# ------------------------------------------------------------ Medianoche: riel de solo iconos
def build_rail(app, pages, settings):
    side = ctk.CTkFrame(app, fg_color=SIDEBAR, corner_radius=0, width=72)
    side.grid(row=1, column=0, sticky="ns")
    side.grid_propagate(False)
    side.pack_propagate(False)
    app.side = side
    logo = _logo(side, 32)
    logo.pack(pady=(14, 10))
    Tip(logo, "PC Master Clear · " + _("versión {v}", v=APP_VERSION))
    app.version_label = logo

    foot = ctk.CTkFrame(side, fg_color=SIDEBAR, corner_radius=0)
    foot.pack(side="bottom", fill="x", pady=(4, 12))
    key, icon, label, _cls = settings
    app.nav[key] = _icon_button(app, foot, key, icon, label)
    app.nav[key].pack(side="bottom", pady=3)
    app.donate_btn = _icon_button(app, foot, "donate", "heart", DONATE_TEXT, command=lambda: _donate(app))
    app.donate_btn.pack(side="bottom", pady=3)
    ctk.CTkFrame(foot, height=2, width=36, fg_color=SEPARATOR).pack(side="bottom", pady=6)
    _notice_icon(app, foot, "shield", "muted", LOCAL_TEXT).pack(side="bottom", pady=2)
    if not app.admin:
        _notice_icon(app, foot, "warning", "warn", ADMIN_TEXT).pack(side="bottom", pady=2)
    app._rail_foot = foot

    navbox = app.navbox = ScrollNav(side)
    navbox.pack(side="top", fill="both", expand=True)
    for key, icon, label, _cls in pages:
        app.nav[key] = _icon_button(app, navbox.inner, key, icon, label)
        app.nav[key].pack(pady=3)
        navbox.add_wheel(app.nav[key])

    def place_update():
        b = button(navbox.inner, "", app.start_update, "green", width=42, height=42, icon="refresh")
        b._pcmc_compact = True
        Tip(b, app.update_text())
        b.pack(after=app.nav["manual"], pady=(8, 3))
        navbox.add_wheel(b)
        return b
    app._place_update = place_update
    _content(app)


# ------------------------------------------------------------ Glass: píldora flotante de cristal
class GlassNav(ctk.CTkFrame):
    """Barra flotante de cristal, separada del borde. Plegada: solo iconos (con su nombre al pasar el mouse y un
    puntito rojo si esa pantalla tiene algo que avisar). Expandida: logo y nombre, buscador de pantallas,
    secciones y Configuración abajo. «>» la expande y «<» la pliega."""

    W_COLLAPSED = 66
    W_EXPANDED = 218  # + 12 de margen = 230, lo mismo que la barra lateral de Oscuro

    def __init__(self, app, pages, settings):
        super().__init__(app, fg_color="transparent", corner_radius=0)
        self.app, self.pages, self.settings = app, pages, settings
        self.query = ""
        self.pill = None
        self._rows = []  # (clave o None para títulos, widget) en orden, para el buscador
        self.build()

    @property
    def expanded(self):
        return bool(getattr(self.app, "_glass_expanded", False))

    def toggle(self):
        self.app._glass_expanded = not self.expanded
        self.query = ""
        self.build()
        self.app._restyle_nav(self.app.current)
        if self.expanded and getattr(self, "search", None) is not None:
            self.after(50, self.search.focus_set)

    def open_search(self):
        if not self.expanded:
            self.toggle()
        elif getattr(self, "search", None) is not None:
            self.search.focus_set()

    def build(self):
        app = self.app
        for w in {getattr(self, "shell", None), self.pill} - {None}:
            if w.winfo_exists():
                w.destroy()
        self.shell = None
        app.nav, app.notices, app.update_btn = {}, [], None
        self._rows = []
        self.search = None
        exp = self.expanded
        width = self.W_EXPANDED if exp else self.W_COLLAPSED
        if ACTIVE.get("liquid"):
            # v1.0.33 Liquid Glass: la píldora deja ver el fondo desenfocado de Windows (su tinte es casi negro) y
            # lleva luz en el borde: brillante arriba y a la izquierda, tenue abajo y a la derecha, y un reflejo
            # blanco fino arriba por dentro. Es la pieza que más brilla.
            # v1.0.34: un solo marco con su borde redondeado (antes eran dos marcos anidados y las esquinas del de
            # adentro asomaban como cuadritos fuera de la curva). La luz va encima, solo en los tramos rectos.
            pill = self.pill = ctk.CTkFrame(self, fg_color=SIDEBAR, corner_radius=26, border_width=2,
                                            border_color=LIQUID["rim_soft"], width=width)
            pill.pack(fill="y", expand=True)
            self.shell = pill
            # Borde izquierdo brillante (la luz le da desde arriba a la izquierda)
            tk.Frame(pill, bg=LIQUID["rim"], bd=0, highlightthickness=0).place(x=0, y=30, relheight=1.0,
                                                                               height=-60, width=2)
            if exp:  # reflejo blanco fino por dentro, arriba (plegada, el tramo recto de arriba mide casi nada)
                tk.Frame(pill, bg=LIQUID["shine"], bd=0, highlightthickness=0).place(x=34, y=5, relwidth=1.0,
                                                                                     width=-68, height=1)
        else:
            pill = self.pill = ctk.CTkFrame(self, fg_color=SIDEBAR, corner_radius=26, border_width=1,
                                            border_color=BORDER, width=width)
            pill.pack(fill="y", expand=True)
        pill.pack_propagate(False)

        # Cabecera: logo (y nombre, si está expandida) y la flecha
        head = ctk.CTkFrame(pill, fg_color="transparent")
        head.pack(fill="x", padx=10, pady=(14, 6))
        arrow = ctk.CTkButton(head, text="<" if exp else ">", width=24, height=24, corner_radius=12,
                              font=font(12, "bold"), fg_color=c(NAV_ACTIVE), hover_color=CARD2, text_color=TEXT,
                              border_width=1, border_color=BORDER, command=self.toggle)
        Tip(arrow, _("Plegar menú") if exp else _("Expandir menú"))
        self.arrow = arrow
        logo = _logo(head, 30 if exp else 28)
        app.version_label = logo
        if exp:
            logo.pack(side="left")
            names = ctk.CTkFrame(head, fg_color="transparent")
            names.pack(side="left", padx=(8, 0))
            ctk.CTkLabel(names, text="PC Master Clear", font=font(14, "bold"), text_color=TEXT,
                         height=18).pack(anchor="w")
            ctk.CTkLabel(names, text=_("versión {v}", v=APP_VERSION), font=font(10), text_color=MUTED,
                         height=14).pack(anchor="w")
            arrow.pack(side="right")
        else:
            logo.pack()
            arrow.pack(pady=(6, 0))

        # Buscador
        if exp:
            self.search = ctk.CTkEntry(pill, placeholder_text=_("Buscar pantallas"), height=34, corner_radius=12,
                                       font=font(12), fg_color=CARD2, border_color=BORDER, text_color=TEXT)
            self.search.pack(fill="x", padx=12, pady=(6, 6))
            self.search.bind("<KeyRelease>", self._filter)
        else:
            b = _icon_button(app, pill, "search", "search_file", "Buscar pantallas", size=18, box=40,
                             command=self.open_search)
            b.pack(pady=(4, 2))
        ctk.CTkFrame(pill, height=1, fg_color=SEPARATOR).pack(fill="x", padx=16, pady=(4, 2))

        # Abajo (siempre visible): avisos, Donar y Configuración como «tarjeta del usuario»
        foot = ctk.CTkFrame(pill, fg_color="transparent")
        foot.pack(side="bottom", fill="x", padx=8, pady=(2, 12))
        key, icon, label, _cls = self.settings
        if exp:
            card = _text_button(app, foot, key, icon, label, height=44, size=20, fsize=13)
            card.pack(side="bottom", fill="x", padx=2, pady=(4, 0))
            app.donate_btn = _text_button(app, foot, "donate", "heart", DONATE_TEXT, height=34, size=18, fsize=12,
                                          command=lambda: _donate(app))
            app.donate_btn.pack(side="bottom", fill="x", padx=2, pady=2)
            ctk.CTkFrame(foot, height=1, fg_color=SEPARATOR).pack(side="bottom", fill="x", padx=8, pady=4)
            local = ctk.CTkLabel(foot, text=_(LOCAL_TEXT), font=font(10), text_color=MUTED, justify="center")
            local.pack(side="bottom", pady=(2, 0))
            app.notices.append((local, _(LOCAL_TEXT)))
            if not app.admin:
                warn = ctk.CTkLabel(foot, text=_(ADMIN_TEXT), image=icons.icon("warning", 16, "warn"),
                                    compound="left", font=font(10, "bold"), text_color=YELLOW, justify="left")
                warn.pack(side="bottom", pady=2)
                app.notices.append((warn, _(ADMIN_TEXT)))
        else:
            card = _icon_button(app, foot, key, icon, label, box=42)
            # v1.0.35: radio 16 (con 21 el botón quedaba más ancho que la píldora plegada y la tuerca salía recortada)
            card.configure(corner_radius=16)
            card.pack(side="bottom", pady=(4, 0))
            app.donate_btn = _icon_button(app, foot, "donate", "heart", DONATE_TEXT, size=18, box=40,
                                          command=lambda: _donate(app))
            app.donate_btn.pack(side="bottom", pady=2)
            ctk.CTkFrame(foot, height=1, width=30, fg_color=SEPARATOR).pack(side="bottom", pady=4)
            _notice_icon(app, foot, "shield", "muted", LOCAL_TEXT).pack(side="bottom")
            if not app.admin:
                _notice_icon(app, foot, "warning", "warn", ADMIN_TEXT).pack(side="bottom")
        app.nav[key] = card
        self._dot(card, bool(app.update_info))

        # Pantallas (con desplazamiento si no caben)
        box = self.box = ScrollNav(pill, bg=SIDEBAR)
        box.pack(side="top", fill="both", expand=True, padx=(6, 4), pady=2)
        app.navbox = box
        names = {k: (i, l) for k, i, l, _c in self.pages}
        if exp:
            empty = ctk.CTkLabel(box.inner, text=_("Ninguna pantalla coincide"), font=font(11), text_color=MUTED)
            self._empty = empty
            for title, keys in GLASS_SECTIONS:
                t = ctk.CTkLabel(box.inner, text=_(title), font=font(10, "bold"), text_color=MUTED, anchor="w",
                                 height=22)
                self._rows.append((None, t, title))
                for k in keys:
                    i, l = names[k]
                    b = _text_button(app, box.inner, k, i, l, height=36, size=18, fsize=13)
                    app.nav[k] = b
                    box.add_wheel(b)
                    self._rows.append((k, b, title))
            self._repack()
        else:
            for k, i, l, _c in self.pages:
                b = _icon_button(app, box.inner, k, i, l, box=42)
                b.pack(pady=2)
                app.nav[k] = b
                box.add_wheel(b)

        def place_update():
            if self.expanded:
                b = button(box.inner, app.update_text(), app.start_update, "green", width=180, height=34,
                           icon="refresh")
                b.pack(after=app.nav["manual"], fill="x", padx=6, pady=(6, 3))
            else:
                b = button(box.inner, "", app.start_update, "green", width=42, height=42, icon="refresh")
                b._pcmc_compact = True
                Tip(b, app.update_text())
                b.pack(after=app.nav["manual"], pady=(6, 3))
            box.add_wheel(b)
            self._dot(app.nav[self.settings[0]], True)
            return b
        app._place_update = place_update
        app._nav_dots = lambda on: self._dot(app.nav.get(self.settings[0]), on)
        if app.update_info:
            app._show_update_button()

    def _dot(self, widget, on):
        """Puntito rojo de aviso sobre un botón (Configuración, cuando hay una versión nueva)."""
        if widget is None:
            return
        dot = getattr(widget, "_pcmc_dot", None)
        if on and dot is None:
            dot = ctk.CTkFrame(widget, width=9, height=9, corner_radius=5, fg_color=RED, border_width=0)
            dot.place(relx=1.0, x=-9 if self.expanded else -7, y=5, anchor="ne")
            widget._pcmc_dot = dot
        elif not on and dot is not None:
            dot.destroy()
            widget._pcmc_dot = None

    def _repack(self):
        """Muestra en orden las pantallas que coinciden con el buscador (y el título de cada sección con alguna)."""
        q = self.query.strip().lower()
        visible = {k for k, w, _t in self._rows if k and (not q or q in _(w._pcmc_label).lower())}
        upd = self.app.update_btn
        for _k, w, _t in self._rows:
            w.pack_forget()
        self._empty.pack_forget()
        for k, w, title in self._rows:
            if k is None:
                if any(kk in visible for kk, _w, tt in self._rows if kk and tt == title):
                    w.pack(fill="x", padx=12, pady=(8, 0))
            elif k in visible:
                w.pack(fill="x", padx=4, pady=1)
        if not visible:
            self._empty.pack(pady=10)
        if upd is not None and upd.winfo_exists():
            if "manual" in visible:
                upd.pack(after=self.app.nav["manual"], fill="x", padx=6, pady=(6, 3))
            else:
                upd.pack_forget()

    def _filter(self, _e=None):
        if self.search is None:
            return
        q = self.search.get()
        if q == self.query:
            return
        self.query = q
        self._repack()


def build_glass(app, pages, settings):
    nav = GlassNav(app, pages, settings)
    nav.grid(row=1, column=0, sticky="ns", padx=(12, 0), pady=12)
    app.side = nav
    app.glass = nav
    _content(app)


# ------------------------------------------------------------ Atardecer: barra de cuero (v1.0.36)
# Como el video «Menu atardecer» (Skeuomorphism Dashboard V2): barra lateral flotante color cuero, logo en una
# moneda dorada, secciones en versalitas, el ítem activo como una pastilla crema en relieve, burbujas rojas con
# número, una tarjeta crema abajo con barra de progreso (aquí: el espacio usado del disco C:) y «Plegar menú».
# Son colores propios del menú: el resto de Atardecer (pantallas, diálogos) no cambia.
FOLIO = {
    "leather": "#4b2e22", "edge": "#6b4636", "text": "#efe1cf", "muted": "#b9977f", "hover": "#5d3b2d",
    "active": "#f1e6d4", "active_hover": "#f7eee1", "ink": "#3a2418", "coin": "#c99a3b", "coin_edge": "#efd38f",
    "card": "#f1e6d4", "card_muted": "#7d5f4b", "bar": "#c99a3b", "bar_bg": "#d8c7ad", "badge": "#b5383a",
}
LOOK_FOLIO = {"fg": FOLIO["active"], "hover": FOLIO["active_hover"], "text": FOLIO["ink"],
              "icon": (FOLIO["ink"], FOLIO["ink"])}
FOLIO_ICON = (FOLIO["text"], FOLIO["text"])  # iconos crema sobre el cuero
FOLIO_SECTIONS = GLASS_SECTIONS + [("AJUSTES", ["settings"])]


def _folio_small_caps(parent, text):
    return ctk.CTkLabel(parent, text=" ".join(_(text)), font=font(9, "bold"), text_color=FOLIO["muted"],
                        anchor="w", height=20)


def _disk_usage():
    """(usado, total) en bytes del disco C:, o None si no se puede leer (la tarjeta de abajo)."""
    try:
        import shutil
        u = shutil.disk_usage("C:\\")
        return u.used, u.total
    except (OSError, ValueError):
        return None


class FolioNav(ctk.CTkFrame):
    W_EXPANDED = 216  # + 14 de margen = 230, igual que la barra lateral de Oscuro
    W_COLLAPSED = 70

    def __init__(self, app, pages, settings):
        super().__init__(app, fg_color="transparent", corner_radius=0)
        self.app, self.pages, self.settings = app, pages, settings
        self.bar = None
        self.build()

    @property
    def expanded(self):
        return bool(getattr(self.app, "_folio_expanded", True))  # como en el video, empieza expandida

    def toggle(self):
        self.app._folio_expanded = not self.expanded
        self.build()
        self.app._restyle_nav(self.app.current)

    def _item(self, parent, key, icon, label, command=None):
        app, exp = self.app, self.expanded
        b = ctk.CTkButton(parent, text=("  " + _(label)) if exp else "", anchor="w" if exp else "center",
                          height=36, width=20 if exp else 44, corner_radius=12, font=font(13, "bold"),
                          fg_color="transparent", hover_color=FOLIO["hover"], text_color=FOLIO["text"],
                          image=icons.icon(icon, 18, FOLIO_ICON), compound="left",
                          command=command or (lambda k=key: app.show(k)))
        b._pcmc_icon, b._pcmc_size, b._pcmc_label = icon, 18, label
        b._pcmc_idle = {"hover": FOLIO["hover"], "text": FOLIO["text"], "icon": FOLIO_ICON}
        if not exp:
            Tip(b, _(label))
        return b

    def _badge(self, widget, number):
        """Burbuja roja con número (como «3» en Inbox del video): en Configuración, cuando hay versión nueva."""
        old = getattr(widget, "_pcmc_badge", None)
        if old is not None:
            old.destroy()
            widget._pcmc_badge = None
        if not number:
            return
        if self.expanded:
            b = ctk.CTkLabel(widget, text=str(number), width=18, height=18, corner_radius=9,
                             fg_color=FOLIO["badge"], text_color="#ffffff", font=font(10, "bold"))
            b.place(relx=1.0, x=-10, rely=0.5, anchor="e")
        else:  # plegada: un puntito en la esquina, para no tapar el icono
            b = ctk.CTkFrame(widget, width=9, height=9, corner_radius=5, fg_color=FOLIO["badge"])
            b.place(relx=1.0, x=-3, y=3, anchor="ne")
        widget._pcmc_badge = b

    def build(self):
        app = self.app
        if self.bar is not None and self.bar.winfo_exists():
            self.bar.destroy()
        app.nav, app.notices, app.update_btn = {}, [], None
        exp = self.expanded
        bar = self.bar = ctk.CTkFrame(self, fg_color=FOLIO["leather"], corner_radius=22, border_width=1,
                                      border_color=FOLIO["edge"], width=self.W_EXPANDED if exp else self.W_COLLAPSED)
        bar.pack(fill="y", expand=True)
        bar.pack_propagate(False)

        # Cabecera: moneda dorada con el logo, nombre en letra con serifa y versión en versalitas
        head = ctk.CTkFrame(bar, fg_color="transparent")
        head.pack(fill="x", padx=14, pady=(16, 8))
        # Moneda: un círculo (marco redondo) con el logo encima. Una etiqueta con esquinas tan redondas recortaba
        # el logo y se estiraba en óvalo.
        coin = ctk.CTkFrame(head, width=38, height=38, corner_radius=19, fg_color=FOLIO["coin"], border_width=1,
                            border_color=FOLIO["coin_edge"])
        coin.pack_propagate(False)
        ctk.CTkLabel(coin, text="", fg_color="transparent", width=22, height=22,
                     image=icons.icon("sparkles", 20, (FOLIO["ink"], FOLIO["ink"]))).place(relx=0.5, rely=0.5,
                                                                                        anchor="center")
        app.version_label = coin
        if exp:
            coin.pack(side="left")
            names = ctk.CTkFrame(head, fg_color="transparent")
            names.pack(side="left", padx=(10, 0))
            ctk.CTkLabel(names, text="PC Master Clear", font=ctk.CTkFont(family="Georgia", size=13, weight="bold"),
                         text_color=FOLIO["text"], height=20).pack(anchor="w")
            ctk.CTkLabel(names, text=" ".join(_("versión {v}", v=APP_VERSION).upper()), font=font(8, "bold"),
                         text_color=FOLIO["muted"], height=12).pack(anchor="w")
        else:
            coin.pack()
            Tip(coin, "PC Master Clear · " + _("versión {v}", v=APP_VERSION))

        # Abajo (siempre visible): plegar, tarjeta crema del disco, avisos
        foot = ctk.CTkFrame(bar, fg_color="transparent")
        foot.pack(side="bottom", fill="x", padx=10, pady=(4, 10))
        fold = ctk.CTkButton(foot, text=("‹   " + _("Plegar menú")) if exp else "›", anchor="w" if exp else "center",
                             height=28, width=20, fg_color="transparent", hover_color=FOLIO["hover"],
                             text_color=FOLIO["muted"], font=font(12), command=self.toggle)
        fold.pack(side="bottom", fill="x" if exp else None)
        if not exp:
            Tip(fold, _("Expandir menú"))
        self.fold = fold
        self._card(foot, exp)
        if exp:
            local = ctk.CTkLabel(foot, text=_(LOCAL_TEXT), font=font(10), text_color=FOLIO["muted"],
                                 justify="center")
            local.pack(side="bottom", pady=(4, 2))
            app.notices.append((local, _(LOCAL_TEXT)))
            if not app.admin:
                warn = ctk.CTkLabel(foot, text=_(ADMIN_TEXT), image=icons.icon("warning", 16, "warn"),
                                    compound="left", font=font(10, "bold"), text_color=YELLOW, justify="left")
                warn.pack(side="bottom", pady=2)
                app.notices.append((warn, _(ADMIN_TEXT)))
        else:
            _notice_icon(app, foot, "shield", FOLIO_ICON, LOCAL_TEXT).pack(side="bottom")
            if not app.admin:
                _notice_icon(app, foot, "warning", "warn", ADMIN_TEXT).pack(side="bottom")

        # Pantallas por sección (con desplazamiento si no caben), Configuración y Donar en «Ajustes»
        box = self.box = ScrollNav(bar, bg=FOLIO["leather"])
        box.pack(side="top", fill="both", expand=True, padx=(8, 4), pady=2)
        app.navbox = box
        names = {k: (i, l) for k, i, l, _c in self.pages + [self.settings]}
        for title, keys in FOLIO_SECTIONS:
            if exp:
                _folio_small_caps(box.inner, title).pack(fill="x", padx=12, pady=(10, 2))
            else:
                ctk.CTkFrame(box.inner, height=1, width=30, fg_color=FOLIO["edge"]).pack(pady=(8, 4))
            for k in keys:
                i, l = names[k]
                b = self._item(box.inner, k, i, l)
                b.pack(fill="x" if exp else None, padx=4, pady=1)
                box.add_wheel(b)
                app.nav[k] = b
        app.donate_btn = self._item(box.inner, "donate", "heart", DONATE_TEXT, command=lambda: _donate(app))
        app.donate_btn.pack(fill="x" if exp else None, padx=4, pady=1)
        box.add_wheel(app.donate_btn)
        self._badge(app.nav[self.settings[0]], 1 if app.update_info else 0)

        def place_update():
            if self.expanded:
                b = button(box.inner, app.update_text(), app.start_update, "green", width=180, height=34,
                           icon="refresh")
                b.pack(after=app.nav["manual"], fill="x", padx=6, pady=(6, 3))
            else:
                b = button(box.inner, "", app.start_update, "green", width=42, height=42, icon="refresh")
                b._pcmc_compact = True
                Tip(b, app.update_text())
                b.pack(after=app.nav["manual"], pady=(6, 3))
            box.add_wheel(b)
            self._badge(app.nav[self.settings[0]], 1)
            return b
        app._place_update = place_update
        app._nav_dots = lambda on: self._badge(app.nav.get(self.settings[0]), 1 if on else 0)
        if app.update_info:
            app._show_update_button()

    def _card(self, foot, exp):
        """Tarjeta crema de abajo (la del «Q4 quota» del video): cuánto está usado el disco C:."""
        uso = _disk_usage()
        if uso is None:
            return
        used, total = uso
        pct = used / total if total else 0
        if not exp:
            ic = ctk.CTkLabel(foot, text="", image=icons.icon("disk", 18, FOLIO_ICON), width=36, height=30)
            Tip(ic, _("Disco C: {p} % usado", p=int(round(pct * 100))))
            ic.pack(side="bottom", pady=(2, 4))
            return
        card = ctk.CTkFrame(foot, fg_color=FOLIO["card"], corner_radius=14, border_width=1,
                            border_color="#fff8ec")
        card.pack(side="bottom", fill="x", pady=(6, 6))
        ctk.CTkLabel(card, text=" ".join(_("Disco C: {p} % usado", p=int(round(pct * 100))).upper()),
                     font=font(8, "bold"), text_color=FOLIO["card_muted"], anchor="w", height=14).pack(
            fill="x", padx=12, pady=(8, 0))
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=12)
        ctk.CTkLabel(row, text="", image=icons.icon("disk", 18, (FOLIO["ink"], FOLIO["ink"])), width=22).pack(
            side="left")
        from .util import fmt_size
        ctk.CTkLabel(row, text=" " + _("{u} de {t}", u=fmt_size(used), t=fmt_size(total)),
                     font=ctk.CTkFont(family="Georgia", size=13, weight="bold"), text_color=FOLIO["ink"],
                     height=22).pack(side="left")
        prog = ctk.CTkProgressBar(card, height=6, corner_radius=3, fg_color=FOLIO["bar_bg"],
                                  progress_color=FOLIO["bar"])
        prog.set(pct)
        prog.pack(fill="x", padx=12, pady=(4, 10))
        self.card = card


def build_folio(app, pages, settings):
    nav = FolioNav(app, pages, settings)
    nav.grid(row=1, column=0, sticky="ns", padx=(14, 0), pady=14)
    app.side = nav
    app.folio = nav
    _content(app)


BUILDERS = {"dark": build_lateral, "light": lambda a, p, s: build_bar(a, p, s, "top"), "glass": build_glass,
            "medianoche": build_rail, "atardecer": build_folio}  # v1.0.36: Atardecer con la barra de cuero
LOOKS = {"glass": LOOK_GLASS, "atardecer": LOOK_FOLIO}


def build(app, theme, pages, settings):
    """Arma la navegación del tema (y el marco del contenido)."""
    _reset_grid(app)
    app.nav, app.notices = {}, []
    app.navbox = None
    app.glass = None
    app.folio = None
    app._nav_dots = lambda on: None
    app._nav_look = LOOK_GLASS_LIQUID if (theme == "glass" and ACTIVE.get("liquid")) else LOOKS.get(theme, LOOK_DEFAULT)
    BUILDERS.get(theme, build_lateral)(app, pages, settings)
