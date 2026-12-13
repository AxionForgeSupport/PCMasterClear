"""Vigilante de la ventana (v1.0.44): telemetría y detección de «ventana vacía».

El Glass podía quedarse vacío (solo el fondo desenfocado de Windows, sin nada encima) al pasar la ventana de un
monitor a otro, y el programa no dejaba ninguna pista: la recuperación de la 1.0.43 solo escribía en el registro si
algo FALLABA, y aquí nada fallaba. Este módulo hace tres cosas:

1. **ventana.log** (en registros/): una línea JSON por cada evento: arranque, cada cambio de monitor, cada
   movimiento de la ventana (cuando se queda quieta), cada cambio de tema y cada paso de una recuperación, siempre
   con el estado de la ventana (tamaño, si está mapeada y armada, cuántos widgets tiene, si el vidrio está puesto…).
2. **estado.json** (en registros/): se reescribe cada segundo desde un HILO propio. Trae el estado de la ventana y dos
   latidos: `latido_hilo` (el proceso vive) y `latido_tk` (el bucle de la interfaz vive). Así se puede comprobar
   desde fuera, sin tocar el programa, si está armada, vacía o colgada (tools/estado_ventana.py).
3. **Detección de ventana vacía:** cada 2 s, con el vidrio puesto, el hilo captura la ventana de la pantalla y mide
   cuánto detalle tiene (bordes). Una ventana con texto y tarjetas tiene mucho; solo el fondo desenfocado, casi
   nada. Si pasa dos veces seguidas, se recupera de forma escalonada (ver App._recuperar_por_vacio): redibujar y
   acomodar de nuevo → rearmar la ventana → quitar y volver a poner el vidrio → apagar el vidrio en esta sesión
   (Glass plano). Cada paso queda en ventana.log, con el detalle medido antes y después.

Nada de esto cambia lo que ve el usuario mientras la ventana está bien. PCMC_NO_VIGILANTE=1 lo apaga (las pruebas).
"""
import ctypes
import datetime
import json
import os
import sys
import threading
import time

from .util import APP_VERSION, data_dir

# Detalle de bordes (0-255) por debajo del cual no hay contenido visible. Medido en esta PC con el Glass puesto:
# ventana sana 14-16; ventana vacía (solo el fondo desenfocado, con el escritorio y otras ventanas detrás) 0,3-3,6.
UMBRAL_VACIA = 6.0
MUESTRAS_PARA_VACIA = 2       # muestras seguidas «vacías» antes de actuar
INTERVALO_LATIDO = 1.0        # s entre escrituras de estado.json (y entre instantáneas de la interfaz)
INTERVALO_MUESTRA = 2.0       # s entre capturas de pantalla
ENFRIAMIENTO = 3.0            # s mínimos entre dos pasos de recuperación
LATIDO_VIEJO = 5.0            # s sin latido para decir que algo está colgado
MAX_LOG = 400_000             # bytes de ventana.log antes de rotarlo (queda ventana.log.1)
NIVEL_MAXIMO = 4


# ------------------------------------------------------------ dónde se escribe
def _carpetas():
    """Carpetas de registros, en orden: la de siempre y, si no se puede escribir ahí, la del usuario."""
    out = []
    try:
        out.append(os.path.join(data_dir(), "registros"))
    except OSError:
        pass
    local = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "PCMasterClear", "registros")
    if local not in out:
        out.append(local)
    return out


def _escribir(nombre, texto, modo="a"):
    """Escribe en la primera carpeta que lo permita. Devuelve la ruta, o None. Nunca lanza errores."""
    for d in _carpetas():
        try:
            os.makedirs(d, exist_ok=True)
            ruta = os.path.join(d, nombre)
            if modo == "w":  # reemplazo atómico
                tmp = ruta + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    f.write(texto)
                os.replace(tmp, ruta)
            else:
                if modo == "a" and nombre == "ventana.log" and os.path.exists(ruta) \
                        and os.path.getsize(ruta) > MAX_LOG:
                    os.replace(ruta, ruta + ".1")
                with open(ruta, "a", encoding="utf-8") as f:
                    f.write(texto)
            return ruta
        except OSError:
            continue
    return None


