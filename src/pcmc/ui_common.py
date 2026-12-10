"""Piezas comunes de la interfaz: colores (modo claro y oscuro), tablas, tareas en segundo plano."""
import itertools
import os
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from . import icons
from .i18n import _

# Cada color es [modo claro, modo oscuro]. customtkinter elige solo según el modo activo.
# v1.0.32: son LISTAS (no tuplas) para que apply_palette() cambie su contenido en el sitio: así todas las
# pantallas, que importaron estos nombres, usan los colores del tema elegido al volver a armarse.
BG = ["#f3f4f8", "#121318"]
SIDEBAR = ["#e8eaf1", "#181a21"]
CARD = ["#ffffff", "#1e2029"]
CARD2 = ["#e6e8f0", "#252834"]
BORDER = ["#d3d6e2", "#2e3140"]
TEXT = ["#1b1d26", "#e8e9f0"]
MUTED = ["#5b6075", "#9a9db0"]
ACCENT = ["#6246ea", "#7c5cff"]
ACCENT_HOVER = ["#5135d6", "#6a4ae6"]
GREEN = ["#0f9f6e", "#2fd39b"]
GREEN_HOVER = ["#0c875d", "#25b483"]
RED = ["#d93650", "#ff5c72"]
RED_HOVER = ["#bd2a43", "#e04a5f"]
YELLOW = ["#a86b00", "#ffc857"]
LOG_BG = ["#f7f8fb", "#15161c"]
LOG_TEXT = ["#2b2f3d", "#c9cbd8"]
WARN_BG = ["#fde8eb", "#2a1d22"]
WARN_TEXT = ["#a0233a", "#ffb3bd"]
SAFE_BG = ["#e4f6ee", "#1f2a26"]
# Pestañas y selectores: el morado de la app en versión suave (menos saturado, más calmado).
# Claro: lavanda pálida con texto oscuro. Oscuro: morado apagado con texto claro.
TAB_SELECTED = ["#d3c8f6", "#4b4278"]
TAB_SELECTED_HOVER = ["#c8bcf1", "#564c88"]
# Línea divisoria entre filas (listas de Apps y Apps de Windows): apenas distinta del fondo de la tarjeta.
ROW_LINE = ["#e4e6ee", "#2f3342"]
# v1.0.32: colores que antes estaban escritos a mano en cada pantalla (ahora siguen el tema)
SEPARATOR = ["#c3c7d6", "#363a4b"]        # línea del pie del menú
NAV_ACTIVE = ["#ffffff", "#ffffff"]       # fondo «escarchado» del ítem activo (menú Glass)
PRIMARY_DISABLED = ["#ddd6ff", "#3b2f7a"]  # texto de botones deshabilitados
GREEN_DISABLED = ["#c9f0e1", "#1d6b52"]
DANGER_DISABLED = ["#fbd3da", "#7a2c38"]
ON_GREEN = ["#ffffff", "#0d0e12"]         # texto sobre verde
CHECK_BORDER = ["#8a90a6", "#8b90a8"]     # borde de las casillas de las tablas

FONT = "Segoe UI"

# ------------------------------------------------------------ temas (v1.0.32)
THEMES = ("dark", "light", "glass", "medianoche", "atardecer")
# Modo de customtkinter sobre el que va cada tema (para los colores que no son nuestros)
THEME_MODE = {"dark": "dark", "light": "light", "glass": "light", "medianoche": "dark", "atardecer": "dark"}
_NOMBRES = ["BG", "SIDEBAR", "CARD", "CARD2", "BORDER", "TEXT", "MUTED", "ACCENT", "ACCENT_HOVER", "GREEN",
            "GREEN_HOVER", "RED", "RED_HOVER", "YELLOW", "LOG_BG", "LOG_TEXT", "WARN_BG", "WARN_TEXT", "SAFE_BG",
            "TAB_SELECTED", "TAB_SELECTED_HOVER", "ROW_LINE", "SEPARATOR", "NAV_ACTIVE", "PRIMARY_DISABLED",
            "GREEN_DISABLED", "DANGER_DISABLED", "ON_GREEN", "CHECK_BORDER"]
# Oscuro y Claro: los colores de siempre (los pares de arriba). Los otros tres: un color por nombre.
PALETTES = {
    # Glass: fondos pálidos azulados, tarjetas casi blancas («translúcidas»), bordes suaves, acentos azules
    "glass": {
        "BG": "#e4ecf6", "SIDEBAR": "#f3f7fc", "CARD": "#fbfdff", "CARD2": "#e9f0f9", "BORDER": "#cdd9e8",
        "TEXT": "#13233a", "MUTED": "#5a6b83", "ACCENT": "#2f7cf6", "ACCENT_HOVER": "#1f68dc",
        "GREEN": "#0e9a6c", "GREEN_HOVER": "#0b845c", "RED": "#d93650", "RED_HOVER": "#bd2a43",
        "YELLOW": "#9e6500", "LOG_BG": "#f4f8fd", "LOG_TEXT": "#22324a", "WARN_BG": "#fde8eb",
        "WARN_TEXT": "#a0233a", "SAFE_BG": "#e2f4ee", "TAB_SELECTED": "#cfe0fb", "TAB_SELECTED_HOVER": "#c0d6fa",
        "ROW_LINE": "#e3eaf3", "SEPARATOR": "#d3deec", "NAV_ACTIVE": "#ffffff", "PRIMARY_DISABLED": "#cfe0fb",
        "GREEN_DISABLED": "#c9f0e1", "DANGER_DISABLED": "#fbd3da", "ON_GREEN": "#ffffff",
        "CHECK_BORDER": "#8798b0",
    },
    # Medianoche: azul noche profundo
    "medianoche": {
        "BG": "#0b1224", "SIDEBAR": "#0f1a33", "CARD": "#14213d", "CARD2": "#1b2a4a", "BORDER": "#253659",
        "TEXT": "#e6ecf8", "MUTED": "#94a3c4", "ACCENT": "#4c8dff", "ACCENT_HOVER": "#3a78e8",
        "GREEN": "#2fd39b", "GREEN_HOVER": "#25b483", "RED": "#ff5c72", "RED_HOVER": "#e04a5f",
        "YELLOW": "#ffc857", "LOG_BG": "#0d1630", "LOG_TEXT": "#c6d1ea", "WARN_BG": "#2a1d2b",
        "WARN_TEXT": "#ffb3bd", "SAFE_BG": "#13302c", "TAB_SELECTED": "#284272", "TAB_SELECTED_HOVER": "#2f4d84",
        "ROW_LINE": "#22335a", "SEPARATOR": "#253659", "NAV_ACTIVE": "#4c8dff", "PRIMARY_DISABLED": "#2a3f6e",
        "GREEN_DISABLED": "#1d6b52", "DANGER_DISABLED": "#7a2c38", "ON_GREEN": "#08101f",
        "CHECK_BORDER": "#7e8fb3",
    },
    # Atardecer: tonos cálidos, naranjas y marrones suaves
    "atardecer": {
        "BG": "#1f1612", "SIDEBAR": "#2a1d17", "CARD": "#2f221b", "CARD2": "#3b2b22", "BORDER": "#4d382c",
        "TEXT": "#f6e9df", "MUTED": "#c4a896", "ACCENT": "#e8803f", "ACCENT_HOVER": "#d26f30",
        "GREEN": "#7fd38f", "GREEN_HOVER": "#68bb78", "RED": "#ff6b6b", "RED_HOVER": "#e85656",
        "YELLOW": "#ffcc66", "LOG_BG": "#231913", "LOG_TEXT": "#ead7c8", "WARN_BG": "#3a1f1f",
        "WARN_TEXT": "#ffb8a8", "SAFE_BG": "#24301f", "TAB_SELECTED": "#6a4128", "TAB_SELECTED_HOVER": "#7a4b2f",
        "ROW_LINE": "#45322a", "SEPARATOR": "#4d382c", "NAV_ACTIVE": "#e8803f", "PRIMARY_DISABLED": "#6a4128",
        "GREEN_DISABLED": "#3f6b47", "DANGER_DISABLED": "#7a3333", "ON_GREEN": "#1a120d",
        "CHECK_BORDER": "#b09280",
    },
}
# Colores de los iconos dibujados (icons.COLORS) para los tres temas nuevos
ICON_PALETTES = {
    "glass": {"text": "#13233a", "muted": "#5a6b83", "accent": "#2f7cf6", "white": "#ffffff",
              "on_green": "#ffffff", "warn": "#9e6500", "danger": "#d93650", "safe": "#0e9a6c"},
    "medianoche": {"text": "#e6ecf8", "muted": "#94a3c4", "accent": "#7fb0ff", "white": "#ffffff",
                   "on_green": "#08101f", "warn": "#ffc857", "danger": "#ff7a8c", "safe": "#2fd39b"},
    "atardecer": {"text": "#f6e9df", "muted": "#c4a896", "accent": "#ffa66b", "white": "#ffffff",
                  "on_green": "#1a120d", "warn": "#ffcc66", "danger": "#ff8a80", "safe": "#7fd38f"},
}
# v1.0.33: Glass con el desenfoque acrílico real de Windows («Liquid Glass», ver liquid.py). Sobre ese vidrio
# Windows SUMA cada color al fondo desenfocado: los fondos son tintes oscuros (se ven translúcidos) y TODO lo que
# va encima (texto, iconos, texto de los botones) es claro, porque un color oscuro desaparecería.
# BG solo se ve en los diálogos (que son ventanas opacas); la ventana principal pinta negro puro (= vidrio).
PALETTES["glass_liquid"] = {
    "BG": "#0f1626", "SIDEBAR": "#0b111e", "CARD": "#1a2436", "CARD2": "#34466a", "BORDER": "#5a6f96",
    "TEXT": "#ffffff", "MUTED": "#cdd7ea", "ACCENT": "#1a428f", "ACCENT_HOVER": "#21509f",
    "GREEN": "#0a5a40", "GREEN_HOVER": "#0e6a4c", "RED": "#8c2234", "RED_HOVER": "#9c2a3e",
    "YELLOW": "#ffd978", "LOG_BG": "#111a2b", "LOG_TEXT": "#eef3fb", "WARN_BG": "#3a1f2a",
    "WARN_TEXT": "#ffd0d7", "SAFE_BG": "#143a32", "TAB_SELECTED": "#264478", "TAB_SELECTED_HOVER": "#2e5089",
    "ROW_LINE": "#2e3d58", "SEPARATOR": "#43567a", "NAV_ACTIVE": "#344670", "PRIMARY_DISABLED": "#9db4dc",
    "GREEN_DISABLED": "#9fd6c2", "DANGER_DISABLED": "#e4a8b2", "ON_GREEN": "#ffffff",
    "CHECK_BORDER": "#b4c3dd",
}
ICON_PALETTES["glass_liquid"] = {"text": "#ffffff", "muted": "#cdd7ea", "accent": "#9cc4ff", "white": "#ffffff",
                                 "on_green": "#ffffff", "warn": "#ffd978", "danger": "#ff9aa8", "safe": "#6ee7b7"}
