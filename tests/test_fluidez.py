"""v1.0.49: fluidez. Manual y Configuración aparecen al instante (se arman por trozos, sin congelar la ventana) y ya
están listas cuando se abren (se adelantan en segundo plano); el análisis corre fuera del hilo de la interfaz.

- Sin pantalla: construir_por_trozos (un paso que falla no frena los demás, se detiene si la pantalla se destruye,
  modo de golpe con PCMC_SIN_TROZOS).
- Con pantalla (sin ella, se salta): Manual y Configuración se arman por partes y quedan completas; ningún trozo
  congela la ventana; el precalentado deja las dos pantallas listas; el análisis no se ejecuta en el hilo de Tk.

Ejecutar:  python -m unittest discover -s tests -p "test_fluidez.py"   (desde la carpeta del proyecto)
"""
import os
import sys
import threading
import time
import tkinter as tk
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import cleaner, ui_manual, ui_settings  # noqa: E402
from pcmc import ui_common  # noqa: E402
from ventana import cerrar, hay_pantalla, nueva_app, saltar_sin_pantalla  # noqa: E402

LIMITE_TROZO = 0.30  # s: ningún trozo debe congelar la ventana más que esto (medido ~0.05 s)


def _sin_trozos_off():
    """Entorno con el armado por trozos ENCENDIDO (en las demás pruebas va apagado)."""
    return mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != "PCMC_SIN_TROZOS"}, clear=True)


def _midiendo(modulo, duraciones):
    """Parche de construir_por_trozos de un módulo que anota cuánto tarda CADA trozo (un update() puede juntar varios,
    por eso se mide aquí y no alrededor de update)."""
    real = modulo.construir_por_trozos

    def envuelto(w, pasos, *a, **k):
        def med(p):
            def f():
                t = time.perf_counter()
                try:
                    p()
                finally:
                    duraciones.append(time.perf_counter() - t)
            return f
        return real(w, [med(p) for p in pasos], *a, **k)
    return mock.patch.object(modulo, "construir_por_trozos", envuelto)


def _bombear(app, hasta, limite=10.0):
    """Atiende eventos hasta que se cumpla la condición. Devuelve (cumplida, lo que más tardó un solo update)."""
    t0, peor = time.perf_counter(), 0.0
    while time.perf_counter() - t0 < limite:
        t = time.perf_counter()
        app.update()
        peor = max(peor, time.perf_counter() - t)
        if hasta():
            return True, peor
        time.sleep(0.002)
    return False, peor