def anotar(evento, **datos):
    """Una línea JSON en ventana.log. Nunca lanza errores. Devuelve la línea (para las pruebas)."""
    try:
        linea = {"t": datetime.datetime.now().isoformat(timespec="milliseconds"), "pid": os.getpid(),
                 "v": APP_VERSION, "evento": evento}
        linea.update(datos)
        texto = json.dumps(linea, ensure_ascii=False, default=str)
        _escribir("ventana.log", texto + "\n")
        return texto
    except Exception:  # noqa: BLE001
        return None


def leer_estado():
    """estado.json más reciente (o None). Lo usa el comprobador externo."""
    mejor, mejor_t = None, -1
    for d in _carpetas():
        ruta = os.path.join(d, "estado.json")
        try:
            t = os.path.getmtime(ruta)
            if t > mejor_t:
                with open(ruta, encoding="utf-8") as f:
                    mejor, mejor_t = json.load(f), t
        except (OSError, ValueError):
            continue
    return mejor


# ------------------------------------------------------------ píxeles
def detalle_de(imagen):
    """Cuánto detalle (bordes) tiene una imagen: media del filtro de bordes, de 0 a 255. Una ventana con texto,
    iconos y tarjetas da 7 o más (14-16 con el Glass); el fondo desenfocado de Windows, menos de 4."""
    from PIL import ImageFilter, ImageStat
    return float(ImageStat.Stat(imagen.convert("L").filter(ImageFilter.FIND_EDGES)).mean[0])


def recortar_cliente(imagen):
    """Quita la barra de título y los bordes (que tienen detalle propio aunque la ventana esté vacía)."""
    w, h = imagen.size
    if w < 120 or h < 120:
        return imagen
    return imagen.crop((8, 40, w - 8, h - 8))


# v1.0.59: comprobación de que el material de Windows SE VE con HDR (ver liquid.py y App._verificar_vidrio_hdr)
BRILLO_MINIMO_HUECOS = 3.0    # brillo medio (0-255) en los huecos por debajo del cual el material no se ve (negro)
HUECOS_MINIMOS = 0.02         # fracción mínima de huecos (negro puro en lo que pinta la app) para poder juzgar
DESV_MINIMA_HUECOS = 1.0      # v1.0.63: desviación (0-255) mínima del brillo en los huecos para que cuente como material


def medir_material(app_img, pantalla_img):
    """Compara lo que pinta la app (PrintWindow con PW_SOLO_LA_APP, v1.0.60) con lo que se ve en pantalla. Los «huecos» son los píxeles que la
    app pinta negro puro (la llave de color): ahí tiene que verse el material. Devuelve {detalle: detalle del
    contenido en pantalla, huecos: fracción de huecos, brillo_huecos: brillo medio en pantalla en los huecos}."""
    from PIL import ImageStat
    a = recortar_cliente(app_img).convert("RGB")
    p = recortar_cliente(pantalla_img).convert("RGB")
    if p.size != a.size:
        p = p.resize(a.size)
    mascara = a.convert("L").point(lambda v: 255 if v == 0 else 0)
    huecos = ImageStat.Stat(mascara).mean[0] / 255.0
    brillo = desv = None
    if huecos > 0:
        st = ImageStat.Stat(p.convert("L"), mascara)
        brillo = round(float(st.mean[0]), 2)
        desv = round(float(st.stddev[0]), 2)  # v1.0.63: un relleno plano tiene desviación 0
    return {"detalle": round(detalle_de(p), 2), "huecos": round(huecos, 3), "brillo_huecos": brillo,
            "desv_huecos": desv}


def motivo_inconcluso(medida):
    """v1.0.60: por qué material_se_ve(medida) no pudo juzgar (para ventana.log), o None si sí pudo."""
    if not medida:
        return "sin medida (ventana minimizada, muy chica o PrintWindow falló)"
    if material_se_ve(medida) is not None:
        return None
    if medida.get("huecos", 0) < HUECOS_MINIMOS:
        return f"casi sin huecos negro puro en lo que pinta la app ({medida.get('huecos', 0)} < {HUECOS_MINIMOS})"
    return "sin brillo medido en los huecos"


