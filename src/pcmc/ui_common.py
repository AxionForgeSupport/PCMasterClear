"""Piezas comunes de la interfaz: colores, tablas oscuras, tareas en segundo plano."""
import queue
import threading
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

BG = "#121318"
SIDEBAR = "#181a21"
CARD = "#1e2029"
CARD2 = "#252834"
BORDER = "#2e3140"
TEXT = "#e8e9f0"
MUTED = "#9a9db0"
ACCENT = "#7c5cff"
ACCENT_HOVER = "#6a4ae6"
GREEN = "#2fd39b"
GREEN_HOVER = "#25b483"
RED = "#ff5c72"
RED_HOVER = "#e04a5f"
YELLOW = "#ffc857"

FONT = "Segoe UI"


def font(size=13, weight="normal"):
    return ctk.CTkFont(family=FONT, size=size, weight=weight)


def setup_styles(root):
    st = ttk.Style(root)
    st.theme_use("clam")
    st.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                 rowheight=28, borderwidth=0, font=(FONT, 10))
    st.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "#ffffff")])
    st.configure("Treeview.Heading", background=CARD2, foreground=MUTED, relief="flat",
                 font=(FONT, 10, "bold"), padding=(6, 6))
    st.map("Treeview.Heading", background=[("active", BORDER)])
    st.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    st.configure("Vertical.TScrollbar", background=CARD2, troughcolor=CARD, bordercolor=CARD,
                 arrowcolor=MUTED, lightcolor=CARD2, darkcolor=CARD2)


def make_tree(parent, columns, headings, widths, show="headings", anchors=None, stretch_col=None):
    """Crea una tabla oscura con barra de desplazamiento. Devuelve (frame, tree)."""
    frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=10)
    tree = ttk.Treeview(frame, columns=columns, show=show, selectmode="extended")
    for i, c in enumerate(columns):
        tree.heading(c, text=headings[i])
        tree.column(c, width=widths[i], anchor=(anchors[i] if anchors else "w"),
                    stretch=(c == stretch_col) if stretch_col else True)
    if show != "headings":
        tree.column("#0", width=widths[-1] if len(widths) > len(columns) else 320, stretch=True)
    sb = ctk.CTkScrollbar(frame, orientation="vertical", command=tree.yview, button_color=BORDER)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
    sb.pack(side="right", fill="y", padx=(0, 4), pady=8)
    return frame, tree


class Worker:
    """Ejecuta una función en segundo plano y entrega mensajes a la interfaz con seguridad."""

    def __init__(self, widget):
        self.widget = widget
        self.q = queue.Queue()
        self._polling = False

    def post(self, fn, *args):
        self.q.put((fn, args))

    def _poll(self):
        try:
            for _ in range(500):
                fn, args = self.q.get_nowait()
                try:
                    fn(*args)
                except Exception as e:  # noqa: BLE001
                    print("UI error:", e)
        except queue.Empty:
            pass
        self.widget.after(60, self._poll)

    def start(self, target, on_done=None, on_error=None):
        if not self._polling:
            self._polling = True
            self.widget.after(60, self._poll)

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
        t = threading.Thread(target=runner, daemon=True)
        t.start()
        return t


def ask(parent, title, message, yes="Sí", no="Cancelar", danger=False):
    """Pregunta Sí/No con el estilo del programa. Devuelve True/False."""
    dlg = ctk.CTkToplevel(parent)
    dlg.title(title)
    dlg.configure(fg_color=BG)
    dlg.resizable(False, False)
    dlg.transient(parent.winfo_toplevel())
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
        ctk.CTkButton(row, text=no, fg_color=CARD2, hover_color=BORDER, width=120, height=36,
                      font=font(13), command=lambda: done(False)).pack(side="right", padx=(8, 0))
    ctk.CTkButton(row, text=yes, fg_color=RED if danger else ACCENT, hover_color=RED_HOVER if danger else ACCENT_HOVER,
                  width=140, height=36, font=font(13, "bold"), command=lambda: done(True)).pack(side="right")
    dlg.protocol("WM_DELETE_WINDOW", lambda: done(False))
    _center(dlg, parent)
    dlg.after(50, dlg.grab_set)
    dlg.after(60, dlg.focus_force)
    parent.wait_window(dlg)
    return res["v"]


def info(parent, title, message):
    ask(parent, title, message, yes="Aceptar", no=None)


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
        ctk.CTkLabel(self, text=subtitle, font=font(13), text_color=MUTED, justify="left",
                     wraplength=900).pack(anchor="w", pady=(2, 0))


def button(parent, text, command, kind="primary", width=150, height=38, big=False):
    colors = {
        "primary": (ACCENT, ACCENT_HOVER),
        "green": (GREEN, GREEN_HOVER),
        "danger": (RED, RED_HOVER),
        "ghost": (CARD2, BORDER),
    }[kind]
    return ctk.CTkButton(parent, text=text, command=command, fg_color=colors[0], hover_color=colors[1],
                         width=width, height=height, corner_radius=10,
                         text_color="#0d0e12" if kind == "green" else "#ffffff",
                         font=font(16 if big else 13, "bold"))


def tk_text_safe(s: str) -> str:
    # Tk no muestra algunos caracteres fuera del plano básico
    return "".join(ch if ord(ch) < 0x10000 else "?" for ch in str(s))


__all__ = ["tk", "ttk", "ctk"]
