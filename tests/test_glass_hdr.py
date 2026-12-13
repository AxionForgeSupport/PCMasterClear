"""v1.0.56 / v1.0.59 / v1.0.60: Glass con HDR que SE VE.

v1.0.60: un resultado que no puede juzgar (se_ve None) ya no se da por bueno: tras liquid.INCONCLUSOS_MAX mediciones
seguidas cuenta como «no se ve» y se prueba el siguiente camino (TestInconclusos, sin pantalla). Lo que pinta la app
se mide sin lo que compone Windows (PrintWindow sin PW_RENDERFULLCONTENT): con Mica, el negro de la llave salía gris.

v1.0.59: con HDR, Tk pinta con GDI (alfa 0) y Windows deja esos píxeles transparentes: la ventana quedaba vacía o
negra aunque el Mica «se aplicara». Ahora, con HDR, la ventana usa la llave de color (el negro del fondo transparente,
lo demás opaco) y se prueban en orden los caminos de liquid.CAMINOS_HDR (Mica, acrílico del sistema, acento acrílico
y vidrio dibujado por la app), comprobando que cada uno se ve.

- Sin pantalla: selección del camino, códigos de retorno, llave de color, descartes y reintentos, y la medida de
  «se ve / no se ve» con imágenes sintéticas, sin tocar Windows de verdad (llamadas simuladas).
- Con pantalla (sin ella, se salta): el gancho de WM_NCACTIVATE y la ventana principal con HDR simulado: llave puesta,
  cambio de camino cuando no se ve, vidrio dibujado, reintentos, cambio de monitor, vigilante y ventana.log.

Ejecutar:  python -m unittest discover -s tests -p "test_glass_hdr.py"   (desde la carpeta del proyecto)
"""
import ctypes
import json
import os
import shutil
import sys
import tempfile
import tkinter as tk
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from PIL import Image, ImageDraw  # noqa: E402

from pcmc import i18n, liquid, ui_common, vigilante  # noqa: E402
from pcmc import app as appmod  # noqa: E402
from ventana import cerrar, nueva_app, saltar_sin_pantalla  # noqa: E402

HDR_ON = {"hdr": True, "soportado": True, "valor": 3, "bits": 10, "monitor": r"\\.\DISPLAY2"}
HDR_OFF = {"hdr": False, "soportado": True, "valor": 5, "bits": 8, "monitor": r"\\.\DISPLAY1"}
NO_SE_VE = {"detalle": 13.38, "huecos": 0.4, "brillo_huecos": 0.0}   # contenido, pero huecos negros
SE_VE = {"detalle": 13.38, "huecos": 0.4, "brillo_huecos": 42.0}
_ENTORNO = {}


def setUpModule():
    tmp = tempfile.mkdtemp(prefix="pcmc_glass_hdr_")
    env = mock.patch.dict(os.environ, {"ProgramData": os.path.join(tmp, "pd"),
                                       "LOCALAPPDATA": os.path.join(tmp, "la")})
    env.start()
    os.environ.pop("PCMC_NO_LIQUID", None)
    _ENTORNO.update(env=env, tmp=tmp, estado=(i18n.LANG, i18n.THEME, i18n.VIDRIO), fallo=liquid.ESTADO["fallo"])


def tearDownModule():
    i18n.LANG, i18n.THEME, i18n.VIDRIO = _ENTORNO["estado"]
    _limpiar()
    liquid.ESTADO["fallo"] = _ENTORNO["fallo"]
    ui_common.apply_palette(i18n.THEME)
    _ENTORNO["env"].stop()
    shutil.rmtree(_ENTORNO["tmp"], ignore_errors=True)


ORDEN_ANTERIOR = ("mica", "acrilico_sistema", "acrilico", "dibujado")  # v1.0.59-1.0.62, para la lógica de descartes


def _orden_anterior(testcase):
    """v1.0.63: estas pruebas describen cómo se descarta un camino; se hacen con el orden de antes (Mica primero).
    El orden real (acento acrílico primero) lo prueba TestOrdenDeCaminos."""
    for p in (mock.patch.object(liquid, "CAMINOS_HDR", ORDEN_ANTERIOR),
              mock.patch.object(liquid, "MATERIALES_HDR", ORDEN_ANTERIOR[:-1])):
        p.start()
        testcase.addCleanup(p.stop)


def _sin_acrilico(testcase):
    """v1.0.64: con HDR el acento acrílico no se verifica (se pone directo). Para probar el descarte en cadena se usa
    la cadena sin él: Mica, acrílico del sistema y vidrio dibujado."""
    orden = ("mica", "acrilico_sistema", "dibujado")
    for p in (mock.patch.object(liquid, "CAMINOS_HDR", orden), mock.patch.object(liquid, "MATERIALES_HDR", orden[:-1])):
        p.start()
        testcase.addCleanup(p.stop)


def _limpiar():
    liquid.ESTADO.update(fallo=False, hwnd=None, modo=None, mantener_activa=False, llave=False, win=None,
                         codigos={}, se_ve=None)
    liquid.HDR.update(activo=False, monitor=None, sistema_fallo=False, descartados=set(), reintento_t=0.0,
                      inconclusos=0)
    i18n.VIDRIO = True