def ventana_tapada(hwnd, rect):
    """v1.0.60: True si otra ventana (un juego, por ejemplo) tapa la nuestra en el centro o en las esquinas del área
    de contenido: la captura de pantalla mediría esa otra ventana, no la nuestra. None si no se pudo saber."""
    # v1.0.64: ya no se pregunta qué ventana hay en 5 puntos (WindowFromPoint): con el vidrio de llave de color los
    # huecos son transparentes para el ratón y Windows devolvía la ventana de DEBAJO, así que el vigilante nunca
    # medía una ventana vacía. Ahora se miran las ventanas visibles que quedan ENCIMA en el orden de apilado y que
    # cubren más del 5 % del área de contenido.
    try:
        from ctypes import wintypes
        u = ctypes.windll.user32
        u.GetWindow.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        u.GetWindow.restype = ctypes.c_void_p
        u.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.RECT)]
        l, t, r, b = rect
        area = max(1, (r - l) * (b - t))
        GW_HWNDPREV = 3  # la ventana inmediatamente encima en el orden de apilado
        h = u.GetWindow(hwnd, GW_HWNDPREV)
        veces = 0
        while h and veces < 500:
            veces += 1
            clase = ctypes.create_unicode_buffer(64)
            u.GetClassNameW(h, clase, 64)
            if clase.value in ("Shell_TrayWnd", "Shell_SecondaryTrayWnd"):  # la barra de tareas no tapa la ventana
                h = u.GetWindow(h, GW_HWNDPREV)
                continue
            if u.IsWindowVisible(h) and not u.IsIconic(h):
                rr = wintypes.RECT()
                if u.GetWindowRect(h, ctypes.byref(rr)):
                    il, it = max(l, rr.left), max(t, rr.top)
                    ir, ib = min(r, rr.right), min(b, rr.bottom)
                    if ir > il and ib > it and (ir - il) * (ib - it) > 0.05 * area:
                        return True
            h = u.GetWindow(h, GW_HWNDPREV)
        return False
    except Exception:  # noqa: BLE001
        return None


def material_se_ve(medida):
    """True/False/None (None = no se puede juzgar). False si el contenido no se ve (ventana vacía) o si en los huecos
    no hay nada (negro: el material no se dibuja)."""
    if not medida:
        return None
    if medida.get("detalle") is not None and medida["detalle"] < UMBRAL_VACIA:
        return False
    if medida.get("huecos", 0) < HUECOS_MINIMOS or medida.get("brillo_huecos") is None:
        return None
    # v1.0.63: un relleno plano (Mica con la llave: 32,0 de desviación en todas las pruebas) no es desenfoque ni
    # transparencia: el fondo de detrás no se refleja. Un material de verdad varía con lo que hay detrás.
    desv = medida.get("desv_huecos")
    if desv is not None and desv < DESV_MINIMA_HUECOS:
        return False
    return medida["brillo_huecos"] >= BRILLO_MINIMO_HUECOS


def capturar_pantalla(rect):
    from PIL import ImageGrab
    l, t, r, b = rect
    return ImageGrab.grab((l, t, r, b), all_screens=True)


PW_RENDERFULLCONTENT = 2
PW_SOLO_LA_APP = 0  # v1.0.60: lo que pinta la app (GDI), sin lo que compone Windows encima (ver medir_material)