# Luz del vidrio (solo Glass líquido): borde brillante arriba y a la izquierda, más tenue abajo y a la derecha,
# y un reflejo blanco fino arriba de cada panel.
LIQUID = {"rim": "#e9f1ff", "rim_soft": "#7f93b8", "shine": "#ffffff", "window": "#000000"}
_ORIGINAL = {n: tuple(globals()[n]) for n in _NOMBRES}
ACTIVE = {"theme": "dark", "liquid": False}  # tema cuyos colores están cargados (y si es el Glass líquido)


def normalize_theme(theme):
    return theme if theme in THEMES else "dark"


def apply_palette(theme):
    """Carga los colores del tema en los pares compartidos (y en los iconos). Después hay que volver a armar la
    ventana para que los widgets nuevos los usen (App.apply_theme lo hace)."""
    theme = normalize_theme(theme)
    # v1.0.33: Glass usa la paleta líquida si Windows permite el desenfoque real; si no, el Glass plano (1.0.32)
    from . import liquid
    liquido = theme == "glass" and liquid.disponible()
    pal = "glass_liquid" if liquido else theme
    for n in _NOMBRES:
        par = globals()[n]
        if pal in PALETTES:
            v = PALETTES[pal][n]
            par[:] = [v, v]
        else:
            par[:] = list(_ORIGINAL[n])
    icons.set_palette(ICON_PALETTES.get(pal))
    ACTIVE["theme"], ACTIVE["liquid"] = theme, liquido
    return "dark" if liquido else THEME_MODE[theme]


def _cristal_en_tarjetas():
    """v1.0.33: con el Glass líquido, cada tarjeta (marco con el color CARD) lleva borde de luz: un borde fino
    claro alrededor, una línea de reflejo blanco arriba y otra a la izquierda (la luz «le da» desde arriba a la
    izquierda). Con cualquier otro tema no cambia nada."""
    if getattr(ctk.CTkFrame, "_pcmc_cristal", False):
        return
    original = ctk.CTkFrame.__init__

    def init(self, *args, **kw):
        if ACTIVE.get("liquid") and kw.get("fg_color") is CARD and "border_width" not in kw:
            kw["border_width"] = 1
            kw["border_color"] = LIQUID["rim_soft"]
        original(self, *args, **kw)
        if ACTIVE.get("liquid") and kw.get("fg_color") is CARD:
            try:
                r = max(int(kw.get("corner_radius", 10) or 0), 6)
                top = tk.Frame(self, height=1, bg=LIQUID["shine"], bd=0, highlightthickness=0)
                top.place(x=r, y=1, relwidth=1.0, width=-2 * r, height=1)
                left = tk.Frame(self, width=1, bg=LIQUID["rim"], bd=0, highlightthickness=0)
                left.place(x=1, y=r, relheight=1.0, height=-2 * r, width=1)
                self._pcmc_brillo = (top, left)
            except tk.TclError:
                pass
    ctk.CTkFrame.__init__ = init
    ctk.CTkFrame._pcmc_cristal = True


_cristal_en_tarjetas()


def c(color):
    """Devuelve el color del tema activo (para widgets de tkinter/ttk que no entienden pares)."""
    if isinstance(color, (tuple, list)):
        return color[1] if ctk.get_appearance_mode() == "Dark" else color[0]
    return color


def font(size=13, weight="normal"):
    return ctk.CTkFont(family=FONT, size=size, weight=weight)


def setup_styles(root):
    st = ttk.Style(root)
    st.theme_use("clam")
    st.configure("Treeview", background=c(CARD), fieldbackground=c(CARD), foreground=c(TEXT),
                 rowheight=28, borderwidth=0, font=(FONT, 10))
    st.map("Treeview", background=[("selected", c(ACCENT))], foreground=[("selected", "#ffffff")])
    st.configure("Treeview.Heading", background=c(CARD2), foreground=c(MUTED), relief="flat",
                 font=(FONT, 10, "bold"), padding=(6, 6))
    st.map("Treeview.Heading", background=[("active", c(BORDER))])
    st.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    _setup_list_style(root, st)


LIST_STYLE = "Apps.Treeview"


ROW_HEIGHT = 44   # filas con aire arriba y abajo (v1.0.8)
LIST_FONT = (FONT, 12)
LIST_HEAD_FONT = (FONT, 11, "bold")


def _row_image(root, bg, line, inset=0):
    """Imagen del tamaño de una fila (muy ancha, sin estirar: Tk solo la recorta, así el scroll es rápido).
    Una imagen chica que Tk estira en 9 partes tardaba ~1,5 s por paso de scroll."""
    w, h = 4000, ROW_HEIGHT
    img = tk.PhotoImage(master=root, width=w, height=h)
    img.put(bg, to=(0, 0, w, h))
    if line:
        img.put(line, to=(inset, h - 1, w, h))
    return img


