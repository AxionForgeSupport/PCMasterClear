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

v1.0.59: con HDR el Mica «se aplicaba» (la API devolvía 0) pero la ventana se veía VACÍA o negra. La causa: Tk pinta con
GDI, que deja el canal alfa de cada píxel en 0. Sin HDR, Windows compone esos píxeles sumándolos al vidrio (por eso el
contenido se ve); con HDR, Windows compone en otro espacio de color y esos píxeles con alfa 0 quedan TRANSPARENTES: se
ve solo el material (o negro) y nada del contenido. Además, la captura de pantalla clásica (la del vigilante) pasa por
el camino viejo y sí «ve» el contenido: por eso la app creía que todo estaba bien (detalle 13,38 con la ventana negra).
Arreglo: con HDR la ventana usa una «llave de color» (-transparentcolor de Tk, ventana en capas): el negro puro del
fondo queda transparente (ahí se ve el material) y TODO lo demás queda opaco con alfa 255, así que el contenido se ve
siempre. Se prueban, en orden, los caminos de CAMINOS_HDR: Mica, acrílico del sistema, acento acrílico y, si ninguno
se ve, el vidrio DIBUJADO por la app (tintes de la paleta líquida sobre un azul noche): nunca plano en silencio.
Cada camino se comprueba (App._verificar_vidrio_hdr): si no se ve, se descarta y se prueba el siguiente. Los
descartes se reintentan al cambiar de monitor y cada REINTENTO_S segundos (ver App._vigilar_hdr).