def imprimir_ventana(hwnd, w, h, flags=PW_RENDERFULLCONTENT):
    """Lo que la ventana dibuja de sí misma (PrintWindow), aunque no se vea en pantalla. Devuelve una imagen o None.
    Se llama SOLO desde el hilo de la interfaz: PrintWindow le pide a la ventana que se pinte.
    v1.0.60: con PW_RENDERFULLCONTENT (el de siempre) Windows devuelve la ventana ya compuesta: con Mica, el negro de
    la llave sale gris (32,32,32), el color de respaldo del material, y no queda ni un píxel negro puro (por eso en la
    1.0.59 los huecos daban 0,0 y la comprobación nunca podía juzgar). Con flags=PW_SOLO_LA_APP se pide solo lo que
    pinta la app, donde la llave sí es negro puro."""
    try:
        from ctypes import wintypes

        from PIL import Image
        u, g = ctypes.windll.user32, ctypes.windll.gdi32
        u.GetWindowDC.restype = ctypes.c_void_p
        u.GetWindowDC.argtypes = [ctypes.c_void_p]
        g.CreateCompatibleDC.restype = ctypes.c_void_p
        g.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
        g.CreateCompatibleBitmap.restype = ctypes.c_void_p
        g.CreateCompatibleBitmap.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        g.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        g.SelectObject.restype = ctypes.c_void_p
        u.PrintWindow.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
        g.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT, wintypes.UINT, ctypes.c_void_p,
                                ctypes.c_void_p, wintypes.UINT]
        g.DeleteObject.argtypes = [ctypes.c_void_p]
        g.DeleteDC.argtypes = [ctypes.c_void_p]
        u.ReleaseDC.argtypes = [ctypes.c_void_p, ctypes.c_void_p]

        class BIH(ctypes.Structure):
            _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                        ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD),
                        ("biCompression", wintypes.DWORD), ("biSizeImage", wintypes.DWORD),
                        ("x", wintypes.LONG), ("y", wintypes.LONG), ("c", wintypes.DWORD), ("i", wintypes.DWORD)]
        hdc = u.GetWindowDC(hwnd)
        mem = g.CreateCompatibleDC(hdc)
        bmp = g.CreateCompatibleBitmap(hdc, w, h)
        g.SelectObject(mem, bmp)
        ok = u.PrintWindow(hwnd, mem, flags)
        bi = BIH()
        bi.biSize, bi.biWidth, bi.biHeight, bi.biPlanes, bi.biBitCount = ctypes.sizeof(BIH), w, -h, 1, 32
        buf = ctypes.create_string_buffer(w * h * 4)
        g.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(bi), 0)
        g.DeleteObject(bmp)
        g.DeleteDC(mem)
        u.ReleaseDC(hwnd, hdc)
        return Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1) if ok else None
    except Exception:  # noqa: BLE001
        return None


# ------------------------------------------------------------ estado de la ventana
def _contar_widgets(w):
    n = 0
    try:
        for ch in w.winfo_children():
            n += 1 + _contar_widgets(ch)
    except Exception:  # noqa: BLE001
        pass
    return n


def estado_de_la_ventana(app, con_widgets=True):
    """Instantánea del estado de la ventana. SOLO desde el hilo de la interfaz. Cada dato va aparte: si uno falla,
    los demás se guardan igual."""
    from . import liquid
    from .ui_common import ACTIVE
    e = {"pid": os.getpid(), "version": APP_VERSION, "frozen": bool(getattr(sys, "frozen", False)),
         "exe": sys.executable, "tema": ACTIVE.get("theme"), "vidrio": bool(ACTIVE.get("liquid")),
         "vidrio_puesto": liquid.activo(), "vidrio_modo": liquid.ESTADO.get("modo"),
         "vidrio_fallo": bool(liquid.ESTADO.get("fallo"))}
    # v1.0.48: HDR del monitor de la ventana y si por eso el desenfoque del Glass está apagado solo
    e["hdr"] = bool(liquid.HDR.get("activo"))
    e["hdr_monitor"] = liquid.HDR.get("monitor")
    e["vidrio_llave"] = bool(liquid.ESTADO.get("llave"))       # v1.0.59
    e["vidrio_se_ve"] = liquid.ESTADO.get("se_ve")
    e["hdr_descartados"] = sorted(liquid.HDR.get("descartados") or ())
    e["vidrio_inconclusos"] = int(liquid.HDR.get("inconclusos", 0))  # v1.0.60
    from . import i18n
    e["vidrio_auto_apagado"] = bool(e["hdr"] and ACTIVE.get("theme") == "glass" and i18n.VIDRIO
                                    and not ACTIVE.get("liquid"))

    def dato(clave, fn):
        try:
            e[clave] = fn()
        except Exception as ex:  # noqa: BLE001
            e[clave] = f"error: {type(ex).__name__}"
    hwnd = None
    try:
        u = ctypes.windll.user32
        hwnd = u.GetParent(app.winfo_id()) or app.winfo_id()
        e["hwnd"] = int(hwnd)
    except Exception:  # noqa: BLE001
        pass
    dato("estado", app.state)
    dato("minimizada", lambda: app.state() == "iconic")
    dato("rect", lambda: _rect(hwnd))
    dato("tam", lambda: [app.winfo_width(), app.winfo_height()])
    dato("mapeada", app.winfo_ismapped)
    dato("viewable", app.winfo_viewable)
    dato("visible_win", lambda: bool(ctypes.windll.user32.IsWindowVisible(hwnd)))
    dato("armada", app._esta_armada)
    dato("pantalla", lambda: app.current)
    dato("contenido", lambda: [app.content.winfo_width(), app.content.winfo_height()])
    dato("monitor", lambda: hex(app._monitor_actual() or 0))
    dato("alpha", lambda: float(app.attributes("-alpha")))
    dato("recuperaciones", lambda: getattr(app, "_recuperaciones", 0))
    dato("dpi_ventana", lambda: int(ctypes.windll.user32.GetDpiForWindow(ctypes.c_void_p(hwnd))))
    dato("dpi_sistema", lambda: int(ctypes.windll.user32.GetDpiForSystem()))
    if con_widgets:
        dato("widgets", lambda: _contar_widgets(app))
    return e