def _setup_list_style(root, st):
    """Estilo de lista con una línea fina entre cada fila y filas más altas."""
    mode = ACTIVE["theme"]  # v1.0.32: una imagen de fila por tema (cada uno tiene sus colores)
    elem = f"PCMCRow{mode}.row"
    cache = getattr(root, "_pcmc_row_imgs", None)
    if cache is None:
        cache = {}
        root._pcmc_row_imgs = cache  # mantener las imágenes vivas
    if mode not in cache:
        normal = _row_image(root, c(CARD), c(ROW_LINE))
        selected = _row_image(root, c(ACCENT), None)
        cache[mode] = (normal, selected)
        try:
            st.element_create(elem, "image", normal, ("selected", selected), sticky="nw")
        except tk.TclError:
            pass  # ya existía
    st.layout(LIST_STYLE + ".Row", [(elem, {"sticky": "nswe"})])
    st.configure(LIST_STYLE, background=c(CARD), fieldbackground=c(CARD), foreground=c(TEXT),
                 rowheight=ROW_HEIGHT, borderwidth=0, font=LIST_FONT, indent=6)
    st.map(LIST_STYLE, background=[("selected", c(ACCENT))], foreground=[("selected", "#ffffff")])
    st.layout(LIST_STYLE, [("Treeview.treearea", {"sticky": "nswe"})])
    st.configure(LIST_STYLE + ".Heading", background=c(CARD2), foreground=c(MUTED), relief="flat",
                 font=LIST_HEAD_FONT, padding=(8, 10))
    st.map(LIST_STYLE + ".Heading", background=[("active", c(BORDER))])


def make_tree(parent, columns, headings, widths, show="headings", anchors=None, stretch_col=None, style=None):
    """Crea una tabla con barra de desplazamiento. Devuelve (frame, tree).
    style=LIST_STYLE: lista con línea divisoria entre filas.
    Las columnas se achican juntas cuando la ventana es chica (ver _fit_columns): la tabla nunca se corta."""
    frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=10)
    tree = ttk.Treeview(frame, columns=columns, show=show, selectmode="extended", style=style or "Treeview")
    base = {}
    hfont = LIST_HEAD_FONT if style == LIST_STYLE else (FONT, 10, "bold")
    for i, col in enumerate(columns):
        tree.heading(col, text=headings[i])
        tree.column(col, width=widths[i], anchor=(anchors[i] if anchors else "w"),
                    stretch=(col == stretch_col) if stretch_col else True)
        base[col] = widths[i]
    if show != "headings":
        w0 = widths[-1] if len(widths) > len(columns) else 320
        tree.column("#0", width=w0, stretch=True)
        base["#0"] = w0
    sb = ctk.CTkScrollbar(frame, orientation="vertical", command=tree.yview, button_color=BORDER)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
    sb.pack(side="right", fill="y", padx=(0, 4), pady=8)
    _fit_columns(tree, base, hfont)
    bind_wheel(tree, [frame, sb])
    return frame, tree


def _min_col_width(hfont_obj, heading, width):
    """Ancho mínimo de una columna: lo que mide su título (para que no se corte) o 60 px."""
    return min(width, max(60, hfont_obj.measure(heading) + 26))


def fit_column_widths(base, mins, avail):
    """Anchos de las columnas para un ancho disponible `avail` (función pura, sin ventana).
    Si caben, quedan como `base`. Si no, se achican todas en proporción sin bajar de `mins`.
    Si ni con los mínimos caben, quedan los mínimos (la tabla se desplaza: caso extremo)."""
    total = sum(base.values())
    if total <= avail:
        return dict(base)
    lo = sum(mins.values())
    if avail <= lo:
        return dict(mins)
    r = (avail - lo) / (total - lo)
    return {k: mins[k] + (base[k] - mins[k]) * r for k in base}


# ------------------------------------------------------------ redimensionado suave (v1.0.27 → v1.0.28)
# Al arrastrar el borde de la ventana Tk manda un <Configure> por cada píxel, a cada widget que cambia.
# v1.0.27 agrupaba el trabajo (como mucho una vez cada 40 ms), pero seguía corriendo DURANTE el arrastre:
# 25 veces por segundo se volvían a partir los textos de ~40 filas, eso cambiaba alturas, y la barra de
# desplazamiento de customtkinter forzaba un redibujo completo de la ventana (ver _sin_redibujo_forzado).
# v1.0.28: mientras la ventana cambia de tamaño no se hace NINGÚN ajuste propio; pack/grid y sus pesos acomodan
# solos. Cuando el tamaño deja de cambiar durante SETTLE_MS, todo lo pendiente corre UNA vez con el tamaño final.
# Si el evento no viene de un cambio de tamaño de la ventana (cambia un texto, aparece un botón), el ajuste corre
# como antes, a los RESIZE_MS.
RESIZE_MS = 40
SETTLE_MS = 150
_pendientes = {}   # agrupadores con trabajo pendiente, en orden de llegada (dict usado como conjunto ordenado)
_tareas = {}       # raíz de Tk → tarea programada (una sola por raíz, no una por widget)
_tamanos = {}      # ventana (ruta) → último tamaño visto
_ultimo = {"t": -1e9}  # cuándo cambió por última vez el tamaño de alguna ventana
_sucios = {}       # widgets fuera de la vista cuyo dibujo se aplazó durante el arrastre → su raíz
_visto = {}        # ventana (ruta) → momento de la última consulta (en un mismo paso del arrastre basta una)


def _ventana_cambio(co):
    """¿El evento llegó porque la ventana de este widget cambió de tamaño? (anota cuándo pasó)"""
    try:
        if co._top is None:
            co._top = str(co.widget.winfo_toplevel())
        ahora = time.monotonic()
        if ahora - _visto.get(co._top, -1.0) < 0.004:  # ya se miró en este mismo paso
            return
        _visto[co._top] = ahora
        tam = co.widget.tk.call("wm", "geometry", co._top).split("+", 1)[0]
    except (tk.TclError, AttributeError, RuntimeError):
        return
    antes = _tamanos.get(co._top)
    _tamanos[co._top] = tam
    if antes is not None and antes != tam:
        _ultimo["t"] = time.monotonic()


def _programar(raiz, ms):
    if raiz in _tareas:
        return  # ya hay una tarea: al correr revisa si toca esperar más
    try:
        _tareas[raiz] = raiz.after(max(1, int(ms)), lambda: _tick(raiz))
    except (tk.TclError, RuntimeError):
        _tareas.pop(raiz, None)


def _espera_ms():
    """Cuánto falta para que la ventana lleve SETTLE_MS sin cambiar de tamaño (0 = ya está quieta)."""
    return max(0.0, SETTLE_MS - (time.monotonic() - _ultimo["t"]) * 1000)


def _tick(raiz):
    _tareas.pop(raiz, None)
    falta = _espera_ms()
    if falta > 0:  # la ventana se sigue arrastrando: nada todavía (se vuelve a mirar en un momento)
        _programar(raiz, min(falta, 50))
        return
    _correr_pendientes(raiz)


def _correr_pendientes(raiz=None):
    lote = [co for co in _pendientes if raiz is None or co._raiz is raiz]
    for co in lote:
        _pendientes.pop(co, None)
    for co in lote:
        co._run()
    _dibujar_sucios(raiz)


def _dibujar_sucios(raiz=None):
    """Dibuja (con su tamaño final) los widgets cuyo dibujo se aplazó mientras estaban fuera de la vista."""
    lote = [w for w, r in _sucios.items() if raiz is None or r is raiz]
    for w in lote:
        _sucios.pop(w, None)
        try:
            if w.winfo_exists():
                w._draw(no_color_updates=True)
        except (tk.TclError, AttributeError):
            pass


class Coalescer:
    """Manejador de <Configure> que agrupa los eventos: no trabaja en el evento, sino una vez cuando la ventana
    deja de cambiar de tamaño (o a los RESIZE_MS si no es un cambio de tamaño). `func` lee el tamaño cuando
    corre, así siempre usa el último."""

    def __init__(self, widget, func, delay=RESIZE_MS):
        self.widget, self.func, self.delay = widget, func, delay
        self._top = None
        self._raiz = None
        self.runs = 0  # veces que corrió func (lo usan las pruebas)

    def __call__(self, e=None):
        if e is not None:
            _ventana_cambio(self)
        try:
            # Se programa en la raíz: si el widget se destruye antes, la tarea no apunta a un comando borrado
            self._raiz = self.widget._root()
        except (tk.TclError, RuntimeError, AttributeError):
            return
        _pendientes[self] = None
        _programar(self._raiz, self.delay)

    @property
    def pending(self):
        return self in _pendientes

    def _run(self):
        try:
            if self.widget.winfo_exists():
                self.runs += 1
                self.func()
        except tk.TclError:
            pass  # el widget ya no existe

    def flush(self):
        """Ejecuta ya el trabajo pendiente (si hay)."""
        if self in _pendientes:
            del _pendientes[self]
            self._run()


