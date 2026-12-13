"""v1.0.44: telemetría y vigilante de la ventana (detección de «ventana vacía», estado.json, ventana.log).

- Sin pantalla: medida de detalle de una imagen, veredicto a partir de estado.json (armada / vacía / colgada / no
  abierta / minimizada), escritura de ventana.log (con rotación y carpeta de respaldo) y la lógica del vigilante
  (cuántas muestras vacías hacen falta, escalones de recuperación, enfriamiento).
- Con pantalla (sin ella, se salta): cada cambio de monitor y cada cambio de configuración de pantallas quedan en
  ventana.log con el estado de la ventana; el vigilante escribe estado.json; y de punta a punta: con el vidrio
  puesto, una ventana que se deja vacía a propósito se detecta y se recupera sola.

Los registros van a una carpeta de prueba (no tocan los de verdad).
Ejecutar:  python -m unittest discover -s tests -p "test_vigilante.py"   (desde la carpeta del proyecto)
"""
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from PIL import Image, ImageDraw  # noqa: E402

from pcmc import i18n, liquid, ui_common, vigilante  # noqa: E402
from ventana import cerrar, nueva_app  # noqa: E402

_ENTORNO = {}


def setUpModule():
    tmp = tempfile.mkdtemp(prefix="pcmc_vigilante_")
    env = mock.patch.dict(os.environ, {"ProgramData": os.path.join(tmp, "pd"),
                                       "LOCALAPPDATA": os.path.join(tmp, "la")})
    env.start()
    os.environ.pop("PCMC_NO_LIQUID", None)
    _ENTORNO.update(env=env, tmp=tmp, estado=(i18n.LANG, i18n.THEME), fallo=liquid.ESTADO["fallo"])


def tearDownModule():
    i18n.LANG, i18n.THEME = _ENTORNO["estado"]
    liquid.ESTADO["fallo"] = _ENTORNO["fallo"]
    ui_common.apply_palette(i18n.THEME)
    _ENTORNO["env"].stop()
    shutil.rmtree(_ENTORNO["tmp"], ignore_errors=True)


def _registros():
    return os.path.join(os.environ["ProgramData"], "PCMasterClear", "registros")


