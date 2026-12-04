"""Apps de Windows: lista sin apps críticas, buscador, y desinstalación SIMULADA (no se quita ninguna app).

v1.0.30: importar este módulo no hace nada; la carpeta de datos falsa y los reemplazos se crean en setUp.

Ejecutar:  python -m unittest discover -s tests -p "test_apps_windows.py"   (desde la carpeta del proyecto)
"""
import os
import shutil
import sys
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

from comun import SANDBOX, carpeta_sandbox, cuando, presionar, ventanas  # noqa: E402
from ventana import cerrar, nueva_app, saltar_sin_pantalla  # noqa: E402

CRITICAS = ["microsoft.windowsstore", "microsoft.windows.shellexperiencehost",
            "microsoft.windows.startmenuexperiencehost", "microsoft.sechealthui", "microsoft.windows.sechealthui"]


@unittest.skipUnless(os.name == "nt", "necesita Windows (apps de la Tienda)")
class TestAppsDeWindows(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        from pcmc import history, leftovers, restore, winapps
        self.fake = os.path.join(os.environ["LOCALAPPDATA"], "Packages",
                                 "PCMCTest.WorldNationalParks_8wekyb3d8bbwe")
        self.addCleanup(shutil.rmtree, self.fake, True)
        os.makedirs(os.path.join(self.fake, "LocalState"), exist_ok=True)
        with open(os.path.join(self.fake, "LocalState", "cache.bin"), "wb") as f:
            f.write(b"x" * 50000)
        carpeta_sandbox()
        self.llamadas, self.fuera = [], []

        def borrar_en_prueba(path):
            if os.path.normcase(path) != os.path.normcase(self.fake):
                self.fuera.append(path)
                return False, "fuera"
            shutil.rmtree(path)
            return True, ""

        for p in (mock.patch.object(history, "HIST_FILE", os.path.join(SANDBOX, "historial.json")),
                  mock.patch.object(history, "LOG_DIR", SANDBOX),
                  mock.patch.object(winapps, "uninstall",
                                    lambda a: (self.llamadas.append(a.full_name) or True, "")),  # SIMULADO
                  mock.patch.object(winapps, "data_folder", lambda a: self.fake),
                  mock.patch.object(leftovers, "send_to_recycle_bin", borrar_en_prueba),
                  mock.patch.object(restore, "protection_enabled", lambda d="C": True),
                  mock.patch.object(restore, "create_point", lambda description="": (
                      True, "ok", "ok", {"seq": 8, "desc": "PRUEBA", "date": None}, ""))):
            p.start()
            self.addCleanup(p.stop)
        self.app = nueva_app(admin=True, geometry="1280x800+40+20")
        self.addCleanup(cerrar, self.app)

    def test_lista_buscador_y_desinstalacion_simulada(self):
        from pcmc.i18n import _
        app, res, vencidos, st = self.app, {}, [], {}

        def esperar(cond, luego, etiqueta=""):
            cuando(app, cond, luego, etiqueta=etiqueta, al_vencer=vencidos.append)

        def p1():
            app.show("winapps")
            st["page"] = app.pages["winapps"]
            esperar(lambda: st["page"].apps, p2, "lista")

        def p2(_r):
            page = st["page"]
            nombres = [a.name.lower() for a in page.apps]
            res["criticas"] = [c for c in CRITICAS if c in nombres]
            page.search.insert(0, "xbox")
            page.fill()
            res["xbox"] = [(a.display, a.name, getattr(a, "full_name", "")) for a in page.visible]
            page.search.delete(0, "end")
            page.search.insert(0, "National")
            page.fill()
            res["national"] = [a.display for a in page.visible]
            if not page.visible:  # esta PC no tiene esa app: no se puede simular la desinstalación
                app.after(100, app.destroy)
                return
            page.tree.selection_set("0")
            cuando(app, lambda: next((t for t in ventanas(app) if _("Desinstalar") in t.title()), None),
                   lambda d: presionar(d, _("Desinstalar")))
            page.uninstall()
            esperar(lambda: next((t for t in ventanas(app) if type(t).__name__ == "LeftoversDialog"
                                  and hasattr(t, "btn")), None), p3, "residuos")

        def p3(dlg):
            res["desinstaladas"] = list(self.llamadas)
            cuando(app, lambda: next((t for t in ventanas(app) if _("¿Eliminar los residuos?") in t.title()), None),
                   lambda d: presionar(d, _("Eliminar")))
            presionar(dlg, _("Eliminar seleccionados"))
            esperar(lambda: next((t for t in ventanas(app) if _("Residuos eliminados") in t.title()), None), p4,
                    "resultado")

        def p4(w):
            presionar(w, _("Aceptar"))
            res["datos_borrados"] = not os.path.exists(self.fake)
            app.after(300, app.destroy)

        app.after(1200, p1)
        app.mainloop()

        self.assertEqual(vencidos, [], f"se venció el tiempo esperando: {vencidos}")
        self.assertEqual(res["criticas"], [], "las apps críticas de Windows no deben aparecer en la lista")
        self.assertTrue(all(any("xbox" in str(t).lower() for t in x) for x in res["xbox"]), res["xbox"])  # nombre visible o interno
        self.assertEqual(self.fuera, [], "intentó borrar algo fuera de la prueba")
        if not res["national"]:
            self.skipTest("esta PC no tiene la app de prueba (Microsoft.WorldNationalParks)")
        self.assertEqual(len(res["desinstaladas"]), 1)
        self.assertIn("WorldNationalParks", res["desinstaladas"][0])
        self.assertTrue(res["datos_borrados"], "la carpeta de datos de prueba se elimina")


if __name__ == "__main__":
    unittest.main()