def _eventos(nombre):
    ruta = os.path.join(os.environ["ProgramData"], "PCMasterClear", "registros", "ventana.log")
    if not os.path.exists(ruta):
        return []
    with open(ruta, encoding="utf-8") as f:
        return [e for e in (json.loads(x) for x in f if x.strip()) if e["evento"] == nombre]


class TestSeleccionDelCamino(unittest.TestCase):
    """Sin pantalla: qué camino elige liquid, con las llamadas a Windows simuladas."""

    def setUp(self):
        _orden_anterior(self)
        _limpiar()
        self.win = object()
        self.llamadas = []
        self.accent_ok = True
        p = [mock.patch.object(liquid, "_build", lambda: 26300),
             mock.patch.object(liquid, "_hwnd", lambda w: 777),
             mock.patch.object(liquid, "_accent", self._accent),
             mock.patch.object(liquid, "_mantener_activa", lambda h: self.llamadas.append(("gancho", h)) or True),
             mock.patch.object(liquid, "redibujar", lambda h=None: None),
             mock.patch.object(liquid, "_poner_llave", self._llave),
             mock.patch.object(liquid, "_quitar_llave", self._sin_llave),
             mock.patch.object(liquid, "_dwm_attr", lambda *a: 0),
             mock.patch.object(liquid, "_margins", lambda *a: ctypes.c_int(0))]
        for x in p:
            x.start()
            self.addCleanup(x.stop)
        self.addCleanup(_limpiar)

    def _accent(self, h, estado, color=0):
        self.llamadas.append(("accent", estado))
        return 0 if (estado == liquid.ACCENT_ENABLE_ACRYLICBLURBEHIND and not self.accent_ok) else 1

    def _llave(self, win):
        self.llamadas.append(("llave", True))
        liquid.ESTADO["llave"] = True

    def _sin_llave(self, win=None, hwnd=None):
        if liquid.ESTADO["llave"]:
            self.llamadas.append(("llave", False))
        liquid.ESTADO["llave"] = False

    def _fondo(self, aceptados):
        """Parche de _poner_fondo_sistema: acepta solo los tipos de `aceptados`."""
        def falso(hwnd, tipo):
            self.llamadas.append(("fondo", tipo))
            return tipo in aceptados
        return mock.patch.object(liquid, "_poner_fondo_sistema", falso)

    def _fondos(self):
        return [c for c in self.llamadas if c[0] == "fondo"]

    def test_hdr_apagado_usa_el_acento_acrilico_de_siempre_sin_llave(self):
        with self._fondo({2, 3}):
            self.assertFalse(liquid.modo_sistema())
            self.assertTrue(liquid.activar(self.win))
        self.assertIn(("accent", liquid.ACCENT_ENABLE_ACRYLICBLURBEHIND), self.llamadas)
        self.assertFalse(self._fondos(), "con HDR apagado no se toca el fondo del sistema")
        self.assertIn(("llave", True), self.llamadas, "v1.0.64: también sin HDR el acento acrílico va con la llave")
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")
        self.assertEqual(liquid.ESTADO["codigos"], {"accent_acrilico": 1})
        self.assertFalse(liquid.ESTADO["mantener_activa"])

    def test_hdr_encendido_usa_mica_con_la_llave_de_color(self):
        liquid.HDR["activo"] = True
        with self._fondo({2, 3}):
            self.assertTrue(liquid.modo_sistema())
            self.assertTrue(liquid.disponible())
            self.assertTrue(liquid.activar(self.win))
        self.assertEqual(self._fondos(), [("fondo", 2)], "Mica (tipo 2) primero")
        self.assertIn(("llave", True), self.llamadas, "con HDR el contenido va opaco (llave de color)")
        self.assertTrue(liquid.ESTADO["llave"])
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertIsNone(liquid.ESTADO["se_ve"], "todavía sin comprobar")
        self.assertTrue(liquid.ESTADO["mantener_activa"], "sin foco no se vuelve gris sólido")
        self.assertIn(("gancho", 777), self.llamadas)

    def test_si_mica_falla_se_prueba_el_acrilico_del_sistema(self):
        liquid.HDR["activo"] = True
        with self._fondo({3}):
            self.assertTrue(liquid.activar(self.win))
        self.assertEqual(self._fondos(), [("fondo", 2), ("fondo", 3)])
        self.assertEqual(liquid.ESTADO["modo"], "acrilico_sistema")
        self.assertEqual(liquid.HDR["descartados"], {"mica"})
        self.assertFalse(liquid.HDR["sistema_fallo"])

    def test_si_el_fondo_del_sistema_falla_se_usa_el_acento_con_llave_no_el_plano(self):
        liquid.HDR["activo"] = True
        with self._fondo(set()):
            self.assertTrue(liquid.activar(self.win))
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")
        self.assertTrue(liquid.ESTADO["llave"])
        self.assertFalse(liquid.ESTADO["mantener_activa"])
        self.assertFalse(liquid.HDR["sistema_fallo"])
        self.assertTrue(liquid.disponible(), "nunca vidrio plano en silencio")

    def test_si_ningun_material_va_queda_el_vidrio_dibujado(self):
        liquid.HDR["activo"] = True
        self.accent_ok = False
        with self._fondo(set()):
            self.assertTrue(liquid.activar(self.win))
        self.assertEqual(liquid.ESTADO["modo"], "dibujado")
        self.assertFalse(liquid.ESTADO["llave"], "el vidrio dibujado no usa la llave")
        self.assertEqual(liquid.color_ventana(), liquid.COLOR_DIBUJADO)
        self.assertEqual(liquid.HDR["descartados"], set(liquid.MATERIALES_HDR))

    def test_los_caminos_descartados_no_se_vuelven_a_probar_hasta_reiniciar(self):
        liquid.HDR["activo"] = True
        liquid.descartar("mica")
        liquid.descartar("dibujado")  # el vidrio dibujado nunca se descarta
        with self._fondo({2, 3}):
            self.assertTrue(liquid.activar(self.win))
        self.assertEqual(self._fondos(), [("fondo", 3)])
        self.assertEqual(liquid.ESTADO["modo"], "acrilico_sistema")
        antes = liquid.reiniciar_hdr()
        self.assertEqual(antes["descartados"], ["mica"])
        self.assertEqual(liquid.HDR["descartados"], set())

    def test_windows_anterior_a_la_22621_usa_el_acento_con_llave(self):
        liquid.HDR["activo"] = True
        with mock.patch.object(liquid, "_build", lambda: 19045), self._fondo({2, 3}):
            self.assertTrue(liquid.disponible())
            self.assertTrue(liquid.activar(self.win))
        self.assertFalse(self._fondos(), "sin fondo del sistema en Windows 10")
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")

    def test_si_falla_todo_queda_el_vidrio_plano_solo_con_hdr(self):
        liquid.HDR["activo"] = True
        with mock.patch.object(liquid, "_poner_camino", side_effect=OSError("roto")):
            self.assertFalse(liquid.activar(self.win))
        self.assertTrue(liquid.HDR["sistema_fallo"])
        self.assertFalse(liquid.disponible())
        self.assertFalse(liquid.ESTADO["fallo"], "no se apaga el vidrio para siempre: solo mientras haya HDR")
        liquid.HDR["activo"] = False
        self.assertTrue(liquid.disponible())

    def test_el_interruptor_manual_apagado_se_respeta_con_y_sin_hdr(self):
        i18n.VIDRIO = False  # el usuario apagó el desenfoque a mano
        for hdr in (False, True):
            liquid.HDR["activo"] = hdr
            self.assertFalse(liquid.disponible(), f"hdr={hdr}")
            with self._fondo({2, 3}):
                self.assertFalse(liquid.activar(self.win))
        self.assertFalse([c for c in self.llamadas if c[0] in ("fondo", "gancho", "llave")])
        self.assertFalse(liquid.HDR["sistema_fallo"], "el automático no marca fallo por algo que apagó el usuario")

    def test_desactivar_quita_la_llave_el_gancho_y_el_fondo(self):
        liquid.HDR["activo"] = True
        with self._fondo({2}), mock.patch.object(ctypes, "windll", mock.MagicMock(), create=True):
            liquid.activar(self.win)
            self.assertTrue(liquid.ESTADO["mantener_activa"] and liquid.ESTADO["llave"])
            liquid.desactivar(self.win)
        self.assertFalse(liquid.ESTADO["mantener_activa"])
        self.assertFalse(liquid.ESTADO["llave"])
        self.assertIsNone(liquid.ESTADO["hwnd"])
        self.assertEqual(liquid.color_ventana(), liquid.LLAVE)

    def test_reintentar_solo_con_hdr_y_algo_descartado_y_cada_cierto_tiempo(self):
        liquid.HDR["reintento_t"] = 1000.0
        self.assertFalse(liquid.toca_reintentar(ahora=1000.0 + liquid.REINTENTO_S + 1), "nada descartado")
        liquid.descartar("mica")
        self.assertFalse(liquid.toca_reintentar(ahora=1000.0 + liquid.REINTENTO_S + 1), "sin HDR")
        liquid.HDR["activo"] = True
        self.assertFalse(liquid.toca_reintentar(ahora=1000.0 + 5))
        self.assertTrue(liquid.toca_reintentar(ahora=1000.0 + liquid.REINTENTO_S + 1))
        liquid.HDR["descartados"].clear()
        liquid.HDR["sistema_fallo"] = True
        self.assertTrue(liquid.toca_reintentar(ahora=1000.0 + liquid.REINTENTO_S + 1), "el fallo tampoco se traba")