def _rect(hwnd):
    from ctypes import wintypes
    r = wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(r))
    return [r.left, r.top, r.right, r.bottom]


def pid_vivo(pid):
    try:
        k = ctypes.windll.kernel32
        k.OpenProcess.restype = ctypes.c_void_p
        h = k.OpenProcess(0x100000 | 0x1000, False, int(pid))  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION
        if not h:
            return k.GetLastError() == 5
        try:
            return k.WaitForSingleObject(ctypes.c_void_p(h), 0) == 0x102
        finally:
            k.CloseHandle(ctypes.c_void_p(h))
    except Exception:  # noqa: BLE001
        return False


def diagnosticar(estado, ahora=None, detalle=None, vivo=None):
    """(veredicto, motivo) a partir de estado.json y, si se tiene, del detalle medido en pantalla. Función pura:
    veredicto = no_abierta | colgada | minimizada | vacia | armada."""
    ahora = time.time() if ahora is None else ahora
    if not estado:
        return "no_abierta", "no hay estado.json"
    if vivo is None:
        vivo = pid_vivo(estado.get("pid"))
    if not vivo:
        return "no_abierta", "el proceso ya no existe"
    if ahora - float(estado.get("latido_hilo", 0)) > LATIDO_VIEJO:
        return "colgada", "el proceso no da señales (ni su hilo vigilante)"
    if ahora - float(estado.get("latido_tk", 0)) > LATIDO_VIEJO:
        return "colgada", "el bucle de la interfaz no responde (el hilo vigilante sí)"
    if estado.get("minimizada"):
        return "minimizada", "la ventana está minimizada"
    if estado.get("armada") is False:
        return "vacia", "la ventana no está armada (sin menú o sin pantalla)"
    if detalle is not None and detalle < UMBRAL_VACIA:
        return "vacia", f"la ventana no muestra contenido (detalle {detalle:.2f} < {UMBRAL_VACIA})"
    return "armada", "con contenido" if detalle is not None else "armada (sin medir la pantalla)"


