"""«Ordenar por» de las listas de Ver lista (v1.0.46)."""
import os
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import cleaner, ui_clean  # noqa: E402
from pcmc.ui_clean import ordenar_categorias, ordenar_items  # noqa: E402

from ventana import cerrar, nueva_app  # noqa: E402


def _it(nombre, size, path=None, kind="file"):
    return cleaner.Item(path=path or nombre, size=size, kind=kind)


class OrdenarItemsTest(unittest.TestCase):
    def test_tamano_por_bytes_reales(self):
        items = [_it("a", 9), _it("b", 100), _it("c", 20)]  # como texto «9» > «20» > «100»
        self.assertEqual([i.size for i in ordenar_items(items, "size", False)], [100, 20, 9])
        self.assertEqual([i.size for i in ordenar_items(items, "size", True)], [9, 20, 100])

    def test_nombre_sin_distinguir_mayusculas(self):
        items = [_it("banana", 1), _it("Cereza", 1), _it("avena", 1), _it("Zeta", 1)]
        self.assertEqual([i.path for i in ordenar_items(items, "name", True)], ["avena", "banana", "Cereza", "Zeta"])
        self.assertEqual([i.path for i in ordenar_items(items, "name", False)], ["Zeta", "Cereza", "banana", "avena"])

    def test_fecha_real_de_modificacion(self):
        with tempfile.TemporaryDirectory() as d:
            rutas = []
            for nombre, t in (("viejo", 1_500_000_000), ("medio", 1_600_000_000), ("nuevo", 1_700_000_000)):
                p = os.path.join(d, nombre)
                open(p, "w").close()
                os.utime(p, (t, t))
                rutas.append(p)
            # el nombre y el tamaño van al revés de la fecha, para que solo la fecha pueda ordenarlos bien
            items = [_it("x", 1, rutas[2]), _it("y", 2, rutas[0]), _it("z", 3, rutas[1])]
            self.assertEqual([os.path.basename(i.path) for i in ordenar_items(items, "date", True)],
                             ["viejo", "medio", "nuevo"])
            self.assertEqual([os.path.basename(i.path) for i in ordenar_items(items, "date", False)],
                             ["nuevo", "medio", "viejo"])

    def test_sin_fecha_no_rompe_y_no_modifica_la_lista(self):
        items = [_it("nada1", 1, r"Z:\no\existe", "file"), _it("accion", 2, "x", "action")]
        original = list(items)
        self.assertEqual(len(ordenar_items(items, "date", True)), 2)
        self.assertEqual(items, original)


class OrdenarEnPantallaTest(unittest.TestCase):
    def setUp(self):
        self.app = nueva_app(geometry="1500x800")
        self._orden = dict(ui_clean.ORDEN)

    def tearDown(self):
        ui_clean.ORDEN.update(self._orden)
        cerrar(self.app)

    def _pagina(self):
        for w in self.app.winfo_children():
            pass
        found = []

        def buscar(w):
            if isinstance(w, ui_clean.CleanPage):
                found.append(w)
            for h in w.winfo_children():
                buscar(h)
        buscar(self.app)
        return found[0]

    def test_control_a_la_derecha_de_ninguna_y_cambia_el_orden_sin_tocar_la_seleccion(self):
        pg = self._pagina()
        self.app.update()
        # la etiqueta, el desplegable y el botón están a la derecha del botón «Ninguna»
        ninguna = pg.btn_ninguna
        self.assertTrue(pg._orden_junto, "con la ventana ancha va en la misma fila")
        self.assertAlmostEqual(pg.menu_orden.winfo_rooty(), ninguna.winfo_rooty(), delta=12)
        self.assertGreater(pg.lbl_orden.winfo_rootx(), ninguna.winfo_rootx())
        self.assertGreater(pg.menu_orden.winfo_rootx(), pg.lbl_orden.winfo_rootx())
        self.assertGreater(pg.btn_sentido.winfo_rootx(), pg.menu_orden.winfo_rootx())
        for w in (pg.lbl_orden, pg.menu_orden, pg.btn_sentido):
            self.assertTrue(w.winfo_viewable())
        self.assertEqual(pg.menu_orden.cget("values"), ["Nombre", "Tamaño", "Fecha de modificación"])
        self.assertEqual(ui_clean.ORDEN, {"campo": "size", "asc": False})  # por defecto, como antes
        self.assertEqual(pg.btn_sentido.cget("text"), "▼")

        marcadas = [(r.cat.id, r.var.get()) for r in pg.rows]
        items = {r.cat.id: list(r.cat.items) for r in pg.rows}
        pg._cambiar_campo("Nombre")
        pg._cambiar_sentido()
        self.assertEqual(ui_clean.ORDEN, {"campo": "name", "asc": True})
        self.assertEqual(pg.btn_sentido.cget("text"), "▲")
        pg._cambiar_campo("Fecha de modificación")
        self.assertEqual(ui_clean.ORDEN["campo"], "date")
        self.assertEqual(marcadas, [(r.cat.id, r.var.get()) for r in pg.rows])
        self.assertEqual(items, {r.cat.id: list(r.cat.items) for r in pg.rows})

    def test_con_ventana_angosta_baja_debajo_sin_apretar_los_botones(self):
        pg = self._pagina()
        self.app.geometry("1000x680")
        self.app.update()
        self.app.update_idletasks()
        pg._acomodar_orden()
        self.app.update()
        for b in (pg.btn_reco, pg.btn_ninguna):
            self.assertGreaterEqual(b.winfo_width(), 70 if b is pg.btn_ninguna else 100)
        self.assertTrue(pg.menu_orden.winfo_viewable())


