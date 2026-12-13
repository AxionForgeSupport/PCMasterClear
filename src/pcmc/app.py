"""Ventana principal de PC Master Clear."""
import os
import sys
import tkinter as tk

import customtkinter as ctk

from . import ayudante, hdr, i18n, icons, instancia, liquid, ui_nav, updates, vigilante
from .i18n import _
from .ui_clean import CleanPage
from .ui_common import (ACCENT, ACTIVE, BG, BORDER, CARD2, MUTED, RECUPERAR, TEXT, YELLOW, Worker,
                        apply_palette, button, c, flush_resize, font, info, setup_styles, solo_eventos_propios)
from .ui_manual import ManualPage
from .ui_pages import AppsPage, DiskPage, DupPage, HistoryPage, RestorePage, StartupPage
from .ui_settings import DONATE_URL, SettingsPage  # noqa: F401  (DONATE_URL: lo usan las pruebas)
from .ui_winapps import WinAppsPage
from .util import APP_NAME, APP_VERSION, is_admin, relaunch_as_admin, resource_path

# (clave, icono (ver icons.py), texto en español, pantalla)
PAGES = [
    ("clean", "clean", "Limpieza", CleanPage),
    ("disk", "disk", "Disco", DiskPage),
    ("dup", "dup", "Duplicados", DupPage),
    ("startup", "startup", "Inicio", StartupPage),
    ("apps", "apps", "Apps", AppsPage),
    ("winapps", "winapps", "Apps de Windows", WinAppsPage),
    ("restore", "restore", "Restauración", RestorePage),
    ("history", "history", "Historial", HistoryPage),
    ("manual", "manual", "Manual de usuario", ManualPage),
]
SETTINGS = ("settings", "settings", "Configuración", SettingsPage)


# La zona del menú con desplazamiento vive en ui_nav (v1.0.32: la usan varias navegaciones)
_SideNav = ui_nav.ScrollNav


def registrar_error(titulo, con_traza=True, traza_fija=None):
    """v1.0.41: anota un error en ProgramData/PCMasterClear/registros/errores.log (fecha, versión, tema y
    el detalle). El programa compilado no tiene consola: sin esto, un error dentro de la ventana no queda en
    ningún lado. Nunca lanza errores."""
    try:
        import datetime
        import traceback
        from .util import data_dir
        traza = (traza_fija if traza_fija is not None else traceback.format_exc()) if con_traza else ""
        if traza.strip() == "NoneType: None":
            traza = ""
        ruta = os.path.join(data_dir(), "registros", "errores.log")
        cabecera = f"--- {datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {APP_NAME} {APP_VERSION}  tema={i18n.THEME}"
        with open(ruta, "a", encoding="utf-8") as f:
            f.write("\n".join([cabecera, titulo, traza, ""]))
    except Exception:  # noqa: BLE001
        pass


def _set_icon(win):
    try:
        win.iconbitmap(resource_path("assets/icon.ico"))
    except Exception:
        pass


def apply_appearance():
    """Carga los colores del tema guardado y el modo de customtkinter que le corresponde (v1.0.32: cinco temas;
    Claro y Glass van sobre el modo claro, Oscuro, Medianoche y Atardecer sobre el oscuro)."""
    ctk.set_appearance_mode(apply_palette(i18n.THEME))


