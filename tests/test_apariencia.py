"""v1.0.59: pestaña Apariencia de Configuración. Idioma y Tema siguen apiladas a lo ancho, cada una del alto de su
contenido. Idioma: Español y English en UNA barra, uno al lado del otro, con la elegida en el color de acento. Tema: los
5 temas como tarjetitas en cuadrícula (muestra de color arriba, nombre abajo) que se acomodan al ancho, con borde de
acento en la elegida. El interruptor «Desenfoque de Windows» va en su propia fila al final de Tema, bajo una línea fina.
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

    def test_idioma_y_tema_van_apiladas_a_lo_ancho(self):
        xi, yi, wi, hi = _geo(self.p.card_idioma)
        xt, yt, wt, ht = _geo(self.p.card_tema)
        self.assertEqual(xi, xt, "una encima de la otra, con el mismo borde izquierdo")
        self.assertGreaterEqual(yt, yi + hi, "Tema debajo de Idioma")
        self.assertEqual(wi, wt, "las dos a todo el ancho")
        ancho_panel = self.p.paneles["apariencia"].winfo_width()
        self.assertGreaterEqual(wi, ancho_panel - 4, "a lo ancho del panel")
        self.assertLess(yt - (yi + hi), 24, "poco espacio entre las dos tarjetas")

    def test_espanol_e_english_en_una_sola_barra_lado_a_lado(self):
        es, en = (self.p.lang_seg._botones[n] for n in ("Español", "English"))
        self.assertAlmostEqual(es.winfo_rooty(), en.winfo_rooty(), delta=1, msg="misma fila")
        self.assertLess(es.winfo_rootx(), en.winfo_rootx(), "Español a la izquierda de English")
        self.assertGreaterEqual(en.winfo_rootx(), es.winfo_rootx() + es.winfo_width(), "no se encimen")
        # las dos dentro de la misma barra
        barra = self.p.lang_seg
        for b in (es, en):
            self.assertTrue(str(b).startswith(str(barra) + "."))
        # la elegida lleva el color de acento; la otra, el del fondo de la barra
        self.assertEqual(es.cget("fg_color"), ui_common.ACCENT)
        self.assertEqual(en.cget("fg_color"), ui_common.CARD2)

    def test_la_barra_del_idioma_queda_dentro_de_su_tarjeta(self):
        card = self.p.card_idioma
        self.assertTrue(str(self.p.lang_seg).startswith(str(card) + "."))
        self.assertLess(self.p.lang_seg.winfo_width(), card.winfo_width() / 2, "no a lo ancho de la tarjeta")

    def test_cambiar_de_idioma_con_la_barra(self):
        guardados = []
        with mock.patch.object(ui_settings.i18n, "save_settings", lambda **kw: guardados.append(kw)), \
                mock.patch.object(self.app, "rebuild") as rearmar:
            self.p.lang_seg._botones["English"].invoke()
            self.assertEqual(guardados, [{"lang": "en"}])
            rearmar.assert_called_once_with("settings")
            self.assertEqual(self.p.lang_seg.get(), "English")
            i18n.LANG = "en"
            self.p.lang_seg._botones["Español"].invoke()
            self.assertEqual(guardados[-1], {"lang": "es"})
        i18n.LANG = "es"

    def test_los_cinco_temas_son_tarjetitas_en_cuadricula(self):
        orden = ["Modo oscuro", "Modo claro", "Glass", "Medianoche", "Atardecer"]
        self.assertEqual(list(self.p.theme_names.values()), orden)
        tarjetas = [self.p.theme_seg._botones[n] for n in orden]
        for t in tarjetas:
            self.assertTrue(str(t).startswith(str(self.p.theme_seg) + "."))
        # en un ancho como este caben las cinco en una fila
        self.assertEqual(len({t.winfo_rooty() for t in tarjetas}), 1, "una fila si hay ancho")
        self.assertTrue(all(t.winfo_width() <= 160 for t in tarjetas), "tarjetitas chicas")

    def test_la_cuadricula_se_acomoda_al_ancho(self):
        seg = self.p.theme_seg
        with mock.patch.object(seg, "winfo_width", return_value=330):
            seg._cols = 0
            seg._reacomodar()
        filas = {t.grid_info()["row"] for t in seg._tarjetas}
        self.assertEqual(len(filas), 3, "con poco ancho: 2 por fila, 5 temas en 3 filas")
        with mock.patch.object(seg, "winfo_width", return_value=120):
            seg._cols = 0
            seg._reacomodar()
        self.assertEqual(seg._cols, 1, "nunca menos de una columna")

    def test_el_tema_elegido_lleva_borde_de_acento(self):
        seg = self.p.theme_seg
        for n in self.p.theme_names.values():
            seg.set(n)
            self.assertEqual(seg.get(), n)
            for k, t in seg._botones.items():
                if k == n:
                    self.assertEqual(t.cget("border_color"), ui_common.ACCENT, "el elegido: borde de acento")
                    self.assertEqual(t.cget("border_width"), 2)
                else:
                    self.assertEqual(t.cget("border_color"), ui_common.BORDER)

    def test_tocar_un_tema_lo_cambia(self):
        self.p.theme_seg._tocar(self.p.theme_names["glass"])
        self.app.update()
        self.assertEqual(i18n.THEME, "glass")
        p = self.app.pages["settings"]
        self.assertEqual(p.theme_seg.get(), p.theme_names["glass"])
        self.assertEqual(ui_settings.PESTANA_ACTUAL["id"], "apariencia")
        self.assertEqual(self.app.current, "settings")

    def test_el_desenfoque_va_en_su_fila_al_final_de_tema_bajo_una_rayita(self):
        card = self.p.card_tema
        self.assertTrue(str(self.p.vidrio_switch).startswith(str(card) + "."))
        hijos = [h for h in card.winfo_children() if h.winfo_manager() == "pack"]
        rayas = [h for h in hijos if h.winfo_class() == "Frame" and h.winfo_height() == 1]
        self.assertEqual(len(rayas), 1, "una rayita divisoria")
        self.assertGreaterEqual(rayas[0].winfo_rooty(), self.p.theme_seg.winfo_rooty() + self.p.theme_seg.winfo_height(),
                                "la raya va debajo de los temas")
        self.assertGreater(self.p.vidrio_switch.winfo_rooty(), rayas[0].winfo_rooty(), "y el interruptor debajo de la raya")
        # su propia fila: el interruptor a la derecha
        fila = self.p.vidrio_switch.master
        self.assertGreater(self.p.vidrio_switch.winfo_rootx(), fila.winfo_rootx() + fila.winfo_width() // 2)

    def test_el_desenfoque_tiene_su_titulo_y_su_explicacion(self):
        fila = self.p.vidrio_switch.master
        bloque = [w for w in fila.winfo_children() if w is not self.p.vidrio_switch][0]
        textos = [w.cget("text") for w in bloque.winfo_children()]
        self.assertEqual(textos[0], "Desenfoque de Windows")
        self.assertTrue(textos[1].startswith("Solo en el tema Glass"), "la línea corta que explica qué hace")

    def test_el_interruptor_muestra_encendido_o_apagado(self):
        self.assertEqual(self.p.vidrio_switch.cget("text"), "Encendido" if i18n.VIDRIO else "Apagado")

    def test_margenes_iguales_en_las_dos_tarjetas(self):
        margenes = set()
        for card in (self.p.card_idioma, self.p.card_tema):
            titulo = [h for h in card.winfo_children() if h.winfo_manager() == "pack"][0]
            margenes.add((titulo.winfo_rootx() - card.winfo_rootx(), titulo.winfo_rooty() - card.winfo_rooty()))
        self.assertEqual(len(margenes), 1, "mismos márgenes interiores")

    def test_vidrio_sigue_funcionando(self):
        with mock.patch.object(ui_settings.i18n, "save_settings") as guardar:
            self.p.vidrio_var.set(False)
            self.p.on_vidrio()
            guardar.assert_called_with(vidrio=False)
        i18n.VIDRIO = True

    def test_idioma_sigue_rearmando_en_configuracion(self):
        with mock.patch.object(ui_settings.i18n, "save_settings") as guardar:
            self.p.on_lang("English")
            guardar.assert_called_with(lang="en")
        i18n.LANG = "es"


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
