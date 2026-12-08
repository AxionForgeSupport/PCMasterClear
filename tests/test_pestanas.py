"""v1.0.50: Configuración con 5 pestañas arriba (Apariencia, Limpieza automática, Actualizaciones, Privacidad y datos,
Apoyo).

- Al tocar una pestaña solo se ve el panel de ese grupo; los demás quedan escondidos.
- Todas las opciones siguen presentes y cada una en su grupo.
- La pestaña activa se marca y se recuerda al salir de Configuración y volver (y al rearmar la ventana).
- El armado por trozos de la 1.0.49 sigue: la pestaña abierta se arma primero y el resto después.
Con pantalla (sin ella, se salta). Ejecutar:  python -m unittest discover -s tests -p "test_pestanas.py"
"""
import os
import sys
import time
import tkinter as tk
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import i18n, ui_settings  # noqa: E402
from ventana import cerrar, nueva_app, saltar_sin_pantalla  # noqa: E402

CLAVES = ["apariencia", "limpieza", "actualizaciones", "privacidad", "apoyo"]
# lo que hay en cada pestaña (textos que ya existían: no se cambió ninguno)
CONTENIDO = {
    "apariencia": ["Idioma", "Tema", "Glass: desenfoque de Windows"],
    "limpieza": ["Limpieza programada", "Categorías que se limpian solas", "Guardar"],
    "actualizaciones": ["Actualizaciones", "Buscar actualizaciones"],
    "privacidad": ["Los ajustes se guardan en", "Privacidad", "Ver política de privacidad",
                   "Mostrar aviso de permisos de administrador"],
    "apoyo": ["Apoyar el proyecto", "Donar para el cafecito"],
}


def _textos(w):
    out = []
    try:
        out.append(str(w.cget("text")))
    except (tk.TclError, ValueError, AttributeError):
        pass
    try:
        for v in w.cget("values"):
            out.append(str(v))
    except (tk.TclError, ValueError, AttributeError):
        pass
    for h in w.winfo_children():
        out += _textos(h)
    return out


def _bombear(app, hasta, limite=10.0):
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < limite:
        app.update()
        if hasta():
            return True
        time.sleep(0.002)
    return False