class TestCodigosDeRetorno(unittest.TestCase):
    """Sin pantalla: _poner_fondo_sistema anota los códigos de cada llamada a Windows."""

    def tearDown(self):
        _limpiar()

    def _windll(self, extender=0):
        w = mock.MagicMock()
        w.dwmapi.DwmExtendFrameIntoClientArea.return_value = extender
        w.user32.SetWindowPos.return_value = 1
        return w

    def test_mica_aceptado_guarda_todos_los_codigos_y_avisa_del_cambio_de_marco(self):
        w = self._windll()
        with mock.patch.object(ctypes, "windll", w, create=True), \
                mock.patch.object(liquid, "_accent", lambda *a: 1), mock.patch.object(liquid, "_dwm_attr", lambda *a: 0):
            self.assertTrue(liquid._poner_fondo_sistema(777, liquid.DWMSBT_MAINWINDOW))
        cod = liquid.ESTADO["codigos"]
        self.assertEqual(cod, {"tipo": 2, "accent_apagado": 1, "modo_oscuro": 0, "extender_marco": 0,
                               "fondo_sistema": 0, "marco_cambiado": 1})
        flags = w.user32.SetWindowPos.call_args[0][-1]
        self.assertTrue(flags & 0x20, "SWP_FRAMECHANGED")

    def test_codigo_de_error_de_dwm_queda_anotado(self):
        e_fail = -2147467259  # E_FAIL
        with mock.patch.object(ctypes, "windll", self._windll(), create=True), \
                mock.patch.object(liquid, "_accent", lambda *a: 1), \
                mock.patch.object(liquid, "_dwm_attr", lambda h, a, v: e_fail if a == 38 else 0):
            self.assertFalse(liquid._poner_fondo_sistema(777, liquid.DWMSBT_MAINWINDOW))
        self.assertEqual(liquid.ESTADO["codigos"]["fondo_sistema"], e_fail)

    def test_quitar_la_llave_quita_tambien_la_ventana_en_capas(self):
        w = self._windll()
        w.user32.GetWindowLongW.return_value = 0x80000 | 0x100
        win = mock.MagicMock()
        win.attributes.side_effect = lambda *a: "1.0" if a == ("-alpha",) else ""
        liquid.ESTADO.update(llave=True, win=win)
        with mock.patch.object(ctypes, "windll", w, create=True):
            liquid._quitar_llave(None, 777)
        win.attributes.assert_any_call("-transparentcolor", "")
        w.user32.SetWindowLongW.assert_called_once_with(777, -20, 0x100)
        self.assertFalse(liquid.ESTADO["llave"])


