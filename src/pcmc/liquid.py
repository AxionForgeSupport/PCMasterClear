"""Efecto «Liquid Glass» del tema Glass (v1.0.33): el desenfoque acrílico real de Windows detrás de la ventana.

Cómo funciona:
- v1.0.34: SetWindowCompositionAttribute con el acento acrílico (y un tinte azul noche). En la 1.0.33 se usaba el
  fondo de sistema de Windows 11 (DWMWA_SYSTEMBACKDROP_TYPE), pero Windows lo vuelve gris sólido cuando la
  ventana no tiene el foco.
  Es la versión oscura porque el Glass líquido usa el modo oscuro de customtkinter (que también pone oscura la
  barra de título de Windows).
- Windows más viejos: SetWindowCompositionAttribute con el acento «desenfoque detrás».
- Donde la ventana pinta negro puro (#000000) se ve el fondo desenfocado. Por eso, con el efecto activo, el fondo
  de la ventana principal es negro y los paneles son tintes oscuros (la ventana NO usa -alpha: el texto y los
  botones no se transparentan).

Límite importante (es de Windows, no se puede evitar con customtkinter): sobre ese vidrio, Windows SUMA cada color
al fondo desenfocado. Un color claro se ve sólido; un color oscuro casi desaparece. Por eso el Glass líquido es un
vidrio oscuro translúcido con texto claro: el texto oscuro del Glass plano no se leería. Tampoco se puede pintar
una sombra más oscura que el fondo.

Si Windows no lo permite o la llamada falla, activar() devuelve False y la app usa el Glass plano de la 1.0.32.
Nunca lanza errores. PCMC_NO_LIQUID=1 lo apaga (lo usan las pruebas).
"""
import os
import sys

ESTADO = {"fallo": False, "hwnd": None, "modo": None}
# v1.0.48: con el HDR encendido en el monitor donde está la ventana, el desenfoque deja la ventana VACÍA: mientras
# eso pase (lo pone App._revisar_hdr, leyendo el estado real con hdr.py) el Glass usa el vidrio plano. No toca el
# interruptor manual de Configuración (i18n.VIDRIO): el automático solo APAGA, nunca enciende lo que el usuario apagó.
HDR = {"activo": False, "monitor": None}

DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_SYSTEMBACKDROP_TYPE = 38
DWMSBT_NONE, DWMSBT_TRANSIENTWINDOW = 1, 3  # 3 = acrílico
WCA_ACCENT_POLICY = 19
ACCENT_DISABLED, ACCENT_ENABLE_BLURBEHIND, ACCENT_ENABLE_ACRYLICBLURBEHIND = 0, 3, 4
# Tinte del acrílico (formato AABBGGRR): azul noche con 50 % de opacidad. Oscurece lo que hay detrás para que el
# texto blanco se lea aunque detrás haya algo muy claro, y deja ver el desenfoque.
TINTE = 0x801C1410


def _build():
    try:
        return sys.getwindowsversion().build
    except AttributeError:
        return 0


def disponible():
    """True si se puede intentar el efecto (Windows 10 1809 o más nuevo, sin un fallo anterior)."""
    if os.environ.get("PCMC_NO_LIQUID"):
        return False
    from . import i18n
    if not i18n.VIDRIO:  # v1.0.42: apagado en Configuración
        return False
    if HDR["activo"]:  # v1.0.48: HDR encendido en el monitor de la ventana: vidrio plano
        return False
    return sys.platform == "win32" and not ESTADO["fallo"] and _build() >= 17763


def _hwnd(win):
    import ctypes
    win.update_idletasks()
    hid = win.winfo_id()
    parent = ctypes.windll.user32.GetParent(hid)
    return parent or hid


def _margins(l, r, t, b):
    import ctypes

    class MARGINS(ctypes.Structure):
        _fields_ = [("l", ctypes.c_int), ("r", ctypes.c_int), ("t", ctypes.c_int), ("b", ctypes.c_int)]
    return MARGINS(l, r, t, b)


def _dwm_attr(hwnd, attr, value):
    import ctypes
    v = ctypes.c_int(value)
    return ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(v), ctypes.sizeof(v))