class OrdenarTarjetasTest(unittest.TestCase):
    """v1.0.47: «Ordenar por» reordena las tarjetas de la vista principal, sin volver a analizar."""

    def setUp(self):
        self.app = nueva_app(geometry="1500x800")
        self._orden = dict(ui_clean.ORDEN)
        self.pg = OrdenarEnPantallaTest._pagina(self)

    def tearDown(self):
        ui_clean.ORDEN.update(self._orden)
        cerrar(self.app)

    def _simular_analisis(self, d):
        """Marca todo como analizado con tamaños conocidos (papelera 322,9 MB; temporales de Windows 106,6 MB)."""
        MB = 1024 * 1024
        for r in self.pg.rows:
            r.cat.items = []
            r.cat.scanned = True
        tam = {"recycle": int(322.9 * MB), "win_temp": int(106.6 * MB)}
        ids = [r.cat.id for r in self.pg.rows]
        self.assertIn("recycle", ids)
        for n, r in enumerate(self.pg.rows):
            t = tam.get(r.cat.id, (n + 1) * 1000)
            ruta = os.path.join(d, f"{r.cat.id}.bin")
            open(ruta, "w").close()
            os.utime(ruta, (1_500_000_000 + n * 1000, 1_500_000_000 + n * 1000))
            r.cat.items = [cleaner.Item(ruta, t)]

    def _ids_en_pantalla(self):
        self.app.update()
        hijos = self.pg.scroll.winfo_children()
        filas = [h for h in hijos if isinstance(h, ui_clean.CategoryRow) and h.winfo_manager() == "pack"]
        filas.sort(key=lambda w: w.winfo_y())
        return [f.cat.id for f in filas]

    def test_tamano_descendente_ascendente_nombre_y_fecha(self):
        with tempfile.TemporaryDirectory() as d:
            self._simular_analisis(d)
            marcadas = [(r.cat.id, r.var.get()) for r in self.pg.rows]
            items = {r.cat.id: list(r.cat.items) for r in self.pg.rows}
            tamanos = {r.cat.id: r.cat.size for r in self.pg.rows}
            self.pg.rows[3].var.set(not self.pg.rows[3].var.get())  # una marca distinta de la de fábrica
            marcadas = [(r.cat.id, r.var.get()) for r in self.pg.rows]

            self.pg._scan_done()  # al terminar el análisis se aplica el orden por defecto: Tamaño, mayor primero
            ids = self._ids_en_pantalla()
            self.assertEqual(ids[0], "recycle")
            self.assertEqual(ids[1], "win_temp")
            self.assertEqual(ids, [c.id for c in ordenar_categorias(self.pg.cats, "size", False)])

            self.pg._cambiar_sentido()  # ascendente: la papelera, la última
            ids = self._ids_en_pantalla()
            self.assertEqual(ids[-1], "recycle")
            self.assertEqual(ids[-2], "win_temp")

            self.pg._cambiar_campo("Nombre")
            nombres = [ui_clean._(next(r.cat for r in self.pg.rows if r.cat.id == i).name).casefold()
                       for i in self._ids_en_pantalla()]
            self.assertEqual(nombres, sorted(nombres))
            self.pg._cambiar_sentido()
            nombres = [ui_clean._(next(r.cat for r in self.pg.rows if r.cat.id == i).name).casefold()
                       for i in self._ids_en_pantalla()]
            self.assertEqual(nombres, sorted(nombres, reverse=True))

            # fecha: la última categoría (mtime más reciente) primero con ▼; se lee en segundo plano
            self.pg._cambiar_campo("Fecha de modificación")
            for _i in range(100):
                self.app.update()
                if self.pg._fechas is not None:
                    break
                import time
                time.sleep(0.05)
            self.assertIsNotNone(self.pg._fechas)
            self.assertEqual(self._ids_en_pantalla(), [c.id for c in ordenar_categorias(
                self.pg.cats, "date", False, self.pg._fechas)])
            self.assertEqual(self._ids_en_pantalla()[0], self.pg.cats[-1].id)

            # nada de lo demás cambió
            self.assertEqual(marcadas, [(r.cat.id, r.var.get()) for r in self.pg.rows])
            self.assertEqual(items, {r.cat.id: list(r.cat.items) for r in self.pg.rows})
            self.assertEqual(tamanos, {r.cat.id: r.cat.size for r in self.pg.rows})
            self.assertEqual([r.cat.id for r in self.pg.rows], [c.id for c in self.pg.cats])

    def test_sin_analizar_queda_el_orden_de_siempre(self):
        self.pg._cambiar_sentido()
        self.pg._cambiar_campo("Nombre")
        self.assertEqual(self._ids_en_pantalla(), [c.id for c in self.pg.cats])

    def test_ordenar_categorias_sin_fecha_van_al_final(self):
        from types import SimpleNamespace as NS
        cats = [NS(id="a", name="Beta", size=1), NS(id="b", name="Alfa", size=2), NS(id="c", name="Gamma", size=3)]
        f = {"a": 5.0, "b": 0.0, "c": 9.0}
        self.assertEqual([x.id for x in ordenar_categorias(cats, "date", False, f)], ["c", "a", "b"])
        self.assertEqual([x.id for x in ordenar_categorias(cats, "date", True, f)], ["a", "c", "b"])


if __name__ == "__main__":
    unittest.main()
