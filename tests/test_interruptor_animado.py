"""Interruptores animados (v1.0.58): los 3 interruptores de Configuración son InterruptorAnimado. Al cambiar, la
variable y el command se actualizan al instante y solo lo visual se anima (la bolita se desliza y la pista se funde
de gris a ACCENT). Mientras anima se ignoran los clicks extra, y con Espacio también cambia.

Ejecutar:  python -m unittest discover -s tests -p "test_interruptor_animado.py"   (desde la carpeta del proyecto)
"""
import os
import sys
import time
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

import comun  # noqa: E402,F401  (añade src/ a sys.path)
from ventana import preparar_raiz, saltar_sin_pantalla  # noqa: E402


def _bombear(root, cond, maximo=3.0):
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < maximo:
        root.update()
        if cond():
            return True
        time.sleep(0.005)
    root.update()
    return cond()


class InterruptorAnimadoTest(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        import customtkinter as ctk
        from pcmc import ui_common
        self.ctk, self.uc = ctk, ui_common
        preparar_raiz()
        self.root = ctk.CTk()
        self.root.geometry("420x200+40+40")
        self.card = ctk.CTkFrame(self.root, fg_color=ui_common.CARD)
        self.card.pack(fill="both", expand=True)
        self.llamadas = []

    def tearDown(self):
        try:
            self.root.destroy()
        except Exception:  # noqa: BLE001
            pass

    def _nuevo(self, valor):
        var = self.ctk.BooleanVar(value=valor)
        sw = self.uc.InterruptorAnimado(self.card, text="Prueba", variable=var,
                                        command=lambda: self.llamadas.append(var.get()),
                                        font=self.uc.font(13, "bold"), text_color=self.uc.TEXT,
                                        progress_color=self.uc.ACCENT, switch_width=46, switch_height=24)
        sw.pack(anchor="w", padx=20, pady=20)
        _bombear(self.root, lambda: sw.winfo_viewable())
        return var, sw

    def _x_bolita(self, sw):
        """Centro horizontal de la bolita en el lienzo."""
        x0, _y0, x1, _y1 = sw._canvas.bbox("slider_parts")
        return (x0 + x1) / 2

    def _color_pista(self, sw):
        ids = sw._canvas.find_withtag("inner_parts")
        return sw._canvas.itemcget(ids[0], "fill").lower()

    def test_estado_inicial(self):
        var_off, off = self._nuevo(False)
        var_on, on = self._nuevo(True)
        self.assertFalse(var_off.get())
        self.assertTrue(var_on.get())
        self.assertEqual(off.posicion, 0.0)
        self.assertEqual(on.posicion, 1.0)
        self.assertFalse(off.animando or on.animando)
        self.assertLess(self._x_bolita(off), self._x_bolita(on), "apagado a la izquierda, encendido a la derecha")
        self.assertEqual(off.cget("text"), "Prueba")
        self.assertIsInstance(off, self.ctk.CTkSwitch)
        # Mismo tamaño de pista que el CTkSwitch de antes
        self.assertEqual(int(off._canvas.cget("width")), int(off._apply_widget_scaling(46)))
        self.assertEqual(int(off._canvas.cget("height")), int(off._apply_widget_scaling(24)))

    def test_click_cambia_al_instante_y_command_una_vez(self):
        var, sw = self._nuevo(False)
        x_ini = self._x_bolita(sw)
        sw.toggle()
        # Al instante: la variable ya cambió y el command se llamó una vez; lo visual apenas empieza
        self.assertTrue(var.get())
        self.assertEqual(self.llamadas, [True])
        self.assertTrue(sw.animando)
        self.assertLess(sw.posicion, 1.0)
        # Clicks extra mientras anima: no cuentan
        sw.toggle()
        sw.toggle()
        self.assertTrue(var.get())
        self.assertEqual(self.llamadas, [True])
        # A mitad de camino la bolita está entre los dos extremos
        self.assertTrue(_bombear(self.root, lambda: 0.05 < (sw.posicion or 0) < 0.95, 1.0), "no se vio el deslizamiento")
        self.assertTrue(_bombear(self.root, lambda: not sw.animando))
        self.assertEqual(self.llamadas, [True])

    def test_animacion_termina_en_el_extremo_correcto(self):
        var, sw = self._nuevo(False)
        gris = self.uc.c(sw._fg_color).lower()
        x_apagado = self._x_bolita(sw)
        t0 = time.perf_counter()
        sw.toggle()
        self.assertTrue(_bombear(self.root, lambda: not sw.animando))
        dur = (time.perf_counter() - t0) * 1000
        self.assertGreaterEqual(dur, 150, f"la animación duró {dur:.0f} ms")
        self.assertLess(dur, 600, f"la animación duró {dur:.0f} ms")
        self.assertEqual(sw.posicion, 1.0)
        x_encendido = self._x_bolita(sw)
        self.assertGreater(x_encendido, x_apagado + 10)
        acento = self.uc._mezclar(sw._canvas, gris, self.uc.c(self.uc.ACCENT), 1.0)
        self.assertEqual(self._color_pista(sw), acento.lower(), "encendido: la pista termina en ACCENT")
        # Y de vuelta
        sw.toggle()
        self.assertFalse(var.get())
        self.assertTrue(_bombear(self.root, lambda: not sw.animando))
        self.assertEqual(sw.posicion, 0.0)
        self.assertAlmostEqual(self._x_bolita(sw), x_apagado, delta=1)
        self.assertEqual(self._color_pista(sw), self.uc._mezclar(sw._canvas, gris, gris, 0).lower())
        self.assertEqual(self.llamadas, [True, False])

    def test_color_se_funde(self):
        _var, sw = self._nuevo(False)
        gris = self.uc._mezclar(sw._canvas, self.uc.c(sw._fg_color), self.uc.c(sw._fg_color), 0).lower()
        acento = self.uc._mezclar(sw._canvas, gris, self.uc.c(self.uc.ACCENT), 1.0).lower()
        sw.toggle()
        intermedio = _bombear(self.root, lambda: 0.2 < (sw.posicion or 0) < 0.8, 1.0)
        self.assertTrue(intermedio)
        self.assertNotIn(self._color_pista(sw), (gris, acento), "a mitad de camino el color está entre los dos")

    def test_espacio_y_enter(self):
        var, sw = self._nuevo(False)
        sw._canvas.focus_force()
        _bombear(self.root, lambda: self.root.focus_get() is sw._canvas, 1.0)
        sw._canvas.event_generate("<space>")
        self.root.update()
        self.assertTrue(var.get())
        self.assertEqual(self.llamadas, [True])
        self.assertTrue(_bombear(self.root, lambda: not sw.animando))
        self.assertEqual(sw.posicion, 1.0)
        sw._canvas.event_generate("<Return>")
        self.root.update()
        self.assertFalse(var.get())
        self.assertEqual(self.llamadas, [True, False])
        self.assertTrue(_bombear(self.root, lambda: not sw.animando))
        self.assertEqual(sw.posicion, 0.0)

    def test_click_con_raton(self):
        var, sw = self._nuevo(False)
        sw._canvas.event_generate("<Button-1>", x=10, y=10)
        self.root.update()
        self.assertTrue(var.get())
        self.assertEqual(self.llamadas, [True])
        self.assertTrue(_bombear(self.root, lambda: not sw.animando))
        self.assertEqual(sw.posicion, 1.0)

    def test_variable_desde_el_codigo(self):
        """Si el programa regresa la variable (como on_vidrio cuando hay una limpieza en curso), la bolita vuelve a
        su sitio sin llamar al command."""
        var, sw = self._nuevo(True)
        var.set(False)
        self.assertTrue(_bombear(self.root, lambda: not sw.animando))
        self.assertEqual(sw.posicion, 0.0)
        self.assertEqual(sw.get(), False)
        self.assertEqual(self.llamadas, [])


class InterruptoresEnConfiguracionTest(unittest.TestCase):
    def test_los_tres_son_animados(self):
        from unittest import mock
        from ventana import cerrar, nueva_app
        from pcmc import ui_common, ui_settings
        app = nueva_app()
        try:
            app.show("settings")
            app.update()
            p = app.pages["settings"]
            for nombre in ("vidrio_switch", "notice_switch", "prog_switch"):
                self.assertIsInstance(getattr(p, nombre), ui_common.InterruptorAnimado, nombre)
            # El aviso de administrador sigue haciendo lo mismo: guarda (simulado) y cambia el texto
            with mock.patch.object(ui_settings.i18n, "save_settings") as guardar:
                antes = p.notice_var.get()
                p.notice_switch.toggle()
                self.assertEqual(p.notice_var.get(), not antes)
                guardar.assert_called_once_with(show_admin_notice=not antes)
                self.assertEqual(p.notice_switch.cget("text"), p._notice_text())
            # Limpieza programada: solo cambia el texto (se guarda con «Guardar»)
            antes = p.prog_var.get()
            p.prog_switch.toggle()
            self.assertEqual(p.prog_var.get(), not antes)
            self.assertEqual(p.prog_switch.cget("text"), p._prog_text())
        finally:
            cerrar(app)


if __name__ == "__main__":
    unittest.main()
