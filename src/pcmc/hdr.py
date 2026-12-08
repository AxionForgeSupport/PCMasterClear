"""Detección del HDR por monitor (v1.0.48).

Con el HDR encendido en un monitor, el desenfoque acrílico del Glass hace que Windows deje la ventana VACÍA (solo se
ve el fondo borroso, sin contenido). Con el HDR apagado, o en otro monitor sin HDR, se ve bien. Este módulo lee el
estado REAL del HDR con la API DisplayConfig de Windows (DISPLAYCONFIG_DEVICE_INFO_GET_ADVANCED_COLOR_INFO), sin
suponer nada, para que la app apague el desenfoque solo en el monitor que lo tenga encendido (ver App._revisar_hdr).

- monitores_hdr(): {nombre GDI del monitor («\\\\.\\DISPLAY1»): True/False} de los monitores activos.
- hdr_de_monitor(hmonitor): True/False/None (None = no se pudo saber).
- hdr_de_ventana(hwnd): lo mismo para el monitor donde está la ventana, con detalle para el registro.

Nunca lanza errores: si algo falla devuelve None (y el programa sigue como siempre, con el Glass).
PCMC_NO_HDR=1 lo apaga (lo usan las pruebas: así la lectura real de esta PC no cambia su resultado).
"""
import ctypes
import os
import sys
from ctypes import wintypes

QDC_ONLY_ACTIVE_PATHS = 0x2
DISPLAYCONFIG_DEVICE_INFO_GET_SOURCE_NAME = 1
DISPLAYCONFIG_DEVICE_INFO_GET_ADVANCED_COLOR_INFO = 9
MONITOR_DEFAULTTONEAREST = 2

# Bits de DISPLAYCONFIG_GET_ADVANCED_COLOR_INFO.value
BIT_SOPORTADO = 0x1      # advancedColorSupported: el monitor y la conexión pueden hacer HDR
BIT_ACTIVO = 0x2         # advancedColorEnabled: el HDR está encendido en Windows para ese monitor
BIT_COLOR_AMPLIO = 0x4   # wideColorEnforced: solo color amplio (SDR), no HDR
BIT_FORZADO_OFF = 0x8    # advancedColorForceDisabled


class LUID(ctypes.Structure):
    _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]


class CABECERA(ctypes.Structure):
    _fields_ = [("type", wintypes.UINT), ("size", wintypes.UINT), ("adapterId", LUID), ("id", wintypes.UINT)]


class NOMBRE_ORIGEN(ctypes.Structure):
    _fields_ = [("header", CABECERA), ("viewGdiDeviceName", ctypes.c_wchar * 32)]


class COLOR_AVANZADO(ctypes.Structure):
    _fields_ = [("header", CABECERA), ("value", wintypes.UINT), ("colorEncoding", wintypes.UINT),
                ("bitsPerColorChannel", wintypes.UINT)]


class _Origen(ctypes.Structure):
    _fields_ = [("adapterId", LUID), ("id", wintypes.UINT), ("modeInfoIdx", wintypes.UINT),
                ("statusFlags", wintypes.UINT)]


class _Destino(ctypes.Structure):
    _fields_ = [("adapterId", LUID), ("id", wintypes.UINT), ("modeInfoIdx", wintypes.UINT),
                ("outputTechnology", wintypes.UINT), ("rotation", wintypes.UINT), ("scaling", wintypes.UINT),
                ("refreshN", wintypes.UINT), ("refreshD", wintypes.UINT), ("scanLineOrdering", wintypes.UINT),
                ("targetAvailable", wintypes.BOOL), ("statusFlags", wintypes.UINT)]


class RUTA(ctypes.Structure):  # DISPLAYCONFIG_PATH_INFO (72 bytes)
    _fields_ = [("sourceInfo", _Origen), ("targetInfo", _Destino), ("flags", wintypes.UINT)]


class MODO(ctypes.Structure):  # DISPLAYCONFIG_MODE_INFO (64 bytes)
    _fields_ = [("infoType", wintypes.UINT), ("id", wintypes.UINT), ("adapterId", LUID),
                ("datos", ctypes.c_ubyte * 48)]