Si Windows no lo permite o la llamada falla, activar() devuelve False y la app usa el Glass plano de la 1.0.32.
Nunca lanza errores. PCMC_NO_LIQUID=1 lo apaga (lo usan las pruebas).
"""
import os
import sys

ESTADO = {"fallo": False, "hwnd": None, "modo": None, "mantener_activa": False,
          # v1.0.59: llave de color puesta (con HDR), ventana que la tiene, códigos de retorno de las llamadas a
          # Windows del último camino y si se comprobó que se ve (True/False/None = no se pudo medir)
          "llave": False, "win": None, "codigos": {}, "se_ve": None}
# v1.0.48: con el HDR encendido en el monitor donde está la ventana, el desenfoque deja la ventana VACÍA: mientras
# eso pase (lo pone App._revisar_hdr, leyendo el estado real con hdr.py) el Glass usa el vidrio plano. No toca el
# interruptor manual de Configuración (i18n.VIDRIO): el automático solo APAGA, nunca enciende lo que el usuario apagó.
HDR = {"activo": False, "monitor": None, "sistema_fallo": False, "descartados": set(), "reintento_t": 0.0,
       # v1.0.60: mediciones seguidas del camino de ahora que no pudieron juzgar si se ve (se_ve None)
       "inconclusos": 0}
# v1.0.59: caminos del Glass con HDR, en orden. Los tres primeros son materiales de Windows (con la llave de color);
# «dibujado» es el vidrio pintado por la app (sin material de Windows), que siempre se ve.
# v1.0.64: con HDR solo el acento acrílico con llave (desenfoca lo que hay detrás y deja el texto legible) y, si se
# cae, el vidrio dibujado por la app. Mica y el acrílico del sistema con llave dan un relleno plano (medido en esta PC:
# color fijo, sin desenfoque ni transparencia), así que ya no están en la cadena (sus funciones siguen en el código).
CAMINOS_HDR = ("dibujado",)  # v1.0.66: con HDR solo el vidrio dibujado (el acrílico con llave deja la ventana vacía)
MATERIALES_HDR = CAMINOS_HDR[:-1]
LLAVE = "#000000"            # color de la llave: el fondo de la ventana con el Glass líquido (LIQUID["window"])
COLOR_DIBUJADO = "#0e1c3a"   # fondo de la ventana con el vidrio dibujado (azul noche: los tintes se ven encima)
REINTENTO_S = 600            # s entre reintentos de los caminos descartados mientras haya HDR
# v1.0.60: con HDR, un camino que no se puede comprobar no se da por bueno: tras INCONCLUSOS_MAX mediciones seguidas
# sin poder juzgar (una cada App.VERIFICAR_MS) cuenta como «no se ve» y se prueba el siguiente de CAMINOS_HDR
INCONCLUSOS_MAX = 3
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
    if HDR["activo"] and HDR["sistema_fallo"]:
        return False  # HDR encendido y ni siquiera el vidrio dibujado se pudo poner: vidrio plano (v1.0.48)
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


def _marco_cambiado(hwnd):
    """v1.0.59: SetWindowPos con SWP_FRAMECHANGED: Windows recalcula el marco y aplica ya el fondo nuevo."""
    import ctypes
    # SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED
    return int(ctypes.windll.user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, 0x1 | 0x2 | 0x4 | 0x10 | 0x20))


def _poner_fondo_sistema(hwnd, tipo):
    """Fondo del sistema (DWMWA_SYSTEMBACKDROP_TYPE) con el marco extendido a toda la ventana, que es lo que deja
    ver el material donde la ventana es transparente. True si Windows lo aceptó. v1.0.59: guarda los códigos de
    retorno en ESTADO['codigos'] (van a ventana.log) y avisa del cambio de marco (SWP_FRAMECHANGED)."""
    import ctypes
    cod = {"tipo": tipo}
    ESTADO["codigos"] = cod
    cod["accent_apagado"] = int(_accent(hwnd, ACCENT_DISABLED))  # sin el acento acrílico
    cod["modo_oscuro"] = int(_dwm_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, 1))
    cod["extender_marco"] = int(ctypes.windll.dwmapi.DwmExtendFrameIntoClientArea(
        hwnd, ctypes.byref(_margins(-1, -1, -1, -1))))
    cod["fondo_sistema"] = int(_dwm_attr(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, tipo))
    try:
        cod["marco_cambiado"] = _marco_cambiado(hwnd)
    except Exception:  # noqa: BLE001
        cod["marco_cambiado"] = None
    return cod["extender_marco"] == 0 and cod["fondo_sistema"] == 0


def _poner_llave(win):
    """v1.0.59: llave de color (ventana en capas): el negro puro del fondo es transparente y lo demás, opaco. Con HDR
    es lo que hace que el contenido se vea (ver la nota de arriba)."""
    win.attributes("-transparentcolor", LLAVE)
    ESTADO["llave"], ESTADO["win"] = True, win


def _quitar_llave(win=None, hwnd=None):
    """Quita la llave de color. Tk deja la ventana «en capas» (WS_EX_LAYERED) aunque se quite la llave: sin HDR eso
    taparía el acento acrílico (la ventana se compondría opaca), así que se quita también ese estilo. Nunca lanza
    errores."""
    if not ESTADO.get("llave"):
        return
    win = win if win is not None else ESTADO.get("win")
    try:
        if win is not None:
            win.attributes("-transparentcolor", "")
            alfa = float(win.attributes("-alpha"))
            if alfa >= 1.0 and hwnd:
                import ctypes
                u = ctypes.windll.user32
                ex = u.GetWindowLongW(hwnd, -20)  # GWL_EXSTYLE
                if ex & 0x80000:  # WS_EX_LAYERED
                    u.SetWindowLongW(hwnd, -20, ex & ~0x80000)
    except Exception:  # noqa: BLE001
        pass
    ESTADO["llave"], ESTADO["win"] = False, None


def _poner_camino(win, hwnd, camino):
    """Pone un camino del Glass con HDR (ver CAMINOS_HDR). True si Windows lo aceptó."""
    if camino in ("mica", "acrilico_sistema"):
        if _build() < BUILD_FONDO_SISTEMA:
            ESTADO["codigos"] = {"build": _build(), "motivo": "Windows anterior a la 22621"}
            return False
        _poner_llave(win)
        return _poner_fondo_sistema(hwnd, DWMSBT_MAINWINDOW if camino == "mica" else DWMSBT_TRANSIENTWINDOW)
    if camino == "acrilico":
        _poner_llave(win)
        r = int(_accent(hwnd, ACCENT_ENABLE_ACRYLICBLURBEHIND, TINTE))
        ESTADO["codigos"] = {"accent_acrilico": r}
        return bool(r)
    # «dibujado»: ningún material de Windows; la app pinta el vidrio (tintes sobre COLOR_DIBUJADO)
    _quitar_llave(win, hwnd)
    ESTADO["codigos"] = {"accent_apagado": int(_accent(hwnd, ACCENT_DISABLED))}
    return True


def descartar(camino):
    """v1.0.59: ese camino no se ve (o falló) con el HDR de ahora: no se vuelve a probar hasta el próximo reintento."""
    if camino in MATERIALES_HDR:
        HDR["descartados"].add(camino)


def reiniciar_hdr():
    """v1.0.59: vuelve a probar todos los caminos con HDR (al cambiar de monitor y cada REINTENTO_S). Devuelve lo que
    estaba descartado (para el registro)."""
    import time
    antes = {"descartados": sorted(HDR["descartados"]), "sistema_fallo": bool(HDR["sistema_fallo"])}
    HDR["descartados"].clear()
    HDR["sistema_fallo"] = False
    HDR["inconclusos"] = 0
    HDR["reintento_t"] = time.monotonic()
    return antes


def toca_reintentar(ahora=None):
    """True si, con HDR, hay caminos descartados (o fallo) y ya pasó REINTENTO_S desde el último reintento."""
    import time
    ahora = time.monotonic() if ahora is None else ahora
    hay = bool(HDR["descartados"]) or bool(HDR["sistema_fallo"])
    return bool(HDR["activo"]) and hay and ahora - HDR.get("reintento_t", 0.0) >= REINTENTO_S


def color_ventana():
    """Fondo de la ventana principal con el Glass líquido: negro puro (= vidrio) o el azul del vidrio dibujado."""
    return COLOR_DIBUJADO if ESTADO.get("modo") == "dibujado" else LLAVE


def resumen():
    """Estado del vidrio para ventana.log (v1.0.59)."""
    return {"camino": ESTADO.get("modo"), "llave": bool(ESTADO.get("llave")), "se_ve": ESTADO.get("se_ve"),
            "codigos": dict(ESTADO.get("codigos") or {}), "descartados": sorted(HDR["descartados"]),
            "sistema_fallo": bool(HDR["sistema_fallo"]), "inconclusos": int(HDR.get("inconclusos", 0))}


def activar_sistema(win, hwnd=None):
    """Con el HDR encendido: pone el primer camino de CAMINOS_HDR que no esté descartado y que Windows acepte (el
    vidrio dibujado siempre se puede). True si quedó puesto; False (sin errores) si ni eso: vidrio plano."""
    try:
        hwnd = hwnd or _hwnd(win)
        for camino in CAMINOS_HDR:
            if camino in HDR["descartados"]:
                continue
            if _poner_camino(win, hwnd, camino):
                ESTADO["hwnd"], ESTADO["modo"], ESTADO["se_ve"] = hwnd, camino, None
                HDR["inconclusos"] = 0  # v1.0.60: camino nuevo, cuenta nueva
                ESTADO["mantener_activa"] = camino in ("mica", "acrilico_sistema")
                if ESTADO["mantener_activa"]:
                    _mantener_activa(hwnd)
                redibujar(hwnd)
                return True
            descartar(camino)  # Windows lo rechazó
            _quitar_llave(win, hwnd)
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
        _quitar_llave(win, hwnd)
        # v1.0.34: acento acrílico (SetWindowCompositionAttribute) en todas las versiones. El fondo de sistema de
        # Windows 11 (DWMWA_SYSTEMBACKDROP_TYPE, el de la 1.0.33) se vuelve gris sólido cuando la ventana no
        # tiene el foco; este acento mantiene el vidrio también con la ventana inactiva (probado en esta PC).
        # v1.0.64: el acento acrílico va CON la llave de color también sin HDR (igual que con HDR). Sin la llave, en la
        # pantalla sin HDR el fondo casi no se desenfocaba (franja negro/blanco: 30/35); con la llave, igual que con
        # HDR (19/65). El texto se lee bien y el arrastre no cambia (≈4 ms por paso en las dos pantallas).
        _poner_llave(win)
        r = int(_accent(hwnd, ACCENT_ENABLE_ACRYLICBLURBEHIND, TINTE))
        ESTADO["codigos"] = {"accent_acrilico": r}
        ok, modo = bool(r), "acrilico"
        if not ok:  # versiones que no tienen el acrílico: desenfoque simple (sin llave, como antes)
            _quitar_llave(win, hwnd)
            r = int(_accent(hwnd, ACCENT_ENABLE_BLURBEHIND))
            ESTADO["codigos"]["accent_desenfoque"] = r
            ok, modo = bool(r), "desenfoque"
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
        if ESTADO.get("modo") == "dibujado":  # v1.0.59: el vidrio dibujado no depende de Windows
            ESTADO["hwnd"] = hwnd
            redibujar(hwnd)
            return True
        if ESTADO.get("llave") or ESTADO.get("modo") in ("mica", "acrilico_sistema"):  # v1.0.56/59: camino HDR
            ok = _poner_camino(win, hwnd, ESTADO["modo"])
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
        _quitar_llave(win, hwnd)  # v1.0.59
        _accent(hwnd, ACCENT_DISABLED)
        if _build() >= 22621:  # por si quedó puesto el fondo de sistema (de la 1.0.33 o de la 1.0.56)
            ctypes.windll.dwmapi.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(_margins(0, 0, 0, 0)))
            _dwm_attr(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_NONE)
    except Exception:  # noqa: BLE001
        pass
    ESTADO["hwnd"], ESTADO["modo"], ESTADO["se_ve"] = None, None, None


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
