"""Piezas comunes de la interfaz: colores (modo claro y oscuro), tablas, tareas en segundo plano."""
import queue
import threading
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from . import icons
from .i18n import _

# Cada color es (modo claro, modo oscuro). customtkinter elige solo según el tema activo.
BG = ("#f3f4f8", "#121318")
SIDEBAR = ("#e8eaf1", "#181a21")
CARD = ("#ffffff", "#1e2029")
CARD2 = ("#e6e8f0", "#252834")
BORDER = ("#d3d6e2", "#2e3140")
TEXT = ("#1b1d26", "#e8e9f0")
MUTED = ("#5b6075", "#9a9db0")
ACCENT = ("#6246ea", "#7c5cff")
ACCENT_HOVER = ("#5135d6", "#6a4ae6")
GREEN = ("#0f9f6e", "#2fd39b")
GREEN_HOVER = ("#0c875d", "#25b483")
RED = ("#d93650", "#ff5c72")
RED_HOVER = ("#bd2a43", "#e04a5f")
YELLOW = ("#a86b00", "#ffc857")
LOG_BG = ("#f7f8fb", "#15161c")
LOG_TEXT = ("#2b2f3d", "#c9cbd8")
WARN_BG = ("#fde8eb", "#2a1d22")
WARN_TEXT = ("#a0233a", "#ffb3bd")
SAFE_BG = ("#e4f6ee", "#1f2a26")
# Pestañas y selectores: el morado de la app en versión suave (menos saturado, más calmado).
# Claro: lavanda pálida con texto oscuro. Oscuro: morado apagado con texto claro.
TAB_SELECTED = ("#d3c8f6", "#4b4278")
TAB_SELECTED_HOVER = ("#c8bcf1", "#564c88")

FONT = "Segoe UI"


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


# Línea divisoria entre filas (listas de Apps y Apps de Windows). Colores por tema:
# oscuro: gris azulado apenas más claro que el fondo; claro: gris suave apenas más oscuro.
ROW_LINE = ("#e4e6ee", "#2f3342")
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
    mode = "dark" if ctk.get_appearance_mode() == "Dark" else "light"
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


# ------------------------------------------------------------ redimensionado ligero (v1.0.27)
# Al arrastrar el borde de la ventana Tk manda un <Configure> por cada píxel, a cada widget que cambia.
# Antes cada uno recalculaba textos, barras y columnas en el acto (decenas de veces por movimiento).
# Ahora los eventos se agrupan: el trabajo corre como mucho una vez cada RESIZE_MS, con el tamaño de ese momento.
RESIZE_MS = 40
_pendientes = set()  # agrupadores con trabajo programado (flush_resize los ejecuta ya)


class Coalescer:
    """Manejador de <Configure> que agrupa los eventos: el primero programa `func` dentro de `delay` ms y los
    que llegan mientras tanto no hacen nada. `func` lee el tamaño cuando corre, así siempre usa el último."""

    def __init__(self, widget, func, delay=RESIZE_MS):
        self.widget, self.func, self.delay = widget, func, delay
        self._job = None
        self.runs = 0  # veces que corrió func (lo usan las pruebas)

    def __call__(self, _e=None):
        if self._job is not None:
            return
        try:
            # Se programa en la raíz: si el widget se destruye antes, la tarea no apunta a un comando borrado
            self._job = self.widget._root().after(self.delay, self._run)
        except (tk.TclError, RuntimeError):
            return
        _pendientes.add(self)

    def _run(self):
        self._job = None
        _pendientes.discard(self)
        try:
            if self.widget.winfo_exists():
                self.runs += 1
                self.func()
        except tk.TclError:
            pass  # el widget ya no existe

    def flush(self):
        """Ejecuta ya el trabajo pendiente (si hay)."""
        if self._job is None:
            return
        try:
            self.widget._root().after_cancel(self._job)
        except (tk.TclError, RuntimeError):
            pass
        self._run()


def flush_resize(rounds=5):
    """Ejecuta ahora todo el trabajo de redimensionado pendiente (lo usan las pruebas)."""
    for _ in range(rounds):
        if not _pendientes:
            return
        for co in list(_pendientes):
            co.flush()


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
        self._relayout = Coalescer(self, self._layout)  # v1.0.27: un acomodo por grupo de eventos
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
                w.place(x=x + padx, y=(h - w.winfo_reqheight()) // 2)
                x += padx * 2 + rw
            x = avail
            for w, _side, padx, rw, ch in rights:
                x -= padx + rw
                w.place(x=x, y=(h - w.winfo_reqheight()) // 2)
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
                    w.place(x=x + padx, y=y + (rh - w.winfo_reqheight()) // 2)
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
    # v1.0.27: al arrastrar el borde se recalcula como mucho una vez cada RESIZE_MS (no en cada píxel)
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
    mode = "dark" if ctk.get_appearance_mode() == "Dark" else "light"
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
    border = rgb("#8b90a8" if mode == "dark" else "#8a90a6")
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


def small_button(parent, text, command, width=80, height=24):
    return ctk.CTkButton(parent, text=text, width=width, height=height, font=font(11), fg_color=CARD2,
                         hover_color=BORDER, text_color=TEXT, command=command)


def button(parent, text, command, kind="primary", width=150, height=38, big=False, icon=None):
    colors = {
        "primary": (ACCENT, ACCENT_HOVER, "#ffffff", ("#ddd6ff", "#3b2f7a")),
        "green": (GREEN, GREEN_HOVER, ("#ffffff", "#0d0e12"), ("#c9f0e1", "#1d6b52")),
        "danger": (RED, RED_HOVER, "#ffffff", ("#fbd3da", "#7a2c38")),
        "ghost": (CARD2, BORDER, TEXT, MUTED),
    }[kind]
    return ctk.CTkButton(parent, text=text, command=command, fg_color=colors[0], hover_color=colors[1],
                         width=width, height=height, corner_radius=10, text_color=colors[2],
                         text_color_disabled=colors[3], font=font(16 if big else 13, "bold"),
                         image=icons.icon(icon, 22 if big else 18, ICON_COLOR[kind]) if icon else None,
                         compound="left")


def icon_label(parent, text, icon, size=20, color="text", **kw):
    """Etiqueta con icono a la izquierda (mismo estilo de iconos en toda la app)."""
    return ctk.CTkLabel(parent, text=("  " + text) if (text and icon) else (text or ""),
                        image=icons.icon(icon, size, color) if icon else None,
                        compound="left", **kw)


def tk_text_safe(s: str) -> str:
    # Tk no muestra algunos caracteres fuera del plano básico
    return "".join(ch if ord(ch) < 0x10000 else "?" for ch in str(s))


__all__ = ["tk", "ttk", "ctk"]