# ------------------------------------------------------------ el vigilante
class Vigilante:
    """Hilo que escribe estado.json cada segundo y mide la pantalla cada 2 s. Desde ese hilo NO se toca Tk: la
    interfaz le pasa una instantánea (`snap`) y el hilo le pide la recuperación con `pedido`."""

    def __init__(self, app, capturar=None, reloj=time.time):
        self.app = app
        self.capturar = capturar or capturar_pantalla
        self.reloj = reloj
        self.snap = {}
        self.snap_t = 0.0
        self.pedido = None            # nivel de recuperación que el hilo pide a la interfaz
        self.nivel = 0                # último nivel aplicado (0 = nada)
        self.vacias = 0
        self.ultima_accion = 0.0
        self.ultimo_detalle = None
        self.muestras = 0
        self.recuperada = False
        self._parar = threading.Event()
        self._hilo = None
        self._after = None
        self._ticks = 0

    # ---- lado de la interfaz (hilo de Tk)
    def iniciar(self):
        self.tick()
        self._hilo = threading.Thread(target=self._bucle, name="vigilante-ventana", daemon=True)
        self._hilo.start()

    def parar(self):
        self._parar.set()
        try:
            if self._after is not None:
                self.app.after_cancel(self._after)
        except Exception:  # noqa: BLE001
            pass

    def tick(self):
        """Cada segundo: instantánea de la ventana y, si el hilo pidió recuperarla, se hace aquí."""
        self._after = None
        try:
            self._ticks += 1
            self.snap = estado_de_la_ventana(self.app, con_widgets=(self._ticks % 10 == 1))
            self.snap_t = self.reloj()
            self.app._vigilar_pantallas()  # ¿cambió la configuración de pantallas?
            pedido, self.pedido = self.pedido, None
            if pedido:
                self.app._recuperar_por_vacio(pedido, self.ultimo_detalle)
        except Exception:  # noqa: BLE001
            pass
        try:
            if not self._parar.is_set():
                self._after = self.app.after(int(INTERVALO_LATIDO * 1000), self.tick)
        except Exception:  # noqa: BLE001  (la ventana ya no existe)
            pass

    # ---- lado del hilo
    def _bucle(self):
        siguiente_muestra = 0.0
        while not self._parar.wait(INTERVALO_LATIDO):
            try:
                self.escribir_estado()
                ahora = self.reloj()
                if ahora >= siguiente_muestra:
                    siguiente_muestra = ahora + INTERVALO_MUESTRA
                    self.muestrear()
            except Exception:  # noqa: BLE001
                pass

    def escribir_estado(self):
        e = dict(self.snap)
        e["latido_hilo"] = self.reloj()
        e["latido_tk"] = self.snap_t
        e["nivel_recuperacion"] = self.nivel
        e["ultimo_detalle"] = self.ultimo_detalle
        return _escribir("estado.json", json.dumps(e, ensure_ascii=False, default=str), "w")

    def muestrear(self):
        """Mide cuánto detalle tiene la ventana en pantalla (solo con el vidrio puesto y la ventana a la vista)."""
        s = self.snap
        if not (s.get("vidrio") and s.get("vidrio_puesto")) or s.get("minimizada") or not s.get("visible_win"):
            self.vacias = 0
            return None
        if self.reloj() - self.snap_t > LATIDO_VIEJO:
            return None  # la interfaz no responde: no es una ventana «vacía», está colgada
        rect = s.get("rect")
        if not rect or rect[2] - rect[0] < 300 or rect[3] - rect[1] < 250:
            return None
        if s.get("hwnd") and ventana_tapada(s["hwnd"], tuple(rect)):
            # v1.0.60: otra ventana encima (un juego a pantalla completa): la captura mediría esa ventana, no la
            # nuestra. En la 1.0.59 eso se tomó por «ventana vacía» y terminó apagando el vidrio.
            self.vacias = 0
            return None
        img = self.capturar(tuple(rect))
        d = detalle_de(recortar_cliente(img))
        return self.evaluar(d)

    def evaluar(self, detalle, ahora=None):
        """Decide qué hacer con una medida. Devuelve 'vacia', 'recuperada' o None. Es la lógica que prueban los tests."""
        ahora = self.reloj() if ahora is None else ahora
        self.ultimo_detalle = round(detalle, 2)
        self.muestras += 1
        s = self.snap
        if detalle >= UMBRAL_VACIA:
            self.vacias = 0
            if self.nivel:
                anotar("recuperada", nivel=self.nivel, detalle=self.ultimo_detalle, estado=s)
                self.nivel = 0
                return "recuperada"
            return None
        self.vacias += 1
        if self.vacias < MUESTRAS_PARA_VACIA:
            return None
        if ahora - self.ultima_accion < ENFRIAMIENTO or self.pedido:
            return "vacia"
        siguiente = min(self.nivel + 1, NIVEL_MAXIMO)
        if self.nivel >= NIVEL_MAXIMO:
            return "vacia"  # ya se hizo todo lo posible
        anotar("vacia", detalle=self.ultimo_detalle, umbral=UMBRAL_VACIA, siguiente_nivel=siguiente, estado=s)
        self.ultima_accion = ahora
        self.nivel = siguiente
        self.pedido = siguiente
        return "vacia"
