"""Ventana real para las pruebas (v1.0.30). Importar este módulo no hace nada: no crea ventanas ni cambia nada.

- hay_pantalla(): True si Tk puede abrir una ventana (en Windows casi siempre; por SSH o en Linux sin DISPLAY, no).
- nueva_app(admin): crea la ventana principal. Sin pantalla lanza unittest.SkipTest("sin pantalla ..."), así la
  prueba se reporta como saltada y no como error.

Por qué se vacía la caché de iconos: customtkinter guarda cada icono como imagen de Tk ligada a la raíz donde se
dibujó por primera vez. Si una prueba anterior ya cerró su ventana, la siguiente que crea otra raíz recibiría
imágenes de una raíz destruida («image "pyimage3" doesn't exist»). El programa nunca crea dos ventanas
principales en el mismo proceso: esto solo pasa en las pruebas, al correr toda la suite junta.
"""
import os
import tkinter as tk
import unittest
from unittest import mock

# v1.0.45: la animación de entrada del menú del tema Claro queda apagada en las pruebas (su prueba la enciende)
os.environ.setdefault("PCMC_SIN_ENTRADA", "1")
# v1.0.48: la lectura real del HDR de esta PC queda apagada en las pruebas (las de HDR simulan el estado)
os.environ.setdefault("PCMC_NO_HDR", "1")
# v1.0.59: la comprobación automática de que el vidrio con HDR se ve (captura de pantalla real) queda apagada en las
# pruebas; test_glass_hdr.py la llama a mano con medidas simuladas
os.environ.setdefault("PCMC_NO_VERIFICAR_VIDRIO", "1")
# v1.0.49: las pantallas pesadas (Manual, Configuración) se arman completas de golpe en las pruebas que las miran;
# las pruebas de fluidez (test_fluidez.py) encienden el armado por trozos
os.environ.setdefault("PCMC_SIN_TROZOS", "1")

_PANTALLA = {}
SIN_PANTALLA = "sin pantalla: hace falta un escritorio (en Linux, DISPLAY con Xvfb)"


def hay_pantalla():
    if "ok" not in _PANTALLA:
        try:
            r = tk.Tk()
            r.withdraw()
            r.destroy()
            _PANTALLA["ok"] = True
        except tk.TclError:
            _PANTALLA["ok"] = False
    return _PANTALLA["ok"]


def saltar_sin_pantalla():
    if not hay_pantalla():
        raise unittest.SkipTest(SIN_PANTALLA)


def preparar_raiz():
    """Antes de crear una raíz de Tk nueva (ventana principal o aviso de permisos): iconos sin raíz vieja."""
    from pcmc import icons
    icons._cache.clear()


def nueva_app(admin=False, geometry=None, lang="es", theme="dark"):
    """Ventana principal lista para probar. Nunca consulta GitHub. Sin pantalla: unittest.SkipTest."""
    saltar_sin_pantalla()
    from pcmc import app as appmod
    from pcmc import i18n
    i18n.LANG, i18n.THEME = lang, theme
    appmod.apply_appearance()
    preparar_raiz()
    try:
        # Solo mientras se crea: la revisión de actualizaciones se programa en __init__
        # v1.0.44: el vigilante (hilo, capturas de pantalla, ventana.log) queda apagado en las pruebas, salvo las suyas
        with mock.patch.dict(os.environ, {"PCMC_NO_UPDATE_CHECK": "1", "PCMC_NO_VIGILANTE": "1"}):
            app = appmod.App(admin=admin)
    except tk.TclError:
        _PANTALLA.pop("ok", None)
        if not hay_pantalla():
            raise unittest.SkipTest(SIN_PANTALLA)
        raise  # hay pantalla: es un error de verdad, no se esconde
    if geometry:
        app.geometry(geometry)
    app.update()
    return app


def cerrar(app):
    try:
        if app is not None and app.winfo_exists():
            app.destroy()
    except tk.TclError:
        pass
