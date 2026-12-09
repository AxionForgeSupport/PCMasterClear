"""v1.0.56: Glass compatible con HDR usando el fondo oficial de Windows 11 (Mica).

- Sin pantalla: la selección del camino (HDR encendido -> fondo del sistema, Mica y, si no, acrílico del sistema;
  HDR apagado -> el acento acrílico de siempre; el interruptor manual de Configuración apagado se respeta; si el
  fondo del sistema falla -> vidrio plano solo mientras haya HDR), sin tocar Windows de verdad (llamadas simuladas).
- Con pantalla (sin ella, se salta): el gancho de WM_NCACTIVATE que evita el gris sólido sin foco, y la ventana
  principal con HDR simulado: Mica puesto, cambio de HDR/monitor, fallo del fondo, ventana vacía.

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

from pcmc import i18n, liquid, ui_common, vigilante  # noqa: E402
from pcmc import app as appmod  # noqa: E402
from ventana import cerrar, nueva_app, saltar_sin_pantalla  # noqa: E402

HDR_ON = {"hdr": True, "soportado": True, "valor": 3, "bits": 10, "monitor": r"\\.\DISPLAY1"}
HDR_OFF = {"hdr": False, "soportado": False, "valor": 0, "bits": 8, "monitor": r"\\.\DISPLAY2"}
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
    liquid.ESTADO.update(fallo=_ENTORNO["fallo"], hwnd=None, modo=None, mantener_activa=False)
    liquid.HDR.update(activo=False, monitor=None, sistema_fallo=False)
    ui_common.apply_palette(i18n.THEME)
    _ENTORNO["env"].stop()
    shutil.rmtree(_ENTORNO["tmp"], ignore_errors=True)


def _limpiar():
    liquid.ESTADO.update(fallo=False, hwnd=None, modo=None, mantener_activa=False)
    liquid.HDR.update(activo=False, monitor=None, sistema_fallo=False)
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
        _limpiar()
        self.win = object()
        self.llamadas = []
        p = [mock.patch.object(liquid, "_build", lambda: 26300),
             mock.patch.object(liquid, "_hwnd", lambda w: 777),
             mock.patch.object(liquid, "_accent", lambda h, estado, color=0: self.llamadas.append(("accent", estado)) or 1),
             mock.patch.object(liquid, "_mantener_activa", lambda h: self.llamadas.append(("gancho", h)) or True),
             mock.patch.object(liquid, "redibujar", lambda h=None: None),
             mock.patch.object(liquid, "disponible", liquid.disponible)]
        for x in p:
            x.start()
            self.addCleanup(x.stop)
        self.addCleanup(_limpiar)

    def _fondo(self, aceptados):
        """Parche de _poner_fondo_sistema: acepta solo los tipos de `aceptados`."""
        def falso(hwnd, tipo):
            self.llamadas.append(("fondo", tipo))
            return tipo in aceptados
        return mock.patch.object(liquid, "_poner_fondo_sistema", falso)

    def test_hdr_apagado_usa_el_acento_acrilico_de_siempre(self):
        with self._fondo({2, 3}):
            self.assertFalse(liquid.modo_sistema())
            self.assertTrue(liquid.activar(self.win))
        self.assertIn(("accent", liquid.ACCENT_ENABLE_ACRYLICBLURBEHIND), self.llamadas)
        self.assertFalse([c for c in self.llamadas if c[0] == "fondo"], "con HDR apagado no se toca el fondo del sistema")
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")
        self.assertFalse(liquid.ESTADO["mantener_activa"])

    def test_hdr_encendido_usa_mica(self):
        liquid.HDR["activo"] = True
        with self._fondo({2, 3}):
            self.assertTrue(liquid.modo_sistema())
            self.assertTrue(liquid.disponible())
            self.assertTrue(liquid.activar(self.win))
        self.assertEqual([c for c in self.llamadas if c[0] == "fondo"], [("fondo", 2)], "Mica (tipo 2) primero")
        self.assertFalse([c for c in self.llamadas if c == ("accent", liquid.ACCENT_ENABLE_ACRYLICBLURBEHIND)],
                         "con HDR no se usa el acento acrílico (deja la ventana vacía)")
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertTrue(liquid.ESTADO["mantener_activa"], "sin foco no se vuelve gris sólido")
        self.assertIn(("gancho", 777), self.llamadas)

    def test_si_mica_falla_se_prueba_el_acrilico_del_sistema(self):
        liquid.HDR["activo"] = True
        with self._fondo({3}):
            self.assertTrue(liquid.activar(self.win))
        self.assertEqual([c for c in self.llamadas if c[0] == "fondo"], [("fondo", 2), ("fondo", 3)])
        self.assertEqual(liquid.ESTADO["modo"], "acrilico_sistema")
        self.assertFalse(liquid.HDR["sistema_fallo"])

    def test_si_el_fondo_del_sistema_falla_queda_el_vidrio_plano_solo_con_hdr(self):
        liquid.HDR["activo"] = True
        with self._fondo(set()):
            self.assertFalse(liquid.activar(self.win))
        self.assertTrue(liquid.HDR["sistema_fallo"])
        self.assertFalse(liquid.disponible(), "con HDR y sin fondo del sistema: vidrio plano")
        self.assertFalse(liquid.ESTADO["fallo"], "no se apaga el vidrio para siempre: solo mientras haya HDR")
        self.assertIsNone(liquid.ESTADO["modo"])
        liquid.HDR["activo"] = False  # al quitar el HDR (o pasar a otro monitor) vuelve el acento acrílico
        self.assertTrue(liquid.disponible())

    def test_windows_anterior_a_la_22621_no_tiene_el_fondo_del_sistema(self):
        liquid.HDR["activo"] = True
        with mock.patch.object(liquid, "_build", lambda: 19045):
            self.assertFalse(liquid.disponible())  # vidrio plano con HDR, como en la 1.0.48
            liquid.HDR["activo"] = False
            self.assertTrue(liquid.disponible())  # sin HDR sigue el acento acrílico

    def test_el_interruptor_manual_apagado_se_respeta_con_y_sin_hdr(self):
        i18n.VIDRIO = False  # el usuario apagó el desenfoque a mano
        for hdr in (False, True):
            liquid.HDR["activo"] = hdr
            self.assertFalse(liquid.disponible(), f"hdr={hdr}")
            with self._fondo({2, 3}):
                self.assertFalse(liquid.activar(self.win))
        self.assertFalse([c for c in self.llamadas if c[0] in ("fondo", "gancho")])
        self.assertFalse(liquid.HDR["sistema_fallo"], "el automático no marca fallo por algo que apagó el usuario")

    def test_desactivar_quita_el_gancho_de_activa_y_el_fondo(self):
        liquid.HDR["activo"] = True
        with self._fondo({2}), mock.patch.object(liquid, "_dwm_attr", lambda *a: self.llamadas.append(("dwm", a[1:]))), \
                mock.patch("ctypes.windll", create=True):
            liquid.activar(self.win)
            self.assertTrue(liquid.ESTADO["mantener_activa"])
            liquid.desactivar(self.win)
        self.assertFalse(liquid.ESTADO["mantener_activa"])
        self.assertIsNone(liquid.ESTADO["hwnd"])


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

    def test_instalar_el_gancho_dos_veces_no_lo_duplica(self):
        liquid._mantener_activa(self.hwnd)
        antes = liquid._GANCHOS[self.hwnd]
        liquid._mantener_activa(self.hwnd)
        self.assertIs(liquid._GANCHOS[self.hwnd], antes)


class TestVentanaConHdr(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        _limpiar()
        self.app = None
        self.hdr = HDR_OFF
        p = mock.patch.object(appmod.App, "_leer_hdr", lambda s: self.hdr)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(_limpiar)

    def tearDown(self):
        cerrar(self.app)

    def _abrir(self):
        self.app = nueva_app(theme="glass", geometry="1200x780")
        if liquid._build() < liquid.BUILD_FONDO_SISTEMA:
            self.skipTest("Windows anterior a la 22621: sin fondo del sistema")
        return self.app

    def test_con_hdr_al_abrir_se_pone_mica_con_el_glass_liquido(self):
        self.hdr = HDR_ON
        self._abrir()
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertTrue(ui_common.ACTIVE["liquid"], "paleta del Glass líquido, ya no plana")
        self.assertTrue(liquid.activo(self.app))
        self.assertTrue(self.app._esta_armada())

    def test_cambio_de_hdr_cambia_de_camino_sin_perder_el_vidrio(self):
        self.hdr = HDR_OFF
        self._abrir()
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")
        self.hdr = HDR_ON
        self.app._revisar_hdr("prueba: se enciende el HDR")
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.assertTrue(ui_common.ACTIVE["liquid"] and liquid.activo(self.app))
        self.assertTrue(self.app._esta_armada())
        self.hdr = HDR_OFF  # la ventana pasa a un monitor sin HDR: vuelve el acrílico normal
        self.app._revisar_hdr("prueba: monitor sin HDR")
        self.assertEqual(liquid.ESTADO["modo"], "acrilico")
        self.assertFalse(liquid.ESTADO["mantener_activa"])
        ev = [e for e in _eventos("hdr") if e["motivo"] == "prueba: se enciende el HDR"][0]
        self.assertEqual(ev["camino"], "mica")

    def test_si_el_fondo_del_sistema_falla_vuelve_el_vidrio_plano_y_al_quitar_el_hdr_el_acrilico(self):
        self.hdr = HDR_OFF
        self._abrir()
        with mock.patch.object(liquid, "_poner_fondo_sistema", lambda h, t: False):
            self.hdr = HDR_ON
            self.assertTrue(self.app._revisar_hdr("prueba: falla el fondo"))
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
        self.assertFalse(liquid.HDR["sistema_fallo"])

    def test_si_el_vigilante_ve_la_ventana_vacia_con_el_fondo_del_sistema_vuelve_al_vidrio_plano(self):
        self.hdr = HDR_ON
        self._abrir()
        self.assertEqual(liquid.ESTADO["modo"], "mica")
        self.app._recuperar_por_vacio(1, 0.4)
        self.assertTrue(liquid.HDR["sistema_fallo"])
        self.assertFalse(ui_common.ACTIVE["liquid"])
        self.assertTrue(self.app._esta_armada())
        self.assertTrue(_eventos("hdr_fondo_sistema_vacio"))

    def test_otros_temas_no_usan_el_fondo_del_sistema(self):
        self.hdr = HDR_ON
        self.app = nueva_app(theme="dark", geometry="1200x780")
        self.assertIsNone(liquid.ESTADO["modo"])
        self.assertFalse(liquid.ESTADO["mantener_activa"])


if __name__ == "__main__":
    unittest.main()
