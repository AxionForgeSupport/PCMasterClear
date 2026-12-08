"""«Ordenar por» de las listas de Ver lista (v1.0.46)."""
import os
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import cleaner, ui_clean  # noqa: E402
from pcmc.ui_clean import ordenar_items  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
