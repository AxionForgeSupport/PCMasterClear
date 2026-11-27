"""Ventana principal de PC Master Clear."""
import sys

import customtkinter as ctk

from .ui_clean import CleanPage
from .ui_common import ACCENT, BG, BORDER, CARD2, MUTED, SIDEBAR, TEXT, YELLOW, button, font, setup_styles
from .ui_manual import ManualPage
from .ui_pages import AppsPage, DiskPage, DupPage, HistoryPage, RestorePage, StartupPage
from .util import APP_NAME, APP_VERSION, is_admin, relaunch_as_admin, resource_path

PAGES = [
    ("clean", "🧹  Limpieza", CleanPage),
    ("disk", "💽  Disco", DiskPage),
    ("dup", "📑  Duplicados", DupPage),
    ("startup", "🚀  Inicio", StartupPage),
    ("apps", "📦  Apps", AppsPage),
    ("restore", "🛟  Restauración", RestorePage),
    ("history", "🕘  Historial", HistoryPage),
    ("manual", "📖  Manual de usuario", ManualPage),
]


def _set_icon(win):
    try:
        win.iconbitmap(resource_path("assets/icon.ico"))
    except Exception:
        pass


class App(ctk.CTk):
    def __init__(self, admin: bool):
        super().__init__()
        self.admin = admin
        self.title(f"{APP_NAME} {APP_VERSION}" + ("" if admin else "  (sin permisos de administrador)"))
        self.geometry("1280x800")
        self.minsize(1100, 680)
        self.configure(fg_color=BG)
        setup_styles(self)
        _set_icon(self)
        self.after(300, lambda: _set_icon(self))

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        side = ctk.CTkFrame(self, fg_color=SIDEBAR, corner_radius=0, width=220)
        side.grid(row=0, column=0, sticky="ns")
        side.grid_propagate(False)
        ctk.CTkLabel(side, text="✨", font=font(34)).pack(pady=(22, 0))
        ctk.CTkLabel(side, text="PC Master Clear", font=font(19, "bold"), text_color=TEXT).pack()
        ctk.CTkLabel(side, text=f"versión {APP_VERSION}", font=font(11), text_color=MUTED).pack(pady=(0, 18))
        self.nav = {}
        for key, label, _ in PAGES:
            b = ctk.CTkButton(side, text=label, anchor="w", height=42, corner_radius=10, font=font(14),
                              fg_color="transparent", hover_color=CARD2, text_color=TEXT,
                              command=lambda k=key: self.show(k))
            b.pack(fill="x", padx=12, pady=3)
            self.nav[key] = b
        foot = ctk.CTkLabel(side, text="100% local · sin internet\nsin anuncios · sin telemetría",
                            font=font(11), text_color=MUTED, justify="center")
        foot.pack(side="bottom", pady=16)
        if not admin:
            ctk.CTkLabel(side, text="⚠ Sin administrador:\nsolo puedes ver, no limpiar", font=font(11, "bold"),
                         text_color=YELLOW, justify="center").pack(side="bottom", pady=4)

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=22, pady=18)
        self.pages = {}
        self.current = None
        self.show("clean")

    def page(self, key):
        if key not in self.pages:
            cls = next(c for k, _, c in PAGES if k == key)
            self.pages[key] = cls(self.content, self)
        return self.pages[key]

    def show(self, key):
        if self.current:
            self.pages[self.current].pack_forget()
        p = self.page(key)
        p.pack(fill="both", expand=True)
        self.current = key
        for k, b in self.nav.items():
            b.configure(fg_color=ACCENT if k == key else "transparent")
        if hasattr(p, "on_show"):
            p.on_show()

    def refresh_history(self):
        if "history" in self.pages:
            self.pages["history"].refresh()


def admin_gate() -> bool | None:
    """Explica por qué se piden permisos y lanza el aviso de Windows (UAC).
    Devuelve True si seguir como admin, False para modo solo-ver, None para salir."""
    res = {"v": None}
    w = ctk.CTk()
    w.title(APP_NAME)
    w.configure(fg_color=BG)
    w.resizable(False, False)
    _set_icon(w)
    w.after(300, lambda: _set_icon(w))
    ctk.CTkLabel(w, text="✨ PC Master Clear", font=font(22, "bold"), text_color=TEXT).pack(anchor="w", padx=26, pady=(22, 4))
    ctk.CTkLabel(w, text="Se necesitan permisos de administrador", font=font(15, "bold"), text_color=ACCENT).pack(
        anchor="w", padx=26)
    ctk.CTkLabel(w, text=(
        "Varias limpiezas tocan carpetas de Windows (temporales del sistema, restos de Windows Update, "
        "registros, Prefetch) y antes de limpiar se crea un punto de restauración. Para todo eso Windows "
        "pide permiso de administrador.\n\n"
        "Al presionar «Continuar», Windows te mostrará un aviso: elige «Sí».\n"
        "Nada se borra sin que tú veas la lista y presiones «Limpiar»."),
        font=font(13), text_color=MUTED, justify="left", wraplength=480).pack(anchor="w", padx=26, pady=(8, 18))
    row = ctk.CTkFrame(w, fg_color="transparent")
    row.pack(fill="x", padx=26, pady=(0, 10))
    msg = ctk.CTkLabel(w, text="", font=font(12), text_color=YELLOW, wraplength=480, justify="left")
    msg.pack(anchor="w", padx=26, pady=(0, 16))

    def go():
        if relaunch_as_admin():
            res["v"] = None  # el programa se abre de nuevo como administrador
            w.destroy()
        else:
            msg.configure(text="No se dieron los permisos. Puedes intentarlo otra vez o abrir el programa solo para "
                               "ver (sin limpiar).")

    def view_only():
        res["v"] = False
        w.destroy()
    button(row, "Continuar", go, "primary", width=150, height=40).pack(side="right")
    ctk.CTkButton(row, text="Abrir solo para ver", command=view_only, fg_color="transparent", hover_color=BORDER,
                  text_color=MUTED, font=font(12), width=150, height=40).pack(side="right", padx=8)
    w.update_idletasks()
    x = (w.winfo_screenwidth() - w.winfo_reqwidth()) // 2
    y = (w.winfo_screenheight() - w.winfo_reqheight()) // 3
    w.geometry(f"+{x}+{y}")
    w.mainloop()
    return res["v"]


def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PCMasterClear.App.1")
    except Exception:
        pass
    admin = is_admin()
    if not admin:
        r = admin_gate()
        if r is None:
            sys.exit(0)
    App(admin).mainloop()