def _accent(hwnd, state, color=0):
    import ctypes

    class ACCENT(ctypes.Structure):
        _fields_ = [("AccentState", ctypes.c_int), ("AccentFlags", ctypes.c_int), ("GradientColor", ctypes.c_uint),
                    ("AnimationId", ctypes.c_int)]

    class WCAD(ctypes.Structure):
        _fields_ = [("Attribute", ctypes.c_int), ("Data", ctypes.c_void_p), ("SizeOfData", ctypes.c_size_t)]
    acc = ACCENT(state, 2, color, 0)
    data = WCAD(WCA_ACCENT_POLICY, ctypes.cast(ctypes.pointer(acc), ctypes.c_void_p), ctypes.sizeof(acc))
    return ctypes.windll.user32.SetWindowCompositionAttribute(hwnd, ctypes.byref(data))


def activar(win):
    """Pone el fondo acrílico real detrás de la ventana. True si quedó puesto; False (sin errores) si no."""
    if not disponible():
        return False
    try:
        import ctypes
        hwnd = _hwnd(win)
        # v1.0.34: acento acrílico (SetWindowCompositionAttribute) en todas las versiones. El fondo de sistema de
        # Windows 11 (DWMWA_SYSTEMBACKDROP_TYPE, el de la 1.0.33) se vuelve gris sólido cuando la ventana no
        # tiene el foco; este acento mantiene el vidrio también con la ventana inactiva (probado en esta PC).
        ok = bool(_accent(hwnd, ACCENT_ENABLE_ACRYLICBLURBEHIND, TINTE))
        modo = "acrilico"
        if not ok:  # versiones que no tienen el acrílico: desenfoque simple
            ok = bool(_accent(hwnd, ACCENT_ENABLE_BLURBEHIND))
            modo = "desenfoque"
        if not ok:
            desactivar(win, hwnd)
            ESTADO["fallo"] = True
            return False
        ESTADO["hwnd"], ESTADO["modo"] = hwnd, modo
        redibujar(hwnd)
        return True
    except Exception:  # noqa: BLE001  el efecto es un extra: nunca debe impedir que la app abra
        ESTADO["fallo"] = True
        return False


def redibujar(hwnd=None):
    """v1.0.41: pide a Windows que vuelva a dibujar la ventana entera (marco e hijos) ya mismo. Al poner o quitar
    el vidrio con la ventana ya abierta, Windows podía quedarse con la ventana sin dibujar (solo se veía el fondo
    desenfocado). Nunca lanza errores."""
    try:
        import ctypes
        hwnd = hwnd or ESTADO["hwnd"]
        if hwnd:
            # RDW_INVALIDATE | RDW_ERASE | RDW_ALLCHILDREN | RDW_UPDATENOW | RDW_FRAME
            ctypes.windll.user32.RedrawWindow(hwnd, None, None, 0x1 | 0x4 | 0x80 | 0x100 | 0x400)
    except Exception:  # noqa: BLE001
        pass


def reaplicar(win):
    """v1.0.43: vuelve a poner el vidrio y redibuja (por si Windows lo soltó al cambiar la ventana de monitor).
    True si quedó puesto. Nunca lanza errores."""
    if not ESTADO["hwnd"]:
        return False
    try:
        hwnd = _hwnd(win)
        ok = bool(_accent(hwnd, ACCENT_ENABLE_ACRYLICBLURBEHIND, TINTE))
        if ok:
            ESTADO["hwnd"] = hwnd
            redibujar(hwnd)
        return ok
    except Exception:  # noqa: BLE001
        return False


def desactivar(win=None, hwnd=None):
    """Quita el efecto (al cambiar a otro tema). Nunca lanza errores."""
    try:
        import ctypes
        hwnd = hwnd or ESTADO["hwnd"] or (_hwnd(win) if win is not None else None)
        if not hwnd:
            return
        _accent(hwnd, ACCENT_DISABLED)
        if _build() >= 22621:  # por si quedó puesto el fondo de sistema de la 1.0.33
            ctypes.windll.dwmapi.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(_margins(0, 0, 0, 0)))
            _dwm_attr(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_NONE)
    except Exception:  # noqa: BLE001
        pass
    ESTADO["hwnd"], ESTADO["modo"] = None, None


def activo(win=None):
    """True si el efecto está puesto (en esa ventana, si se da: una ventana nueva necesita el suyo)."""
    if ESTADO["hwnd"] is None:
        return False
    if win is None:
        return True
    try:
        return _hwnd(win) == ESTADO["hwnd"]
    except Exception:  # noqa: BLE001
        return False
