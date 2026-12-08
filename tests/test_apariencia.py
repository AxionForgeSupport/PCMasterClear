"""v1.0.51/52: pestaña Apariencia de Configuración ordenada: Idioma y Tema apiladas a lo ancho (v1.0.52; la 1.0.51 las
ponía lado a lado y estiraba Idioma), cada tarjeta del alto de su contenido; los 5 temas apilados (v1.0.55), chicos y a la
izquierda; el interruptor del Glass dentro de la tarjeta de Tema, aparte, bajo una rayita divisoria.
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

    def test_idioma_y_tema_van_apilados_a_lo_ancho_no_lado_a_lado(self):
        xi, yi, wi, hi = _geo(self.p.card_idioma)
        xt, yt, wt, ht = _geo(self.p.card_tema)
        self.assertEqual(xi, xt, "una encima de la otra, con el mismo borde izquierdo")
        self.assertGreaterEqual(yt, yi + hi, "Tema debajo de Idioma")
        self.assertEqual(wi, wt, "las dos a todo el ancho")
        ancho_panel = self.p.paneles["apariencia"].winfo_width()
        self.assertGreaterEqual(wi, ancho_panel - 4, "a lo ancho del panel")
        self.assertLess(yt - (yi + hi), 24, "poco espacio entre las dos tarjetas")

    def test_espanol_arriba_y_english_debajo_pequenos_y_a_la_izquierda(self):
        es, en = (self.p.lang_seg._botones[n] for n in ("Español", "English"))
        card = self.p.card_idioma
        self.assertLess(es.winfo_rooty(), en.winfo_rooty(), "Español arriba y English debajo")
        self.assertGreaterEqual(en.winfo_rooty(), es.winfo_rooty() + es.winfo_height(), "no se encimen")
        self.assertAlmostEqual(es.winfo_rootx(), en.winfo_rootx(), delta=1, msg="uno debajo del otro, no lado a lado")
        # alineados a la izquierda, junto al texto de la tarjeta
        self.assertLess(es.winfo_rootx() - card.winfo_rootx(), 40)
        # pequeños: del tamaño de su texto, nada que ver con el ancho de la tarjeta
        for b in (es, en):
            self.assertLess(b.winfo_width(), 160)
            self.assertLess(b.winfo_width(), card.winfo_width() / 4)
            self.assertGreater(b.winfo_width(), 70)
        # cada uno es una tarjetita aparte (con su propio fondo)
        self.assertEqual(es.cget("fg_color"), ui_common.TAB_SELECTED)  # el idioma actual (español)
        self.assertEqual(en.cget("fg_color"), ui_common.CARD2)
        # la tarjeta termina justo después del botón English
        hueco = card.winfo_rooty() + card.winfo_height() - (en.winfo_rooty() + en.winfo_height())
        self.assertLessEqual(hueco, 24)
        self.assertGreaterEqual(hueco, 0)

    def test_cambiar_de_idioma_con_los_botones_apilados(self):
        guardados = []
        with mock.patch.object(ui_settings.i18n, "save_settings", lambda **kw: guardados.append(kw)),                 mock.patch.object(self.app, "rebuild") as rearmar:
            self.p.lang_seg._botones["English"].invoke()
            self.assertEqual(guardados, [{"lang": "en"}])
            rearmar.assert_called_once_with("settings")
            self.assertEqual(self.p.lang_seg.get(), "English")
            i18n.LANG = "en"
            self.p.lang_seg._botones["Español"].invoke()
            self.assertEqual(guardados[-1], {"lang": "es"})
        i18n.LANG = "es"

    def test_cada_tarjeta_mide_lo_que_su_contenido_sin_hueco_vacio(self):
        # Idioma termina justo después del botón English
        c = self.p.card_idioma
        fondo = self.p.lang_seg.winfo_rooty() + self.p.lang_seg.winfo_height()
        self.assertLessEqual(c.winfo_rooty() + c.winfo_height() - fondo, 24)
        self.assertLess(c.winfo_height(), 240)  # dos botones apilados

    def test_los_cinco_temas_apilados_chicos_y_a_la_izquierda(self):
        orden = ["Modo oscuro", "Modo claro", "Glass", "Medianoche", "Atardecer"]
        self.assertEqual(list(self.p.theme_names.values()), orden)
        botones = [self.p.theme_seg._botones[n] for n in orden]
        card = self.p.card_tema
        for arriba, abajo in zip(botones, botones[1:]):
            self.assertGreaterEqual(abajo.winfo_rooty(), arriba.winfo_rooty() + arriba.winfo_height(),
                                    "uno debajo del otro, sin encimarse")
            self.assertAlmostEqual(abajo.winfo_rootx(), arriba.winfo_rootx(), delta=1, msg="alineados a la izquierda")
        self.assertLess(botones[0].winfo_rootx() - card.winfo_rootx(), 40, "junto al borde izquierdo de la tarjeta")
        for b in botones:
            self.assertLess(b.winfo_width(), 200, "chicos: del tamaño de su texto")
            self.assertLess(b.winfo_width(), card.winfo_width() / 3, "no a lo ancho")
            self.assertGreaterEqual(b.winfo_width(), 60)
        # cada ancho sale de su texto: «Modo oscuro» es más ancho que «Glass»
        self.assertGreater(botones[0].winfo_width(), botones[2].winfo_width())
        self.assertEqual(len({b.winfo_rooty() for b in botones}), 5, "cinco filas")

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
        margenes = set()
        for card in (self.p.card_idioma, self.p.card_tema):
            titulo = [h for h in card.winfo_children() if h.winfo_manager() == "pack"][0]
            margenes.add((titulo.winfo_rootx() - card.winfo_rootx(), titulo.winfo_rooty() - card.winfo_rooty()))
        self.assertEqual(len(margenes), 1, "mismos márgenes interiores")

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