def flush_resize(rounds=5):
    """Ejecuta ahora todo el trabajo de redimensionado pendiente, sin esperar (lo usan las pruebas)."""
    for _ in range(rounds):
        if not _pendientes:
            break
        _correr_pendientes()
    _dibujar_sucios()
    for raiz, job in list(_tareas.items()):
        try:
            raiz.after_cancel(job)
        except (tk.TclError, RuntimeError):
            pass
        _tareas.pop(raiz, None)


def _sin_redibujo_forzado():
    """customtkinter (5.2.x) termina CTkScrollbar._draw con `update_idletasks()`: cada vez que una lista con
    barra cambia de tamaño o de contenido, eso obliga a acomodar y redibujar TODA la ventana en ese mismo
    instante, y en cadena (la barra vuelve a moverse y a forzar otro redibujo). Al arrastrar el borde era la
    causa principal de los tirones (≈70 % del tiempo medido). Aquí la barra se dibuja igual, pero sin forzar
    nada: Tk la muestra en su siguiente redibujo normal, en el mismo ciclo del programa."""
    cls = getattr(ctk, "CTkScrollbar", None)
    orig = getattr(cls, "_draw", None)
    if orig is None or getattr(orig, "_pcmc_sin_forzar", False):
        return

    def _draw(self, *a, **k):
        canvas = getattr(self, "_canvas", None)
        if canvas is None:
            return orig(self, *a, **k)
        canvas.update_idletasks = _nada  # solo durante este dibujo
        try:
            return orig(self, *a, **k)
        finally:
            try:
                del canvas.update_idletasks
            except AttributeError:
                pass
    _draw._pcmc_sin_forzar = True
    cls._draw = _draw

    # Varios set() seguidos (la lista se movió varias veces en el mismo ciclo) → un solo dibujo, al final del
    # ciclo; si la posición no cambió, ninguno.
    oset = getattr(cls, "set", None)
    if oset is None:
        return

    def set_(self, start_value, end_value):
        nuevo = (float(start_value), float(end_value))
        if nuevo == (getattr(self, "_start_value", None), getattr(self, "_end_value", None)):
            return
        self._start_value, self._end_value = nuevo
        if getattr(self, "_pcmc_job", None) is not None:
            return
        try:
            self._pcmc_job = self._root().after_idle(lambda: _dibujar_barra(self))
        except (tk.TclError, RuntimeError):
            self._pcmc_job = None
            oset(self, *nuevo)
    cls.set = set_


def _dibujar_barra(bar):
    bar._pcmc_job = None
    try:
        if bar.winfo_exists():
            bar._draw()
    except (tk.TclError, AttributeError):
        pass


def _nada(*_a, **_k):
    return None


def _invisible(w):
    """Marco o etiqueta de customtkinter con fondo «transparent», sin borde y sin esquinas de otro color: su
    rectángulo se pinta del mismo color que el fondo de su propio lienzo, así que estirarlo no cambia nada."""
    return (getattr(w, "_fg_color", None) == "transparent" and not getattr(w, "_border_width", 0)
            and getattr(w, "_background_corner_colors", None) is None)


def _fuera_de_la_vista(w, event):
    """¿El widget queda entero fuera de su ventana (por ejemplo, filas de una lista más abajo del borde)?
    Solo se usa MIENTRAS se arrastra el borde: lo que no se ve se dibuja al soltar."""
    try:
        top = w.winfo_toplevel()
        y = w.winfo_rooty() - top.winfo_rooty()
        x = w.winfo_rootx() - top.winfo_rootx()
        return (y >= top.winfo_height() or y + event.height <= 0 or x >= top.winfo_width()
                or x + event.width <= 0)
    except (tk.TclError, AttributeError):
        return False


def _sin_redibujos_invisibles():
    """Al arrastrar el borde, customtkinter vuelve a dibujar el rectángulo de cada marco y etiqueta que cambia de
    tamaño. En los transparentes ese dibujo es invisible (ver _invisible) y era ~40 % de los redibujos por paso
    en Limpieza. Para ellos solo se anota el tamaño nuevo: si después cambian de color o de tema, customtkinter
    los redibuja completos con el tamaño correcto. Los que tienen color (tarjetas, botones) se dibujan igual."""
    for nombre in ("CTkFrame", "CTkLabel"):
        cls = getattr(ctk, nombre, None)
        orig = getattr(cls, "_update_dimensions_event", None)
        if orig is None or getattr(orig, "_pcmc_invisibles", False):
            continue

        def _update_dimensions_event(self, event, _orig=orig):
            if _invisible(self) or (_espera_ms() > 0 and _fuera_de_la_vista(self, event)):
                try:
                    self._current_width = self._reverse_widget_scaling(event.width)
                    self._current_height = self._reverse_widget_scaling(event.height)
                    if not _invisible(self):  # tiene color: se dibuja cuando la ventana se quede quieta
                        raiz = self._root()
                        _sucios[self] = raiz
                        _programar(raiz, _espera_ms())
                    return None
                except Exception:  # noqa: BLE001  (versión distinta de customtkinter: lo normal)
                    pass
            _sucios.pop(self, None)
            return _orig(self, event)
        _update_dimensions_event._pcmc_invisibles = True
        cls._update_dimensions_event = _update_dimensions_event


_sin_redibujos_invisibles()


class _Tam:
    """Lo único que customtkinter lee del evento de tamaño."""
    __slots__ = ("width", "height")

    def __init__(self, width, height):
        self.width, self.height = width, height


# ------------------------------------------------------------ nombres de comando de Tcl únicos (v1.0.43)
# tkinter nombra cada comando de Tcl «<id del objeto><nombre de la función>», y todos los lambdas se llaman
# «<lambda>». Cuando un widget se destruye, tkinter borra sus comandos, pero un `after` que ese widget dejó
# pendiente SIGUE en la cola de Tcl con ese nombre. Python reutiliza los id: el nombre pasa a ser de OTRO lambda
# y, cuando vence el `after` viejo, Tcl llama al lambda nuevo sin los argumentos que espera
# («<lambda>() missing 2 required positional arguments: 'w' y 'h'»). Con nombres que nunca se repiten, un
# `after` viejo solo da «invalid command name» (inofensivo) y no puede llamar a un comando ajeno.
_contador_de_nombres = itertools.count(1)


def _nombres_de_tcl_unicos():
    orig = tk.Misc._register
    if getattr(orig, "_pcmc_unicos", False):
        return

    def _register(self, func, subst=None, needcleanup=1):
        f = tk.CallWrapper(func, subst, self).__call__
        name = f"p{next(_contador_de_nombres)}"
        try:
            func = func.__func__
        except AttributeError:
            pass
        try:
            name = name + func.__name__
        except AttributeError:
            pass
        self.tk.createcommand(name, f)
        if needcleanup:
            if self._tclCommands is None:
                self._tclCommands = []
            self._tclCommands.append(name)
        return name
    _register._pcmc_unicos = True
    tk.Misc._register = _register
    tk.Misc.register = _register


_nombres_de_tcl_unicos()

# Quien se ocupa de recuperar la ventana si el manejador de tamaño falla (lo pone la ventana principal)
RECUPERAR = {"hook": None}


def _eventos_de_tamano_ligeros():
    """Cada widget de customtkinter enlaza <Configure> con tkinter normal, y tkinter traduce los 19 datos del
    evento a Python antes de llamar al manejador (que solo usa el ancho y el alto). Al arrastrar el borde eso
    pasa ~115 veces por paso en Limpieza y era ~20 % del tiempo. Aquí el mismo manejador recibe solo %w y %h.
    v1.0.43: el lambda acepta cualquier forma de llamada (sin argumentos, con %w %h o con un evento) y, si el
    manejador falla, la ventana se recupera en vez de quedarse sin acomodar."""
    try:
        from customtkinter.windows.widgets.core_widget_classes import CTkBaseClass
    except ImportError:
        return
    orig = CTkBaseClass.__init__
    if getattr(orig, "_pcmc_ligero", False):
        return

    def __init__(self, *a, **k):
        orig(self, *a, **k)
        try:
            handler = self._update_dimensions_event

            def al_cambiar_tamano(*args):
                try:
                    if len(args) >= 2 and str(args[0]) != "" and str(args[1]) != "":
                        tam = _Tam(int(args[0]), int(args[1]))
                    elif len(args) == 1 and hasattr(args[0], "width") and hasattr(args[0], "height"):
                        tam = args[0]  # un evento
                    else:  # sin argumentos: se usa el tamaño de ahora
                        tam = _Tam(self.winfo_width(), self.winfo_height())
                    handler(tam)
                except tk.TclError:
                    pass  # el widget ya no existe
                except Exception:  # noqa: BLE001  nunca debe quedar la ventana sin acomodar
                    hook = RECUPERAR["hook"]
                    if hook is not None:
                        hook("El manejador de tamaño de un widget falló")
            cmd = self.register(al_cambiar_tamano)
            # Reemplaza solo el enlace que customtkinter acaba de poner en el propio widget
            self.tk.call("bind", self._w, "<Configure>", f"{cmd} %w %h")
        except (tk.TclError, AttributeError, RuntimeError):
            pass
    __init__._pcmc_ligero = True
    CTkBaseClass.__init__ = __init__