class TestMedidaDelMaterial(unittest.TestCase):
    """Sin pantalla: «se ve / no se ve» comparando lo que pinta la app con lo que hay en pantalla."""

    def _app(self):
        """Ventana como la pinta la app: fondo negro puro (huecos) y una tarjeta con texto."""
        img = Image.new("RGB", (600, 400), (0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle((60, 80, 540, 330), fill=(26, 36, 54))
        for y in range(100, 320, 12):
            d.line((80, y, 500, y), fill=(255, 255, 255))
        return img

    def _pantalla(self, hueco, contenido=True, varia=False):
        img = self._app() if contenido else Image.new("RGB", (600, 400), (0, 0, 0))
        px = img.load()
        base = self._app().load()
        for x in range(600):
            for y in range(400):
                if base[x, y] == (0, 0, 0):
                    # varia=True: el fondo de detrás cambia de un punto a otro (como un desenfoque real)
                    px[x, y] = (hueco[0] + (x * 7) % 60, hueco[1] + (x * 3) % 30, hueco[2]) if varia else hueco
        return img

    def test_material_visible(self):
        m = vigilante.medir_material(self._app(), self._pantalla((40, 48, 70), varia=True))
        self.assertGreater(m["huecos"], 0.3)
        self.assertGreaterEqual(m["detalle"], vigilante.UMBRAL_VACIA)
        self.assertGreater(m["desv_huecos"], vigilante.DESV_MINIMA_HUECOS)
        self.assertTrue(vigilante.material_se_ve(m))

    def test_relleno_plano_no_cuenta_como_vidrio(self):
        # v1.0.63: Mica con la llave da un color fijo en todos los huecos (desviación 0): no es desenfoque
        m = vigilante.medir_material(self._app(), self._pantalla((32, 32, 32)))
        self.assertEqual(m["desv_huecos"], 0.0)
        self.assertFalse(vigilante.material_se_ve(m))

    def test_huecos_negros_el_material_no_se_ve(self):
        m = vigilante.medir_material(self._app(), self._pantalla((0, 0, 0)))
        self.assertLess(m["brillo_huecos"], vigilante.BRILLO_MINIMO_HUECOS)
        self.assertFalse(vigilante.material_se_ve(m))

    def test_ventana_vacia_no_se_ve(self):
        m = vigilante.medir_material(self._app(), self._pantalla((40, 48, 70), contenido=False))
        self.assertLess(m["detalle"], vigilante.UMBRAL_VACIA)
        self.assertFalse(vigilante.material_se_ve(m))

    def test_sin_huecos_o_sin_medida_no_se_puede_juzgar(self):
        lleno = Image.new("RGB", (600, 400), (26, 36, 54))
        ImageDraw.Draw(lleno).line((0, 200, 600, 200), fill=(255, 255, 255))
        self.assertIsNone(vigilante.material_se_ve({"detalle": 9.0, "huecos": 0.0, "brillo_huecos": None}))
        self.assertIsNone(vigilante.material_se_ve(None))

    def test_motivo_de_un_inconcluso_queda_explicado(self):
        self.assertIn("huecos", vigilante.motivo_inconcluso({"detalle": 13.39, "huecos": 0.0, "brillo_huecos": None}))
        self.assertIn("sin medida", vigilante.motivo_inconcluso(None))
        self.assertIsNone(vigilante.motivo_inconcluso(SE_VE), "si se pudo juzgar, no hay motivo")
        self.assertIsNone(vigilante.motivo_inconcluso(NO_SE_VE))


class _FalsaApp:
    """Lo justo de App para probar _verificar_vidrio_hdr y _siguiente_camino_hdr sin pantalla (v1.0.60)."""
    VERIFICAR_MS = appmod.App.VERIFICAR_MS
    TAPADA_MS = appmod.App.TAPADA_MS
    _verificar_vidrio_hdr = appmod.App._verificar_vidrio_hdr
    _siguiente_camino_hdr = appmod.App._siguiente_camino_hdr
    _revisar_hdr = appmod.App._revisar_hdr

    def __init__(self, medidas):
        self.medidas = list(medidas)
        self.programadas = []
        self.planos = 0
        self.current = "clean"
        self._tapada_avisada = None
        self._hdr_info = None

    def _medir_vidrio(self):
        return self.medidas.pop(0) if self.medidas else None

    def _programar_verificacion(self, ms=None):
        self.programadas.append(ms or self.VERIFICAR_MS)

    def _estado(self):
        return {}

    def _actualizar_hdr(self):
        return True

    def winfo_exists(self):
        return True

    def update_idletasks(self):
        pass

    def configure(self, **kw):
        pass

    def rebuild(self, pantalla):
        pass

    def apply_theme(self):
        self.planos += 1


class TestInconclusos(unittest.TestCase):
    """Sin pantalla (v1.0.60): con HDR, un «no se puede juzgar» repetido cuenta como «no se ve»."""

    def setUp(self):
        _orden_anterior(self)
        _limpiar()
        liquid.HDR["activo"] = True
        liquid.ESTADO.update(modo="mica", hwnd=777, llave=True)

        def activar(win):  # como activar_sistema: el primer camino no descartado, con la cuenta en cero
            for c in liquid.CAMINOS_HDR:
                if c not in liquid.HDR["descartados"]:
                    liquid.ESTADO.update(modo=c, hwnd=777, se_ve=None)
                    liquid.HDR["inconclusos"] = 0
                    return True
            return False
        for p in (mock.patch.object(liquid, "activar", activar),
                  mock.patch.object(liquid, "desactivar", lambda *a, **k: None),
                  mock.patch.object(liquid, "activo", lambda *a: True),
                  mock.patch.object(liquid, "redibujar", lambda *a: None),
                  mock.patch.dict(appmod.ACTIVE, {"liquid": True})):
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(_limpiar)

    def _medir(self, app, veces):
        for _ in range(veces):
            app._verificar_vidrio_hdr()

    def test_inconcluso_repetido_cambia_al_siguiente_camino(self):
        inconclusa = {"detalle": 13.39, "huecos": 0.0, "brillo_huecos": None}  # lo que dio la PC de Erick
        app = _FalsaApp([inconclusa] * liquid.INCONCLUSOS_MAX)
        self._medir(app, liquid.INCONCLUSOS_MAX - 1)
        self.assertEqual(liquid.ESTADO["modo"], "mica", "todavía no: se vuelve a medir")
        self.assertEqual(liquid.HDR["inconclusos"], liquid.INCONCLUSOS_MAX - 1)
        self.assertEqual(app.programadas, [app.VERIFICAR_MS] * (liquid.INCONCLUSOS_MAX - 1),
                         "un inconcluso no se da por bueno: se programa otra medición al mismo ritmo")
        self._medir(app, 1)
        self.assertEqual(liquid.ESTADO["modo"], "acrilico_sistema")
        self.assertIn("mica", liquid.HDR["descartados"])
        self.assertEqual(liquid.HDR["inconclusos"], 0, "camino nuevo, cuenta nueva")
        cuentas = [e.get("inconclusos") for e in _eventos("vidrio_camino")][-liquid.INCONCLUSOS_MAX:]
        self.assertEqual(cuentas, list(range(1, liquid.INCONCLUSOS_MAX + 1)))
        self.assertIn("huecos", _eventos("vidrio_camino")[-1]["motivo"])
        cambio = _eventos("vidrio_cambio_de_camino")[-1]
        self.assertEqual((cambio["antes"], cambio["despues"]), ("mica", "acrilico_sistema"))
        self.assertTrue(cambio["motivo"].startswith("no se puede juzgar"))
        self.assertEqual(cambio["inconclusos_antes"], liquid.INCONCLUSOS_MAX)

    def test_inconcluso_inconcluso_y_se_ve_se_queda(self):
        inconclusa = {"detalle": 13.0, "huecos": 0.0, "brillo_huecos": None}
        app = _FalsaApp([inconclusa, inconclusa, SE_VE])
        self._medir(app, 3)
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertTrue(liquid.ESTADO["se_ve"])
        self.assertEqual(liquid.HDR["inconclusos"], 0)
        self.assertFalse(liquid.HDR["descartados"])
        self.assertEqual(len(app.programadas), 2, "con True ya no se vuelve a medir")

    def test_no_se_ve_cambia_de_inmediato(self):
        app = _FalsaApp([NO_SE_VE])
        self._medir(app, 1)
        self.assertEqual(liquid.ESTADO["modo"], "acrilico_sistema")
        self.assertEqual(_eventos("vidrio_cambio_de_camino")[-1]["motivo"], "no se ve")

    def test_si_nunca_se_puede_juzgar_termina_en_el_vidrio_dibujado_sin_bucles(self):
        _sin_acrilico(self)
        app = _FalsaApp([None] * 50)  # sin medida nunca (PrintWindow falla)
        self._medir(app, 3 * liquid.INCONCLUSOS_MAX)
        self.assertEqual(liquid.ESTADO["modo"], "dibujado")
        self.assertEqual(liquid.HDR["descartados"], set(liquid.MATERIALES_HDR))
        self.assertEqual(app.planos, 0, "nunca vidrio plano en silencio")
        antes = len(_eventos("vidrio_cambio_de_camino"))
        self._medir(app, 5)  # el dibujado siempre se ve: no hay más cambios
        self.assertEqual(liquid.ESTADO["modo"], "dibujado")
        self.assertTrue(liquid.ESTADO["se_ve"])
        self.assertEqual(len(_eventos("vidrio_cambio_de_camino")), antes)
        caminos = [(e["antes"], e["despues"]) for e in _eventos("vidrio_cambio_de_camino")][-2:]
        self.assertEqual(caminos, [("mica", "acrilico_sistema"), ("acrilico_sistema", "dibujado")])

    def test_con_otra_ventana_encima_no_se_mide_ni_se_cuenta(self):
        app = _FalsaApp([{"tapada": True}] * 4)
        self._medir(app, 4)
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertEqual(liquid.HDR["inconclusos"], 0)
        self.assertEqual(app.programadas, [app.TAPADA_MS] * 4)
        self.assertEqual(len([e for e in _eventos("vidrio_camino") if e.get("tapada")]), 1, "se anota una vez")

    def test_la_cuenta_se_reinicia_al_cambiar_de_monitor_y_al_reintentar(self):
        liquid.HDR["inconclusos"] = 2
        app = _FalsaApp([])
        tema = i18n.THEME
        i18n.THEME = "dark"  # solo interesa la cuenta: sin Glass, _revisar_hdr no toca el vidrio
        try:
            with mock.patch.dict(appmod.ACTIVE, {"liquid": False}):
                app._revisar_hdr("prueba: otro monitor")
        finally:
            i18n.THEME = tema
        self.assertEqual(liquid.HDR["inconclusos"], 0)
        liquid.HDR["inconclusos"] = 2
        liquid.reiniciar_hdr()
        self.assertEqual(liquid.HDR["inconclusos"], 0)

    def test_pcmc_no_verificar_vidrio_se_respeta(self):
        falsa = mock.MagicMock()
        falsa.VERIFICAR_MS = appmod.App.VERIFICAR_MS
        with mock.patch.dict(os.environ, {"PCMC_NO_VERIFICAR_VIDRIO": "1"}):
            appmod.App._programar_verificacion(falsa)
        falsa.after.assert_not_called()
        with mock.patch.dict(os.environ, {"PCMC_NO_VERIFICAR_VIDRIO": ""}):
            appmod.App._programar_verificacion(falsa)
        falsa.after.assert_called_once()
        self.assertEqual(falsa.after.call_args[0][0], appmod.App.VERIFICAR_MS)


class TestGanchoDeActivacion(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        _limpiar()
        self.raiz = tk.Tk()
        self.raiz.update()
        self.hwnd = ctypes.windll.user32.GetParent(self.raiz.winfo_id()) or self.raiz.winfo_id()

    def tearDown(self):
        try:
            self.raiz.destroy()
        except tk.TclError:
            pass
        _limpiar()

    def _mandar_ncactivate(self, activa):
        """Envía WM_NCACTIVATE y devuelve el wParam que recibió el procedimiento original de la ventana."""
        visto = []
        u = ctypes.windll.user32
        real = u.CallWindowProcW

        def espia(anterior, h, msg, wp, lp):
            if msg == liquid.WM_NCACTIVATE:
                visto.append(wp)
            return real(anterior, h, msg, wp, lp)
        with mock.patch.object(u, "CallWindowProcW", espia):
            u.SendMessageW(self.hwnd, liquid.WM_NCACTIVATE, 1 if activa else 0, 0)
        return visto

    def test_con_el_vidrio_del_sistema_la_ventana_siempre_contesta_activa(self):
        self.assertTrue(liquid._mantener_activa(self.hwnd))
        liquid.ESTADO["mantener_activa"] = True
        self.assertEqual(self._mandar_ncactivate(False), [1], "perder el foco llega como «activa»")
        self.assertEqual(self._mandar_ncactivate(True), [1])

    def test_sin_el_vidrio_del_sistema_la_barra_de_titulo_se_comporta_normal(self):
        liquid._mantener_activa(self.hwnd)
        liquid.ESTADO["mantener_activa"] = False
        self.assertEqual(self._mandar_ncactivate(False), [0], "con otros temas, perder el foco sigue siendo perder el foco")

    def test_lo_que_pinta_la_app_se_mide_sin_lo_que_compone_windows(self):
        """v1.0.60: con Mica, PW_RENDERFULLCONTENT devuelve el negro de la llave en gris; PW_SOLO_LA_APP, en negro."""
        if liquid._build() < liquid.BUILD_FONDO_SISTEMA:
            self.skipTest("Windows anterior a la 22621: sin fondo del sistema")
        self.raiz.geometry("700x500")
        self.raiz.configure(bg=liquid.LLAVE)
        tk.Frame(self.raiz, bg="#1a2436").place(x=150, y=150, width=400, height=200)
        liquid._poner_llave(self.raiz)
        try:
            if not liquid._poner_fondo_sistema(self.hwnd, liquid.DWMSBT_MAINWINDOW):
                self.skipTest("Windows no aceptó el Mica")
            self.raiz.update()
            self.raiz.after(300)
            self.raiz.update()
            r = vigilante._rect(self.hwnd)
            img = vigilante.imprimir_ventana(self.hwnd, r[2] - r[0], r[3] - r[1], vigilante.PW_SOLO_LA_APP)
            self.assertIsNotNone(img)
            m = vigilante.medir_material(img, img)
            self.assertGreater(m["huecos"], 0.5, "los huecos de la llave salen negro puro: ya se puede juzgar")
        finally:
            liquid.desactivar(self.raiz, self.hwnd)

    def test_instalar_el_gancho_dos_veces_no_lo_duplica(self):
        liquid._mantener_activa(self.hwnd)
        antes = liquid._GANCHOS[self.hwnd]
        liquid._mantener_activa(self.hwnd)
        self.assertIs(liquid._GANCHOS[self.hwnd], antes)

    def test_llave_de_color_real_se_pone_y_se_quita(self):
        liquid._poner_llave(self.raiz)
        self.assertEqual(str(self.raiz.attributes("-transparentcolor")).lower(), liquid.LLAVE)
        self.assertTrue(ctypes.windll.user32.GetWindowLongW(self.hwnd, -20) & 0x80000, "ventana en capas")
        liquid._quitar_llave(self.raiz, self.hwnd)
        self.assertEqual(str(self.raiz.attributes("-transparentcolor")), "")
        self.assertFalse(ctypes.windll.user32.GetWindowLongW(self.hwnd, -20) & 0x80000,
                         "sin la llave la ventana deja de estar en capas (el acrílico sin HDR sigue igual)")


class TestVentanaConHdr(unittest.TestCase):
    def setUp(self):
        _orden_anterior(self)
        saltar_sin_pantalla()
        _limpiar()
        self.app = None
        self.hdr = HDR_OFF
        self.medida = SE_VE
        for p in (mock.patch.object(appmod.App, "_leer_hdr", lambda s: self.hdr),
                  mock.patch.object(appmod.App, "_medir_vidrio", lambda s: self.medida)):
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(_limpiar)

    def tearDown(self):
        cerrar(self.app)

    def _abrir(self, tema="glass"):
        self.app = nueva_app(theme=tema, geometry="1200x780")
        if tema == "glass" and liquid._build() < liquid.BUILD_FONDO_SISTEMA:
            self.skipTest("Windows anterior a la 22621: sin fondo del sistema")
        return self.app

    def _llave(self):
        return str(self.app.attributes("-transparentcolor")).lower()

    def test_con_hdr_al_abrir_se_pone_mica_con_la_llave_y_se_comprueba(self):
        self.hdr = HDR_ON
        self._abrir()
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertEqual(self._llave(), liquid.LLAVE, "el contenido queda opaco: nunca ventana vacía con HDR")
        self.assertTrue(ui_common.ACTIVE["liquid"], "paleta del Glass líquido, ya no plana")
        self.assertTrue(liquid.activo(self.app))
        self.assertTrue(self.app._esta_armada())
        self.app._verificar_vidrio_hdr()
        self.assertTrue(liquid.ESTADO["se_ve"])
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        ev = _eventos("vidrio_camino")[-1]
        self.assertEqual((ev["camino"], ev["se_ve"]), ("mica", True))
        self.assertIn("fondo_sistema", ev["vidrio_hdr"]["codigos"], "códigos de retorno en ventana.log")
        self.assertTrue(ev["vidrio_hdr"]["llave"])

    def test_si_el_material_no_se_ve_se_prueba_el_siguiente_hasta_el_vidrio_dibujado(self):
        _sin_acrilico(self)
        self.hdr = HDR_ON
        self._abrir()
        self.medida = NO_SE_VE
        vistos = []
        for _ in range(3):
            self.app._verificar_vidrio_hdr()
            vistos.append(liquid.ESTADO["modo"])
        self.assertEqual(vistos, ["acrilico_sistema", "dibujado", "dibujado"])
        self.assertTrue(ui_common.ACTIVE["liquid"], "nunca plano en silencio")
        self.assertEqual(self._llave(), "", "el vidrio dibujado no usa la llave")
        self.assertEqual(str(self.app.cget("fg_color")).lower(), liquid.COLOR_DIBUJADO)
        self.assertTrue(self.app._esta_armada())
        self.app._verificar_vidrio_hdr()  # el dibujado siempre se ve
        self.assertTrue(liquid.ESTADO["se_ve"])
        cambios = [(e["antes"], e["despues"]) for e in _eventos("vidrio_cambio_de_camino")][-2:]
        self.assertEqual(cambios, [("mica", "acrilico_sistema"), ("acrilico_sistema", "dibujado")])

    def test_reintento_vuelve_a_probar_mica_y_deja_de_estar_trabado(self):
        _sin_acrilico(self)
        self.hdr = HDR_ON
        self._abrir()
        self.medida = NO_SE_VE
        for _ in range(3):
            self.app._verificar_vidrio_hdr()
        self.assertEqual(liquid.ESTADO["modo"], "dibujado")
        self.medida = SE_VE
        liquid.HDR["reintento_t"] = -10 * liquid.REINTENTO_S
        self.assertTrue(liquid.toca_reintentar())
        self.app._reintentar_vidrio_hdr("prueba: reintento periódico")
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertEqual(liquid.HDR["descartados"], set())
        self.assertEqual(self._llave(), liquid.LLAVE)
        self.assertTrue(self.app._esta_armada())
        ev = [e for e in _eventos("hdr_reintento") if e["motivo"] == "prueba: reintento periódico"][0]
        self.assertEqual(ev["antes"]["descartados"], sorted(liquid.MATERIALES_HDR))

    def test_cambio_de_monitor_cambia_de_camino_y_reintenta_lo_descartado(self):
        self.hdr = HDR_OFF
        self._abrir()
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")
        self.assertEqual(self._llave(), liquid.LLAVE, "v1.0.64: DISPLAY1 sin HDR también con la llave (acento acrílico)")
        self.hdr = HDR_ON
        self.app._revisar_hdr("prueba: se enciende el HDR")
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertEqual(self._llave(), liquid.LLAVE)
        liquid.descartar("mica")
        self.hdr = HDR_OFF  # la ventana pasa a un monitor sin HDR: vuelve el acrílico normal, sin llave
        self.app._revisar_hdr("prueba: monitor sin HDR")
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")
        self.assertEqual(self._llave(), liquid.LLAVE)
        self.assertFalse(liquid.ESTADO["mantener_activa"])
        self.hdr = HDR_ON  # y de vuelta al de HDR: lo descartado se vuelve a probar
        self.app._revisar_hdr("prueba: vuelve al monitor con HDR")
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertTrue(_eventos("hdr_reintento"))
        ev = [e for e in _eventos("hdr") if e["motivo"] == "prueba: se enciende el HDR"][0]
        self.assertEqual(ev["camino"], "mica")
        self.assertEqual(ev["vidrio_hdr"]["camino"], "mica")

    def test_si_no_se_puede_poner_nada_vidrio_plano_y_al_quitar_el_hdr_el_acrilico(self):
        self.hdr = HDR_OFF
        self._abrir()

        def falla(win, hwnd=None):
            liquid.HDR["sistema_fallo"] = True
            return False
        with mock.patch.object(liquid, "activar_sistema", falla):
            self.hdr = HDR_ON
            self.assertTrue(self.app._revisar_hdr("prueba: falla todo"))
        self.assertTrue(liquid.HDR["sistema_fallo"])
        self.assertFalse(ui_common.ACTIVE["liquid"], "vidrio plano")
        self.assertTrue(self.app._esta_armada())
        self.hdr = HDR_OFF
        self.app._revisar_hdr("prueba: se apaga el HDR")
        self.assertTrue(ui_common.ACTIVE["liquid"] and liquid.activo(self.app))
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")

    def test_interruptor_manual_apagado_nada_cambia_con_el_hdr(self):
        i18n.VIDRIO = False
        self.hdr = HDR_OFF
        self._abrir()
        for h in (HDR_ON, HDR_OFF, HDR_ON):
            self.hdr = h
            self.assertFalse(self.app._revisar_hdr("prueba"))
            self.assertFalse(ui_common.ACTIVE["liquid"])
            self.assertFalse(liquid.activo(self.app))
        self.app._reintentar_vidrio_hdr("prueba")  # el reintento tampoco enciende lo que el usuario apagó
        self.assertFalse(ui_common.ACTIVE["liquid"])
        self.assertFalse(liquid.HDR["sistema_fallo"])

    def test_si_el_vigilante_ve_la_ventana_vacia_pasa_al_siguiente_camino(self):
        self.hdr = HDR_ON
        self._abrir()
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.app._recuperar_por_vacio(1, 0.4)
        self.assertEqual(liquid.ESTADO["modo"], "acrilico_sistema")
        self.assertIn("mica", liquid.HDR["descartados"])
        self.assertTrue(ui_common.ACTIVE["liquid"], "no se cae al vidrio plano")
        self.assertTrue(self.app._esta_armada())
        self.assertTrue(_eventos("hdr_fondo_sistema_vacio"))

    def test_otros_temas_no_usan_el_fondo_del_sistema(self):
        self.hdr = HDR_ON
        self._abrir("dark")
        self.assertIsNone(liquid.ESTADO["modo"])
        self.assertFalse(liquid.ESTADO["mantener_activa"])
        self.assertEqual(self._llave(), "")


if __name__ == "__main__":
    unittest.main()


class TestOrdenDeCaminos(unittest.TestCase):
    """v1.0.64: con HDR solo el acento acrílico con llave y, si se cae, el vidrio dibujado (Mica queda fuera: relleno plano)."""

    def test_con_hdr_solo_el_vidrio_dibujado(self):
        # v1.0.66: el acrílico con llave deja la ventana vacía con HDR (en la pantalla HDR), así que ya no está en la cadena
        self.assertEqual(liquid.CAMINOS_HDR, ("dibujado",))
        self.assertEqual(liquid.MATERIALES_HDR, ())