class App(ctk.CTk):
    def __init__(self, admin: bool):
        super().__init__()
        self.admin = admin
        self.geometry("1280x800")
        self.minsize(1100, 680)
        # v1.0.48: ¿el monitor donde abre tiene el HDR encendido? Con HDR el desenfoque del Glass deja la ventana
        # vacía: se decide ANTES de elegir los colores y armar la ventana. Lee el estado real (hdr.py).
        self._hdr_info = None
        self._hdr_job = None
        self._verif_job = None  # v1.0.59: comprobación de que el vidrio con HDR se ve
        self._tapada_avisada = None  # v1.0.60: camino del que ya se anotó «otra ventana la tapa»
        self._actualizar_hdr()
        if liquid.HDR["activo"]:
            apply_appearance()
        # v1.0.34: con el Glass líquido, el fondo negro (vidrio) va ANTES de armar la ventana: así todo lo
        # «transparente» (esquinas redondeadas, áreas que se desplazan) toma ese fondo y no un gris pintado.
        self.configure(fg_color=liquid.color_ventana() if ACTIVE.get("liquid") else BG)
        setup_styles(self)
        _set_icon(self)
        self.after(300, lambda: _set_icon(self))
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        # v1.0.28: el manejador de tamaño de customtkinter solo con los eventos de la ventana (no de cada widget)
        solo_eventos_propios(self)
        # v1.0.42: con el Glass líquido, al mover la ventana (por ejemplo, a otra pantalla), al volver a la vista o al
        # recibir el foco se le pide a Windows que la redibuje: en algunas pantallas se quedaba sin dibujar.
        # El filtro «solo eventos de la propia ventana» se hace en Tcl, igual que solo_eventos_propios (v1.0.28):
        # así los <Configure> de cada widget al arrastrar el borde no pasan por Python.
        self._pos = None
        self._monitor = None          # monitor en el que está la ventana (para detectar que la pasan a otro)
        self._mov_job = None
        self._firma_pantallas = None  # lista de monitores (ids, tamaños, escalas) para detectar que cambió
        self._recup_job = None
        self._recup_ultima = 0.0
        self._fallos_anotados = 0
        self._redibujar_soon = None
        # v1.0.43: si el manejador de tamaño de cualquier widget falla, la ventana se recupera (acomoda de nuevo,
        # redibuja y, si hace falta, se rearma) en vez de quedarse vacía
        RECUPERAR["hook"] = self._al_fallar_el_tamano
        ruta = str(self)
        mover = self.register(lambda x, y: self._al_mover(int(x), int(y)))
        redib = self.register(self._vidrio_redibujar)
        self.tk.call("bind", ruta, "<Configure>", f'+if {{"%W" eq "{ruta}"}} {{{mover} %x %y}}')
        for ev in ("<Map>", "<FocusIn>"):
            self.tk.call("bind", ruta, ev, f'+if {{"%W" eq "{ruta}"}} {{{redib}}}')
        self.side = None
        self.content = None
        # v1.0.25: actualizaciones desde la app
        self.worker = Worker(self)
        self.update_info = None      # updates.Update cuando hay una versión más nueva
        self.update_busy = False     # descargando el instalador
        self._checking = False
        self.update_btn = None
        self._build()
        self.show("clean")
        self._aplicar_vidrio()
        self._precalentar_soon()
        self._tema_bueno = i18n.THEME  # v1.0.41: tema al que volver si un cambio de tema falla
        self._recuperaciones = 0
        # v1.0.44: telemetría (ventana.log y estado.json) y detección de «ventana vacía»
        self.vigilante = None
        if not os.environ.get("PCMC_NO_VIGILANTE"):
            self.after(600, self._iniciar_vigilante)
        # Revisión automática en segundo plano, cuando la ventana ya se ve (nunca retrasa la apertura).
        # PCMC_NO_UPDATE_CHECK=1 la apaga (lo usan las pruebas).
        if not os.environ.get("PCMC_NO_UPDATE_CHECK"):
            self.after(1500, self.check_updates)
        # v1.0.48: el HDR se enciende o se apaga con el programa abierto: se revisa cada 2 s (una consulta barata)
        if hdr.disponible():
            self._hdr_job = self.after(2000, self._vigilar_hdr)

    # ------------------------------------------------------------ armado
    def _build(self):
        self.title(f"{APP_NAME} {APP_VERSION}" + ("" if self.admin else "  " + _("(sin permisos de administrador)")))
        self.update_btn = None  # «Actualizar a la X.Y.Z»: solo existe si hay una versión más nueva
        # v1.0.32: cada tema tiene su navegación (ver ui_nav). Todas tienen las 10 pantallas, el Manual y el pie.
        ui_nav.build(self, i18n.THEME, PAGES, SETTINGS)
        self.pages = {}
        self.current = None
        if self.update_info:  # al cambiar de idioma o de tema se rearma todo: el aviso vuelve a aparecer
            self._show_update_button()

    def _precalentar_soon(self):
        """v1.0.49: con la ventana ya a la vista y sin hacer nada, arma en segundo plano (por trozos, sin congelar) las
        dos pantallas más pesadas: Manual y Configuración. Cuando se abren, ya están listas y salen al instante."""
        if os.environ.get("PCMC_SIN_TROZOS"):
            return
        try:
            self.after(1500, self._precalentar)
        except tk.TclError:
            pass

    def _precalentar(self):
        try:
            if not self.winfo_exists():
                return
            for key in ("manual", "settings"):
                if key not in self.pages:
                    self.page(key)
        except Exception:  # noqa: BLE001  adelantar trabajo nunca debe molestar
            pass

    def rebuild(self, page="clean"):
        """Vuelve a armar toda la ventana (al cambiar de idioma o de tema)."""
        for w in (self.side, getattr(getattr(self, "side", None), "_pcmc_line", None), self.content):
            if w is not None:
                try:
                    w.destroy()
                except tk.TclError:
                    pass
        self._build()
        self.show(page)
        self._precalentar_soon()

    def apply_theme(self):
        """Cambia de tema al instante: colores y navegación (v1.0.32). Se rearma la ventana entera, igual que al
        cambiar de idioma, para que todas las pantallas y el menú usen los colores del tema nuevo.
        v1.0.41: si algo falla a la mitad, la ventana NUNCA se queda vacía: se anota el error y se vuelve al tema
        Oscuro (sin vidrio). Después se comprueba que la ventana quedó armada."""
        anterior = getattr(self, "_tema_bueno", "dark")
        try:
            self._cambiar_tema()
            self._tema_bueno = i18n.THEME
            vigilante.anotar("tema", tema=i18n.THEME, estado=self._estado())
        except Exception:  # noqa: BLE001
            registrar_error("Error al cambiar al tema " + str(i18n.THEME))
            self._volver_a_tema_seguro(anterior)
            return
        self.after(600, self._comprobar_armado)

    def _volver_a_tema_seguro(self, tema):
        """Deja la ventana armada con un tema que funciona (el anterior, o Oscuro), sin el vidrio de Windows."""
        try:
            liquid.desactivar(self)
            liquid.ESTADO["fallo"] = True  # no volver a intentar el vidrio en esta sesión
            i18n.THEME = tema if tema in ("dark", "light", "glass", "medianoche", "atardecer") else "dark"
            i18n.save_settings(theme=i18n.THEME)
            apply_appearance()
            self.configure(fg_color=BG)
            setup_styles(self)
            self.rebuild("settings")
        except Exception:  # noqa: BLE001
            registrar_error("Error al volver a un tema seguro")

    def _comprobar_armado(self):
        """La ventana tiene que tener su menú y su pantalla. Si no (algo falló sin avisar), se vuelve a armar."""
        ok = self._esta_armada()
        if not ok:
            registrar_error("La ventana quedó sin armar después de cambiar de tema", con_traza=False)
            self._volver_a_tema_seguro("dark")
        else:
            liquid.redibujar()

    def destroy(self):
        try:
            if self._hdr_job is not None:
                self.after_cancel(self._hdr_job)
            if getattr(self, "_verif_job", None) is not None:
                self.after_cancel(self._verif_job)
            if getattr(self, "_fundido_job", None) is not None:
                self.after_cancel(self._fundido_job)
        except Exception:  # noqa: BLE001
            pass
        self._hdr_job = self._verif_job = None
        if RECUPERAR.get("hook") == self._al_fallar_el_tamano:
            RECUPERAR["hook"] = None
        if getattr(self, "vigilante", None) is not None:
            self.vigilante.parar()
        super().destroy()

    # ------------------------------------------------------------ telemetría y vigilante (v1.0.44)
    def _estado(self):
        """Estado de la ventana para el registro (una instantánea completa, con la cuenta de widgets)."""
        try:
            return vigilante.estado_de_la_ventana(self)
        except Exception:  # noqa: BLE001
            return {}

    # ------------------------------------------------------------ HDR (v1.0.48)
    def _leer_hdr(self):
        """Estado real del HDR del monitor donde está la ventana (dict de hdr.py) o None si no se pudo saber."""
        try:
            import ctypes
            self.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id()) or self.winfo_id()
            return hdr.hdr_de_ventana(hwnd)
        except Exception:  # noqa: BLE001
            return None

    def _actualizar_hdr(self):
        """Lee el HDR y lo deja en liquid.HDR (lo que decide si el Glass lleva desenfoque), SIN rearmar la ventana.
        Si no se puede leer, se queda como estaba. Devuelve True si el estado cambió."""
        info = self._leer_hdr()
        if info is None:
            return False
        self._hdr_info = info
        nuevo = bool(info.get("hdr"))
        cambio = nuevo != liquid.HDR["activo"]
        liquid.HDR["activo"], liquid.HDR["monitor"] = nuevo, info.get("monitor")
        return cambio

    def _revisar_hdr(self, motivo=""):
        """Al arrancar (ver __init__), al mover la ventana entre monitores, al cambiar de tema y cada 2 s: si el HDR del
        monitor de la ventana cambió, el Glass cambia de camino: con HDR usa el fondo oficial de Windows 11 (Mica) y sin
        HDR el acento acrílico de siempre (v1.0.56; en la 1.0.48 a 1.0.55 con HDR quedaba el vidrio plano). Si el fondo
        del sistema no se puede usar, queda el vidrio plano solo mientras haya HDR.
        Solo actúa sobre el Glass y respeta el interruptor manual: con el desenfoque apagado a mano nada cambia."""
        if not self._actualizar_hdr():
            return False
        liquid.HDR["inconclusos"] = 0  # v1.0.60: otro monitor u otro estado del HDR: cuenta nueva
        if liquid.HDR["activo"] and (liquid.HDR["descartados"] or liquid.HDR["sistema_fallo"]):
            # v1.0.59: otro monitor con HDR (o el HDR se volvió a encender): se vuelve a probar todo, no se queda
            # trabado lo que falló antes
            vigilante.anotar("hdr_reintento", motivo=motivo, antes=liquid.reiniciar_hdr())
        glass = i18n.THEME == "glass" and liquid.disponible()
        camino = None
        if glass and liquid.activo(self):
            # mismo Glass con vidrio, pero otro camino: quitar el anterior y poner el que corresponde al HDR de ahora
            liquid.desactivar(self)
            self.update_idletasks()
            if liquid.activar(self):
                self.configure(fg_color=liquid.color_ventana())
                self.update_idletasks()
                liquid.redibujar()
                camino = liquid.ESTADO.get("modo")
                self._programar_verificacion()
        debe = i18n.THEME == "glass" and liquid.disponible()  # si el fondo del sistema falló, ya no
        rearmar = debe != bool(ACTIVE.get("liquid"))
        info = self._hdr_info or {}
        vigilante.anotar("hdr", motivo=motivo, monitor=info.get("monitor"), hdr=bool(info.get("hdr")),
                         soportado=info.get("soportado"), valor=info.get("valor"), tema=i18n.THEME,
                         vidrio_antes=bool(ACTIVE.get("liquid")), vidrio_despues=debe, rearmar=rearmar,
                         camino=camino, sistema_fallo=bool(liquid.HDR.get("sistema_fallo")),
                         vidrio_hdr=liquid.resumen(), estado=self._estado())
        if rearmar:
            self.apply_theme()  # rearma con la paleta que toque (plana o líquida) y lo anota
        return rearmar

    def _vigilar_hdr(self):
        self._hdr_job = None
        try:
            if self.winfo_exists():
                self._revisar_hdr("revisión periódica")
                if liquid.toca_reintentar():  # v1.0.59: lo descartado con HDR no queda trabado toda la sesión
                    self._reintentar_vidrio_hdr("reintento periódico")
        except Exception:  # noqa: BLE001
            pass
        try:
            self._hdr_job = self.after(2000, self._vigilar_hdr)
        except Exception:  # noqa: BLE001  (la ventana ya no existe)
            pass

    # ------------------------------------------------------------ vidrio con HDR (v1.0.59)
    VERIFICAR_MS = 900  # tiempo para que Windows componga el material antes de mirarlo
    TAPADA_MS = 5000    # v1.0.60: con otra ventana encima (un juego) no se mide: se vuelve a mirar en 5 s

    def _programar_verificacion(self, ms=None):
        """Con HDR, después de poner un camino: comprobar (con la ventana ya compuesta) que se ve de verdad."""
        if not liquid.HDR["activo"] or os.environ.get("PCMC_NO_VERIFICAR_VIDRIO"):
            return
        try:
            if self._verif_job is not None:
                self.after_cancel(self._verif_job)
            self._verif_job = self.after(ms or self.VERIFICAR_MS, self._verificar_vidrio_hdr)
        except Exception:  # noqa: BLE001
            self._verif_job = None

    def _medir_vidrio(self):
        """Lo que pinta la app frente a lo que se ve en pantalla (vigilante.medir_material), o None.
        v1.0.60: {"tapada": True} si otra ventana tapa la nuestra (no se mide: la captura vería la otra ventana), y
        lo que pinta la app se pide SIN lo que compone Windows (PW_SOLO_LA_APP): con PW_RENDERFULLCONTENT y Mica el
        negro de la llave salía gris y los huecos daban siempre 0 (la 1.0.59 nunca podía juzgar)."""
        import ctypes
        self.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(self.winfo_id()) or self.winfo_id()
        r = vigilante._rect(hwnd)
        w, h = r[2] - r[0], r[3] - r[1]
        if w < 300 or h < 250 or self.state() == "iconic":
            return None
        if vigilante.ventana_tapada(hwnd, tuple(r)):
            return {"tapada": True}
        app_img = vigilante.imprimir_ventana(hwnd, w, h, vigilante.PW_SOLO_LA_APP)
        if app_img is None:
            return None
        return vigilante.medir_material(app_img, vigilante.capturar_pantalla(tuple(r)))

    def _verificar_vidrio_hdr(self):
        """Comprueba que el camino puesto con HDR SE VE (no solo que Windows devolvió 0). Si no se ve, prueba el
        siguiente. Todo queda en ventana.log (evento vidrio_camino) con los códigos de retorno.
        v1.0.60: un resultado que no puede juzgar (se_ve None) ya no se da por bueno: se vuelve a medir y, tras
        liquid.INCONCLUSOS_MAX mediciones seguidas sin poder juzgar, cuenta como «no se ve» y se prueba el siguiente
        camino. Con otra ventana encima no se mide ni se cuenta (se vuelve a mirar en TAPADA_MS)."""
        self._verif_job = None
        try:
            if not self.winfo_exists() or not liquid.HDR["activo"]:
                return
            if not (ACTIVE.get("liquid") and liquid.activo(self)):
                return
            modo = liquid.ESTADO.get("modo")
            if modo == "acrilico" and liquid.HDR["activo"]:
                # v1.0.64: con HDR el acento acrílico se pone directo. La verificación temprana (a los 0,9 s) lo
                # descartaba antes de que Windows terminara de componer el desenfoque: no se mide ni se descarta.
                return
            medida, se_ve = None, True
            if modo in liquid.MATERIALES_HDR:
                try:
                    medida = self._medir_vidrio()
                except Exception:  # noqa: BLE001
                    medida = None
                if medida and medida.get("tapada"):
                    if self._tapada_avisada != modo:  # se anota una vez por camino, no cada 5 s
                        self._tapada_avisada = modo
                        vigilante.anotar("vidrio_camino", camino=modo, se_ve=None, tapada=True,
                                         motivo="otra ventana tapa la de la app: no se mide ni se cuenta",
                                         vidrio_hdr=liquid.resumen())
                    self._programar_verificacion(self.TAPADA_MS)
                    return
                se_ve = vigilante.material_se_ve(medida)
            self._tapada_avisada = None
            liquid.ESTADO["se_ve"] = se_ve
            motivo = None
            if se_ve is None:
                liquid.HDR["inconclusos"] = int(liquid.HDR.get("inconclusos", 0)) + 1
                motivo = vigilante.motivo_inconcluso(medida)
            else:
                liquid.HDR["inconclusos"] = 0
            n = liquid.HDR["inconclusos"]
            vigilante.anotar("vidrio_camino", camino=modo, se_ve=se_ve, medida=medida, inconclusos=n,
                             inconclusos_max=liquid.INCONCLUSOS_MAX, motivo=motivo, vidrio_hdr=liquid.resumen(),
                             estado=self._estado())
            if se_ve is False:
                self._siguiente_camino_hdr(modo, "no se ve")
            elif se_ve is None:
                if n >= liquid.INCONCLUSOS_MAX:
                    self._siguiente_camino_hdr(
                        modo, f"no se puede juzgar ({n} mediciones inconclusas seguidas: {motivo})")
                else:
                    self._programar_verificacion()  # se vuelve a medir: un inconcluso no se da por bueno
        except Exception:  # noqa: BLE001
            registrar_error("Error al comprobar el vidrio con HDR")

    def _siguiente_camino_hdr(self, modo, motivo):
        """Descarta el camino de ahora y pone el siguiente de liquid.CAMINOS_HDR (al final, el vidrio dibujado)."""
        n_antes = int(liquid.HDR.get("inconclusos", 0))
        liquid.HDR["inconclusos"] = 0  # v1.0.60: camino nuevo, cuenta nueva
        liquid.descartar(modo)
        liquid.desactivar(self)
        self.update_idletasks()
        ok = liquid.activar(self)
        nuevo = liquid.ESTADO.get("modo")
        vigilante.anotar("vidrio_cambio_de_camino", antes=modo, despues=nuevo if ok else "plano", motivo=motivo,
                         inconclusos_antes=n_antes, vidrio_hdr=liquid.resumen())
        if not ok:
            self.apply_theme()  # ni el vidrio dibujado: vidrio plano (rearma con la paleta plana)
            return
        self.configure(fg_color=liquid.color_ventana())
        if nuevo == "dibujado":  # los marcos «transparentes» toman el fondo nuevo al rearmarse
            self.rebuild(self.current or "clean")
        self.update_idletasks()
        liquid.redibujar()
        self._programar_verificacion()

    def _reintentar_vidrio_hdr(self, motivo):
        """Vuelve a probar con HDR los caminos descartados (desde el primero: Mica)."""
        vigilante.anotar("hdr_reintento", motivo=motivo, antes=liquid.reiniciar_hdr())
        if i18n.THEME != "glass" or not i18n.VIDRIO or not liquid.disponible():
            return
        if ACTIVE.get("liquid") and liquid.activo(self):
            antes = liquid.ESTADO.get("modo")
            liquid.desactivar(self)
            self.update_idletasks()
            if liquid.activar(self):
                self.configure(fg_color=liquid.color_ventana())
                if antes == "dibujado" and liquid.ESTADO.get("modo") != "dibujado":
                    self.rebuild(self.current or "clean")
                self.update_idletasks()
                liquid.redibujar()
                self._programar_verificacion()
        else:
            self.apply_theme()  # estaba en vidrio plano: rearma con el Glass líquido

    def _monitores(self):
        """Lista de monitores (rectángulo, si es el principal y su escala) para el registro de arranque."""
        out = []
        try:
            import ctypes
            from ctypes import wintypes
            u = ctypes.windll.user32

            class MI(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD), ("rc", wintypes.RECT), ("work", wintypes.RECT),
                            ("flags", wintypes.DWORD), ("dev", ctypes.c_wchar * 32)]
            proto = ctypes.WINFUNCTYPE(wintypes.BOOL, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(wintypes.RECT),
                                       wintypes.LPARAM)

            def cb(h, _hdc, _r, _l):
                mi = MI()
                mi.cb = ctypes.sizeof(MI)
                u.GetMonitorInfoW(ctypes.c_void_p(h), ctypes.byref(mi))
                sf = wintypes.UINT()
                ctypes.windll.shcore.GetScaleFactorForMonitor(ctypes.c_void_p(h), ctypes.byref(sf))
                out.append({"id": hex(h or 0), "rect": [mi.rc.left, mi.rc.top, mi.rc.right, mi.rc.bottom],
                            "principal": bool(mi.flags & 1), "escala": sf.value})
                return True
            u.EnumDisplayMonitors(None, None, proto(cb), 0)
        except Exception:  # noqa: BLE001
            pass
        return out

    def _vigilar_pantallas(self):
        """v1.0.44: la configuración de pantallas de la PC cambia con el programa abierto (otra resolución, un monitor
        que se apaga o se enciende, una pantalla virtual como la de Parsec). Se anota y la ventana se recupera."""
        import json
        firma = json.dumps(self._monitores(), sort_keys=True)
        if self._firma_pantallas is None:
            self._firma_pantallas = firma
            return
        if firma != self._firma_pantallas:
            antes, self._firma_pantallas = self._firma_pantallas, firma
            vigilante.anotar("pantallas_cambiaron", antes=json.loads(antes), ahora=json.loads(firma),
                             estado=self._estado())
            self._programar_recuperacion("Cambió la configuración de las pantallas")

    def _iniciar_vigilante(self):
        """Ya con la ventana a la vista: anota el arranque y pone en marcha el hilo vigilante."""
        try:
            import sys
            self._monitor = self._monitor_actual()
            vigilante.anotar("arranque", frozen=bool(getattr(sys, "frozen", False)), exe=sys.executable,
                             admin=self.admin, monitores=self._monitores(), hdr=self._hdr_info,
                             estado=self._estado())
            self._revisar_hdr("arranque")  # ya con la ventana en su sitio definitivo
            if ACTIVE.get("liquid"):
                self._fundido()  # v1.0.64: entrada suave con el Glass
                # v1.0.64: al abrir, Windows no compone bien el material con HDR hasta que la ventana se repinta (en la
                # prueba, la respuesta del fondo llegaba recién al mover la ventana): se repasa el vidrio dos veces
                self.after(600, self._repasar_vidrio)
                self.after(1500, self._repasar_vidrio)
            self.vigilante = vigilante.Vigilante(self)
            self.vigilante.iniciar()
        except Exception:  # noqa: BLE001
            registrar_error("No se pudo iniciar el vigilante de la ventana")

    def _recuperar_por_vacio(self, nivel, detalle):
        """El vigilante vio la ventana vacía (solo fondo desenfocado). Pasos, de menos a más:
        1) acomodar de nuevo y redibujar; 2) rearmar la ventana; 3) quitar y volver a poner el vidrio;
        4) apagar el vidrio en esta sesión (Glass plano). Cada paso se anota con el estado."""
        self._recuperaciones += 1
        antes = self._estado()
        modo = liquid.ESTADO.get("modo")
        if liquid.HDR["activo"] and modo in liquid.MATERIALES_HDR:
            # v1.0.56/59: con HDR el material de Windows dejó la ventana vacía: se descarta y se prueba el siguiente
            # camino (al final, el vidrio dibujado por la app). Nunca vidrio plano en silencio.
            vigilante.anotar("hdr_fondo_sistema_vacio", nivel=nivel, detalle_en_pantalla=detalle, camino=modo,
                             vidrio_hdr=liquid.resumen(), estado=antes)
            try:
                self._siguiente_camino_hdr(modo, "el vigilante vio la ventana vacía")
            except Exception:  # noqa: BLE001
                registrar_error("Error al cambiar de camino del vidrio con HDR")
            vigilante.anotar("recuperacion_hecha", nivel=nivel, estado=self._estado())
            return
        pantalla = None
        try:  # lo que la ventana dibuja de sí misma frente a lo que se ve: dice si el fallo es de la app o del vidrio
            r = antes.get("rect")
            if r and antes.get("hwnd"):
                img = vigilante.imprimir_ventana(antes["hwnd"], r[2] - r[0], r[3] - r[1])
                if img is not None:
                    pantalla = round(vigilante.detalle_de(vigilante.recortar_cliente(img)), 2)
        except Exception:  # noqa: BLE001
            pass
        vigilante.anotar("recuperacion", nivel=nivel, detalle_en_pantalla=detalle, detalle_que_pinta_la_app=pantalla,
                         estado=antes)
        try:
            if nivel == 1:
                self._recuperar_ventana("ventana vacía (vigilante)", forzar=True)
            elif nivel == 2:
                self.rebuild(self.current or "clean")
                self._aplicar_vidrio()
            elif nivel == 3:
                liquid.desactivar(self)
                self.update_idletasks()
                liquid.ESTADO["fallo"] = False
                liquid.activar(self)
                self.configure(fg_color=liquid.color_ventana() if ACTIVE.get("liquid") else BG)
                self.update_idletasks()
                flush_resize()
                liquid.redibujar()
            else:
                liquid.desactivar(self)
                liquid.ESTADO["fallo"] = True  # Glass plano el resto de la sesión
                self._volver_a_tema_seguro(i18n.THEME if i18n.THEME in i18n.THEMES else "dark")
            self.update_idletasks()
        except Exception:  # noqa: BLE001
            registrar_error(f"Error en el paso {nivel} de la recuperación de la ventana vacía")
        vigilante.anotar("recuperacion_hecha", nivel=nivel, estado=self._estado())

    def report_callback_exception(self, exc, val, tb):
        """v1.0.41: los errores dentro de la ventana (por ejemplo, al pulsar un botón) se anotan en errores.log."""
        import traceback
        registrar_error("Error dentro de la ventana",
                        traza_fija="".join(traceback.format_exception(exc, val, tb)))
        if sys.stderr is not None:
            super().report_callback_exception(exc, val, tb)

    def _al_mover(self, x, y):
        pos = (x, y)
        if pos == self._pos:
            return
        self._pos = pos
        liquido = bool(ACTIVE.get("liquid"))
        if liquido:
            if self._redibujar_soon is None:
                from .ui_common import Coalescer
                self._redibujar_soon = Coalescer(self, self._vidrio_redibujar)
            self._redibujar_soon()
        # v1.0.44: cada cambio de monitor queda en ventana.log (con el estado de la ventana), con cualquier tema
        mon = self._monitor_actual()
        if mon is not None and mon != self._monitor:
            antes, self._monitor = self._monitor, mon
            if antes is not None:
                vigilante.anotar("monitor", antes=hex(antes or 0), ahora=hex(mon or 0), pos=[x, y],
                                 estado=self._estado())
                self._revisar_hdr("la ventana cambió de monitor")  # v1.0.48: el HDR es de cada monitor
                liquido = bool(ACTIVE.get("liquid"))
                # v1.0.43: si la ventana pasó a OTRO monitor, no basta con repintar: hay que acomodar todo de nuevo
                if liquido:
                    self._fundido()  # v1.0.64: que no se vea el momento oscuro mientras Windows prepara el material
                    self.after(150, self._repintar_tras_cambio)  # v1.0.65: el contenido se vuelve a dibujar
                    self._programar_recuperacion("La ventana cambió de monitor")
        if self._mov_job is None:  # y cuando se queda quieta (no en cada paso del arrastre)
            self._mov_job = self.after(400, self._anotar_movimiento)

    def _anotar_movimiento(self):
        self._mov_job = None
        if getattr(self, "vigilante", None) is not None:
            vigilante.anotar("mover", pos=list(self._pos or []), estado=self._estado())

    def _monitor_actual(self):
        """Identificador del monitor donde está la ventana (None si no se puede saber)."""
        try:
            import ctypes
            u = ctypes.windll.user32
            u.MonitorFromWindow.restype = ctypes.c_void_p
            hwnd = u.GetParent(self.winfo_id()) or self.winfo_id()
            return u.MonitorFromWindow(hwnd, 2)  # MONITOR_DEFAULTTONEAREST
        except Exception:  # noqa: BLE001
            return None

    def _al_fallar_el_tamano(self, motivo):
        """Lo llama el manejador de tamaño de un widget cuando falla (ver ui_common._eventos_de_tamano_ligeros)."""
        try:
            if self._fallos_anotados < 5:  # se anotan los primeros: si es una ráfaga, no se llena el registro
                self._fallos_anotados += 1
                registrar_error(motivo)
            self._programar_recuperacion(motivo)
        except Exception:  # noqa: BLE001  (la ventana ya no existe)
            pass

    def _programar_recuperacion(self, motivo):
        """Una sola recuperación por ráfaga de eventos: se hace cuando la ventana se queda quieta (200 ms)."""
        if self._recup_job is not None:
            return
        self._recup_job = self.after(200, lambda: self._recuperar_ventana(motivo))

    def _esta_armada(self):
        try:
            return bool(self.side is not None and self.side.winfo_exists() and self.content is not None
                        and self.content.winfo_exists() and self.current in self.pages
                        and self.pages[self.current].winfo_manager())  # empaquetada
        except tk.TclError:
            return False

    def _recuperar_ventana(self, motivo="", forzar=False):
        """v1.0.43: deja la ventana bien puesta después de un cambio de monitor o de un fallo del manejador de tamaño:
        1) acomoda todo de nuevo ya (los ajustes pendientes que no se hicieron), 2) vuelve a poner el vidrio de
        Windows y redibuja la ventana entera, 3) si la ventana no quedó armada, la rearma con el mismo tema.
        Nunca lanza errores y nunca hace más de una recuperación por segundo."""
        import time
        self._recup_job = None
        try:
            if not self.winfo_exists():
                return
            ahora = time.monotonic()
            if not forzar and ahora - self._recup_ultima < 1.0:
                return
            self._recup_ultima = ahora
            self._recuperaciones += 1
            if getattr(self, "vigilante", None) is not None:  # v1.0.44: también cuando todo sale bien
                vigilante.anotar("recuperar_ventana", motivo=motivo, estado=self._estado())
            self.update_idletasks()
            flush_resize()
            try:  # customtkinter baja la opacidad al cambiar de escala de monitor: que no se quede así
                if float(self.attributes("-alpha")) < 1.0 and not getattr(self, "_fundiendo", False):
                    self.attributes("-alpha", 1.0)  # v1.0.64: no corta el fundido de entrada si está en curso
            except (tk.TclError, ValueError):
                pass
            if ACTIVE.get("liquid"):
                liquid.reaplicar(self)
            if not self._esta_armada():
                registrar_error("La ventana quedó sin armar (" + str(motivo) + "): se vuelve a armar", con_traza=False)
                self.rebuild(self.current or "clean")
                self._aplicar_vidrio()
            self.update_idletasks()
            flush_resize()
            liquid.redibujar()
        except Exception:  # noqa: BLE001
            registrar_error("Error al recuperar la ventana")
            try:
                self._volver_a_tema_seguro("dark")
            except Exception:  # noqa: BLE001
                pass

    def _vidrio_redibujar(self):
        if ACTIVE.get("liquid") and liquid.activo():
            liquid.redibujar()

    def _repintar_tras_cambio(self):
        """v1.0.65: tras pasar la ventana a otra pantalla con el Glass, vuelve a armar el contenido y repinta todo (el
        vidrio se queda como está). Sin esto, el vidrio podía verse con la ventana sin contenido. Nunca lanza errores."""
        try:
            if self.winfo_exists() and ACTIVE.get("liquid"):
                self.update_idletasks()
                self.rebuild(self.current or "clean")
                liquid.redibujar()
        except Exception:  # noqa: BLE001
            registrar_error("No se pudo repintar la ventana tras cambiar de pantalla")

    def _repasar_vidrio(self):
        """v1.0.64: vuelve a poner el vidrio y lo redibuja (sin cambiar de camino). Nunca lanza errores."""
        try:
            if self.winfo_exists() and ACTIVE.get("liquid") and liquid.activo(self):
                liquid.reaplicar(self)
        except Exception:  # noqa: BLE001
            pass

    FUNDIDO_MS = 280  # v1.0.64: duración del fundido de entrada (al abrir y al cambiar de pantalla)

    def _fundido(self, desde=0.0):
        """v1.0.64: fundido suave de `desde` a opaco, para que no se vea el momento oscuro mientras Windows prepara
        el material al abrir o al pasar la ventana a otra pantalla. Nunca lanza errores."""
        try:
            if not self.winfo_exists():
                return
            if getattr(self, "_fundido_job", None) is not None:
                self.after_cancel(self._fundido_job)
                self._fundido_job = None
            pasos = 8
            self._fundiendo = True

            def paso(i):
                self._fundido_job = None
                try:
                    a = desde + (1.0 - desde) * i / pasos
                    self.attributes("-alpha", max(0.05, min(1.0, a)))
                    if i < pasos:
                        self._fundido_job = self.after(self.FUNDIDO_MS // pasos, paso, i + 1)
                    else:
                        self._fundiendo = False
                except Exception:  # noqa: BLE001
                    self._fundiendo = False
            paso(0)
        except Exception:  # noqa: BLE001
            self._fundiendo = False

    def _cambiar_tema(self):
        self._actualizar_hdr()  # v1.0.48: el HDR de ahora decide si el Glass lleva desenfoque
        self._entrada_para = None  # v1.0.45: la animación de entrada del menú se repite al elegir un tema
        apply_appearance()
        if not ACTIVE.get("liquid") and liquid.activo(self):
            liquid.desactivar(self)  # se sale del Glass líquido: fuera el desenfoque de Windows
        # v1.0.34: con el Glass líquido, el fondo negro (vidrio) va ANTES de armar la ventana: así todo lo
        # «transparente» (esquinas redondeadas, áreas que se desplazan) toma ese fondo y no un gris pintado.
        self.configure(fg_color=liquid.color_ventana() if ACTIVE.get("liquid") else BG)
        setup_styles(self)
        self.rebuild(self.current or "clean")
        self._aplicar_vidrio()

    def _aplicar_vidrio(self):
        """v1.0.33: con el Glass líquido, pone el desenfoque acrílico real de Windows detrás de la ventana y pinta
        su fondo de negro puro (donde Windows muestra el vidrio). Si Windows no lo permite, vuelve al Glass plano
        de la 1.0.32 sin errores: el efecto es un extra, nunca un requisito para abrir."""
        if not ACTIVE.get("liquid"):
            return False
        if liquid.activo(self) or liquid.activar(self):
            self.configure(fg_color=liquid.color_ventana())
            self._programar_verificacion()
            return True
        # Falló: liquid.disponible() ya da False, así que esto carga el Glass plano y rearma la ventana
        apply_appearance()
        self.configure(fg_color=BG)
        setup_styles(self)
        self.rebuild(self.current or "clean")
        return False

    # ------------------------------------------------------------ navegación
    def page(self, key):
        if key not in self.pages:
            cls = next(cl for k, _i, _l, cl in PAGES + [SETTINGS] if k == key)
            self.pages[key] = cls(self.content, self)
        return self.pages[key]

    def show(self, key):
        if self.current and self.current in self.pages:
            self.pages[self.current].pack_forget()
        p = self.page(key)
        p.pack(fill="both", expand=True)
        self.current = key
        self._restyle_nav(key)
        if hasattr(p, "on_show"):
            p.on_show()

    def _restyle_nav(self, key):
        """Marca el botón de la pantalla activa. Seleccionado: el color de acento (en Glass, un fondo «escarchado»
        con el icono y el texto en azul); al pasar el puntero solo se oscurece un poco. Los demás: el resaltado
        de siempre."""
        look = self._nav_look
        for k, b in self.nav.items():
            # v1.0.37: los botones que se dibujan solos (la barra curva de Medianoche) saben marcarse ellos mismos
            style = getattr(b, "_pcmc_style", None)
            if style is not None:
                try:
                    style(k == key)
                except tk.TclError:
                    pass
                continue
            # Los menús con colores propios (la barra de cuero de Atardecer) dicen cómo se ve un botón sin elegir
            idle = getattr(b, "_pcmc_idle", None) or {"hover": CARD2, "text": TEXT, "icon": "text"}
            try:
                b.configure(fg_color=look["fg"] if k == key else "transparent",
                            hover_color=look["hover"] if k == key else idle["hover"],
                            text_color=look["text"] if k == key else idle["text"],
                            image=icons.icon(b._pcmc_icon, b._pcmc_size, look["icon"] if k == key else idle["icon"]))
            except tk.TclError:
                pass

    def refresh_history(self):
        if "history" in self.pages:
            self.pages["history"].refresh()

    # ------------------------------------------------------------ actualizaciones (v1.0.25)
    def update_text(self):
        if self.update_busy:
            return _("Descargando…")
        return _("Actualizar a la {v}", v=self.update_info.version) if self.update_info else ""

    def check_updates(self, on_done=None):
        """Revisa GitHub en segundo plano. on_done(estado, update) con estado "new" / "latest" / "error".
        Sin on_done (revisión al abrir) un error no muestra nada: la app sigue normal."""
        if self._checking:
            if on_done:
                on_done("busy", None)
            return
        self._checking = True

        def work():
            try:
                return ("ok", updates.check())
            except Exception:  # noqa: BLE001  sin internet, GitHub no responde, respuesta mal formada
                return ("error", None)

        def done(r):
            self._checking = False
            kind, upd = r
            if kind == "ok":
                if not self.update_busy:
                    self.update_info = upd
                    self._show_update_button() if upd else self._hide_update_button()
                    self._settings_refresh()
                kind = "new" if upd else "latest"
            if on_done:
                on_done(kind, self.update_info if kind == "new" else None)
        self.worker.start(work, done, lambda e: done(("error", None)))

    def _show_update_button(self):
        try:
            if self.update_btn is not None and self.update_btn.winfo_exists():
                self._update_btn_text(self.update_text())
                self.update_btn.configure(state="disabled" if self.update_busy else "normal")
                return
        except tk.TclError:
            pass
        # v1.0.26: en la barra lateral, último elemento del menú, debajo de «Manual de usuario».
        # v1.0.32: cada navegación lo pone en su sitio (en las de solo iconos es un icono verde con su nombre).
        self.update_btn = self._place_update()
        if self.update_busy:
            self.update_btn.configure(state="disabled")

    def _update_btn_text(self, text):
        """Texto del botón de actualizar (en los de solo icono va en el nombre que sale al pasar el mouse)."""
        b = self.update_btn
        if b is None:
            return
        if getattr(b, "_pcmc_compact", False):
            tip = getattr(b, "_pcmc_tip", None)
            if tip is not None:
                tip.set_text(text)
        else:
            b.configure(text=text)

    def _hide_update_button(self):
        try:
            if self.update_btn is not None and self.update_btn.winfo_exists():
                self.update_btn.destroy()
        except tk.TclError:
            pass
        self.update_btn = None
        self._nav_dots(False)

    def _settings_refresh(self):
        p = self.pages.get("settings")
        if p is not None and hasattr(p, "refresh_update"):
            try:
                p.refresh_update()
            except tk.TclError:
                pass

    def _set_update_state(self, text=None):
        """Aplica el estado (texto y habilitado) al botón de la barra lateral y al de Configuración."""
        if self.update_info:
            self._show_update_button()
            if text and self.update_btn is not None:
                self._update_btn_text(text)
        self._settings_refresh()
        p = self.pages.get("settings")
        if text and p is not None and getattr(p, "update_btn", None) is not None:
            try:
                p.update_btn.configure(text=text)
            except tk.TclError:
                pass

    def start_update(self):
        """Descarga el instalador de la versión nueva a la carpeta temporal y lo verifica (tamaño y, si la release
        lo trae, SHA-256). v1.0.29: la app se cierra y un ayudante aparte instala cuando ya está cerrada."""
        u = self.update_info
        if not u or self.update_busy:
            return
        clean = self.pages.get("clean")
        if clean is not None and getattr(clean, "busy", False):
            info(self, _("Espera un momento"), _("Hay una limpieza o un análisis en curso. Actualiza cuando termine."))
            return
        self.update_busy = True
        self._set_update_state()
        last = {"p": -1}

        def progress(got, total):
            pct = int(got * 100 / total) if total else 0
            if pct != last["p"]:
                last["p"] = pct
                self.worker.post(self._set_update_state, _("Descargando… {p}%", p=pct))

        def work():
            try:
                return updates.download(u, progress)
            except updates.HashMismatch:  # el archivo ya se borró
                return "hash"
            except Exception:  # noqa: BLE001  tamaño distinto, sin internet, etc. (el archivo ya se borró)
                return None
        self.worker.start(work, self._update_downloaded, lambda e: self._update_downloaded(None))

    def _update_failed(self, text):
        self.update_busy = False
        self._set_update_state()
        info(self, _("No se pudo actualizar"), text)

    def _update_downloaded(self, path):
        if path == "hash":
            self._update_failed(_("El instalador descargado no coincide con el publicado (falló la verificación "
                                  "SHA-256). Se borró y no se instaló nada. Inténtalo de nuevo más tarde."))
            return
        if not path:
            self._update_failed(_("La descarga falló, inténtalo de nuevo."))
            return
        try:
            # v1.0.29: el ayudante espera a que la app se cierre del todo y recién entonces corre el instalador
            ayudante.start_helper(path)
        except OSError:
            self._update_failed(_("El instalador se descargó, pero no se pudo iniciar la actualización. "
                                  "Inténtalo de nuevo."))
            return
        self.after(300, self.destroy)


def admin_gate() -> bool | None:
    """Explica por qué se piden permisos y lanza el aviso de Windows (UAC).
    Devuelve None: el programa se reabre como administrador, o se cerró este aviso."""
    res = {"v": None}
    w = ctk.CTk()
    w.title(APP_NAME)
    w.configure(fg_color=BG)
    w.resizable(False, False)
    _set_icon(w)
    w.after(300, lambda: _set_icon(w))
    ctk.CTkLabel(w, text="  PC Master Clear", image=icons.icon("sparkles", 28, "accent"), compound="left",
                 font=font(22, "bold"), text_color=TEXT).pack(anchor="w", padx=26,
                                                                                           pady=(22, 4))
    ctk.CTkLabel(w, text=_("Se necesitan permisos de administrador"), font=font(15, "bold"), text_color=ACCENT).pack(
        anchor="w", padx=26)
    ctk.CTkLabel(w, text=_(
        "Varias limpiezas tocan carpetas de Windows (temporales del sistema, restos de Windows Update, "
        "registros, Prefetch) y antes de limpiar se crea un punto de restauración. Para todo eso Windows "
        "pide permiso de administrador.\n\n"
        "Al presionar «Continuar», Windows te mostrará un aviso: elige «Sí».\n"
        "Nada se borra sin que tú veas la lista y presiones «Limpiar»."),
        font=font(13), text_color=MUTED, justify="left", wraplength=480).pack(anchor="w", padx=26, pady=(8, 12))
    dont_show = ctk.BooleanVar(value=False)
    ctk.CTkCheckBox(w, text=_("No mostrar de nuevo"), variable=dont_show, font=font(12), text_color=MUTED,
                    fg_color=ACCENT, hover_color=ACCENT, border_color=BORDER, checkbox_width=20,
                    checkbox_height=20).pack(anchor="w", padx=26, pady=(0, 14))

    def remember():
        # Solo oculta este aviso informativo; la seguridad no cambia
        if dont_show.get():
            i18n.save_settings(show_admin_notice=False)
    row = ctk.CTkFrame(w, fg_color="transparent")
    row.pack(fill="x", padx=26, pady=(0, 10))
    msg = ctk.CTkLabel(w, text="", font=font(12), text_color=YELLOW, wraplength=480, justify="left")
    msg.pack(anchor="w", padx=26, pady=(0, 16))

    def go():
        remember()
        if relaunch_as_admin():
            res["v"] = None  # el programa se abre de nuevo como administrador
            w.destroy()
        else:
            msg.configure(text=_("No se dieron los permisos. Puedes intentarlo otra vez."))

    # v1.0.14: un solo botón, centrado (se quitó «Abrir solo para ver»)
    button(row, _("Continuar"), go, "primary", width=170, height=40).pack(anchor="center")
    w.update_idletasks()
    x = (w.winfo_screenwidth() - w.winfo_reqwidth()) // 2
    y = (w.winfo_screenheight() - w.winfo_reqheight()) // 3
    w.geometry(f"+{x}+{y}")
    w.mainloop()
    return res["v"]


def _anotar_sin_atrapar(tipo, valor, tb):
    import traceback
    registrar_error("Error sin atrapar", traza_fija="".join(traceback.format_exception(tipo, valor, tb)))


def main():
    # v1.0.41: cualquier error que no se atrape queda anotado en registros/errores.log
    sys.excepthook = _anotar_sin_atrapar
    # v1.0.27: una sola copia. Si ya hay una abierta, se trae al frente y esta no abre nada.
    lock = instancia.adquirir()
    if lock == instancia.OCUPADO:
        instancia.traer_al_frente()
        return
    i18n.load_settings()
    apply_appearance()
    ctk.set_default_color_theme("dark-blue")
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PCMasterClear.App.1")
    except Exception:
        pass
    admin = is_admin()
    if not admin:
        # Se suelta antes de pedir permisos: la copia que se reabre como administrador tiene que poder tomarlo
        instancia.soltar(lock)
        if i18n.SHOW_ADMIN_NOTICE:
            r = admin_gate()
            if r is None:
                sys.exit(0)
        elif relaunch_as_admin():
            # Sin el aviso informativo: Windows pide el permiso (UAC) directamente
            sys.exit(0)
        # Si no se dio el permiso, se abre en modo "solo ver"
        lock = instancia.adquirir()
        if lock == instancia.OCUPADO:
            instancia.traer_al_frente()
            return
    try:
        App(admin).mainloop()
    finally:
        # Al cerrarse (también para dejar paso al instalador de una actualización) el bloqueo queda libre
        instancia.soltar(lock)

__all__ = ["App", "main", "c"]