_eventos_de_tamano_ligeros()


def solo_eventos_propios(win):
    """customtkinter enlaza <Configure> de la ventana (CTk o CTkToplevel) a su manejador de tamaño. Pero en Tk
    la etiqueta de la ventana está en los bindtags de TODOS sus widgets: ese manejador se llamaba desde Python
    por cada widget que cambia de tamaño (≈150 veces por paso del arrastre en Limpieza), solo para comparar y
    no hacer nada. Aquí se deja el mismo manejador, pero Tk lo llama solo con los eventos de la propia ventana
    (el filtro se hace en Tcl, sin pasar por Python). Devuelve True si se aplicó."""
    handler = getattr(win, "_update_dimensions_event", None)
    if handler is None:
        return False
    try:
        path = str(win)
        actual = win.tk.call("bind", path, "<Configure>")
        cmd = win.register(lambda: handler(None))
        win.tk.call("bind", path, "<Configure>", f'if {{"%W" eq "{path}"}} {{{cmd}}}')
        win._pcmc_configure_antes = actual
        return True
    except (tk.TclError, RuntimeError):
        return False


_sin_redibujo_forzado()


def _fit_columns(tree, base, hfont):
    """Ajusta los anchos de las columnas al ancho de la tabla (ver fit_column_widths). Los títulos se miden
    al cambiar el tamaño: así se usa el texto que la tabla tiene en ese momento."""
    from tkinter import font as tkfont
    fuente = tkfont.Font(root=tree, font=hfont)  # una sola vez: se usa en cada cambio de tamaño
    last = {"k": None}

    def on_resize():
        avail = tree.winfo_width()
        if avail <= 1:
            return
        heads = tuple(tree.heading(k, "text") for k in base)
        if last["k"] == (avail, heads):  # mismo ancho y mismos títulos: nada que recalcular
            return
        last["k"] = (avail, heads)
        mins = {k: _min_col_width(fuente, h, base[k]) for k, h in zip(base, heads)}
        for col, w in fit_column_widths(base, mins, avail).items():
            tree.column(col, width=int(w))
    tree._pcmc_fit = Coalescer(tree, on_resize)
    tree.bind("<Configure>", tree._pcmc_fit, "+")


def wrap_rows(needs, avail):
    """Reparte elementos (anchos con su margen, en orden) en líneas que no pasen de `avail`.
    Devuelve una lista de líneas con los índices de los elementos. Un elemento más ancho que la línea va solo."""
    rows, x = [[]], 0
    for i, n in enumerate(needs):
        if x + n > avail and rows[-1]:
            rows.append([])
            x = 0
        rows[-1].append(i)
        x += n
    return rows


def wrap_width(container_w, pad=0, maxw=None):
    """Ancho de línea para un texto dentro de un contenedor de `container_w` px (None si aún no tiene tamaño).
    maxw = el ancho de siempre: en ventanas grandes el texto se parte igual que antes."""
    if container_w is None or container_w < 60 + pad:
        return None
    w = container_w - pad
    return min(w, maxw) if maxw else w


