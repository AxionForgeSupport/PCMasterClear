"""Utilidades para las pruebas de interfaz de PC Master Clear (no borran nada real)."""
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
SANDBOX = os.path.join(AQUI, "_sandbox")
CAPTURAS = os.path.join(AQUI, "_capturas")
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
os.makedirs(SANDBOX, exist_ok=True)
os.makedirs(CAPTURAS, exist_ok=True)
os.environ["PCMC_NO_UPDATE_CHECK"] = "1"  # v1.0.25: las pruebas no consultan GitHub

import customtkinter as ctk  # noqa: E402
from PIL import ImageGrab  # noqa: E402


def captura(app, nombre, win=None):
    win = win or app
    app.update()
    x, y = win.winfo_rootx(), win.winfo_rooty()
    ImageGrab.grab((x, y, x + win.winfo_width(), y + win.winfo_height()), all_screens=True).save(
        os.path.join(CAPTURAS, nombre + ".png"))


def ventanas(app):
    found = []

    def walk(w):
        for ch in w.winfo_children():
            if isinstance(ch, ctk.CTkToplevel) and ch.winfo_exists():
                found.append(ch)
            walk(ch)
    walk(app)
    return found


def presionar(win, texto):
    def walk(w):
        for ch in w.winfo_children():
            if isinstance(ch, ctk.CTkButton) and texto in str(ch.cget("text")):
                return ch
            r = walk(ch)
            if r:
                return r
    b = walk(win)
    if not b:
        raise RuntimeError(f"no encontré el botón {texto!r}")
    b.invoke()


def cuando(app, cond, luego, timeout=120, etiqueta=""):
    t0 = time.time()

    def chk():
        r = cond()
        if r:
            luego(r)
        elif time.time() - t0 > timeout:
            print("  TIMEOUT esperando", etiqueta, flush=True)
            app.destroy()
        else:
            app.after(300, chk)
    app.after(300, chk)
