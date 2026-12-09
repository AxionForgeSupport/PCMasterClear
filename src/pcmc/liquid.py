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

v1.0.56: con el HDR encendido en el monitor de la ventana el acento acrílico deja la ventana vacía; entonces se usa
el fondo oficial de Windows 11 (DWMWA_SYSTEMBACKDROP_TYPE, Mica; si no, acrílico del sistema) con el marco extendido
a toda la ventana. El gris sólido de la 1.0.33 cuando la ventana pierde el foco es el material «de ventana inactiva»
de Windows: se evita contestando «activa» a WM_NCACTIVATE (ver _mantener_activa).

Si Windows no lo permite o la llamada falla, activar() devuelve False y la app usa el Glass plano de la 1.0.32.
Nunca lanza errores. PCMC_NO_LIQUID=1 lo apaga (lo usan las pruebas).
"""
import os
import sys

ESTADO = {"fallo": False, "hwnd": None, "modo": None, "mantener_activa": False}
# v1.0.48: con el HDR encendido en el monitor donde está la ventana, el desenfoque deja la ventana VACÍA: mientras
# eso pase (lo pone App._revisar_hdr, leyendo el estado real con hdr.py) el Glass usa el vidrio plano. No toca el
# interruptor manual de Configuración (i18n.VIDRIO): el automático solo APAGA, nunca enciende lo que el usuario apagó.
HDR = {"activo": False, "monitor": None, "sistema_fallo": False}
# v1.0.56: con el HDR encendido ya no se deja el vidrio plano: se usa el fondo oficial de Windows 11 (Mica) en vez del
# acento acrílico (el que deja la ventana vacía con HDR). Solo si ese fondo falla (o Windows es anterior a la 22621, o
# el vigilante ve la ventana vacía) se vuelve al vidrio plano, y solo mientras haya HDR.
BUILD_FONDO_SISTEMA = 22621

DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_SYSTEMBACKDROP_TYPE = 38
DWMSBT_NONE, DWMSBT_MAINWINDOW, DWMSBT_TRANSIENTWINDOW = 1, 2, 3  # 2 = Mica, 3 = acrílico del sistema
# v1.0.56: material del sistema que se usa con el HDR encendido (ver activar_sistema). Mica (2) es el oficial de
# Windows 11 para ventanas principales; si falla se prueba el acrílico del sistema (3).
TIPOS_SISTEMA = (DWMSBT_MAINWINDOW, DWMSBT_TRANSIENTWINDOW)
WM_NCACTIVATE = 0x0086
GWLP_WNDPROC = -4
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
    if HDR["activo"] and (HDR["sistema_fallo"] or _build() < BUILD_FONDO_SISTEMA):
        return False  # HDR encendido y el fondo del sistema no se puede usar: vidrio plano (v1.0.48)
    return sys.platform == "win32" and not ESTADO["fallo"] and _build() >= 17763


def modo_sistema():
    """True si, ahora, el vidrio va con el fondo oficial de Windows 11 (HDR encendido) y no con el acento acrílico."""
    return bool(HDR["activo"])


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


_GANCHOS = {}  # hwnd -> (devolución de llamada, procedimiento anterior): hay que guardarlos vivos


def _mantener_activa(hwnd):
    """v1.0.56: los fondos del sistema (Mica y acrílico del sistema) se vuelven un gris sólido cuando Windows cree que
    la ventana está inactiva (era el problema de la 1.0.33). Se mide en esta PC: basta con que la ventana conteste
    «activa» a WM_NCACTIVATE y el material se mantiene aunque la ventana pierda el foco. Solo mientras el vidrio del
    sistema está puesto (ESTADO['mantener_activa']); con cualquier otro tema la barra de título se comporta normal.
    Nunca lanza errores."""
    if hwnd in _GANCHOS:
        return True
    try:
        import ctypes
        from ctypes import wintypes
        u = ctypes.windll.user32
        proc_t = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
        u.SetWindowLongPtrW.restype = ctypes.c_void_p
        u.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
        u.CallWindowProcW.restype = ctypes.c_ssize_t
        u.CallWindowProcW.argtypes = [ctypes.c_void_p, wintypes.HWND, wintypes.UINT, wintypes.WPARAM,
                                      wintypes.LPARAM]
        anterior = [None]

        def proc(h, msg, wp, lp):
            try:
                if msg == WM_NCACTIVATE and ESTADO.get("mantener_activa"):
                    wp = 1
            except Exception:  # noqa: BLE001
                pass
            return u.CallWindowProcW(anterior[0], h, msg, wp, lp)
        cb = proc_t(proc)
        anterior[0] = u.SetWindowLongPtrW(hwnd, GWLP_WNDPROC, ctypes.cast(cb, ctypes.c_void_p))
        if not anterior[0]:
            return False
        _GANCHOS[hwnd] = (cb, anterior[0])
        return True
    except Exception:  # noqa: BLE001
        return False


def _poner_fondo_sistema(hwnd, tipo):
    """Fondo del sistema (DWMWA_SYSTEMBACKDROP_TYPE) con el marco extendido a toda la ventana, que es lo que deja
    ver el material donde la ventana pinta negro puro. True si Windows lo aceptó."""
    import ctypes
    _accent(hwnd, ACCENT_DISABLED)  # sin el acento acrílico (el que falla con HDR)
    _dwm_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, 1)
    if ctypes.windll.dwmapi.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(_margins(-1, -1, -1, -1))) != 0:
        return False
    return _dwm_attr(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, tipo) == 0


def activar_sistema(win, hwnd=None):
    """Con el HDR encendido: pone el fondo oficial de Windows 11 (Mica; si no, el acrílico del sistema). True si quedó
    puesto; False (sin errores) si no: entonces App vuelve al vidrio plano solo mientras haya HDR."""
    try:
        hwnd = hwnd or _hwnd(win)
        if _build() < BUILD_FONDO_SISTEMA:
            HDR["sistema_fallo"] = True
            return False
        for tipo in TIPOS_SISTEMA:
            if _poner_fondo_sistema(hwnd, tipo):
                ESTADO["hwnd"], ESTADO["modo"] = hwnd, "mica" if tipo == DWMSBT_MAINWINDOW else "acrilico_sistema"
                ESTADO["mantener_activa"] = True
                _mantener_activa(hwnd)
                redibujar(hwnd)
                return True
        desactivar(win, hwnd)
    except Exception:  # noqa: BLE001
        pass
    HDR["sistema_fallo"] = True
    return False


def activar(win):
    """Pone el fondo acrílico real detrás de la ventana. True si quedó puesto; False (sin errores) si no.
    v1.0.56: con el HDR encendido pone el fondo oficial del sistema en lugar del acento acrílico."""
    if not disponible():
        return False
    if modo_sistema():
        return activar_sistema(win)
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
        if ESTADO.get("modo") in ("mica", "acrilico_sistema"):  # v1.0.56: el fondo del sistema, no el acento
            tipo = DWMSBT_MAINWINDOW if ESTADO["modo"] == "mica" else DWMSBT_TRANSIENTWINDOW
            ok = _poner_fondo_sistema(hwnd, tipo)
            if ok:
                ESTADO["hwnd"] = hwnd
                redibujar(hwnd)
            return ok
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
        ESTADO["mantener_activa"] = False  # la barra de título vuelve a su comportamiento normal
        _accent(hwnd, ACCENT_DISABLED)
        if _build() >= 22621:  # por si quedó puesto el fondo de sistema (de la 1.0.33 o de la 1.0.56)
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