class Toolbar(ctk.CTkFrame):
    """Barra de botones que se acomoda al ancho: los elementos van en una sola línea si caben (como siempre);
    si no caben, pasan a la línea siguiente. Nada se corta ni se encima.
    Se añaden con add(widget, side=..., padx=..., pady=...); side="right" los pega a la derecha (línea única)."""

    ROW_GAP = 6

    def __init__(self, parent, pady=(10, 8), padx=0):
        super().__init__(parent, fg_color="transparent", corner_radius=0)
        self._items = []
        self._sig = None  # último acomodo hecho (ancho y tamaños): si no cambió, no se vuelve a hacer
        self._relayout = Coalescer(self, self._layout)  # un acomodo por grupo de eventos (ver Coalescer)
        self.pack(fill="x", pady=pady, padx=padx)
        self.bind("<Configure>", self._relayout, "+")

    def add(self, w, side="left", padx=0, pady=0, before=None):
        """before = widget ya añadido delante del cual va este (opcional)."""
        self.remove(w, relayout=False)
        entry = (w, side, padx, pady)
        self._sig = None
        if before is None:
            self._items.append(entry)
        else:
            self._items.insert(next(i for i, it in enumerate(self._items) if it[0] is before), entry)
        if not getattr(w, "_pcmc_bar_bound", False):  # una sola vez, aunque el elemento se vuelva a añadir
            w._pcmc_bar_bound = True
            tk.Misc.bind(w, "<Configure>", self._relayout, "+")
        self._layout()
        return w

    def remove(self, w, relayout=True):
        """Quita el elemento de la barra (se puede volver a añadir con add)."""
        self._items = [it for it in self._items if it[0] is not w]
        w.place_forget()
        self._sig = None
        if relayout:
            self._layout()

    def _layout(self):
        avail = self.winfo_width()
        if avail <= 1 or not self._items:
            return
        # (widget, lado, padx, ancho pedido, alto de la celda = alto pedido + pady)
        items = [(w, side, padx, w.winfo_reqwidth(), w.winfo_reqheight() + 2 * pady)
                 for w, side, padx, pady in self._items]
        sig = (avail, tuple((str(i[0]), i[1], i[2], i[3], i[4]) for i in items))
        if sig == self._sig:  # mismo ancho y mismos elementos: ya está acomodado
            return
        self._sig = sig
        lefts = [i for i in items if i[1] != "right"]
        rights = [i for i in items if i[1] == "right"]
        if sum(i[3] + 2 * i[2] for i in items) <= avail:
            # Una sola línea: igual que el empaquetado de siempre (izquierda y derecha)
            h = max(i[4] for i in items)
            x = 0
            for w, _side, padx, rw, ch in lefts:
                w.place(relx=0, x=x + padx, y=(h - w.winfo_reqheight()) // 2)
                x += padx * 2 + rw
            # v1.0.28: los de la derecha se miden desde el borde derecho (relx=1): mientras se arrastra la
            # ventana siguen pegados al borde sin que el programa tenga que volver a acomodarlos
            x = avail
            for w, _side, padx, rw, ch in rights:
                x -= padx + rw
                w.place(relx=1.0, x=x - avail, y=(h - w.winfo_reqheight()) // 2)
                x -= padx
        else:
            # Varias líneas: se llenan en orden, de izquierda a derecha
            seq = lefts + rights
            rows = wrap_rows([it[3] + 2 * it[2] for it in seq], avail)
            y = 0
            for row in rows:
                x, rh = 0, max(seq[i][4] for i in row)
                for i in row:
                    w, _side, padx, rw, ch = seq[i]
                    w.place(relx=0, x=x + padx, y=y + (rh - w.winfo_reqheight()) // 2)
                    x += rw + 2 * padx
                y += rh + self.ROW_GAP
            h = y - self.ROW_GAP
        self.configure(height=max(h, 1))


def fit_wrap(label, container, pad=0, maxw=None):
    """Ajusta el ancho de línea del texto al ancho del contenedor: al achicar la ventana el texto se parte
    en más líneas en vez de cortarse. maxw = ancho máximo (el de siempre, así en ventanas grandes no cambia)."""
    def upd(_e=None):
        w = wrap_width(container.winfo_width(), pad, maxw)
        if w is None or getattr(label, "_fit_w", None) == w:
            return
        label._fit_w = w
        label.configure(wraplength=w)
    label._fit_w = None
    # v1.0.28: al arrastrar el borde no se recalcula; corre una vez cuando la ventana se queda quieta
    label._pcmc_fit = Coalescer(label, upd)
    container.bind("<Configure>", label._pcmc_fit, add="+")
    upd()


WHEEL_ROWS = 3  # filas por cada "clic" de la ruedita (lo normal en Windows)


def bind_wheel(tree, extra_widgets=()):
    """Scroll suave con la ruedita: responde sobre las filas, el borde de la tabla y la barra.
    Acumula los movimientos pequeños de los touchpads para que no se pierdan."""
    acc = {"d": 0.0}

    def on_wheel(event):
        acc["d"] += event.delta / 120.0 * WHEEL_ROWS
        steps = int(acc["d"])
        if steps:
            acc["d"] -= steps
            tree.yview_scroll(-steps, "units")
        return "break"
    tree.bind("<MouseWheel>", on_wheel)  # reemplaza el scroll de 1 fila por clic de Tk
    for w in extra_widgets:
        # Borde de la tabla y barra: son widgets de customtkinter que dibujan sobre un canvas interno
        for target in (w, getattr(w, "_canvas", None)):
            if target is None:
                continue
            try:
                tk.Misc.bind(target, "<MouseWheel>", on_wheel, "+")
            except Exception:
                pass


def _faster_scrollable_frames():
    """CTkScrollableFrame en Windows baja solo 20 px por clic de la ruedita: lo subimos a ~60 px."""
    import sys
    cls = ctk.CTkScrollableFrame
    if getattr(cls, "_pcmc_fast", False) or not sys.platform.startswith("win"):
        return
    orig = cls._set_scroll_increments

    def patched(self):
        orig(self)
        self._parent_canvas.configure(xscrollincrement=3, yscrollincrement=3)
    cls._set_scroll_increments = patched
    cls._pcmc_fast = True


_faster_scrollable_frames()


def check_images(root, size=20):
    """Casillas dibujadas (marcada / desmarcada) para las tablas, nítidas y del tamaño pedido.
    Se dibujan 4 veces más grandes y se reducen con suavizado para que la marca quede limpia."""
    from PIL import Image, ImageDraw, ImageTk
    mode = ACTIVE["theme"]  # v1.0.32: casillas por tema (cada uno tiene sus colores)
    cache = getattr(root, "_pcmc_checks", None)
    if cache is None:
        cache = {}
        root._pcmc_checks = cache
    key = (mode, size)
    if key in cache:
        return cache[key]
    k = 4
    s = size * k
    r = 5 * k

    def rgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    # Marcada: cuadro del color de acento con una marca blanca gruesa
    on = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(on)
    d.rounded_rectangle([k, k, s - k, s - k], radius=r, fill=rgb(c(ACCENT)) + (255,))
    d.line([(s * 0.26, s * 0.52), (s * 0.43, s * 0.69), (s * 0.75, s * 0.33)], fill=(255, 255, 255, 255),
           width=int(2.6 * k), joint="curve")
    # Desmarcada: cuadro vacío con borde bien visible
    off = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(off)
    border = rgb(c(CHECK_BORDER))
    d.rounded_rectangle([k, k, s - k, s - k], radius=r, fill=rgb(c(CARD)) + (255,), outline=border + (255,),
                        width=int(1.8 * k))
    imgs = (ImageTk.PhotoImage(on.resize((size, size), Image.LANCZOS), master=root),
            ImageTk.PhotoImage(off.resize((size, size), Image.LANCZOS), master=root))
    cache[key] = imgs
    return imgs


class CheckTable:
    """Lista con una CASILLA por fila (primera columna). La casilla muestra la selección: clic en la casilla
    marca o desmarca esa fila; clic en la fila, Ctrl+clic y Mayús+clic siguen seleccionando como siempre y
    también actualizan las casillas. on_change() se llama cada vez que cambia la selección."""
    CHECK_X = 40  # px desde el borde izquierdo de la primera columna: zona de la casilla

    def __init__(self, parent, columns, headings, widths, anchors, title, on_change, stretch_col="__ninguna__"):
        self.frame, self.tree = make_tree(parent, columns, headings, widths, show="tree headings", anchors=anchors,
                                          stretch_col=stretch_col, style=LIST_STYLE)
        self.tree.heading("#0", text=title, anchor="w")
        self.img_on, self.img_off = check_images(parent, 18)
        self._on_change = on_change
        self.tree.bind("<Button-1>", self._click)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.refresh())

    def insert(self, iid, text, values, tags=()):
        self.tree.insert("", "end", iid=iid, text="  " + text, image=self.img_off, values=values, tags=tags)

    def selected(self):
        return list(self.tree.selection())

    def _click(self, e):
        if self.tree.identify_region(e.x, e.y) == "heading":
            return None
        row = self.tree.identify_row(e.y)
        if not row or self.tree.identify_column(e.x) != "#0" or e.x >= self.CHECK_X:
            return None  # clic normal en la fila: lo maneja Tk (seleccionar, Ctrl+clic, Mayús+clic)
        if row in self.tree.selection():
            self.tree.selection_remove(row)
        else:
            self.tree.selection_add(row)
        self.refresh()
        return "break"  # la casilla no cambia la selección de las demás filas

    def refresh(self):
        sel = set(self.tree.selection())
        for iid in self.tree.get_children():
            self.tree.item(iid, image=self.img_on if iid in sel else self.img_off)
        self._on_change()

    def select_all(self):
        kids = self.tree.get_children()
        if kids:
            self.tree.selection_set(*kids)
        self.refresh()

    def select_none(self):
        sel = self.tree.selection()
        if sel:
            self.tree.selection_remove(*sel)
        self.refresh()

    def clear(self):
        self.tree.delete(*self.tree.get_children())


class Loading(ctk.CTkFrame):
    """Indicador «Cargando…» con barra animada. Se muestra encima de una tabla mientras carga."""

    def __init__(self, parent, text):
        super().__init__(parent, fg_color=CARD2, bg_color=CARD, corner_radius=12)
        ctk.CTkLabel(self, text=text, font=font(14, "bold"), text_color=TEXT).pack(padx=30, pady=(18, 8))
        self.bar = ctk.CTkProgressBar(self, mode="indeterminate", width=260, progress_color=ACCENT, fg_color=BORDER)
        self.bar.pack(padx=30, pady=(0, 20))

    def show(self, over):
        self.place(in_=over, relx=0.5, rely=0.4, anchor="center")
        self.lift()
        self.bar.start()

    def hide(self):
        self.bar.stop()
        self.place_forget()


class Worker:
    """Ejecuta una función en segundo plano y entrega mensajes a la interfaz con seguridad."""

    def __init__(self, widget):
        self.widget = widget
        self.q = queue.Queue()
        self._polling = False
        self._running = 0
        self._lock = threading.Lock()

    def post(self, fn, *args):
        self.q.put((fn, args))

    def _poll(self):
        try:
            if not self.widget.winfo_exists():
                return
        except tk.TclError:
            return
        try:
            for _i in range(500):
                fn, args = self.q.get_nowait()
                try:
                    fn(*args)
                except Exception as e:  # noqa: BLE001
                    print("UI error:", e)
        except queue.Empty:
            pass
        with self._lock:
            busy = self._running > 0
        if busy or not self.q.empty():
            self.widget.after(50, self._poll)
        else:
            self._polling = False  # sin trabajo: deja de revisar hasta la próxima tarea

    def start(self, target, on_done=None, on_error=None):
        with self._lock:
            self._running += 1
        if not self._polling:
            self._polling = True
            self.widget.after(50, self._poll)

        def runner():
            try:
                r = target()
                if on_done:
                    self.post(on_done, r)
            except Exception as e:  # noqa: BLE001
                import traceback
                traceback.print_exc()
                if on_error:
                    self.post(on_error, e)
            finally:
                with self._lock:
                    self._running -= 1
        t = threading.Thread(target=runner, daemon=True)
        t.start()
        return t


def _dialog(parent, title):
    dlg = ctk.CTkToplevel(parent)
    dlg.title(title)
    dlg.configure(fg_color=BG)
    dlg.resizable(False, False)
    dlg.transient(parent.winfo_toplevel())
    return dlg


def _show_modal(dlg, parent, on_close):
    dlg.protocol("WM_DELETE_WINDOW", on_close)
    _center(dlg, parent)
    dlg.after(50, dlg.grab_set)
    dlg.after(60, dlg.focus_force)
    parent.wait_window(dlg)


def ask(parent, title, message, yes=None, no="", danger=False):
    """Pregunta Sí/No con el estilo del programa. Devuelve True/False."""
    yes = yes or _("Sí")
    if no == "":
        no = _("Cancelar")
    dlg = _dialog(parent, title)
    res = {"v": False}
    ctk.CTkLabel(dlg, text=title, font=font(17, "bold"), text_color=TEXT).pack(anchor="w", padx=24, pady=(20, 6))
    ctk.CTkLabel(dlg, text=message, font=font(13), text_color=MUTED, justify="left",
                 wraplength=460).pack(anchor="w", padx=24, pady=(0, 18))
    row = ctk.CTkFrame(dlg, fg_color="transparent")
    row.pack(fill="x", padx=24, pady=(0, 20))

    def done(v):
        res["v"] = v
        dlg.grab_release()
        dlg.destroy()
    if no:
        button(row, no, lambda: done(False), "ghost", width=120, height=36).pack(side="right", padx=(8, 0))
    button(row, yes, lambda: done(True), "danger" if danger else "primary", width=140, height=36).pack(side="right")
    _show_modal(dlg, parent, lambda: done(False))
    return res["v"]


def info(parent, title, message):
    ask(parent, title, message, yes=_("Aceptar"), no=None)


def choose(parent, title, message, options, extra=None):
    """Diálogo con varios botones. options = [(clave, texto, tipo)]; extra = (clave, texto) como enlace discreto.
    Devuelve la clave elegida (o 'cancel' si se cierra la ventana)."""
    dlg = _dialog(parent, title)
    res = {"v": "cancel"}
    ctk.CTkLabel(dlg, text=title, font=font(18, "bold"), text_color=TEXT).pack(anchor="w", padx=24, pady=(20, 6))
    ctk.CTkLabel(dlg, text=message, font=font(13), text_color=MUTED, justify="left",
                 wraplength=500).pack(anchor="w", padx=24, pady=(0, 18))
    row = ctk.CTkFrame(dlg, fg_color="transparent")
    row.pack(fill="x", padx=24, pady=(0, 8))

    def done(v):
        res["v"] = v
        dlg.grab_release()
        dlg.destroy()
    for key, text, kind in reversed(options):
        button(row, text, lambda k=key: done(k), kind, width=max(120, 9 * len(text)), height=40).pack(
            side="right", padx=(8, 0))
    if extra:
        ctk.CTkButton(dlg, text=extra[1], command=lambda: done(extra[0]), fg_color="transparent",
                      hover_color=CARD2, text_color=MUTED, font=font(12, "normal"), height=28).pack(
            anchor="w", padx=18, pady=(0, 14))
    else:
        ctk.CTkFrame(dlg, height=12, fg_color="transparent").pack()
    _show_modal(dlg, parent, lambda: done("cancel"))
    return res["v"]


def risk_text():
    return _("Entiendo los riesgos, limpiar sin punto de restauración")


def confirm_risk(parent):
    """Confirmación explícita para limpiar SIN punto de restauración."""
    dlg = _dialog(parent, _("Limpiar sin punto de restauración"))
    res = {"v": False}
    icon_label(dlg, _("Limpiar sin punto de restauración"), "warning", 22, "danger", font=font(18, "bold"),
               text_color=RED).pack(anchor="w", padx=24, pady=(20, 6))
    ctk.CTkLabel(dlg, text=_("Sin un punto de restauración, si algo sale mal después de la limpieza NO podrás "
                             "regresar la PC a como estaba con «Restaurar sistema».\n\nLa limpieza sigue las mismas "
                             "reglas de siempre: solo borra lo que viste en la lista y nunca toca tus archivos "
                             "personales."), font=font(13), text_color=MUTED, justify="left",
                 wraplength=500).pack(anchor="w", padx=24, pady=(0, 14))
    agree = ctk.BooleanVar(value=False)
    row = ctk.CTkFrame(dlg, fg_color="transparent")

    def done(v):
        res["v"] = v
        dlg.grab_release()
        dlg.destroy()
    go = button(row, risk_text(), lambda: done(True), "danger", width=420, height=40)

    def upd():
        go.configure(state="normal" if agree.get() else "disabled")
    ctk.CTkCheckBox(dlg, text=_("Sé que no habrá punto de restauración"), variable=agree, command=upd,
                    font=font(12, "bold"), text_color=TEXT, fg_color=RED, hover_color=RED).pack(
        anchor="w", padx=24, pady=(0, 14))
    row.pack(fill="x", padx=24, pady=(0, 20))
    button(row, _("Cancelar"), lambda: done(False), "ghost", width=120, height=40).pack(side="right", padx=(8, 0))
    go.pack(side="right")
    upd()
    _show_modal(dlg, parent, lambda: done(False))
    return res["v"]


def _center(win, parent):
    win.update_idletasks()
    top = parent.winfo_toplevel()
    x = top.winfo_rootx() + (top.winfo_width() - win.winfo_reqwidth()) // 2
    y = top.winfo_rooty() + (top.winfo_height() - win.winfo_reqheight()) // 3
    win.geometry(f"+{max(0, x)}+{max(0, y)}")


class PageHeader(ctk.CTkFrame):
    def __init__(self, parent, title, subtitle):
        super().__init__(parent, fg_color="transparent")
        ctk.CTkLabel(self, text=title, font=font(24, "bold"), text_color=TEXT).pack(anchor="w")
        sub = ctk.CTkLabel(self, text=subtitle, font=font(13), text_color=MUTED, justify="left", wraplength=900)
        sub.pack(anchor="w", pady=(2, 0))
        fit_wrap(sub, self, maxw=900)


ICON_COLOR = {"primary": "white", "green": "on_green", "danger": "white", "ghost": "text"}


def _borde_cristal():
    """v1.0.34: en el Glass líquido, los botones grises llevan un borde de luz para que se distingan de la
    tarjeta (sobre el vidrio, dos tintes oscuros parecidos se ven casi iguales)."""
    return {"border_width": 1, "border_color": LIQUID["rim_soft"]} if ACTIVE.get("liquid") else {}


def construir_por_trozos(widget, pasos, al_terminar=None, pausa_ms=1):
    """v1.0.49: arma una pantalla pesada por TROZOS. Cada paso es una función sin argumentos que crea una parte; entre
    un paso y el siguiente se le devuelve el control a Tk, así la ventana nunca se congela y la pantalla aparece al
    instante (el resto se va completando a la vista, en milisegundos). Si la pantalla se destruye a la mitad, se
    detiene sin errores. PCMC_SIN_TROZOS=1 arma todo de golpe (lo usan las pruebas que miran la pantalla ya completa)."""
    pasos = list(pasos)
    estado = {"i": 0}

    def uno():
        try:
            if not widget.winfo_exists():
                return
        except tk.TclError:
            return
        if estado["i"] < len(pasos):
            paso = pasos[estado["i"]]
            estado["i"] += 1
            try:
                paso()
            except tk.TclError:
                return
            except Exception as e:  # noqa: BLE001  una parte que falla no impide armar las demás
                print("UI error:", e)
            try:
                widget.after(pausa_ms, uno)
            except tk.TclError:
                pass
        elif al_terminar:
            al_terminar()

    if os.environ.get("PCMC_SIN_TROZOS"):
        for paso in pasos:
            try:
                paso()
            except tk.TclError:
                return
        if al_terminar:
            al_terminar()
        return
    widget.after(pausa_ms, uno)


def small_button(parent, text, command, width=80, height=24):
    return ctk.CTkButton(parent, text=text, width=width, height=height, font=font(11), fg_color=CARD2,
                         hover_color=BORDER, text_color=TEXT, command=command, **_borde_cristal())


def button(parent, text, command, kind="primary", width=150, height=38, big=False, icon=None):
    colors = {
        "primary": (ACCENT, ACCENT_HOVER, "#ffffff", PRIMARY_DISABLED),
        "green": (GREEN, GREEN_HOVER, ON_GREEN, GREEN_DISABLED),
        "danger": (RED, RED_HOVER, "#ffffff", DANGER_DISABLED),
        "ghost": (CARD2, BORDER, TEXT, MUTED),
    }[kind]
    return ctk.CTkButton(parent, text=text, command=command, fg_color=colors[0], hover_color=colors[1],
                         width=width, height=height, corner_radius=10, text_color=colors[2],
                         text_color_disabled=colors[3], font=font(16 if big else 13, "bold"),
                         image=icons.icon(icon, 22 if big else 18, ICON_COLOR[kind]) if icon else None,
                         compound="left", **(_borde_cristal() if kind == "ghost" else {}))


def icon_label(parent, text, icon, size=20, color="text", **kw):
    """Etiqueta con icono a la izquierda (mismo estilo de iconos en toda la app)."""
    return ctk.CTkLabel(parent, text=("  " + text) if (text and icon) else (text or ""),
                        image=icons.icon(icon, size, color) if icon else None,
                        compound="left", **kw)


def _mezclar(w, color_a, color_b, t):
    """Color entre color_a (t=0) y color_b (t=1), en #rrggbb. Acepta cualquier color que entienda Tk."""
    try:
        a = w.winfo_rgb(color_a)
        b = w.winfo_rgb(color_b)
    except tk.TclError:
        return color_b if t >= 0.5 else color_a
    t = min(max(t, 0.0), 1.0)
    return "#%02x%02x%02x" % tuple(int(round((x + (y - x) * t) / 257)) for x, y in zip(a, b))


def _ease_out(t):
    """Curva ease-out (cúbica): arranca rápido y frena al llegar."""
    t = min(max(t, 0.0), 1.0)
    return 1.0 - (1.0 - t) ** 3


class InterruptorAnimado(ctk.CTkSwitch):
    """v1.0.58: interruptor como el CTkSwitch (mismos parámetros, tamaño, colores del tema y texto al lado), pero al
    cambiar la bolita se DESLIZA de un extremo al otro y la pista se funde de gris a ACCENT (y al revés), con
    ease-out en ANIM_MS. Se dibuja sobre el lienzo (tk.Canvas) del propio CTkSwitch con su mismo motor de dibujo.

    La variable (BooleanVar) y el command se actualizan AL INSTANTE, como antes; solo lo visual se anima. Mientras
    anima se ignoran los clicks extra. También se cambia con Espacio o Enter cuando tiene el foco (Tab llega a él).
    Si la variable cambia desde el código (p. ej. on_vidrio la regresa), la bolita también se desliza hasta su
    sitio."""

    ANIM_MS = 200   # duración de la animación
    PASO_MS = 14    # un paso cada ~14 ms (≈70 cuadros por segundo)

    def __init__(self, master, text="", variable=None, command=None, font=None, text_color=None,
                 progress_color=None, switch_width=46, switch_height=24, **kw):
        # Antes del __init__ del CTkSwitch, que ya dibuja una vez
        self._pos = None        # posición visible de la bolita: 0 = apagado (izquierda), 1 = encendido (derecha)
        self._anim_id = None
        self._anim = None       # (posición de inicio, destino, momento de inicio) mientras anima
        if variable is not None and "onvalue" not in kw:  # BooleanVar: get() da True/False
            kw.setdefault("onvalue", True)
            kw.setdefault("offvalue", False)
        super().__init__(master, text=text, variable=variable, command=command, font=font, text_color=text_color,
                         progress_color=progress_color, switch_width=switch_width, switch_height=switch_height,
                         **kw)
        self._pos = 1.0 if self._check_state else 0.0
        self._draw()
        # Teclado: el lienzo del interruptor recibe el foco con Tab (y al hacer click) y responde a Espacio/Enter
        self._canvas.configure(takefocus=1)
        for seq in ("<space>", "<Return>", "<KP_Enter>"):
            self._canvas.bind(seq, self._tecla)
        self._canvas.bind("<Button-1>", self._click_foco, add=True)
        self._text_label.bind("<Button-1>", self._click_foco, add=True)

    # ------------------------------------------------------------ estado
    @property
    def animando(self):
        return self._anim_id is not None

    def _click_foco(self, _event=None):
        try:
            self._canvas.focus_set()
        except tk.TclError:
            pass

    def _tecla(self, _event=None):
        self.toggle()
        return "break"

    def toggle(self, event=None):
        if self._state == tk.DISABLED or self.animando:  # mientras anima, los clicks extra no cuentan
            return
        self._check_state = not self._check_state
        if self._variable is not None:
            self._variable_callback_blocked = True
            self._variable.set(self._onvalue if self._check_state else self._offvalue)
            self._variable_callback_blocked = False
        self._animar_hacia(1.0 if self._check_state else 0.0)
        if self._command is not None:
            self._command()

    def select(self, from_variable_callback=False):
        if self._state != tk.DISABLED or from_variable_callback:
            self._check_state = True
            if self._variable is not None and not from_variable_callback:
                self._variable_callback_blocked = True
                self._variable.set(self._onvalue)
                self._variable_callback_blocked = False
            self._animar_hacia(1.0)

    def deselect(self, from_variable_callback=False):
        if self._state != tk.DISABLED or from_variable_callback:
            self._check_state = False
            if self._variable is not None and not from_variable_callback:
                self._variable_callback_blocked = True
                self._variable.set(self._offvalue)
                self._variable_callback_blocked = False
            self._animar_hacia(0.0)

    # ------------------------------------------------------------ animación
    def _animar_hacia(self, destino):
        if self._pos is None:  # aún se está construyendo
            return
        self._cancelar()
        if abs(self._pos - destino) < 1e-6:
            self._draw()
            return
        try:
            if not self.winfo_viewable():  # no se ve (otra pestaña): directo al final, sin gastar cuadros
                self._pos = destino
                self._draw()
                return
        except tk.TclError:
            return
        self._anim = (self._pos, destino, time.perf_counter())
        self._anim_id = self.after(self.PASO_MS, self._paso)

    def _paso(self):
        self._anim_id = None
        if self._anim is None:
            return
        inicio, destino, t0 = self._anim
        t = (time.perf_counter() - t0) * 1000.0 / self.ANIM_MS
        if t >= 1.0:
            self._pos, self._anim = destino, None
        else:
            self._pos = inicio + (destino - inicio) * _ease_out(t)
        try:
            self._draw()
            if self._anim is not None:
                self._anim_id = self.after(self.PASO_MS, self._paso)
        except tk.TclError:
            self._anim = None

    def _cancelar(self):
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except (tk.TclError, ValueError):
                pass
        self._anim_id = None
        self._anim = None

    def terminar_animacion(self):
        """Lleva la bolita al final al instante (útil en pruebas o al rearmar la pantalla)."""
        self._cancelar()
        if self._pos is not None:
            self._pos = 1.0 if self._check_state else 0.0
            self._draw()

    def destroy(self):
        self._cancelar()
        super().destroy()

    # ------------------------------------------------------------ dibujo
    def _draw(self, no_color_updates=False):
        if self._pos is None:  # primer dibujo, desde el __init__ del CTkSwitch: como siempre
            return super()._draw(no_color_updates)
        ctk.CTkBaseClass._draw(self, no_color_updates)
        s = self._apply_widget_scaling
        self._draw_engine.draw_rounded_slider_with_border_and_button(
            s(self._switch_width), s(self._switch_height), s(self._corner_radius), s(self._border_width),
            s(self._button_length), s(self._corner_radius), self._pos, "w")
        modo = self._apply_appearance_mode
        fondo = modo(self._bg_color)
        self._bg_canvas.configure(bg=fondo)
        self._canvas.configure(bg=fondo)
        borde = fondo if self._border_color == "transparent" else modo(self._border_color)
        self._canvas.itemconfig("border_parts", fill=borde, outline=borde)
        gris = modo(self._fg_color)
        acento = gris if self._progress_color == "transparent" else modo(self._progress_color)
        pista = _mezclar(self._canvas, gris, acento, self._pos)  # el color se funde junto con el deslizamiento
        self._canvas.itemconfig("inner_parts", fill=pista, outline=pista)
        self._canvas.itemconfig("progress_parts", fill=pista, outline=pista)
        bolita = modo(self._button_hover_color if self._hover_state else self._button_color)
        self._canvas.itemconfig("slider_parts", fill=bolita, outline=bolita)
        self._text_label.configure(fg=modo(self._text_color_disabled if self._state == tk.DISABLED
                                            else self._text_color), bg=fondo)

    @property
    def posicion(self):
        """Dónde está la bolita ahora (0 = izquierda/apagado, 1 = derecha/encendido)."""
        return self._pos


def tk_text_safe(s: str) -> str:
    # Tk no muestra algunos caracteres fuera del plano básico
    return "".join(ch if ord(ch) < 0x10000 else "?" for ch in str(s))


__all__ = ["tk", "ttk", "ctk"]