def disponible():
    return sys.platform == "win32" and not os.environ.get("PCMC_NO_HDR")


def hdr_activo(valor):
    """True si el valor de advancedColorEnabled significa HDR encendido (activo y no solo color amplio SDR)."""
    return bool(valor & BIT_ACTIVO) and not (valor & BIT_COLOR_AMPLIO)


def monitores_hdr():
    """{nombre GDI: {"hdr": bool, "soportado": bool, "valor": int, "bits": int}} de los monitores activos, o None."""
    if not disponible():
        return None
    try:
        u = ctypes.windll.user32
        n_rutas, n_modos = wintypes.UINT(), wintypes.UINT()
        if u.GetDisplayConfigBufferSizes(QDC_ONLY_ACTIVE_PATHS, ctypes.byref(n_rutas), ctypes.byref(n_modos)) != 0:
            return None
        rutas = (RUTA * n_rutas.value)()
        modos = (MODO * n_modos.value)()
        if u.QueryDisplayConfig(QDC_ONLY_ACTIVE_PATHS, ctypes.byref(n_rutas), rutas, ctypes.byref(n_modos), modos,
                                None) != 0:
            return None
        out = {}
        for i in range(n_rutas.value):
            r = rutas[i]
            nom = NOMBRE_ORIGEN()
            nom.header.type = DISPLAYCONFIG_DEVICE_INFO_GET_SOURCE_NAME
            nom.header.size = ctypes.sizeof(nom)
            nom.header.adapterId = r.sourceInfo.adapterId
            nom.header.id = r.sourceInfo.id
            if u.DisplayConfigGetDeviceInfo(ctypes.byref(nom)) != 0:
                continue
            col = COLOR_AVANZADO()
            col.header.type = DISPLAYCONFIG_DEVICE_INFO_GET_ADVANCED_COLOR_INFO
            col.header.size = ctypes.sizeof(col)
            col.header.adapterId = r.targetInfo.adapterId
            col.header.id = r.targetInfo.id
            if u.DisplayConfigGetDeviceInfo(ctypes.byref(col)) != 0:
                continue
            out[nom.viewGdiDeviceName] = {"hdr": hdr_activo(col.value), "soportado": bool(col.value & BIT_SOPORTADO),
                                          "valor": int(col.value), "bits": int(col.bitsPerColorChannel)}
        return out
    except Exception:  # noqa: BLE001
        return None


def _nombre_de_monitor(hmon):
    class MI(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("rc", wintypes.RECT), ("work", wintypes.RECT),
                    ("flags", wintypes.DWORD), ("dev", ctypes.c_wchar * 32)]
    mi = MI()
    mi.cb = ctypes.sizeof(MI)
    if not ctypes.windll.user32.GetMonitorInfoW(ctypes.c_void_p(hmon), ctypes.byref(mi)):
        return None
    return mi.dev


def hdr_de_monitor(hmon):
    """Estado del HDR del monitor con ese identificador (HMONITOR): dict como el de monitores_hdr, más "monitor"
    (nombre GDI), o None si no se pudo saber."""
    if not disponible() or not hmon:
        return None
    try:
        nombre = _nombre_de_monitor(hmon)
        todos = monitores_hdr()
        if nombre is None or todos is None or nombre not in todos:
            return None
        d = dict(todos[nombre])
        d["monitor"] = nombre
        return d
    except Exception:  # noqa: BLE001
        return None


def hdr_de_ventana(hwnd):
    """Estado del HDR del monitor donde está la ventana (HWND), o None si no se pudo saber."""
    if not disponible() or not hwnd:
        return None
    try:
        u = ctypes.windll.user32
        u.MonitorFromWindow.restype = ctypes.c_void_p
        return hdr_de_monitor(u.MonitorFromWindow(hwnd, MONITOR_DEFAULTTONEAREST))
    except Exception:  # noqa: BLE001
        return None