def _eventos():
    ruta = os.path.join(_registros(), "ventana.log")
    if not os.path.exists(ruta):
        return []
    with open(ruta, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def _imagen_con_contenido(w=600, h=400):
    """Algo parecido a una ventana con texto y tarjetas: muchos bordes."""
    img = Image.new("RGB", (w, h), (30, 40, 70))
    d = ImageDraw.Draw(img)
    for i in range(0, h, 40):
        d.rectangle([20, i + 6, w - 20, i + 34], outline=(200, 210, 235), fill=(45, 60, 100))
        d.text((30, i + 14), "Archivos temporales de Windows", fill=(255, 255, 255))
    return img


def _imagen_desenfocada(w=600, h=400):
    """Solo el fondo desenfocado de Windows: un degradado suave."""
    img = Image.new("RGB", (w, h))
    px = img.load()
    for x in range(w):
        for y in range(h):
            px[x, y] = (60 + x // 12, 70 + y // 14, 90 + (x + y) // 20)
    return img


# ----------------------------------------------------------------- sin pantalla
class TestMedidas(unittest.TestCase):
    def test_el_detalle_separa_contenido_de_fondo_desenfocado(self):
        con = vigilante.detalle_de(vigilante.recortar_cliente(_imagen_con_contenido()))
        sin = vigilante.detalle_de(vigilante.recortar_cliente(_imagen_desenfocada()))
        self.assertGreater(con, vigilante.UMBRAL_VACIA, con)
        self.assertLess(sin, vigilante.UMBRAL_VACIA / 2, sin)

    def test_recortar_cliente_quita_titulo_y_bordes(self):
        self.assertEqual(vigilante.recortar_cliente(Image.new("RGB", (600, 400))).size, (584, 352))
        self.assertEqual(vigilante.recortar_cliente(Image.new("RGB", (100, 80))).size, (100, 80))


class TestDiagnostico(unittest.TestCase):
    def estado(self, **k):
        e = {"pid": 4242, "latido_hilo": 1000.0, "latido_tk": 1000.0, "minimizada": False, "armada": True}
        e.update(k)
        return e

    def test_veredictos(self):
        ahora = 1001.0
        d = vigilante.diagnosticar
        self.assertEqual(d(None, ahora)[0], "no_abierta")
        self.assertEqual(d(self.estado(), ahora, vivo=False)[0], "no_abierta")
        self.assertEqual(d(self.estado(), ahora, vivo=True)[0], "armada")
        self.assertEqual(d(self.estado(), ahora, detalle=14.0, vivo=True)[0], "armada")
        self.assertEqual(d(self.estado(), ahora, detalle=0.4, vivo=True)[0], "vacia")
        self.assertEqual(d(self.estado(armada=False), ahora, vivo=True)[0], "vacia")
        self.assertEqual(d(self.estado(minimizada=True), ahora, detalle=0.0, vivo=True)[0], "minimizada")

    def test_colgada_si_los_latidos_estan_viejos(self):
        ahora = 1100.0
        v, motivo = vigilante.diagnosticar(self.estado(latido_hilo=1099.5, latido_tk=1000.0), ahora, vivo=True)
        self.assertEqual(v, "colgada")
        self.assertIn("interfaz", motivo)  # el hilo vigilante vive, el bucle de la interfaz no
        v, motivo = vigilante.diagnosticar(self.estado(latido_hilo=1000.0, latido_tk=1000.0), ahora, vivo=True)
        self.assertEqual(v, "colgada")
        self.assertIn("proceso", motivo)


class TestRegistro(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(_registros(), ignore_errors=True)

    def test_anotar_escribe_una_linea_json_con_el_estado(self):
        vigilante.anotar("prueba", dato=3, estado={"armada": True})
        e = _eventos()
        self.assertEqual(len(e), 1)
        self.assertEqual((e[0]["evento"], e[0]["dato"], e[0]["estado"]), ("prueba", 3, {"armada": True}))
        self.assertEqual(e[0]["pid"], os.getpid())
        self.assertIn("t", e[0])

    def test_rota_cuando_crece_demasiado(self):
        with mock.patch.object(vigilante, "MAX_LOG", 300):
            for i in range(30):
                vigilante.anotar("relleno", n=i, texto="x" * 40)
        self.assertTrue(os.path.exists(os.path.join(_registros(), "ventana.log.1")))
        self.assertLess(os.path.getsize(os.path.join(_registros(), "ventana.log")), 600)

    def test_si_no_se_puede_escribir_en_programdata_usa_la_carpeta_del_usuario(self):
        real = os.makedirs

        def sin_permiso(ruta, *a, **k):
            if os.environ["ProgramData"] in str(ruta):
                raise PermissionError("sin permiso")
            return real(ruta, *a, **k)
        with mock.patch("os.makedirs", side_effect=sin_permiso):
            ruta = vigilante._escribir("ventana.log", "hola\n")
        self.assertIsNotNone(ruta)
        self.assertIn(os.environ["LOCALAPPDATA"], ruta)

    def test_estado_json_mas_reciente(self):
        vigilante._escribir("estado.json", json.dumps({"pid": 1, "x": "a"}), "w")
        self.assertEqual(vigilante.leer_estado()["x"], "a")


class _FalsaApp:
    """Lo mínimo para probar la lógica del vigilante sin ventana."""
    def after(self, *a, **k):
        return "x"

    def after_cancel(self, *a):
        pass


class TestLogicaDelVigilante(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(_registros(), ignore_errors=True)
        self.t = [1000.0]
        self.v = vigilante.Vigilante(_FalsaApp(), reloj=lambda: self.t[0])
        self.v.snap = {"vidrio": True, "vidrio_puesto": True, "rect": [0, 0, 800, 600], "visible_win": True}
        self.v.snap_t = self.t[0]

    def avanzar(self, s):
        self.t[0] += s
        self.v.snap_t = self.t[0]

    def test_una_muestra_vacia_no_basta(self):
        self.assertIsNone(self.v.evaluar(0.3))
        self.assertIsNone(self.v.pedido)

    def test_dos_muestras_vacias_piden_el_nivel_1(self):
        self.v.evaluar(0.3)
        self.assertEqual(self.v.evaluar(0.3), "vacia")
        self.assertEqual(self.v.pedido, 1)
        self.assertEqual([e["evento"] for e in _eventos()], ["vacia"])
        self.assertEqual(_eventos()[0]["siguiente_nivel"], 1)

    def test_escala_un_nivel_cada_vez_y_respeta_el_enfriamiento(self):
        niveles = []
        for _ in range(12):
            self.v.evaluar(0.3)
            if self.v.pedido:
                niveles.append(self.v.pedido)
                self.v.pedido = None  # la interfaz ya lo atendió
            self.avanzar(1.0)  # menos que ENFRIAMIENTO (3 s) en cada muestra
        self.assertEqual(niveles, [1, 2, 3, 4])
        self.assertEqual(max(niveles), vigilante.NIVEL_MAXIMO)
        self.assertEqual(sum(1 for e in _eventos() if e["evento"] == "vacia"), 4)

    def test_si_vuelve_el_contenido_se_anota_y_se_reinicia(self):
        self.v.evaluar(0.3)
        self.v.evaluar(0.3)
        self.v.pedido = None
        self.assertEqual(self.v.evaluar(15.0), "recuperada")
        self.assertEqual(self.v.nivel, 0)
        self.assertEqual(_eventos()[-1]["evento"], "recuperada")
        self.assertEqual(_eventos()[-1]["nivel"], 1)

    def test_no_muestrea_si_no_hay_vidrio_o_esta_minimizada_o_colgada(self):
        capturas = []
        self.v.capturar = lambda rect: capturas.append(rect) or _imagen_desenfocada()
        for cambio in ({"vidrio_puesto": False}, {"minimizada": True}, {"visible_win": False}):
            self.v.snap = dict(self.v.snap, **cambio)
            self.assertIsNone(self.v.muestrear())
            self.v.snap = {"vidrio": True, "vidrio_puesto": True, "rect": [0, 0, 800, 600], "visible_win": True}
        self.v.snap_t = self.t[0] - 60  # la interfaz lleva un minuto sin responder: es «colgada», no «vacía»
        self.assertIsNone(self.v.muestrear())
        self.assertEqual(capturas, [])

    def test_con_otra_ventana_encima_no_cuenta_como_vacia(self):
        """v1.0.60: un juego a pantalla completa encima no es «ventana vacía» (en la 1.0.59 apagó el vidrio)."""
        capturas = []
        self.v.capturar = lambda rect: capturas.append(rect) or _imagen_desenfocada()
        self.v.snap = {"vidrio": True, "vidrio_puesto": True, "rect": [0, 0, 800, 600], "visible_win": True,
                       "hwnd": 777}
        self.v.vacias = 1
        with mock.patch.object(vigilante, "ventana_tapada", lambda h, r: True):
            for _ in range(5):
                self.assertIsNone(self.v.muestrear())
        self.assertEqual(capturas, [])
        self.assertEqual(self.v.vacias, 0)
        self.assertIsNone(self.v.pedido)
        with mock.patch.object(vigilante, "ventana_tapada", lambda h, r: False):
            self.v.muestrear()
        self.assertEqual(len(capturas), 1, "sin nada encima se mide como siempre")


# ----------------------------------------------------------------- con pantalla
class TestVentanaConVigilante(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(_registros(), ignore_errors=True)
        self.app = None
        liquid.ESTADO.update(fallo=False, hwnd=None, modo=None)

    def tearDown(self):
        cerrar(self.app)
        liquid.ESTADO.update(fallo=False, hwnd=None, modo=None)
        i18n.THEME = "dark"
        ui_common.apply_palette("dark")

    def _bombear(self, seg):
        t0 = time.time()
        while time.time() - t0 < seg:
            self.app.update()
            time.sleep(0.01)

    def _abrir(self, tema="dark", **k):
        self.app = app = nueva_app(admin=True, theme=tema, geometry="1100x680+60+60", **k)
        self._bombear(0.3)
        return app

    def test_cada_cambio_de_monitor_queda_en_el_registro_con_el_estado(self):
        app = self._abrir("dark")
        app._monitor = None
        app._pos = None
        monitor = {"id": 0x10087}
        with mock.patch.object(app, "_monitor_actual", side_effect=lambda: monitor["id"]):
            app._al_mover(61, 60)      # primera medición: solo se anota en qué monitor está
            monitor["id"] = 0x20001
            app._al_mover(400, -900)   # la ventana pasó al otro monitor
        e = [x for x in _eventos() if x["evento"] == "monitor"]
        self.assertEqual(len(e), 1)
        self.assertEqual((e[0]["antes"], e[0]["ahora"]), ("0x10087", "0x20001"))
        st = e[0]["estado"]
        for clave in ("tam", "mapeada", "viewable", "armada", "pantalla", "widgets", "contenido", "monitor", "alpha",
                      "vidrio", "vidrio_puesto", "rect", "dpi_ventana", "tema", "version"):
            self.assertIn(clave, st, clave)
        self.assertTrue(st["armada"])
        self.assertGreater(st["widgets"], 50, "cuenta los widgets de la ventana")

    def test_un_cambio_en_la_configuracion_de_pantallas_se_anota_y_recupera(self):
        app = self._abrir("dark")
        self._bombear(0.2)
        pantallas = {"v": [{"id": "0x1", "rect": [0, 0, 2560, 1440], "principal": True, "escala": 100}]}
        with mock.patch.object(app, "_monitores", side_effect=lambda: pantallas["v"]):
            app._vigilar_pantallas()          # la primera vez solo toma nota
            llamadas = []
            real = app._recuperar_ventana
            app._recuperar_ventana = lambda motivo="", forzar=False: (llamadas.append(motivo), real(motivo, True))
            pantallas["v"] = [{"id": "0x1", "rect": [0, 0, 1920, 1080], "principal": True, "escala": 100}]
            app._vigilar_pantallas()          # el principal pasó de 2560 a 1920
            self._bombear(0.5)
        e = [x for x in _eventos() if x["evento"] == "pantallas_cambiaron"]
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["antes"][0]["rect"], [0, 0, 2560, 1440])
        self.assertEqual(e[0]["ahora"][0]["rect"], [0, 0, 1920, 1080])
        self.assertEqual(len(llamadas), 1)
        self.assertIn("pantallas", llamadas[0])

    def test_el_vigilante_escribe_estado_json_y_el_diagnostico_dice_armada(self):
        with mock.patch.object(vigilante, "INTERVALO_LATIDO", 0.2):
            self.app = app = nueva_app(admin=True, theme="dark", geometry="1100x680+60+60")
            app.vigilante = vigilante.Vigilante(app)
            app.vigilante.iniciar()
            self._bombear(1.2)
        est = vigilante.leer_estado()
        self.assertIsNotNone(est)
        self.assertEqual(est["pid"], os.getpid())
        self.assertTrue(est["armada"])
        self.assertEqual(est["pantalla"], "clean")
        self.assertGreater(time.time() - 3, 0)
        self.assertEqual(vigilante.diagnosticar(est)[0], "armada")
        app.vigilante.parar()

    def test_de_punta_a_punta_una_ventana_vacia_con_vidrio_se_detecta_y_se_recupera(self):
        """Con el vidrio de Windows puesto de verdad: se esconde el menú y el contenido (queda solo el fondo
        desenfocado, como en el fallo real), el vigilante lo mide en pantalla, lo anota y la ventana se recupera sola."""
        if not liquid.disponible():
            self.skipTest("este Windows no permite el vidrio")
        with mock.patch.object(vigilante, "INTERVALO_LATIDO", 0.25), \
                mock.patch.object(vigilante, "INTERVALO_MUESTRA", 0.4), \
                mock.patch.object(vigilante, "ENFRIAMIENTO", 0.6):
            self.app = app = nueva_app(admin=True, theme="glass", geometry="1100x680+60+60")
            if not ui_common.ACTIVE["liquid"]:
                self.skipTest("el vidrio no quedó puesto")
            app.attributes("-topmost", True)
            app.lift()
            app.vigilante = vigilante.Vigilante(app)
            app.vigilante.iniciar()
            self._bombear(1.5)
            sano = vigilante.detalle_de(vigilante.recortar_cliente(
                vigilante.capturar_pantalla(tuple(app.vigilante.snap["rect"]))))
            self.assertGreater(sano, vigilante.UMBRAL_VACIA, f"la ventana sana debe tener detalle ({sano})")
            self.assertEqual(vigilante.diagnosticar(vigilante.leer_estado(), detalle=sano)[0], "armada")
            # se deja vacía a propósito
            app.side.grid_remove()
            app.content.grid_remove()
            deadline = time.time() + 12
            while time.time() < deadline and not any(e["evento"] == "vacia" for e in _eventos()):
                self._bombear(0.2)
            self.assertTrue(any(e["evento"] == "vacia" for e in _eventos()), "el vigilante vio la ventana vacía")
            vacia = next(e for e in _eventos() if e["evento"] == "vacia")
            self.assertLess(vacia["detalle"], vigilante.UMBRAL_VACIA)
            self.assertEqual(vigilante.diagnosticar(vigilante.leer_estado(),
                                                    detalle=vacia["detalle"])[0], "vacia")
            deadline = time.time() + 15
            while time.time() < deadline and not any(e["evento"] == "recuperada" for e in _eventos()):
                self._bombear(0.2)
            eventos = [e["evento"] for e in _eventos()]
            self.assertIn("recuperacion", eventos, "se intentó recuperar")
            self.assertIn("recuperacion_hecha", eventos)
            self.assertIn("recuperada", eventos, "la ventana volvió a tener contenido")
            self.assertTrue(app.content.winfo_viewable())
            app.vigilante.parar()


if __name__ == "__main__":
    unittest.main()