class TestConstruirPorTrozos(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        self.root = tk.Tk()
        self.root.withdraw()

    def tearDown(self):
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def test_los_pasos_corren_en_orden_y_al_final_avisa(self):
        hechos, fin = [], []
        with _sin_trozos_off():
            ui_common.construir_por_trozos(self.root, [lambda i=i: hechos.append(i) for i in range(5)],
                                           al_terminar=lambda: fin.append(1))
            self.assertEqual(hechos, [])  # nada se arma de golpe: la pantalla ya aparece
            _bombear(self.root, lambda: fin)
        self.assertEqual(hechos, [0, 1, 2, 3, 4])
        self.assertEqual(fin, [1])

    def test_un_paso_que_falla_no_frena_los_demas(self):
        hechos = []

        def malo():
            raise ValueError("falla de prueba")
        with _sin_trozos_off(), mock.patch("builtins.print"):
            ui_common.construir_por_trozos(self.root, [lambda: hechos.append(1), malo, lambda: hechos.append(3)])
            _bombear(self.root, lambda: len(hechos) == 2)
        self.assertEqual(hechos, [1, 3])

    def test_se_detiene_sin_errores_si_la_pantalla_se_destruye(self):
        marco = tk.Frame(self.root)
        hechos = []

        def destruir():
            hechos.append("d")
            marco.destroy()
        with _sin_trozos_off():
            ui_common.construir_por_trozos(marco, [destruir, lambda: hechos.append("x"), lambda: hechos.append("y")])
            for _i in range(20):
                self.root.update()
                time.sleep(0.003)
        self.assertEqual(hechos, ["d"])

    def test_con_la_variable_arma_todo_de_golpe(self):
        hechos = []
        with mock.patch.dict(os.environ, {"PCMC_SIN_TROZOS": "1"}):
            ui_common.construir_por_trozos(self.root, [lambda: hechos.append(1), lambda: hechos.append(2)])
        self.assertEqual(hechos, [1, 2])


class TestPantallasPesadas(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        self.app = None

    def tearDown(self):
        cerrar(self.app)

    def _app_con_trozos(self):
        with _sin_trozos_off():
            self.app = nueva_app(geometry="1300x800")
        return self.app

    def test_manual_aparece_al_instante_y_se_completa_sin_congelar(self):
        app = self._app_con_trozos()
        duraciones = []
        with _sin_trozos_off(), _midiendo(ui_manual, duraciones):
            app.show("manual")
            pagina = app.pages["manual"]
            self.assertEqual(len(pagina.body.winfo_children()), 0, "las tarjetas se arman después, no de golpe")
            self.assertTrue(pagina.winfo_manager())  # la pantalla ya está puesta
            ok, peor = _bombear(app, lambda: self._manual_completo(pagina))
            self.assertTrue(ok, "el Manual no se completó")
            self.assertGreater(len(duraciones), 20)
            self.assertLess(max(duraciones), LIMITE_TROZO, "un trozo del Manual congeló la ventana")

    @staticmethod
    def _manual_completo(pagina):
        # una tarjeta por sección + «Tu seguridad» + el consejo
        tarjetas = [w for w in pagina.body.winfo_children() if w.winfo_class() == "Frame"]
        return len(tarjetas) >= len(ui_manual.SECTIONS) + 2

    def test_configuracion_deja_listo_lo_primero_y_completa_el_resto(self):
        app = self._app_con_trozos()
        duraciones = []
        with _sin_trozos_off(), _midiendo(ui_settings, duraciones):
            app.show("settings")
            p = app.pages["settings"]
            # lo primero (idioma, tema, aviso) está ya; lo demás se arma después
            self.assertTrue(hasattr(p, "theme_seg") and hasattr(p, "vidrio_var"))
            self.assertFalse(hasattr(p, "prog_switch"))
            p.refresh_update()  # llamarlo antes de que exista esa tarjeta no debe fallar
            ok, peor = _bombear(app, lambda: getattr(p, "update_btn", None) is not None
                                and hasattr(p, "prog_switch") and self._tiene_privacidad(p))
            self.assertTrue(ok, "Configuración no se completó")
            self.assertGreater(len(duraciones), 3)
            self.assertLess(max(duraciones), LIMITE_TROZO, "un trozo de Configuración congeló la ventana")

    @staticmethod
    def _tiene_privacidad(p):
        textos = []

        def rec(w):
            try:
                textos.append(str(w.cget("text")))
            except (tk.TclError, ValueError, AttributeError):
                pass
            for h in w.winfo_children():
                rec(h)
        rec(p.body)
        return any("política de privacidad" in t.lower() for t in textos)

    def test_el_precalentado_deja_manual_y_configuracion_listos(self):
        app = self._app_con_trozos()
        with _sin_trozos_off():
            self.assertNotIn("manual", app.pages)
            ok, _p = _bombear(app, lambda: "manual" in app.pages and "settings" in app.pages, limite=8)
            self.assertTrue(ok, "no se adelantaron Manual y Configuración")
            man, ajustes = app.pages["manual"], app.pages["settings"]
            ok, _p = _bombear(app, lambda: self._manual_completo(man) and hasattr(ajustes, "prog_switch")
                              and getattr(ajustes, "update_btn", None) is not None, limite=8)
            self.assertTrue(ok)
            for k in ("manual", "settings"):  # abrirlas ya no arma nada: solo se muestran
                t = time.perf_counter()
                app.show(k)
                app.update()
                self.assertLess(time.perf_counter() - t, 0.2, f"abrir {k} tardó")

    def test_el_analisis_corre_fuera_del_hilo_de_la_interfaz(self):
        app = self._app_con_trozos()
        principal = threading.current_thread()
        hilos = []

        def scan_falso(self, seen=None):
            hilos.append(threading.current_thread())
            time.sleep(0.01)
            self.items, self.scanned = [], True
        # todas las categorías, también las que tienen su propio análisis (así no se tocan los discos de esta PC)
        clases = [cleaner.Category]
        for c in clases:
            clases += [k for k in c.__subclasses__() if k not in clases]
        parches = [mock.patch.object(c, "scan", scan_falso) for c in clases if "scan" in c.__dict__]
        for pa in parches:
            pa.start()
        self.addCleanup(lambda: [pa.stop() for pa in parches])
        if True:
            pagina = app.pages["clean"]
            t = time.perf_counter()
            pagina.on_scan()
            self.assertLess(time.perf_counter() - t, 0.2, "on_scan no debe esperar al análisis")
            self.assertTrue(pagina.busy)
            ok, peor = _bombear(app, lambda: not pagina.busy, limite=20)
        self.assertTrue(ok, "el análisis no terminó")
        self.assertGreaterEqual(len(hilos), len(pagina.cats))
        self.assertTrue(all(h is not principal for h in hilos), "un análisis corrió en el hilo de la interfaz")
        self.assertLess(peor, LIMITE_TROZO, "la ventana se congeló mientras analizaba")


if __name__ == "__main__":
    unittest.main()
