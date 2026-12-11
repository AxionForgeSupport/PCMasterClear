"""v1.0.48: con el HDR encendido en el monitor de la ventana, el Glass pasa a vidrio plano (la ventana se ve entera).

- Sin pantalla: la lectura del HDR (hdr.py: estructuras de DisplayConfig, bits) y que la lectura real no lance errores.
- Con pantalla (sin ella, se salta): HDR simulado encendido/apagado al abrir, al cambiar el HDR con la ventana
  abierta, al pasar la ventana de un monitor con HDR a otro sin HDR, con el interruptor manual apagado y con otros
  temas; y que el estado (monitor, HDR, tema aplicado) queda en ventana.log y en estado.json.

Los registros y los ajustes van a una carpeta de prueba. Ejecutar:  python -m unittest discover -s tests -p "test_hdr.py"
"""
import ctypes
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import hdr, i18n, liquid, ui_common, vigilante  # noqa: E402
from pcmc import app as appmod  # noqa: E402
from ventana import cerrar, nueva_app  # noqa: E402

_ENTORNO = {}
HDR_ON = {"hdr": True, "soportado": True, "valor": 3, "bits": 10, "monitor": r"\\.\DISPLAY1"}
HDR_OFF = {"hdr": False, "soportado": False, "valor": 0, "bits": 8, "monitor": r"\\.\DISPLAY2"}


def setUpModule():
    tmp = tempfile.mkdtemp(prefix="pcmc_hdr_")
    env = mock.patch.dict(os.environ, {"ProgramData": os.path.join(tmp, "pd"),
                                       "LOCALAPPDATA": os.path.join(tmp, "la")})
    env.start()
    os.environ.pop("PCMC_NO_LIQUID", None)
    _ENTORNO.update(env=env, tmp=tmp, estado=(i18n.LANG, i18n.THEME, i18n.VIDRIO), fallo=liquid.ESTADO["fallo"])


def tearDownModule():
    i18n.LANG, i18n.THEME, i18n.VIDRIO = _ENTORNO["estado"]
    liquid.ESTADO["fallo"] = _ENTORNO["fallo"]
    liquid.HDR.update(activo=False, monitor=None, sistema_fallo=False)
    ui_common.apply_palette(i18n.THEME)
    _ENTORNO["env"].stop()
    shutil.rmtree(_ENTORNO["tmp"], ignore_errors=True)


def _eventos(nombre=None):
    ruta = os.path.join(os.environ["ProgramData"], "PCMasterClear", "registros", "ventana.log")
    if not os.path.exists(ruta):
        return []
    with open(ruta, encoding="utf-8") as f:
        todos = [json.loads(x) for x in f if x.strip()]
    return [e for e in todos if nombre is None or e["evento"] == nombre]


