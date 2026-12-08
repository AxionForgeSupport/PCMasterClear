"""v1.0.51: pestaña Apariencia de Configuración ordenada: Idioma y Tema lado a lado (misma altura, borde de arriba
alineado) y apiladas si la ventana es angosta; los 5 temas en rejilla de 3 + 2 con botones del mismo tamaño; el
interruptor del Glass dentro de la tarjeta de Tema, aparte, bajo una rayita divisoria.
Con pantalla (sin ella, se salta). Ejecutar:  python -m unittest discover -s tests -p "test_apariencia.py"
"""
import os
import sys
import time
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import i18n, ui_common, ui_settings  # noqa: E402
from ventana import cerrar, nueva_app, saltar_sin_pantalla  # noqa: E402


def _geo(w):
    return (w.winfo_rootx(), w.winfo_rooty(), w.winfo_width(), w.winfo_height())


class TestApariencia(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        ui_settings.PESTANA_ACTUAL["id"] = "apariencia"
        self.app = nueva_app(geometry="1400x800")
        self.app.show("settings")
        self.app.update()
        self.p = self.app.pages["settings"]

    def tearDown(self):
        cerrar(self.app)
        ui_settings.PESTANA_ACTUAL["id"] = "apariencia"
        i18n.LANG, i18n.THEME = "es", "dark"

    def test_en_ventana_ancha_idioma_y_tema_van_lado_a_lado(self):
        self.p._acomodar_apariencia(force=True)
        self.app.update()
        self.assertTrue(self.p._juntas)
        xi, yi, wi, hi = _geo(self.p.card_idioma)
        xt, yt, wt, ht = _geo(self.p.card_tema)
        self.assertLess(xi, xt, "Idioma a la izquierda y Tema a la derecha")
        self.assertGreaterEqual(xt, xi + wi, "no se encimen")
        self.assertEqual(yi, yt, "el borde de arriba está alineado")
        self.assertEqual(hi, ht, "misma altura")
        self.assertAlmostEqual(wi, wt, delta=2)  # dos columnas iguales

    def test_en_ventana_angosta_se_apilan(self):
        with mock.patch.object(ui_settings.SettingsPage, "ANCHO_DOS_COLUMNAS", 99999):
            self.p._acomodar_apariencia(force=True)
            self.app.update()
            self.assertFalse(self.p._juntas)
            xi, yi, wi, hi = _geo(self.p.card_idioma)
            xt, yt, wt, ht = _geo(self.p.card_tema)
            self.assertEqual(xi, xt, "una debajo de la otra")
            self.assertGreaterEqual(yt, yi + hi, "Tema debajo de Idioma")
            self.assertAlmostEqual(wi, wt, delta=2)
        self.p._acomodar_apariencia(force=True)  # y vuelven a ir juntas al ensancharse
        self.app.update()
        self.assertTrue(self.p._juntas)

    def test_cambia_solo_cuando_cruza_el_ancho(self):
        self.p._juntas = "marca"
        self.p._acomodar_apariencia()  # el mismo estado no se vuelve a acomodar
        self.assertEqual(self.p._juntas, True)  # el ancho real es el de ventana ancha: se acomoda una vez
        antes = self.p.card_idioma.grid_info()
        self.p._acomodar_apariencia()
        self.assertEqual(self.p.card_idioma.grid_info(), antes)

    def test_los_cinco_temas_en_rejilla_de_3_y_2_con_botones_iguales(self):
        botones = [self.p.theme_seg._botones[n] for n in self.p.theme_names.values()]
        self.assertEqual(len(botones), 5)
        pos = [(b.winfo_rooty(), b.winfo_rootx()) for b in botones]
        filas = sorted({y for y, _x in pos})
        self.assertEqual(len(filas), 2, "dos filas")
        self.assertEqual([sum(1 for y, _x in pos if y == f) for f in filas], [3, 2], "3 arriba y 2 abajo")
        self.assertEqual(len({b.winfo_width() for b in botones}), 1, "todos del mismo ancho")
        self.assertEqual(len({b.winfo_height() for b in botones}), 1, "y del mismo alto")
        # las dos de abajo quedan alineadas con las dos primeras columnas
        self.assertEqual(sorted(x for y, x in pos if y == filas[1]), sorted(x for y, x in pos if y == filas[0])[:2])

    def test_el_interruptor_del_glass_va_aparte_bajo_una_rayita(self):
        card = self.p.card_tema
        self.assertTrue(str(self.p.vidrio_switch).startswith(str(card) + "."))
        self.assertTrue(str(self.p.theme_seg).startswith(str(card) + "."))
        hijos = [h for h in card.winfo_children() if h.winfo_manager() == "pack"]
        rayas = [h for h in hijos if h.winfo_class() == "Frame" and h.winfo_height() == 1]
        self.assertEqual(len(rayas), 1, "una rayita divisoria")
        self.assertGreaterEqual(rayas[0].winfo_rooty(), self.p.theme_seg.winfo_rooty() + self.p.theme_seg.winfo_height(),
                                "la raya va debajo de los temas")
        self.assertGreater(self.p.vidrio_switch.winfo_rooty(), rayas[0].winfo_rooty(), "y el interruptor debajo de la raya")
        # separado de los temas (no pegado)
        hueco = self.p.vidrio_switch.winfo_rooty() - (self.p.theme_seg.winfo_rooty() + self.p.theme_seg.winfo_height())
        self.assertGreaterEqual(hueco, 12)

    def test_margenes_iguales_en_las_dos_tarjetas(self):
        for card in (self.p.card_idioma, self.p.card_tema):
            titulo = [h for h in card.winfo_children() if h.winfo_manager() == "pack"][0]
            self.assertEqual(titulo.winfo_rootx() - card.winfo_rootx(), self.p.card_idioma.winfo_children()[0].winfo_rootx()
                             - self.p.card_idioma.winfo_rootx())

    def test_cambiar_idioma_tema_y_vidrio_sigue_funcionando(self):
        # tema: con la rejilla (toque real del botón)
        self.p.theme_seg._botones[self.p.theme_names["glass"]].invoke()
        self.app.update()
        self.assertEqual(i18n.THEME, "glass")
        p = self.app.pages["settings"]
        self.assertEqual(p.theme_seg.get(), p.theme_names["glass"])
        self.assertEqual(ui_settings.PESTANA_ACTUAL["id"], "apariencia")
        self.assertEqual(self.app.current, "settings")
        # vidrio
        with mock.patch.object(ui_settings.i18n, "save_settings") as guardar:
            p.vidrio_var.set(False)
            p.on_vidrio()
            guardar.assert_called_with(vidrio=False)
        i18n.VIDRIO = True
        # idioma (rearma la ventana y se queda en Configuración, pestaña Apariencia)
        with mock.patch.object(ui_settings.i18n, "save_settings") as guardar:
            p.on_lang("English")
            guardar.assert_called_with(lang="en")
        i18n.LANG = "es"

    def test_la_rejilla_marca_el_tema_actual_y_se_comporta_como_el_selector_de_antes(self):
        seg = self.p.theme_seg
        for n in self.p.theme_names.values():
            seg.set(n)
            self.assertEqual(seg.get(), n)
            colores = {k: b.cget("fg_color") for k, b in seg._botones.items()}
            self.assertEqual(colores[n], ui_common.TAB_SELECTED, "el elegido se nota")
            self.assertTrue(all(c == ui_common.CARD2 for k, c in colores.items() if k != n))


class TestAparienciaPorTrozos(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        ui_settings.PESTANA_ACTUAL["id"] = "apariencia"
        self.app = None

    def tearDown(self):
        cerrar(self.app)

    def test_apariencia_sale_ya_y_el_resto_se_arma_por_trozos(self):
        env = {k: v for k, v in os.environ.items() if k != "PCMC_SIN_TROZOS"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.app = nueva_app(geometry="1400x800")
            self.app.show("settings")
            p = self.app.pages["settings"]
            self.assertTrue(hasattr(p, "card_idioma") and hasattr(p, "card_tema") and hasattr(p, "theme_seg"))
            self.assertFalse(hasattr(p, "prog_switch"))
            t0 = time.perf_counter()
            while time.perf_counter() - t0 < 10 and not (hasattr(p, "prog_switch") and hasattr(p, "update_btn")
                                                         and hasattr(p, "notice_switch")):
                self.app.update()
                time.sleep(0.002)
            self.assertTrue(hasattr(p, "prog_switch") and hasattr(p, "update_btn"))


if __name__ == "__main__":
    unittest.main()
