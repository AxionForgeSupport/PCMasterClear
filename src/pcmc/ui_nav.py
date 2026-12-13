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
import os
import tkinter as tk
import webbrowser
from types import SimpleNamespace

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


def _icon_button(app, parent, key, icon, label, size=20, box=42, tip="right", command=None, radius=12):
    # Ojo: CTkButton nunca mide menos de 2 × radio + icono + 4 de ancho (radio 12 e icono 20: 48 aunque se pida 40)
    b = ctk.CTkButton(parent, text="", width=box, height=box, corner_radius=radius, fg_color="transparent",
                      hover_color=CARD2, text_color=TEXT, image=icons.icon(icon, size, "text"),
                      command=command or (lambda k=key: app.show(k)))
    b._pcmc_icon, b._pcmc_size, b._pcmc_label = icon, size, label
    Tip(b, _(label), tip)
    return b


def _notice_icon(app, parent, icon, color, text, tip="right", size=18, box=None):
    lbl = ctk.CTkLabel(parent, text="", image=icons.icon(icon, size, color), width=box or 36, height=box or 30)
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

    # v1.0.61: plegada, todo va en una sola columna centrada: cada elemento ocupa una casilla de SLOT × SLOT con el
    # icono de ICON px (logo, flecha, buscar, pantallas, avisos, corazón y Configuración), con el mismo espacio
    # entre casillas. La píldora mide lo que su contenido (no se estira de arriba abajo) y nunca más que la ventana.
    W_COLLAPSED = 64
    W_EXPANDED = 218  # + 12 de margen = 230, lo mismo que la barra lateral de Oscuro
    SLOT, ICON, GAP = 40, 20, 2

    def __init__(self, app, pages, settings):
        super().__init__(app, fg_color="transparent", corner_radius=0)
        self.app, self.pages, self.settings = app, pages, settings
        self.query = ""
        self.pill = None
        self._rows = []  # (clave o None para títulos, widget) en orden, para el buscador
        self._fit_soon = Coalescer(self, self._fit)
        self.bind("<Configure>", self._fit_soon, "+")
        self.build()

    def _need(self):
        """Alto que necesita el contenido de la píldora (con todas sus pantallas, sin desplazamiento)."""
        pill = self.pill
        total = 2 * int(pill.cget("border_width") or 0) + 4
        for w in pill.pack_slaves():
            v = w.pack_info().get("pady", 0)
            partes = [int(float(str(p))) for p in (v if isinstance(v, (tuple, list)) else str(v).split())] or [0]
            pady = sum(partes) if len(partes) == 2 else 2 * partes[0]
            alto = self.box.inner.winfo_reqheight() if w is self.box else w.winfo_reqheight()
            total += alto + pady
        return total

    def _fit(self, _e=None):
        """La píldora mide lo que su contenido; si la ventana es más baja, lo que quepa (las pantallas se
        desplazan). Así plegada no queda una cápsula larga y vacía de arriba abajo."""
        pill = self.pill
        if pill is None or not pill.winfo_exists():
            return
        try:
            self.update_idletasks()
            disponible = self.winfo_height()
            if disponible <= 1:
                disponible = max(self.app.winfo_height() - 24, 300)
            alto = min(self._need(), disponible)
            alto = pill._reverse_widget_scaling(alto)
            if abs(float(pill.cget("height")) - alto) >= 1:
                pill.configure(height=alto)
                self.update_idletasks()
            # Las pantallas se centran ya (sin esperar a que el menú se acomode solo): al plegar o expandir no
            # se ven un instante corridas a la izquierda
            self.box._sync()
        except tk.TclError:
            pass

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
            pill.pack(side="top", anchor="n")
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
            pill.pack(side="top", anchor="n")
        pill.pack_propagate(False)

        # Cabecera: logo (y nombre, si está expandida) y la flecha
        # v1.0.61: el logo va en la misma columna que los iconos, plegada y expandida (no salta al cambiar)
        S, I, G = self.SLOT, self.ICON, self.GAP
        R = (S - I - 4) // 2  # radio de las casillas: con más, CTkButton las ensancha (2 × radio + icono + 4)
        lado = (self.W_COLLAPSED - S) // 2  # margen a cada lado de la columna
        head = ctk.CTkFrame(pill, fg_color="transparent")
        head.pack(fill="x", padx=(lado, 10 if exp else lado), pady=(12, 4))
        arrow = ctk.CTkButton(head, text="<" if exp else ">", width=28, height=28, corner_radius=10,
                              font=font(12, "bold"), fg_color=c(NAV_ACTIVE), hover_color=CARD2, text_color=TEXT,
                              border_width=1, border_color=BORDER, command=self.toggle)
        Tip(arrow, _("Plegar menú") if exp else _("Expandir menú"))
        self.arrow = arrow
        logo = ctk.CTkLabel(head, text="", width=S, height=S, image=icons.icon("sparkles", 26, "accent"))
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
            arrow.pack(pady=((S - 28) // 2 + G, (S - 28) // 2 + G))  # la flecha ocupa una casilla, como los iconos
            Tip(logo, "PC Master Clear · " + _("versión {v}", v=APP_VERSION))

        # Buscador
        if exp:
            self.search = ctk.CTkEntry(pill, placeholder_text=_("Buscar pantallas"), height=34, corner_radius=12,
                                       font=font(12), fg_color=CARD2, border_color=BORDER, text_color=TEXT)
            self.search.pack(fill="x", padx=12, pady=(6, 6))
            self.search.bind("<KeyRelease>", self._filter)
        else:
            b = _icon_button(app, pill, "search", "search_file", "Buscar pantallas", size=I, box=S, radius=R,
                             command=self.open_search)
            b.pack(pady=G)
        if exp:
            ctk.CTkFrame(pill, height=1, fg_color=SEPARATOR).pack(fill="x", padx=16, pady=(4, 2))
        else:
            ctk.CTkFrame(pill, height=1, width=S - 12, fg_color=SEPARATOR).pack(pady=4)

        # Abajo (siempre visible): avisos, Donar y Configuración como «tarjeta del usuario»
        foot = ctk.CTkFrame(pill, fg_color="transparent")
        foot.pack(side="bottom", fill="x", padx=8 if exp else lado, pady=(2, 12))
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
            # v1.0.61: Configuración, el corazón y los avisos en casillas iguales a las de las pantallas
            card = _icon_button(app, foot, key, icon, label, size=I, box=S, radius=R)
            card.pack(side="bottom", pady=G)
            app.donate_btn = _icon_button(app, foot, "donate", "heart", DONATE_TEXT, size=I, box=S, radius=R,
                                          command=lambda: _donate(app))
            app.donate_btn.pack(side="bottom", pady=G)
            ctk.CTkFrame(foot, height=1, width=S - 12, fg_color=SEPARATOR).pack(side="bottom", pady=4)
            _notice_icon(app, foot, "shield", "muted", LOCAL_TEXT, size=I, box=S).pack(side="bottom", pady=G)
            if not app.admin:
                _notice_icon(app, foot, "warning", "warn", ADMIN_TEXT, size=I, box=S).pack(side="bottom", pady=G)
        app.nav[key] = card
        self._dot(card, bool(app.update_info))

        # Pantallas (con desplazamiento si no caben)
        box = self.box = ScrollNav(pill, bg=SIDEBAR)
        box.pack(side="top", fill="both", expand=True, padx=(6, 4) if exp else lado - 2, pady=2)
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
                b = _icon_button(app, box.inner, k, i, l, size=I, box=S, radius=R)
                b.pack(pady=G)
                app.nav[k] = b
                box.add_wheel(b)

        def place_update():
            if self.expanded:
                b = button(box.inner, app.update_text(), app.start_update, "green", width=180, height=34,
                           icon="refresh")
                b.pack(after=app.nav["manual"], fill="x", padx=6, pady=(6, 3))
            else:
                b = button(box.inner, "", app.start_update, "green", width=self.SLOT, height=self.SLOT,
                           icon="refresh")
                b._pcmc_compact = True
                Tip(b, app.update_text())
                b.pack(after=app.nav["manual"], pady=self.GAP)
            box.add_wheel(b)
            self._dot(app.nav[self.settings[0]], True)
            self.after_idle(self._fit)
            return b
        app._place_update = place_update
        app._nav_dots = lambda on: self._dot(app.nav.get(self.settings[0]), on)
        if app.update_info:
            app._show_update_button()
        self._fit()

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


# ------------------------------------------------------------ Medianoche: barra de vidrio curva (v1.0.37)
# Como el video «Menu curva» (Curved Sidebar): una barra de vidrio con los costados curvos hacia adentro y bordes
# con luz, iconos en cuadritos de vidrio, perfil con insignia, submenú desplegable con líneas de árbol, el ítem
# activo como una pastilla de vidrio con borde brillante, una tarjeta tipo «NOTICE» y plegado con animación.
# La forma curva y el vidrio se dibujan con PIL (suavizados); los colores son propios del menú: las pantallas de
# Medianoche no cambian.
CURVA = {
    "glass": "#16223e", "glass_top": "#24375f", "rim": "#d6e4ff", "rim_soft": "#4f6694", "shine": "#ffffff",
    "text": "#e8eefb", "muted": "#8ea3c9", "box": "#22335a", "box_edge": "#3d5585", "hover": "#203157",
    "hover_edge": "#7d9bd6", "active": "#2b4071", "active_edge": "#d6e4ff", "card_left": "#ece7dd",
    "card_ink": "#121a2c", "card_muted": "#6d7488", "card_right": "#0c1530", "crystal": "#9cc4ff",
    "online": "#2fd39b", "solo_ver": "#ffc857",
}
CURVA_GROUP = ("Programas", "apps", ["startup", "apps", "winapps"])  # el submenú (como «Bookings» del video)
CURVA_FLAT_TOP = ["clean", "disk", "dup"]
CURVA_FLAT_BOTTOM = ["restore", "history", "manual"]


def _boxed_icon(name, size=16, box=28, bg=None, edge=None, color=None):
    """Icono dentro de un cuadrito de vidrio redondeado (como los del video), dibujado con PIL y suavizado."""
    bg, edge, color = bg or CURVA["box"], edge or CURVA["box_edge"], color or CURVA["text"]
    # En la misma caché que los demás iconos: se vacía junto con ella (al cambiar de tema o de ventana)
    key = ("caja", name, size, box, bg, edge, color)
    if key not in icons._cache:
        from PIL import Image, ImageDraw
        s = 4
        img = Image.new("RGBA", (box * s, box * s), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([s, s, box * s - s, box * s - s], radius=8 * s, fill=bg, outline=edge, width=s)
        d.line([(9 * s, 2 * s), (box * s - 9 * s, 2 * s)], fill=(255, 255, 255, 90), width=s)  # brillo arriba
        img = img.resize((box, box), Image.LANCZOS)
        ic = icons.render(name, size, color)
        img.alpha_composite(ic, ((box - size) // 2, (box - size) // 2))
        icons._cache[key] = ctk.CTkImage(light_image=img, dark_image=img, size=(box, box))
    return icons._cache[key]


def _render_curva(w, h, bg, scale=3, bow=9):
    """Fondo de la barra: vidrio con los costados curvos hacia adentro (bow px en el medio), degradado de arriba
    a abajo, borde con luz (brillante arriba y a la izquierda) y un reflejo blanco arriba. Devuelve una imagen."""
    import math

    from PIL import Image, ImageDraw
    W, H, r, b = w * scale, h * scale, 26 * scale, bow * scale
    pts = []
    n = 48
    for i in range(n + 1):  # costado derecho, de arriba a abajo (se curva hacia adentro)
        y = r + (H - 2 * r) * i / n
        pts.append((W - 1 - b * math.sin(math.pi * i / n), y))
    for a in range(0, 91, 10):  # esquina abajo derecha
        t = math.radians(a)
        pts.append((W - 1 - r + r * math.cos(t), H - 1 - r + r * math.sin(t)))
    for a in range(90, 181, 10):  # esquina abajo izquierda
        t = math.radians(a)
        pts.append((r + r * math.cos(t), H - 1 - r + r * math.sin(t)))
    left = []
    for i in range(n + 1):  # costado izquierdo, de abajo a arriba
        y = H - r - (H - 2 * r) * i / n
        left.append((b * math.sin(math.pi * i / n), y))
    pts += left
    top = []
    for a in range(180, 271, 10):  # esquina arriba izquierda
        t = math.radians(a)
        top.append((r + r * math.cos(t), r + r * math.sin(t)))
    for a in range(270, 361, 10):  # esquina arriba derecha
        t = math.radians(a)
        top.append((W - 1 - r + r * math.cos(t), r + r * math.sin(t)))
    pts += top
    # Vidrio: degradado vertical recortado con la forma
    grad = Image.new("RGB", (1, 256))
    c1 = tuple(int(CURVA["glass_top"][i:i + 2], 16) for i in (1, 3, 5))
    c2 = tuple(int(CURVA["glass"][i:i + 2], 16) for i in (1, 3, 5))
    for y in range(256):
        t = min(1.0, y / 90)  # el tono claro solo arriba: el resto es el color del vidrio (detrás de los botones)
        grad.putpixel((0, y), tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3)))
    grad = grad.resize((W, H))
    img = Image.new("RGB", (W, H), bg)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.line(pts + [pts[0]], fill=CURVA["rim_soft"], width=2 * scale)  # borde tenue alrededor
    d.line(left[n // 8:] + top[:len(top) // 2 + 1] + [(W - r, 0)], fill=CURVA["rim"], width=2 * scale)  # luz
    d.line([(r + 10 * scale, 5 * scale), (W - r - 10 * scale, 5 * scale)], fill=CURVA["shine"], width=scale)
    return img.resize((w, h), Image.LANCZOS)


class CurvedNav(ctk.CTkFrame):
    W_EXPANDED = 236
    W_COLLAPSED = 78
    BOW = 9

    def __init__(self, app, pages, settings):
        super().__init__(app, fg_color="transparent", corner_radius=0)
        self.app, self.pages, self.settings = app, pages, settings
        self._bg = c(app.cget("fg_color"))
        self.canvas = tk.Canvas(self, width=self.width, highlightthickness=0, bd=0, background=self._bg)
        self.canvas.pack(fill="y", expand=True)
        self._img_item = self.canvas.create_image(0, 0, anchor="nw")
        self._photo = None
        self._size = None
        self.inner = None
        self._win = None
        self._anim = None
        self._redraw_soon = Coalescer(self, self._redraw)
        self.canvas.bind("<Configure>", self._redraw_soon)
        self.build()

    @property
    def expanded(self):
        return bool(getattr(self.app, "_curva_expanded", True))  # como en el video al abrir el panel

    @property
    def width(self):
        return self.W_EXPANDED if self.expanded else self.W_COLLAPSED

    @property
    def group_open(self):
        return bool(getattr(self.app, "_curva_group_open", True))

    # ---- fondo
    def _redraw(self, scale=3):
        w, h = int(self.canvas.cget("width")), self.canvas.winfo_height()
        if h <= 1:
            return
        if self._size == (w, h, scale):
            return
        self._size = (w, h, scale)
        from PIL import ImageTk
        self._photo = ImageTk.PhotoImage(_render_curva(w, h, self._bg, scale, self.BOW), master=self.canvas)
        self.canvas.itemconfigure(self._img_item, image=self._photo)
        if self._win is not None:
            mx, my = self.BOW + 7, 12
            self.canvas.coords(self._win, mx, my)
            self.canvas.itemconfigure(self._win, width=max(1, w - 2 * mx), height=max(1, h - 2 * my))

    # ---- plegar / expandir con animación
    def toggle(self):
        if self._anim is not None:
            return
        start = int(self.canvas.cget("width"))
        self.app._curva_expanded = not self.expanded
        end = self.width
        if self._win is not None:
            self.canvas.itemconfigure(self._win, state="hidden")
        # v1.0.38: la transición ya no se dibuja en baja calidad (se veía pixeleada). Se dibuja UNA vez la barra
        # ancha con suavizado completo, y cada cuadro se arma cortándola por el medio: la mitad izquierda y la
        # derecha, juntas al ancho de ese momento. Los costados curvos y las esquinas quedan siempre suaves, y
        # cada cuadro tarda muy poco, así que la animación tiene más cuadros.
        from PIL import Image, ImageTk
        h = max(self.canvas.winfo_height(), 2)
        ancho = max(start, end)
        base = _render_curva(ancho, h, self._bg, 3, self.BOW)
        steps = 14

        def cuadro(w):
            w = max(2, min(ancho, w))
            izq = w // 2
            img = Image.new("RGB", (ancho, h), self._bg)
            img.paste(base.crop((0, 0, izq, h)), (0, 0))
            img.paste(base.crop((ancho - (w - izq), 0, ancho, h)), (izq, 0))
            return img

        # El lienzo queda con el ancho mayor durante toda la animación y solo cambia el dibujo: así el resto de la
        # ventana se acomoda UNA vez (al empezar si se expande, al terminar si se pliega) y no en cada cuadro,
        # que era lo que hacía que la animación fuera a tirones.
        self.canvas.configure(width=ancho)

        def step(i=1):
            t = i / steps
            w = round(start + (end - start) * (1 - (1 - t) ** 3))  # arranca rápido y se frena suave al final
            self._photo = ImageTk.PhotoImage(cuadro(w), master=self.canvas)
            self.canvas.itemconfigure(self._img_item, image=self._photo)
            self._size = (w, h, "anim")
            if i < steps:
                self._anim = self.after(15, lambda: step(i + 1))
            else:
                self._anim = None
                self.build()
                self.app._restyle_nav(self.app.current)
        step()

    def toggle_group(self):
        self.app._curva_group_open = not self.group_open
        self.build()
        self.app._restyle_nav(self.app.current)

    # ---- piezas
    def _item(self, parent, key, icon, label, small=False, command=None):
        app, exp = self.app, self.expanded
        if exp and small:  # hijo del submenú: sin cuadrito, con un punto (como Upcoming / Calendar del video)
            b = ctk.CTkButton(parent, text="•  " + _(label), anchor="w", height=28, width=20, corner_radius=10,
                              font=font(12), fg_color="transparent", hover_color=CURVA["hover"],
                              text_color=CURVA["muted"], border_width=0, command=command or (lambda: app.show(key)))
        else:
            b = ctk.CTkButton(parent, text=("  " + _(label)) if exp else "", anchor="w" if exp else "center",
                              height=38, width=20 if exp else 44, corner_radius=12, font=font(13, "bold"),
                              fg_color="transparent", hover_color=CURVA["hover"], text_color=CURVA["text"],
                              border_width=0, image=_boxed_icon(icon), compound="left",
                              command=command or (lambda: app.show(key)))
        b._pcmc_icon, b._pcmc_size, b._pcmc_label = icon, 18, label
        if not exp:
            Tip(b, _(label))

        def style(active, b=b, small=small and exp, icon=icon):
            # Activo: pastilla de vidrio con borde brillante (como en el video); si no, transparente
            b.configure(fg_color=CURVA["active"] if active else "transparent",
                        border_width=1 if active else 0, border_color=CURVA["active_edge"],
                        text_color=CURVA["text"] if (active or not small) else CURVA["muted"],
                        hover_color=CURVA["active"] if active else CURVA["hover"])
            b._pcmc_active = active
        b._pcmc_style = style

        def enter(_e=None, b=b):  # al pasar el mouse, un borde de luz (el reflejo que sigue al cursor del video)
            if not getattr(b, "_pcmc_active", False):
                b.configure(border_width=1, border_color=CURVA["hover_edge"])

        def leave(_e=None, b=b):
            if not getattr(b, "_pcmc_active", False):
                b.configure(border_width=0)
        b.bind("<Enter>", enter, add="+")
        b.bind("<Leave>", leave, add="+")
        style(False)
        return b

    def _small_caps(self, parent, text):
        return ctk.CTkLabel(parent, text=" ".join(_(text).upper()), font=font(9, "bold"),
                            text_color=CURVA["muted"], anchor="w", height=18)

    def _sep(self, parent):
        ctk.CTkFrame(parent, height=1, fg_color=CURVA["rim_soft"]).pack(fill="x", padx=10, pady=6)

    def build(self):
        app = self.app
        if self.inner is not None and self.inner.winfo_exists():
            self.inner.destroy()
        app.nav, app.notices, app.update_btn = {}, [], None
        exp = self.expanded
        self.canvas.configure(width=self.width)
        inner = self.inner = ctk.CTkFrame(self.canvas, fg_color=CURVA["glass"], corner_radius=0)
        mx, my = self.BOW + 7, 12
        if self._win is not None:
            self.canvas.delete(self._win)
        self._win = self.canvas.create_window(mx, my, window=inner, anchor="nw")
        self._size = None

        # Cabecera: logo en cuadrito, nombre en versalitas y botón de plegar
        head = ctk.CTkFrame(inner, fg_color="transparent")
        head.pack(fill="x", pady=(6, 4))
        fold = ctk.CTkButton(head, text="«" if exp else "»", width=30, height=30, corner_radius=10,
                             font=font(14, "bold"), text_color=CURVA["text"], fg_color=CURVA["box"],
                             hover_color=CURVA["hover"], border_width=1, border_color=CURVA["box_edge"],
                             command=self.toggle)
        Tip(fold, _("Plegar menú") if exp else _("Expandir menú"))
        self.fold = fold
        logo = ctk.CTkLabel(head, text="", image=_boxed_icon("sparkles", 16, 28, color=CURVA["crystal"]))
        app.version_label = logo
        if exp:
            logo.pack(side="left", padx=(4, 0))
            ctk.CTkLabel(head, text="  " + " ".join("PC MASTER CLEAR"), font=font(9, "bold"),
                         text_color=CURVA["muted"]).pack(side="left")
            fold.pack(side="right", padx=(0, 2))
        else:
            fold.pack()
        self._sep(inner)

        # Perfil: el equipo, con un punto verde (administrador) o amarillo (solo ver) y su insignia
        prof = ctk.CTkFrame(inner, fg_color="transparent")
        prof.pack(fill="x", pady=(0, 2))
        nombre = (os.environ.get("COMPUTERNAME") or "PC").strip() or "PC"
        partes = nombre.replace("-", " ").replace("_", " ").split()
        ini = ("".join(p[0] for p in partes[:2]) if len(partes) > 1 else nombre[:2]).upper() or "PC"
        av = ctk.CTkFrame(prof, width=44, height=44, corner_radius=22, fg_color=CURVA["box"], border_width=2,
                          border_color=CURVA["rim"])
        av.pack_propagate(False)
        ctk.CTkLabel(av, text=ini, font=font(14, "bold"), text_color=CURVA["text"]).place(relx=0.5, rely=0.5,
                                                                                          anchor="center")
        dot = ctk.CTkFrame(av, width=11, height=11, corner_radius=6, border_width=0,
                           fg_color=CURVA["online"] if app.admin else CURVA["solo_ver"])
        dot.place(relx=1.0, rely=1.0, x=-6, y=-6, anchor="center")
        insignia_txt = _("ADMIN") if app.admin else _("SOLO VER")
        if exp:
            av.pack(side="left", padx=(4, 8))
            col = ctk.CTkFrame(prof, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True)
            row = ctk.CTkFrame(col, fg_color="transparent")
            row.pack(anchor="w")
            ctk.CTkLabel(row, text=nombre[:14], font=font(14, "bold"), text_color=CURVA["text"],
                         height=20).pack(side="left")
            badge = ctk.CTkLabel(row, text=insignia_txt, font=font(8, "bold"), height=16, corner_radius=8,
                                 fg_color=CURVA["card_left"], text_color=CURVA["card_ink"])
            badge.pack(side="left", padx=(6, 0))
            local = ctk.CTkLabel(col, text=_(LOCAL_TEXT_1L), font=font(9), text_color=CURVA["muted"],
                                 anchor="w", justify="left", wraplength=150, height=26)
            local.pack(anchor="w", fill="x")
            app.notices.append((local, _(LOCAL_TEXT_1L)))
            if not app.admin:
                Tip(badge, _(ADMIN_TEXT_1L), "bottom")
                app.notices.append((badge, _(ADMIN_TEXT_1L)))
        else:
            av.pack()
            Tip(av, nombre + " · " + insignia_txt + ("" if app.admin else "\n" + _(ADMIN_TEXT_1L)) +
                "\n" + _(LOCAL_TEXT_1L))
            app.notices.append((av, _(LOCAL_TEXT_1L)))
            if not app.admin:
                app.notices.append((dot, _(ADMIN_TEXT_1L)))
        self._sep(inner)

        # Abajo (siempre visible): tarjeta «NOTICE», Configuración y Donar
        foot = ctk.CTkFrame(inner, fg_color="transparent")
        foot.pack(side="bottom", fill="x", pady=(2, 4))
        names = {k: (i, l) for k, i, l, _c in self.pages + [self.settings]}
        app.donate_btn = self._item(foot, "donate", "heart", DONATE_TEXT, command=lambda: _donate(app))
        app.donate_btn.pack(side="bottom", fill="x" if exp else None, pady=1)
        key = self.settings[0]
        app.nav[key] = self._item(foot, key, names[key][0], names[key][1])
        app.nav[key].pack(side="bottom", fill="x" if exp else None, pady=1)
        self._sep_bottom = ctk.CTkFrame(foot, height=1, fg_color=CURVA["rim_soft"])
        self._sep_bottom.pack(side="bottom", fill="x", padx=10, pady=6)
        self._card(foot, exp)

        # Menú (con desplazamiento si no cabe)
        box = self.box = ScrollNav(inner, bg=CURVA["glass"])
        box.pack(side="top", fill="both", expand=True)
        app.navbox = box
        if exp:
            self._small_caps(box.inner, "Menú").pack(fill="x", padx=8, pady=(2, 2))

        def add(k, small=False, parent=None):
            i, l = names[k]
            b = self._item(parent or box.inner, k, i, l, small=small)
            b.pack(fill="x" if exp else None, padx=2 if exp else 0, pady=1)
            box.add_wheel(b)
            app.nav[k] = b

        for k in CURVA_FLAT_TOP:
            add(k)
        title, gicon, kids = CURVA_GROUP
        if exp:
            g = ctk.CTkButton(box.inner, text="  " + _(title), anchor="w", height=38, width=20, corner_radius=12,
                              font=font(13, "bold"), fg_color="transparent", hover_color=CURVA["hover"],
                              text_color=CURVA["text"], image=_boxed_icon(gicon), compound="left",
                              command=self.toggle_group)
            g.pack(fill="x", padx=2, pady=1)
            box.add_wheel(g)
            chev = ctk.CTkLabel(g, text="˅" if self.group_open else "›", font=font(13, "bold"),
                                text_color=CURVA["muted"], fg_color="transparent", width=14)
            chev.place(relx=1.0, x=-12, rely=0.5, anchor="e")
            chev.bind("<Button-1>", lambda _e: self.toggle_group())
            self.group_btn = g
            if self.group_open:
                tree = ctk.CTkFrame(box.inner, fg_color="transparent")
                tree.pack(fill="x", padx=(16, 2))
                # Línea del árbol: alto mínimo (se estira con los hijos; con el alto por defecto dejaba un hueco)
                ctk.CTkFrame(tree, width=1, height=4, fg_color=CURVA["rim_soft"]).pack(side="left", fill="y",
                                                                                        pady=(0, 10))
                kidbox = ctk.CTkFrame(tree, fg_color="transparent")
                kidbox.pack(side="left", fill="x", expand=True, padx=(6, 0))
                for k in kids:
                    add(k, small=True, parent=kidbox)
            else:
                for k in kids:  # cerrado: sus pantallas siguen existiendo (se abren desde el grupo)
                    i, l = names[k]
                    b = self._item(box.inner, k, i, l, small=True)
                    app.nav[k] = b  # sin empaquetar
        else:
            for k in kids:
                add(k)
        for k in CURVA_FLAT_BOTTOM:
            add(k)

        def place_update():
            if self.expanded:
                b = button(box.inner, app.update_text(), app.start_update, "green", width=180, height=34,
                           icon="refresh")
                b.pack(after=app.nav["manual"], fill="x", padx=4, pady=(6, 3))
            else:
                b = button(box.inner, "", app.start_update, "green", width=42, height=42, icon="refresh")
                b._pcmc_compact = True
                Tip(b, app.update_text())
                b.pack(after=app.nav["manual"], pady=(6, 3))
            box.add_wheel(b)
            return b
        app._place_update = place_update
        if app.update_info:
            app._show_update_button()
        self.after_idle(self._redraw)

    def _card(self, foot, exp):
        """Tarjeta tipo «NOTICE» del video: crema a la izquierda (texto) y azul noche a la derecha (el cristal).
        Aquí avisa del disco C: (o de la versión nueva, si la hay)."""
        uso = _disk_usage()
        pct = int(round(uso[0] * 100 / uso[1])) if uso and uso[1] else None
        if not exp:
            ic = ctk.CTkLabel(foot, text="", image=_boxed_icon("sparkles", 26, 44, bg=CURVA["card_right"],
                                                               color=CURVA["crystal"]))
            Tip(ic, _("Disco C: {p} % usado", p=pct) if pct is not None else "PC Master Clear")
            ic.pack(side="bottom", pady=4)
            self.card = ic
            return
        card = ctk.CTkFrame(foot, fg_color=CURVA["card_right"], corner_radius=14, border_width=1,
                            border_color=CURVA["rim_soft"], height=78)
        card.pack(side="bottom", fill="x", padx=2, pady=(4, 2))
        card.pack_propagate(False)
        left = ctk.CTkFrame(card, fg_color=CURVA["card_left"], corner_radius=12, width=118)
        left.pack(side="left", fill="y", padx=(3, 0), pady=3)
        left.pack_propagate(False)
        ctk.CTkLabel(left, text=" ".join(_("Boletín").upper()) + " · C:", font=font(7, "bold"),
                     text_color=CURVA["card_muted"], anchor="w", height=12).pack(fill="x", padx=8, pady=(6, 0))
        ctk.CTkLabel(left, text=_("AVISO"), font=ctk.CTkFont(family="Impact", size=20), text_color=CURVA["card_ink"],
                     anchor="w", height=26).pack(fill="x", padx=8)
        ctk.CTkLabel(left, text=(_("Disco C: {p} % usado", p=pct) if pct is not None else _("versión {v}", v=APP_VERSION)),
                     font=font(8, "bold"), text_color=CURVA["card_muted"], anchor="w", height=12).pack(
            fill="x", padx=8)
        ctk.CTkLabel(card, text="", image=_boxed_icon("sparkles", 30, 46, bg=CURVA["card_right"],
                                                       edge=CURVA["card_right"], color=CURVA["crystal"])).pack(
            side="left", expand=True)
        self.card = card


def build_curva(app, pages, settings):
    nav = CurvedNav(app, pages, settings)
    nav.grid(row=1, column=0, sticky="ns", padx=(12, 0), pady=12)
    app.side = nav
    app.curva = nav
    _content(app)


# ------------------------------------------------------------ Oscuro: riel negro con círculo coral (v1.0.39)
# Como el video «Dasboard Modo Oscuro» (Dashboard V29): un riel negro flotante, delgado y redondeado, solo con
# iconos. El activo es un círculo coral con brillo y un puntito negro al costado, y los dos SE DESLIZAN suave hasta
# la pantalla elegida. Al pasar el mouse el icono se ilumina y sale su nombre en una pastilla oscura.
# Todo es un solo lienzo (tk.Canvas) con imágenes suavizadas (PIL): mover el círculo es mover un dibujo, sin
# reacomodar nada de la ventana, por eso el deslizamiento es fluido. Las pantallas de Oscuro no cambian.
RAIL = {
    "rail": "#121214", "edge": "#2b2b31", "icon": "#9d9da8", "icon_on": "#ffffff", "hover": "#25252b",
    "active": "#f26b5b", "glow": "#f26b5b", "logo": "#f26b5b", "tip_bg": "#1c1c21", "tip_fg": "#f4f4f6",
    "update": "#2fd39b", "warn": "#ffc857", "titulo": "#ffffff", "insignia": "#d93636",
}
# v1.0.45: el riel del tema Claro, como el video «Dashboard Modo Claro»: un óvalo blanco flotante, el activo como
# círculo negro con el icono blanco que se desliza, e insignia roja con número en el icono de actualizar
RAIL_CLARO = {
    "rail": "#fbfaf8", "edge": "#dedbd4", "icon": "#3b3b3b", "icon_on": "#ffffff", "hover": "#ecebe6",
    "active": "#111111", "glow": "#111111", "logo": "#2f6b52", "tip_bg": "#161616", "tip_fg": "#ffffff",
    "update": "#0f9f6e", "warn": "#b36b00", "titulo": "#161616", "insignia": "#d93636",
}
RAIL_W = 62      # ancho del riel
RAIL_PAD = 10    # sitio a los lados para el brillo y el puntito
RAIL_FRAMES, RAIL_MS = 14, 15  # deslizamiento: 14 cuadros de 15 ms, con frenado suave al final


class _RailItem:
    """Botón del riel (un dibujo en el lienzo). Responde como un botón: invoke(), cget("text"), winfo_exists()."""

    def __init__(self, rail, key, icon, label, command):
        self.rail, self.key, self._icon, self._label, self.command = rail, key, icon, label, command
        self._pcmc_icon, self._pcmc_size, self._pcmc_label, self._pcmc_compact = icon, 20, label, True
        self.y = 0
        self.active = False
        self._pcmc_tip = _CanvasTip(rail, self, _(label))
        self.tag = f"it_{id(self)}"

    def invoke(self):
        self.command()

    def cget(self, name):
        return "" if name == "text" else None

    def configure(self, **kw):  # el riel decide su aspecto; esto es solo para que responda como un botón
        if "state" in kw:
            self.disabled = kw["state"] == "disabled"

    config = configure

    def winfo_exists(self):
        try:
            return bool(self.rail.canvas.winfo_exists()) and self in self.rail.items
        except tk.TclError:
            return False

    def destroy(self):
        self.rail.remove(self)

    def _pcmc_style(self, active):
        self.active = active
        self.rail._paint(self)
        if active:
            self.rail.slide_to(self)


class _CanvasTip:
    """Nombre en una pastilla oscura al lado del icono (como «Messages» en el video)."""

    def __init__(self, rail, item, text):
        self.rail, self.item, self.text = rail, item, text
        self._win = None

    def set_text(self, text):
        self.text = text

    def show(self):
        self.hide()
        if not self.text:
            return
        try:
            cv = self.rail.canvas
            win = tk.Toplevel(cv)
            win.wm_overrideredirect(True)
            win.attributes("-topmost", True)
            P = getattr(self.rail, "P", RAIL)
            tk.Label(win, text=self.text, bg=P["tip_bg"], fg=P["tip_fg"], font=("Segoe UI", 10, "bold"),
                     padx=10, pady=4, justify="left").pack()
            win.update_idletasks()
            x = cv.winfo_rootx() + RAIL_PAD + getattr(self.rail, "w", RAIL_W) + 10
            y = cv.winfo_rooty() + int(self.item.y) - win.winfo_reqheight() // 2
            win.geometry(f"+{x}+{max(0, y)}")
            self._win = win
        except tk.TclError:
            self._win = None

    def hide(self):
        if self._win is not None:
            try:
                self._win.destroy()
            except tk.TclError:
                pass
            self._win = None


def _rail_img(size, draw):
    """Imagen RGBA suavizada (dibujada 4 veces más grande y reducida)."""
    from PIL import Image, ImageDraw
    s = 4
    img = Image.new("RGBA", (size[0] * s, size[1] * s), (0, 0, 0, 0))
    draw(ImageDraw.Draw(img), s, img)
    return img.resize(size, Image.LANCZOS)


class DarkRail(ctk.CTkFrame):
    W_COLLAPSED = RAIL_W
    W_EXPANDED = 214  # v1.0.40: con la flecha se expande y muestra el nombre de cada pantalla
    # v1.0.45: el riel del tema Claro (LightRail) usa el mismo código con otra paleta y otra forma
    P = RAIL              # paleta
    CON_PILDORA = False   # False: el riel ocupa todo el alto. True: un óvalo con los iconos, con el logo arriba y los avisos abajo, fuera
    CON_BRILLO = True     # círculo activo con halo y puntito al costado
    CON_INSIGNIA = False  # insignia roja con número en el icono de actualizar
    ENTRADA = False       # animación de entrada al abrir (el óvalo crece, los iconos aparecen uno tras otro)
    TEMA = "dark"

    def __init__(self, app, pages, settings):
        super().__init__(app, fg_color="transparent", corner_radius=0)
        self.app, self.pages, self.settings = app, pages, settings
        self._bg = c(app.cget("fg_color"))
        self.canvas = tk.Canvas(self, width=self.w + 2 * RAIL_PAD, highlightthickness=0, bd=0,
                                background=self._bg)
        self.canvas.pack(fill="y", expand=True)
        self.items = []
        self._imgs = {}
        self._hover = None
        self._ind_y = None
        self._anim = None
        self._wanim = None
        self._entrando = False
        self._entrada_job = None
        self._h = None
        # Al cambiar el alto de la ventana el riel se vuelve a dibujar una vez, cuando la ventana se queda quieta
        self._sync_soon = Coalescer(self, self._layout)
        self.canvas.bind("<Configure>", self._sync_soon)
        self.canvas.bind("<Leave>", lambda _e: self._set_hover(None))
        self._build()
        self._entrada_programar()

    @property
    def expanded(self):
        return bool(getattr(self.app, "_rail_expanded", False))  # como en el video, empieza plegado

    @property
    def w(self):
        return self.W_EXPANDED if self.expanded else self.W_COLLAPSED

    # ---- dibujos (cacheados)
    def _photo(self, key, make):
        if key not in self._imgs:
            from PIL import ImageTk
            self._imgs[key] = ImageTk.PhotoImage(make(), master=self.canvas)
        return self._imgs[key]

    def _icon(self, name, color, size=20):
        return self._photo(("ic", name, color, size), lambda: icons.render(name, size, color))

    def _glow(self, width=44):
        """Círculo coral con su brillo alrededor (como el activo del video). Expandido es una pastilla."""
        def make():
            from PIL import Image, ImageDraw, ImageFilter
            m = 20
            W, H = width + 2 * m, 44 + 2 * m
            img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if self.CON_BRILLO:
                halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                col = tuple(int(self.P["glow"][i:i + 2], 16) for i in (1, 3, 5))
                ImageDraw.Draw(halo).rounded_rectangle([m - 4, m - 4, W - m + 4, H - m + 4], radius=26,
                                                       fill=col + (235,))
                img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(11)))
            core = _rail_img((width, 44), lambda d, s, _i: d.rounded_rectangle(
                [s, s, (width - 1) * s, 43 * s], radius=21 * s, fill=self.P["active"]))
            img.alpha_composite(core, (m, m))
            return img
        return self._photo(("glow", width), make)

    def _hover_disc(self, width=40):
        return self._photo(("hover", width), lambda: _rail_img((width, 40), lambda d, s, _i: d.rounded_rectangle(
            [s, s, (width - 1) * s, 39 * s], radius=19 * s, fill=self.P["hover"])))

    def _nub(self):
        # En el video el puntito es negro sobre fondo claro; aquí el fondo es oscuro, así que es coral para verse
        return self._photo(("nub",), lambda: _rail_img((9, 9), lambda d, s, _i: d.ellipse(
            [0, 0, 9 * s - 1, 9 * s - 1], fill=self.P["active"])))

    def _arrow_disc(self):
        return self._photo(("arrow",), lambda: _rail_img((28, 28), lambda d, s, _i: d.ellipse(
            [s, s, 27 * s, 27 * s], fill=self.P["hover"], outline=self.P["edge"], width=s)))

    def _shape_img(self, w, h):
        """Forma del riel (píldora negra con borde fino), suavizada."""
        def draw(d, s, _img):
            d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=(self.W_COLLAPSED // 2) * s,
                                fill=self.P["rail"], outline=self.P["edge"], width=s)
        return _rail_img((w, h), draw)

    # ---- armado
    def _add(self, key, icon, label, command=None, group="top"):
        app = self.app
        it = _RailItem(self, key, icon, label, command or (lambda k=key: app.show(k)))
        it.group = group
        self.items.append(it)
        return it

    def _build(self):
        app = self.app
        app.nav, app.notices = {}, []
        for _k, icon, label, _c in self.pages:
            app.nav[_k] = self._add(_k, icon, label)
        self._update_item = None
        if not app.admin:
            w = self._add("aviso_admin", "warning", ADMIN_TEXT_1L, command=lambda: None, group="fuera")
            w.color = "warn"
            app.notices.append((w, _(ADMIN_TEXT_1L)))
        local = self._add("aviso_local", "shield", LOCAL_TEXT_1L, command=lambda: None, group="fuera")
        app.notices.append((local, _(LOCAL_TEXT_1L)))
        app.donate_btn = self._add("donate", "heart", DONATE_TEXT, command=lambda: _donate(app), group="pie")
        key, icon, label, _c = self.settings
        app.nav[key] = self._add(key, icon, label, group="pie")
        self._layout(force=True)

    def remove(self, it):
        if it in self.items:
            self.items.remove(it)
            self.canvas.delete(it.tag)
            it._pcmc_tip.hide()
            if it is self._update_item:
                self._update_item = None
            self._layout(force=True)

    def add_update(self):
        it = _RailItem(self, "update", "refresh", "", self.app.start_update)
        it.group = "top"
        it.color = "update"
        it._pcmc_tip.set_text(self.app.update_text())
        manual = self.app.nav.get("manual")
        i = self.items.index(manual) + 1 if manual in self.items else len(self.items)
        self.items.insert(i, it)
        self._update_item = it
        self._layout(force=True)
        return it

    CORTOS = {"aviso_admin": "Solo ver", "aviso_local": "100% local"}  # el texto completo sale al pasar el mouse

    def _label_of(self, it):
        if it.key == "update":
            return it._pcmc_tip.text
        if it.key in self.CORTOS:
            return _(self.CORTOS[it.key])
        return _(it._pcmc_label)

    def _layout(self, force=False):
        """Coloca todo según el alto disponible (se llama al armar y cuando la ventana se queda quieta)."""
        if self._wanim is not None or self._entrando:
            return
        cv = self.canvas
        h = cv.winfo_height()
        if h <= 1:
            h = max(self.app.winfo_height() - 28, 400)
        if not force and h == self._h:
            return
        self._h = h
        exp, w = self.expanded, self.w
        cv.configure(width=w + 2 * RAIL_PAD)
        cv.delete("all")
        x0 = RAIL_PAD
        cx = x0 + self.W_COLLAPSED // 2  # los iconos quedan siempre en la misma columna (plegado o no)
        logo_y = 34
        arriba = [it for it in self.items if it.group == "top"]
        pie = [it for it in self.items if it.group == "pie"]        # Configuración y Donar
        fuera = [it for it in self.items if it.group == "fuera"]    # los avisos
        if not self.CON_PILDORA:
            # Riel de todo el alto (tema Oscuro): arriba las pantallas y abajo, apilados desde el fondo, los avisos,
            # Donar y Configuración
            self._pill_y, self._pill_h = 0, h
            abajo = fuera + pie
            ay = 70  # v1.0.61: la flecha va debajo del logo, en la misma columna que los iconos
            disponible = h - (ay + 18) - 18 - 16  # logo y flecha arriba, margen abajo y separación entre grupos
            paso = max(30, min(46, disponible // max(len(arriba) + len(abajo), 1)))
            y = ay + 18 + paso // 2
            for it in arriba:
                it.y, it.paso = y, paso
                y += paso
            y = h - 18 - paso // 2
            for it in reversed(abajo):
                it.y, it.paso = y, paso
                y -= paso
        else:
            # Óvalo flotante (tema Claro, como el video): dentro van las pantallas y, abajo, Donar y Configuración;
            # el logo va arriba, fuera del óvalo, y los avisos abajo, también fuera
            paso_f = 38
            self._pill_y = 64
            fondo = h - len(fuera) * paso_f - 22
            self._pill_h = max(fondo - self._pill_y, 220)
            ay = self._pill_y + 26  # v1.0.61: la flecha, arriba dentro del óvalo y en la columna de los iconos
            disponible = self._pill_h - 62
            paso = max(30, min(46, disponible // max(len(arriba) + len(pie), 1)))
            y = ay + 18 + paso // 2
            for it in arriba:
                it.y, it.paso = y, paso
                y += paso
            y = self._pill_y + self._pill_h - 20 - paso // 2
            for it in reversed(pie):
                it.y, it.paso = y, paso
                y -= paso
            y = h - 16 - paso_f // 2
            for it in reversed(fuera):
                it.y, it.paso = y, paso_f
                y -= paso_f
        from PIL import ImageTk
        self._shape = ImageTk.PhotoImage(self._shape_img(w, self._pill_h), master=cv)
        cv.create_image(x0, self._pill_y, image=self._shape, anchor="nw", tags=("rail",))
        cv.create_image(cx, logo_y, image=self._icon("sparkles", self.P["logo"], 24), tags=("logo",))
        self._logo_tip = _CanvasTip(self, SimpleNamespace(y=logo_y), "PC Master Clear · " +
                                    _("versión {v}", v=APP_VERSION))
        if exp:
            cv.create_text(cx + 22, logo_y, text="PC Master Clear", anchor="w", fill=self.P["titulo"],
                           font=("Segoe UI", 12, "bold"), tags=("logo",))
        else:
            cv.tag_bind("logo", "<Enter>", lambda _e: self._logo_tip.show())
            cv.tag_bind("logo", "<Leave>", lambda _e: self._logo_tip.hide())
        self.app.version_label = self
        # Flecha para expandir / plegar (v1.0.40). v1.0.61: en la columna de los iconos (antes asomaba por el borde)
        ax = cx
        cv.create_image(ax, ay, image=self._arrow_disc(), tags=("arrow",))
        cv.create_text(ax, ay - 1, text="‹" if exp else "›", fill=self.P["icon_on"] if self.CON_BRILLO
                       else self.P["icon"], font=("Segoe UI", 12, "bold"), tags=("arrow",))
        self.arrow_tip = _CanvasTip(self, SimpleNamespace(y=ay), _("Plegar menú") if exp else _("Expandir menú"))
        cv.tag_bind("arrow", "<Enter>", lambda _e: self.arrow_tip.show())
        cv.tag_bind("arrow", "<Leave>", lambda _e: self.arrow_tip.hide())
        cv.tag_bind("arrow", "<Button-1>", lambda _e: (self.arrow_tip.hide(), self.toggle()))
        # Puntito y círculo del activo (debajo de los iconos), y el disco de «al pasar el mouse»
        ancho_item = w - 12 if exp else 40
        self._hover_item = cv.create_image(-300, -300, image=self._hover_disc(ancho_item), tags=("hover",))
        self._nub_item = cv.create_image(-300, -300, image=self._nub(), tags=("ind",))
        self._glow_item = cv.create_image(-300, -300, image=self._glow(ancho_item if exp else 44), tags=("ind",))
        for it in self.items:
            it.img = cv.create_image(cx, it.y, image=self._icon(it._icon, self._color(it)), tags=(it.tag, "icon"))
            it.txt = None
            if exp:
                it.txt = cv.create_text(cx + 26, it.y, text=self._label_of(it), anchor="w", fill=self._color(it),
                                        font=("Segoe UI", 11, "bold"), tags=(it.tag, "label"))
            if self.CON_INSIGNIA and it.key == "update":  # insignia roja con número, como la del icono del video
                cv.create_oval(cx + 3, it.y - 15, cx + 17, it.y - 1, fill=self.P["insignia"], outline="",
                               tags=(it.tag, "insignia"))
                cv.create_text(cx + 10, it.y - 8, text="1", fill="#ffffff", font=("Segoe UI", 7, "bold"),
                               tags=(it.tag, "insignia"))
            # zona de clic más grande que el icono (invisible)
            cv.create_rectangle(x0, it.y - it.paso // 2, x0 + w, it.y + it.paso // 2, outline="", fill="",
                                tags=(it.tag, "hit"))
            cv.tag_bind(it.tag, "<Enter>", lambda _e, it=it: self._set_hover(it))
            cv.tag_bind(it.tag, "<Leave>", lambda _e, it=it: self._set_hover(None) if self._hover is it else None)
            cv.tag_bind(it.tag, "<Button-1>", lambda _e, it=it: (it._pcmc_tip.hide(), it.invoke()))
        cv.tag_raise("arrow")
        activo = next((it for it in self.items if it.active), None)
        if activo is not None:
            self._ind_y = activo.y
            self._place_indicator(activo.y)

    def _center_x(self):
        """Centro del círculo / pastilla del activo y del disco de «al pasar el mouse»."""
        return RAIL_PAD + (self.w // 2 if self.expanded else self.W_COLLAPSED // 2)

    def _color(self, it):
        if it.active:
            return self.P["icon_on"]
        if getattr(it, "color", None) == "warn":
            return self.P["warn"]
        if getattr(it, "color", None) == "update":
            return self.P["update"]
        return self.P["icon_on"] if it is self._hover else self.P["icon"]

    def _paint(self, it):
        try:
            if getattr(it, "img", None) is not None:
                self.canvas.itemconfigure(it.img, image=self._icon(it._icon, self._color(it)))
            if getattr(it, "txt", None) is not None:
                self.canvas.itemconfigure(it.txt, fill=self._color(it), text=self._label_of(it))
        except tk.TclError:
            pass

    def _set_hover(self, it):
        if self._entrando:
            return
        old, self._hover = self._hover, it
        for x in (old, it):
            if x is not None:
                self._paint(x)
        if old is not None and old is not it:
            old._pcmc_tip.hide()
        cv = self.canvas
        if it is None or it.active:
            cv.coords(self._hover_item, -300, -300)
        else:
            cv.coords(self._hover_item, self._center_x(), it.y)
            if not self.expanded or it.key in self.CORTOS:  # expandido el nombre ya se ve (salvo los avisos)
                it._pcmc_tip.show()

    def _place_indicator(self, y):
        self.canvas.coords(self._glow_item, self._center_x(), y)
        if self.CON_BRILLO:
            self.canvas.coords(self._nub_item, RAIL_PAD + self.w + 4, y)  # el puntito asoma a la derecha del riel

    def slide_to(self, it):
        """Desliza el círculo coral hasta el ítem, con frenado suave (solo se mueve un dibujo)."""
        if self._anim is not None:
            try:
                self.after_cancel(self._anim)
            except tk.TclError:
                pass
            self._anim = None
        start = self._ind_y if self._ind_y is not None else it.y
        end = it.y
        if self._entrando:  # durante la entrada el círculo aparece en su sitio, no se desliza
            self._ind_y = end
            return
        if start == end or self._wanim is not None:
            self._ind_y = end
            if self._wanim is None:
                self._place_indicator(end)
            return

        def step(i=1):
            t = i / RAIL_FRAMES
            y = start + (end - start) * (1 - (1 - t) ** 3)
            self._ind_y = y
            self._place_indicator(y)
            if i < RAIL_FRAMES:
                self._anim = self.after(RAIL_MS, lambda: step(i + 1))
            else:
                self._anim = None
        step()

    # ---- animación de entrada (v1.0.45)
    def _icon_alpha(self, name, color, alpha, size=20):
        """El icono con una transparencia dada (para que aparezca poco a poco)."""
        def make():
            img = icons.render(name, size, color)
            img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
            return img
        return self._photo(("ica", name, color, size, round(alpha, 2)), make)

    def _circulo_img(self, esc):
        """El círculo del activo a una fracción de su tamaño (mismo lienzo que _glow(44), para que quede centrado)."""
        def make():
            from PIL import Image
            m, d = 20, 44 * esc
            img = Image.new("RGBA", (44 + 2 * m, 44 + 2 * m), (0, 0, 0, 0))
            core = _rail_img((44, 44), lambda dr, s, _i: dr.ellipse(
                [(44 - d) / 2 * s, (44 - d) / 2 * s, (44 + d) / 2 * s - 1, (44 + d) / 2 * s - 1],
                fill=self.P["active"]))
            img.alpha_composite(core, (m, m))
            return img
        return self._photo(("circ", round(esc, 2)), make)

    def _entrada_programar(self):
        """Solo con ENTRADA, una vez por tema elegido (no se repite al cambiar el idioma ni de pantalla)."""
        if not self.ENTRADA or os.environ.get("PCMC_SIN_ENTRADA"):
            return
        if getattr(self.app, "_entrada_para", None) == self.TEMA:
            return
        self.app._entrada_para = self.TEMA
        self._entrada_job = self.after(150, self._entrada)

    def _terminar_entrada(self):
        self._entrando = False
        self._entrada_job = None
        try:
            self._layout(force=True)  # deja todo en su estado final
        except tk.TclError:
            pass

    def _entrada(self, intentos=0):
        """Como en el video: el logo aparece, el óvalo crece desde el logo, los iconos aparecen uno tras otro y el
        círculo del activo aparece con un pequeño rebote. Son unos 0,9 s y solo mueven dibujos del lienzo."""
        cv = self.canvas
        try:
            if not cv.winfo_exists() or self.expanded or self._wanim is not None:
                return
            if cv.winfo_height() <= 1 or not cv.winfo_viewable():  # la ventana aún no se ve: se espera (hasta 3 s)
                if intentos < 30:
                    self._entrada_job = self.after(100, lambda: self._entrada(intentos + 1))
                return
            import time

            from PIL import ImageTk
            self._layout(force=True)  # con el alto real de la ventana (al armarse todavía no lo tenía)
            x0 = RAIL_PAD
            cx = x0 + self.W_COLLAPSED // 2
            ph = self._pill_h
            dentro = sorted((it for it in self.items if it.group in ("top", "pie")), key=lambda it: it.y)
            fuera = [it for it in self.items if it.group == "fuera"]
            activo = next((it for it in self.items if it.active), None)
            logo = cv.find_withtag("logo")
            self._entrando = True
            # estado inicial: todo escondido menos la forma del óvalo (que empieza pequeña)
            ocultos = []
            for it in self.items:
                ocultos += [it.img] + ([it.txt] if it.txt else []) + list(cv.find_withtag(f"{it.tag}&&insignia"))
            for i in ocultos:
                cv.itemconfigure(i, state="hidden")
            cv.itemconfigure("arrow", state="hidden")
            cv.itemconfigure("ind", state="hidden")
            for i in logo:
                cv.itemconfigure(i, state="hidden")
            tiempos = {it: 380 + 45 * k for k, it in enumerate(dentro)}
            t_circulo = 380 + 45 * len(dentro)
            t_fin = t_circulo + 360
            reloj = {"t": 0.0, "ultimo": time.perf_counter()}
            nivel = {}

            def suave(x):
                x = max(0.0, min(1.0, x))
                return 1 - (1 - x) ** 3

            def cuadro():
                self._entrada_job = None
                if not self._entrando or not cv.winfo_exists():
                    return
                # El tiempo avanza como mucho 40 ms por cuadro: si en la primera vez cuesta generar las imágenes, la
                # animación se alarga un poco en vez de saltarse pasos
                ahora = time.perf_counter()
                reloj["t"] += min(40.0, (ahora - reloj["ultimo"]) * 1000)
                reloj["ultimo"] = ahora
                t = reloj["t"]
                # logo
                a = round(suave(t / 250) * 4) / 4
                if nivel.get("logo") != a and logo:
                    nivel["logo"] = a
                    if a > 0:
                        cv.itemconfigure(logo[0], state="normal",
                                         image=self._icon_alpha("sparkles", self.P["logo"], a, 24))
                # el óvalo crece desde el logo
                p = suave((t - 120) / 400)
                hh = int(62 + (ph - 62) * p)
                if nivel.get("pill") != hh:
                    nivel["pill"] = hh
                    self._shape = ImageTk.PhotoImage(self._shape_img(self.w, max(hh, 62)), master=cv)
                    cv.itemconfigure("rail", image=self._shape)
                borde = self._pill_y + hh
                # iconos uno tras otro, solo cuando el óvalo ya llega hasta ellos
                for it in dentro:
                    if activo is it:
                        continue
                    a = suave((t - tiempos[it]) / 160) if it.y <= borde else 0
                    a = round(a * 4) / 4
                    if nivel.get(it) != a:
                        nivel[it] = a
                        if a > 0:
                            cv.itemconfigure(it.img, state="normal",
                                             image=self._icon_alpha(it._icon, self._color(it), a))
                # el círculo del activo aparece con un pequeño rebote
                if activo is not None:
                    x = (t - t_circulo) / 220
                    esc = 0.0 if x <= 0 else (min(1.0, x) * 1.15 if x < 0.7 else 1.15 - 0.15 * min(1.0, (x - 0.7) / 0.3))
                    esc = round(esc, 2)
                    if nivel.get("circ") != esc and esc > 0:
                        nivel["circ"] = esc
                        cv.itemconfigure(self._glow_item, state="normal", image=self._circulo_img(esc))
                        cv.coords(self._glow_item, self._center_x(), activo.y)
                        if esc >= 0.9:
                            cv.itemconfigure(activo.img, state="normal")
                # lo de fuera del óvalo y la flecha, al final
                a = round(suave((t - t_circulo - 80) / 200) * 4) / 4
                if nivel.get("fuera") != a and a > 0:
                    nivel["fuera"] = a
                    for it in fuera:
                        cv.itemconfigure(it.img, state="normal",
                                         image=self._icon_alpha(it._icon, self._color(it), a))
                    cv.itemconfigure("arrow", state="normal")
                if t >= t_fin:
                    self._terminar_entrada()
                else:
                    self._entrada_job = self.after(16, cuadro)
            cuadro()
        except tk.TclError:
            self._entrando = False

    # ---- expandir / plegar con animación (v1.0.40)
    def toggle(self):
        """La flecha: el riel se ensancha (o se encoge) con una animación suave. Igual que en Medianoche, se dibuja
        una vez la forma ancha suavizada y cada cuadro se arma cortándola por el medio; el lienzo mantiene el
        ancho mayor durante la animación, así la ventana se acomoda una sola vez."""
        if self._wanim is not None:
            return
        for it in self.items:
            it._pcmc_tip.hide()
        start = self.w
        self.app._rail_expanded = not self.expanded
        end = self.w
        cv = self.canvas
        h = max(self._pill_h, 2)  # el alto de la forma (todo el riel, o solo el óvalo en el tema Claro)
        ancho = max(start, end)
        base = self._shape_img(ancho, h)
        from PIL import Image, ImageTk
        cv.configure(width=ancho + 2 * RAIL_PAD)
        cv.delete("label", "ind", "hover", "arrow", "logo")
        bg = tuple(int(self._bg[i:i + 2], 16) for i in (1, 3, 5)) + (0,)
        frames = 14

        def cuadro(w):
            w = max(self.W_COLLAPSED, min(ancho, w))
            izq = w // 2
            img = Image.new("RGBA", (ancho, h), bg)
            img.paste(base.crop((0, 0, izq, h)), (0, 0))
            img.paste(base.crop((ancho - (w - izq), 0, ancho, h)), (izq, 0))
            return img

        def step(i=1):
            t = i / frames
            w = round(start + (end - start) * (1 - (1 - t) ** 3))  # arranca rápido y frena suave al final
            self._shape = ImageTk.PhotoImage(cuadro(w), master=cv)
            cv.itemconfigure("rail", image=self._shape)
            if i < frames:
                self._wanim = self.after(RAIL_MS, lambda: step(i + 1))
            else:
                self._wanim = None
                self._layout(force=True)
        self._wanim = True
        step()


class LightRail(DarkRail):
    """Menú del tema Claro (v1.0.45): el mismo riel del Oscuro, con la paleta clara y la forma del video."""
    P = RAIL_CLARO
    ENTRADA = True    # como en el video: el óvalo crece y los iconos aparecen uno tras otro
    TEMA = "light"
    W_EXPANDED = 228  # los nombres van sobre fondo blanco y «Donar para el cafecito» necesita algo más de sitio
    CON_PILDORA = True
    CON_BRILLO = False
    CON_INSIGNIA = True


def build_rail_light(app, pages, settings):
    nav = LightRail(app, pages, settings)
    nav.grid(row=1, column=0, sticky="ns", padx=(8, 0), pady=14)
    app.side = nav
    app.navbox = nav
    app.rail = nav
    app._place_update = nav.add_update
    _content(app)


def build_rail_dark(app, pages, settings):
    nav = DarkRail(app, pages, settings)
    nav.grid(row=1, column=0, sticky="ns", padx=(8, 0), pady=14)
    app.side = nav
    app.navbox = nav
    app.rail = nav
    app._place_update = nav.add_update
    _content(app)


BUILDERS = {"dark": build_rail_dark, "light": build_rail_light, "glass": build_glass,
            "medianoche": build_curva, "atardecer": build_folio}  # v1.0.36-1.0.39: menús de los videos
LOOKS = {"glass": LOOK_GLASS, "atardecer": LOOK_FOLIO}


def build(app, theme, pages, settings):
    """Arma la navegación del tema (y el marco del contenido)."""
    _reset_grid(app)
    app.nav, app.notices = {}, []
    app.navbox = None
    app.glass = None
    app.folio = None
    app.curva = None
    app.rail = None
    app._nav_dots = lambda on: None
    app._nav_look = LOOK_GLASS_LIQUID if (theme == "glass" and ACTIVE.get("liquid")) else LOOKS.get(theme, LOOK_DEFAULT)
    BUILDERS.get(theme, build_lateral)(app, pages, settings)