class TestLecturaDelHdr(unittest.TestCase):
    def test_estructuras_de_displayconfig_tienen_el_tamano_de_windows(self):
        self.assertEqual(ctypes.sizeof(hdr.RUTA), 72)
        self.assertEqual(ctypes.sizeof(hdr.MODO), 64)
        self.assertEqual(ctypes.sizeof(hdr.CABECERA), 20)
        self.assertEqual(ctypes.sizeof(hdr.COLOR_AVANZADO), 32)

    def test_bits_del_valor(self):
        self.assertTrue(hdr.hdr_activo(0x3))       # soportado + encendido
        self.assertFalse(hdr.hdr_activo(0x1))      # soportado pero apagado
        self.assertFalse(hdr.hdr_activo(0x0))
        self.assertFalse(hdr.hdr_activo(0x6))      # encendido pero solo color amplio (SDR), no HDR

    def test_apagado_por_variable_devuelve_none(self):
        with mock.patch.dict(os.environ, {"PCMC_NO_HDR": "1"}):
            self.assertIsNone(hdr.monitores_hdr())
            self.assertIsNone(hdr.hdr_de_ventana(12345))

    def test_lectura_real_no_lanza_errores(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("PCMC_NO_HDR", None)
            r = hdr.monitores_hdr()
            self.assertTrue(r is None or isinstance(r, dict))
            for v in (r or {}).values():
                self.assertIsInstance(v["hdr"], bool)
            self.assertIsNone(hdr.hdr_de_ventana(0))


class TestGlassConHdr(unittest.TestCase):
    def setUp(self):
        self.app = None
        self.hdr = HDR_OFF  # lo que «lee» la app: cambia durante la prueba
        self.parche = mock.patch.object(appmod.App, "_leer_hdr", lambda s: self.hdr)
        self.parche.start()
        # v1.0.56/59: con HDR ahora se prueban los caminos de liquid.CAMINOS_HDR (ver test_glass_hdr.py). Estas
        # pruebas (de la 1.0.48) cubren lo que pasa cuando NINGUNO se puede poner: el vidrio plano mientras haya HDR.
        def falla_todo(win, hwnd=None):
            liquid.HDR["sistema_fallo"] = True
            return False
        self.parche_fondo = mock.patch.object(liquid, "activar_sistema", falla_todo)
        self.parche_fondo.start()
        liquid.HDR.update(activo=False, monitor=None, sistema_fallo=False, descartados=set())
        liquid.ESTADO.update(fallo=False, hwnd=None, modo=None)  # sin restos de una ventana anterior
        i18n.VIDRIO = True

    def tearDown(self):
        cerrar(self.app)
        self.parche.stop()
        self.parche_fondo.stop()
        liquid.HDR.update(activo=False, monitor=None, sistema_fallo=False)
        i18n.VIDRIO = True

    def _abrir(self, tema="glass"):
        self.app = nueva_app(theme=tema)
        return self.app

    def _glass_con_vidrio(self):
        return bool(ui_common.ACTIVE.get("liquid")) and liquid.activo(self.app)

    def test_sin_hdr_abre_con_el_vidrio(self):
        self.hdr = HDR_OFF
        self._abrir()
        if not liquid.disponible():
            self.skipTest("Windows no permite el vidrio en esta PC")
        self.assertTrue(self._glass_con_vidrio())
        self.assertFalse(liquid.HDR["activo"])

    def test_con_hdr_abre_en_tema_solido_y_la_ventana_esta_armada(self):
        self.hdr = HDR_ON
        self._abrir()
        self.assertTrue(liquid.HDR["activo"])
        self.assertEqual(ui_common.ACTIVE["theme"], "glass")
        self.assertFalse(ui_common.ACTIVE["liquid"])      # sin desenfoque: tema sólido
        self.assertFalse(liquid.activo(self.app))          # y Windows no tiene el vidrio puesto
        self.assertTrue(self.app._esta_armada())
        self.assertTrue(self.app.winfo_ismapped())
        e = vigilante.estado_de_la_ventana(self.app)
        self.assertTrue(e["hdr"] and e["vidrio_auto_apagado"])
        self.assertEqual(e["hdr_monitor"], HDR_ON["monitor"])

    def test_cambiar_el_hdr_con_la_ventana_abierta_apaga_y_vuelve_el_glass(self):
        self.hdr = HDR_OFF
        self._abrir()
        if not liquid.disponible():
            self.skipTest("Windows no permite el vidrio en esta PC")
        self.assertTrue(self._glass_con_vidrio())
        self.hdr = HDR_ON
        self.assertTrue(self.app._revisar_hdr("prueba: se enciende el HDR"))
        self.app.update()
        self.assertFalse(ui_common.ACTIVE["liquid"])
        self.assertFalse(liquid.activo(self.app))
        self.assertTrue(self.app._esta_armada())
        self.assertFalse(self.app._revisar_hdr("sin cambios"))  # estable: no rearma otra vez
        self.hdr = HDR_OFF
        self.assertTrue(self.app._revisar_hdr("prueba: se apaga el HDR"))
        self.app.update()
        self.assertTrue(self._glass_con_vidrio())
        self.assertTrue(self.app._esta_armada())

    def test_mover_la_ventana_de_un_monitor_con_hdr_a_otro_sin_hdr(self):
        self.hdr = HDR_ON
        self._abrir()
        self.assertFalse(ui_common.ACTIVE["liquid"])
        if not liquid.disponible() and not liquid.HDR["activo"]:
            self.skipTest("Windows no permite el vidrio en esta PC")
        # la ventana pasa al otro monitor (el que no tiene HDR): lo que lee la app cambia con el monitor
        self.app._pos = (0, 0)
        self.app._monitor = 0x111
        self.app._monitor_actual = lambda: 0x222
        self.hdr = HDR_OFF
        self.app._al_mover(2600, 0)
        self.app.update()
        self.assertFalse(liquid.HDR["activo"])
        self.assertTrue(self._glass_con_vidrio())
        # y de vuelta al principal (con HDR)
        self.app._monitor_actual = lambda: 0x111
        self.hdr = HDR_ON
        self.app._al_mover(0, 0)
        self.app.update()
        self.assertTrue(liquid.HDR["activo"])
        self.assertFalse(ui_common.ACTIVE["liquid"])
        self.assertTrue(self.app._esta_armada())

    def test_interruptor_manual_apagado_se_respeta(self):
        i18n.VIDRIO = False  # el usuario apagó el desenfoque a mano
        self.hdr = HDR_OFF
        self._abrir()
        self.assertFalse(ui_common.ACTIVE["liquid"])
        for h in (HDR_ON, HDR_OFF):
            self.hdr = h
            self.assertFalse(self.app._revisar_hdr("prueba"))  # el HDR no rearma nada
            self.assertFalse(ui_common.ACTIVE["liquid"])        # y nunca enciende lo que el usuario apagó
        self.assertFalse(liquid.activo(self.app))
        e = vigilante.estado_de_la_ventana(self.app)
        self.assertFalse(e["vidrio_auto_apagado"])  # no lo apagó el HDR: lo apagó el usuario

    def test_otros_temas_no_cambian_con_el_hdr(self):
        self.hdr = HDR_OFF
        self._abrir("dark")
        antes = dict(ui_common.ACTIVE)
        self.hdr = HDR_ON
        self.assertFalse(self.app._revisar_hdr("prueba"))
        self.assertEqual(ui_common.ACTIVE, antes)
        self.assertEqual(i18n.THEME, "dark")

    def test_sin_poder_leer_el_hdr_no_cambia_nada(self):
        self.hdr = HDR_OFF
        self._abrir()
        antes = dict(ui_common.ACTIVE)
        self.hdr = None  # la lectura falla
        self.assertFalse(self.app._revisar_hdr("prueba"))
        self.assertEqual(ui_common.ACTIVE, antes)

    def test_elegir_el_tema_glass_con_hdr_usa_el_tema_solido(self):
        self.hdr = HDR_ON
        self._abrir("dark")
        i18n.THEME = "glass"
        self.app.apply_theme()
        self.app.update()
        self.assertEqual(ui_common.ACTIVE["theme"], "glass")
        self.assertFalse(ui_common.ACTIVE["liquid"])
        self.assertTrue(self.app._esta_armada())

    def test_el_estado_queda_en_ventana_log_y_en_estado_json(self):
        self.hdr = HDR_OFF
        self._abrir()
        if not liquid.disponible():
            self.skipTest("Windows no permite el vidrio en esta PC")
        self.hdr = HDR_ON
        self.app._revisar_hdr("prueba de registro")
        ev = [e for e in _eventos("hdr") if e["motivo"] == "prueba de registro"]
        self.assertEqual(len(ev), 1)
        e = ev[0]
        self.assertEqual((e["monitor"], e["hdr"], e["tema"]), (HDR_ON["monitor"], True, "glass"))
        self.assertTrue(e["vidrio_antes"])
        self.assertFalse(e["vidrio_despues"])
        self.assertTrue(e["rearmar"])
        self.assertTrue(e["estado"]["hdr"])
        # estado.json lo escribe el vigilante a partir de la misma instantánea
        v = vigilante.Vigilante(self.app)
        try:
            v.tick()
            v.escribir_estado()
        finally:
            v.parar()
        est = vigilante.leer_estado()
        self.assertTrue(est["hdr"])
        self.assertEqual(est["hdr_monitor"], HDR_ON["monitor"])
        self.assertTrue(est["vidrio_auto_apagado"])
        self.assertEqual(est["tema"], "glass")


if __name__ == "__main__":
    unittest.main()
