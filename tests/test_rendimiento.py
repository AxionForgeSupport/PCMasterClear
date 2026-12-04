"""Rendimiento y scroll: carga de listas, ruedita (filas, borde, barra), caché y congelamientos de la ventana.

v1.0.30: importar este módulo no hace nada; la ventana se crea dentro de la prueba (sin pantalla, se salta).
Las listas de Apps y Apps de Windows son las reales de esta PC (solo se leen).

Ejecutar:  python -m unittest discover -s tests -p "test_rendimiento.py"   (desde la carpeta del proyecto)
           python tests/test_rendimiento.py   (igual, con el detalle impreso)
"""
import os
import sys
import time
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

from comun import cuando  # noqa: E402
from ventana import cerrar, nueva_app  # noqa: E402

CONGELAMIENTO_MAX = 3.0  # s: una pausa así de larga sería un cuelgue, no un tirón (el detalle se imprime igual)


class TestRendimiento(unittest.TestCase):
    def setUp(self):
        self.t0 = time.perf_counter()
        self.app = nueva_app(admin=True, geometry="1280x800+40+20")
        print(f"\n  ventana lista en {time.perf_counter() - self.t0:.2f}s", flush=True)

    def tearDown(self):
        cerrar(self.app)

    def test_listas_scroll_y_pantallas_sin_congelar(self):
        import customtkinter as ctk
        app = self.app
        ultimo = [time.perf_counter()]
        congelamientos, etapa, vencidos, scroll = [], ["inicio"], [], {}
        terminado = []

        def latido():
            ahora = time.perf_counter()
            if ahora - ultimo[0] > 0.15:
                congelamientos.append((round(ahora - ultimo[0], 2), etapa[0]))
            ultimo[0] = ahora
            app.after(20, latido)

        def ruedita(w, clics):
            for _i in range(abs(clics)):
                w.event_generate("<MouseWheel>", delta=-120 if clics > 0 else 120, x=10, y=10)
                app.update()

        def probar_lista(page, nombre, luego):
            t = page.tree
            sb = [w for w in t.master.winfo_children() if isinstance(w, ctk.CTkScrollbar)][0]
            t.yview_moveto(0)
            app.update()
            ruedita(t, 5)
            a = t.yview()[0]
            ruedita(t.master._canvas, 3)
            b = t.yview()[0]
            ruedita(sb._canvas, 3)
            c = t.yview()[0]
            print(f"  {nombre}: ruedita filas→{a:.2f}, borde→{b:.2f}, barra→{c:.2f}", flush=True)
            st, n = time.perf_counter(), 0
            while t.yview()[1] < 1.0 and n < 300:
                ruedita(t, 1)
                n += 1
            print(f"  {nombre}: hasta el final en {n} clics, "
                  f"{(time.perf_counter() - st) / max(n, 1) * 1000:.0f} ms por clic", flush=True)
            sb._command("moveto", 0.5)
            app.update()
            print(f"  {nombre}: barra a la mitad → {t.yview()[0]:.2f}", flush=True)
            scroll[nombre] = (a, b, c, t.yview()[1] >= 1.0 or n < 300)
            luego()

        def apps():
            etapa[0] = "Apps"
            app.show("apps")
            p = app.pages["apps"]
            t1 = time.perf_counter()
            cuando(app, lambda: p.apps and not p._spinner.winfo_ismapped(),
                   lambda _r: (print(f"  Apps visible tras {time.perf_counter() - t1:.2f}s ({len(p.apps)})",
                                     flush=True),
                               app.after(2500, lambda: probar_lista(p, "Apps", win))),
                   etiqueta="Apps", al_vencer=vencidos.append)

        def win():
            etapa[0] = "Apps de Windows"
            app.show("winapps")
            p = app.pages["winapps"]
            cuando(app, lambda: p.apps and not p._spinner.winfo_ismapped(),
                   lambda _r: app.after(2000, lambda: probar_lista(p, "Apps de Windows", resto)),
                   etiqueta="Apps de Windows", al_vencer=vencidos.append)

        def resto():
            for k in ("clean", "disk", "dup", "startup", "restore", "history", "manual", "settings", "apps",
                      "winapps"):
                etapa[0] = "abrir " + k
                t = time.perf_counter()
                app.show(k)
                app.update()
                print(f"  abrir {k}: {time.perf_counter() - t:.2f}s", flush=True)
            etapa[0] = "analizar"
            app.show("clean")
            app.pages["clean"].on_scan()

            def fin(_r):
                print("  Analizar en Limpieza: terminó sin congelar la ventana", flush=True)
                print("congelamientos (>150 ms):", congelamientos, flush=True)
                terminado.append(True)
                app.destroy()
            cuando(app, lambda: not app.pages["clean"].busy, fin, etiqueta="analizar", al_vencer=vencidos.append)

        app.after(20, latido)
        app.after(600, apps)
        app.mainloop()

        self.assertEqual(vencidos, [], f"se venció el tiempo esperando: {vencidos}")
        self.assertTrue(terminado, "el recorrido no llegó al final")
        for nombre in ("Apps", "Apps de Windows"):
            self.assertIn(nombre, scroll)
            self.assertTrue(scroll[nombre][3], f"{nombre}: la ruedita no llegó al final de la lista")
        largos = [c for c in congelamientos if c[0] > CONGELAMIENTO_MAX]
        self.assertEqual(largos, [], f"la ventana se congeló más de {CONGELAMIENTO_MAX} s")


if __name__ == "__main__":
    unittest.main()
