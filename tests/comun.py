"""Utilidades para las pruebas de interfaz de PC Master Clear (no borran nada real).

v1.0.30: importar este módulo no hace nada (no crea carpetas ni cambia variables de entorno). Las carpetas de
prueba se crean cuando una prueba las pide (carpeta_sandbox / captura).
"""
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
SANDBOX = os.path.join(AQUI, "_sandbox")
CAPTURAS = os.path.join(AQUI, "_capturas")
_SRC = os.path.join(os.path.dirname(AQUI), "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)


def carpeta_sandbox(*partes):
    """Carpeta dentro de tests/_sandbox (se crea si no existe)."""
    p = os.path.join(SANDBOX, *partes)
    os.makedirs(p, exist_ok=True)
    return p


def captura(app, nombre, win=None):
    from PIL import ImageGrab
    win = win or app
    app.update()
    os.makedirs(CAPTURAS, exist_ok=True)
    x, y = win.winfo_rootx(), win.winfo_rooty()
    ImageGrab.grab((x, y, x + win.winfo_width(), y + win.winfo_height()), all_screens=True).save(
        os.path.join(CAPTURAS, nombre + ".png"))


def ventanas(app):
    import customtkinter as ctk
    found = []

    def walk(w):
        for ch in w.winfo_children():
            if isinstance(ch, ctk.CTkToplevel) and ch.winfo_exists():
                found.append(ch)
            walk(ch)
    walk(app)
    return found


def presionar(win, texto):
    import customtkinter as ctk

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


def cuando(app, cond, luego, timeout=120, etiqueta="", al_vencer=None):
    """Espera (sin bloquear la ventana) a que cond() devuelva algo y llama luego(resultado).
    Si pasa `timeout`, anota el fallo con al_vencer(etiqueta) (si se da) y cierra la ventana."""
    t0 = time.time()

    def chk():
        r = cond()
        if r:
            luego(r)
        elif time.time() - t0 > timeout:
            print("  TIMEOUT esperando", etiqueta, flush=True)
            if al_vencer:
                al_vencer(etiqueta)
            app.destroy()
        else:
            app.after(300, chk)
    app.after(300, chk)