class TestPestanas(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        ui_settings.PESTANA_ACTUAL["id"] = "apariencia"
        self.app = nueva_app(geometry="1300x800")
        self.app.show("settings")
        self.app.update()
        self.p = self.app.pages["settings"]

    def tearDown(self):
        cerrar(self.app)
        ui_settings.PESTANA_ACTUAL["id"] = "apariencia"
        i18n.LANG = "es"

    def _visibles(self):
        return [k for k in CLAVES if self.p.paneles[k].winfo_manager()]

    def test_hay_cinco_pestanas_arriba_en_orden(self):
        self.assertEqual([k for k, _n in ui_settings.PESTANAS], CLAVES)
        self.assertEqual(list(self.p.tab_names.values()),
                         ["Apariencia", "Limpieza automática", "Actualizaciones", "Privacidad y datos", "Apoyo"])
        # las pestañas están arriba del contenido que se desplaza
        self.assertLess(self.p.tab_seg.winfo_rooty(), self.p.body.winfo_rooty())

    def test_cada_pestana_muestra_solo_su_grupo(self):
        for k in CLAVES:
            self.p._on_tab(self.p.tab_names[k])
            self.app.update()
            self.assertEqual(self._visibles(), [k], f"pestaña {k}")
            self.assertEqual(self.p.tab_seg.get(), self.p.tab_names[k], "la pestaña activa se marca")
            self.assertTrue(self.p.paneles[k].winfo_viewable())

    def test_todas_las_opciones_siguen_y_cada_una_en_su_grupo(self):
        for k, esperados in CONTENIDO.items():
            textos = " | ".join(_textos(self.p.paneles[k]))
            for e in esperados:
                self.assertIn(e, textos, f"falta «{e}» en la pestaña {k}")
        # y el título de cada grupo no aparece en las otras pestañas
        for k, esperados in CONTENIDO.items():
            for otro in CLAVES:
                if otro != k:
                    self.assertNotIn(esperados[0], " | ".join(_textos(self.p.paneles[otro])),
                                     f"«{esperados[0]}» no debe estar en la pestaña {otro}")
        # los controles de siempre existen y funcionan
        for attr in ("lang_seg", "theme_seg", "vidrio_switch", "notice_switch", "prog_switch", "freq_seg",
                     "day_menu", "hour_menu", "min_menu", "check_btn", "update_btn", "update_status", "prog_status"):
            self.assertTrue(hasattr(self.p, attr), attr)
        self.assertEqual(len(self.p.cat_vars), len(ui_settings.programada.SAFE_IDS))

    def test_los_controles_estan_en_el_panel_que_les_toca(self):
        def en(panel, w):
            return str(w).startswith(str(self.p.paneles[panel]) + ".")
        self.assertTrue(all(en("apariencia", getattr(self.p, a)) for a in ("lang_seg", "theme_seg", "vidrio_switch")))
        self.assertTrue(all(en("limpieza", getattr(self.p, a)) for a in ("prog_switch", "freq_seg", "hour_menu")))
        self.assertTrue(en("actualizaciones", self.p.check_btn))
        self.assertTrue(en("privacidad", self.p.notice_switch))

    def test_en_todas_las_pestanas_las_tarjetas_van_apiladas_sin_huecos_vacios(self):
        """v1.0.52: cada tarjeta a todo el ancho, una debajo de otra, del alto de su contenido y con los mismos márgenes."""
        for k in CLAVES:
            self.p._on_tab(self.p.tab_names[k])
            for _i in range(10):
                self.app.update()
                time.sleep(0.01)
            panel = self.p.paneles[k]
            tarjetas = [c for c in panel.winfo_children() if c.winfo_manager() == "pack" and c.winfo_height() > 60]
            self.assertTrue(tarjetas, k)
            self.assertEqual(len({c.winfo_rootx() for c in tarjetas}), 1, f"{k}: mismo borde izquierdo")
            for c in tarjetas:
                self.assertGreaterEqual(c.winfo_width(), panel.winfo_width() - 4, f"{k}: a todo el ancho")
                hijos = [h for h in c.winfo_children() if h.winfo_manager() in ("pack", "grid")]
                fondo = max(h.winfo_rooty() + h.winfo_height() for h in hijos)
                hueco = c.winfo_rooty() + c.winfo_height() - fondo
                self.assertLessEqual(hueco, 24, f"{k}: la tarjeta tiene un hueco vacío abajo ({hueco} px)")
                self.assertGreaterEqual(hueco, 0)
            for arriba, abajo in zip(tarjetas, tarjetas[1:]):
                self.assertGreaterEqual(abajo.winfo_rooty(), arriba.winfo_rooty() + arriba.winfo_height(),
                                        f"{k}: apiladas, no lado a lado")
                self.assertLess(abajo.winfo_rooty() - (arriba.winfo_rooty() + arriba.winfo_height()), 24)

    def test_la_pestana_se_recuerda_al_salir_y_volver(self):
        self.p._on_tab(self.p.tab_names["privacidad"])
        self.app.show("clean")
        self.app.show("settings")
        self.app.update()
        self.assertEqual(self._visibles(), ["privacidad"])
        self.assertEqual(self.p.tab_seg.get(), "Privacidad y datos")

    def test_la_pestana_se_recuerda_al_rearmar_la_ventana(self):
        self.p._on_tab(self.p.tab_names["actualizaciones"])
        self.app.rebuild("settings")  # lo que pasa al cambiar de tema o de idioma
        self.app.update()
        nueva = self.app.pages["settings"]
        self.assertEqual([k for k in CLAVES if nueva.paneles[k].winfo_manager()], ["actualizaciones"])

    def test_en_ingles_las_pestanas_se_traducen(self):
        cerrar(self.app)
        self.app = nueva_app(lang="en", geometry="1300x800")
        self.app.show("settings")
        self.app.update()
        self.assertEqual(list(self.app.pages["settings"].tab_names.values()),
                         ["Appearance", "Automatic cleaning", "Updates", "Privacy and data", "Support"])

    def test_opciones_siguen_funcionando_cambiando_de_pestana(self):
        with mock.patch.object(ui_settings.i18n, "save_settings") as guardar:
            self.p._on_tab(self.p.tab_names["privacidad"])
            self.p.notice_var.set(not self.p.notice_var.get())
            self.p.on_notice()
            guardar.assert_called_once()


class TestPestanasPorTrozos(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        ui_settings.PESTANA_ACTUAL["id"] = "apariencia"
        self.app = None

    def tearDown(self):
        cerrar(self.app)
        ui_settings.PESTANA_ACTUAL["id"] = "apariencia"

    def _sin_trozos_off(self):
        return mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != "PCMC_SIN_TROZOS"},
                               clear=True)

    def test_la_pestana_abierta_se_arma_primero_y_el_resto_despues(self):
        ui_settings.PESTANA_ACTUAL["id"] = "apoyo"
        capturado = []
        real = ui_settings.construir_por_trozos
        with self._sin_trozos_off(), mock.patch.object(
                ui_settings, "construir_por_trozos", lambda w, pasos, *a, **k: (capturado.append(pasos),
                                                                              real(w, pasos, *a, **k))[1]):
            self.app = nueva_app(geometry="1300x800")
            self.app.show("settings")
            p = self.app.pages["settings"]
        self.assertEqual(capturado[0][0].__name__, "_build_apoyo")  # la pestaña abierta, primero
        self.assertEqual(len(capturado[0]), 6)
        with self._sin_trozos_off():
            self.assertTrue(hasattr(p, "lang_seg"))  # la primera pestaña (Apariencia) siempre se arma ya
            self.assertTrue(_bombear(self.app, lambda: hasattr(p, "prog_switch") and hasattr(p, "update_btn")
                                     and hasattr(p, "notice_switch")), "el resto no se armó")

    def test_la_pantalla_aparece_vacia_y_se_completa(self):
        with self._sin_trozos_off():
            self.app = nueva_app(geometry="1300x800")
            self.app.show("settings")
            p = self.app.pages["settings"]
            self.assertFalse(hasattr(p, "prog_switch"), "la limpieza programada se arma después, por trozos")
            self.assertTrue(_bombear(self.app, lambda: hasattr(p, "notice_switch") and hasattr(p, "update_btn")
                                     and hasattr(p, "prog_switch")))


if __name__ == "__main__":
    unittest.main()
