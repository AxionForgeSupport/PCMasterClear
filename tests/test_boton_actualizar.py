"""Botón «Actualizar a la X.Y.Z» en el menú lateral (v1.0.26). Ventana real, sin conectarse a internet.

v1.0.39: el tema Oscuro ya no tiene la barra lateral con texto (ahora es el riel del video, que se prueba en
test_temas.py). Esta prueba usa el menú Glass expandido, que es una barra lateral con texto donde el botón va
igual que antes: último elemento del menú, debajo de «Manual de usuario».

Ejecutar:  python -m unittest discover -s tests -p "test_boton_actualizar.py"   (desde la carpeta del proyecto)
"""
import os
import sys
import unittest
from types import SimpleNamespace

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pcmc import app as appmod  # noqa: E402
from pcmc import i18n  # noqa: E402
from ventana import cerrar, nueva_app  # noqa: E402

HAY_PANTALLA = os.name == "nt" or bool(os.environ.get("DISPLAY"))


@unittest.skipUnless(HAY_PANTALLA, "no hay pantalla")
class TestBotonActualizar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Una sola ventana para todas las pruebas de la clase (sin pantalla: se salta). Nunca consulta GitHub.
        from unittest import mock
        cls._env = mock.patch.dict(os.environ, {"PCMC_NO_LIQUID": "1"})  # Glass plano: lo que importa es el menú
        cls._env.start()
        cls.app = nueva_app(admin=False, theme="glass")
        cls.app._glass_expanded = True
        cls.app.rebuild("clean")
        cls.app.update()

    @classmethod
    def tearDownClass(cls):
        cerrar(cls.app)
        cls._env.stop()
        i18n.THEME = "dark"
        from pcmc import ui_common
        ui_common.apply_palette("dark")

    def setUp(self):  # cada prueba empieza sin actualización pendiente
        self.app.update_info = None
        self.app._hide_update_button()
        self.app.update()

    def _con_actualizacion(self):
        self.app.update_info = SimpleNamespace(version="9.9.9")
        self.app._show_update_button()
        self.app.update()

    def _comprobar_debajo_de_manual(self):
        b = self.app.update_btn
        self.assertIsNotNone(b)
        self.assertEqual(b.cget("text"), "Actualizar a la 9.9.9")
        inner = self.app.navbox.inner
        self.assertIs(b.master, inner)  # dentro del menú, no en la barra lateral junto a «versión …»
        hijos = inner.pack_slaves()
        self.assertIs(hijos[-1], b)  # último elemento del menú
        self.assertIs(hijos[-2], self.app.nav["manual"])  # justo después de «Manual de usuario»
        self.assertNotIn(b, self.app.version_label.master.pack_slaves())
        manual = self.app.nav["manual"]
        self.assertGreater(b.winfo_rooty(), manual.winfo_rooty() + manual.winfo_height() - 1)

    def test_con_actualizacion_queda_debajo_de_manual(self):
        self._con_actualizacion()
        self._comprobar_debajo_de_manual()

    def test_sin_actualizacion_no_aparece(self):
        self.assertIsNone(self.app.update_info)
        self.assertIsNone(self.app.update_btn)
        inner = self.app.navbox.inner
        self.assertIs(inner.pack_slaves()[-1], self.app.nav["manual"])
        textos = [str(w.cget("text")) for w in inner.pack_slaves() + self.app.side.pack_slaves()
                  if "text" in w.keys()]
        self.assertFalse(any("Actualizar a la" in t for t in textos))

    def test_al_cambiar_de_idioma_vuelve_a_su_sitio(self):
        self._con_actualizacion()
        self.app.rebuild("clean")
        self.app.update()
        self._comprobar_debajo_de_manual()

    def test_mostrarlo_dos_veces_no_lo_duplica(self):
        self._con_actualizacion()
        self._con_actualizacion()
        n = sum(1 for w in self.app.navbox.inner.pack_slaves() if "Actualizar a la" in str(w.cget("text")))
        self.assertEqual(n, 1)

    def test_al_quitarlo_el_menu_termina_en_manual(self):
        self._con_actualizacion()
        self.app.update_info = None
        self.app._hide_update_button()
        self.assertIs(self.app.navbox.inner.pack_slaves()[-1], self.app.nav["manual"])


if __name__ == "__main__":
    unittest.main()
