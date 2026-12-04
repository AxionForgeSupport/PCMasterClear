"""Residuos tras desinstalar, de punta a punta, con una app falsa "Zebrafoo Tester".
Program Files y Escritorio son carpetas de prueba; AppData, ProgramData y menú Inicio son reales pero solo con
carpetas creadas aquí. Lo eliminado se borra solo dentro de lo creado por la prueba (no va a tu Papelera).

v1.0.30: importar este módulo no hace nada. Las carpetas, la clave del registro (HKCU, solo la de la app falsa) y
los reemplazos de funciones se crean en setUp y se quitan en tearDown.

Ejecutar:  python -m unittest discover -s tests -p "test_residuos.py"   (desde la carpeta del proyecto)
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

KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\PCMC_ZebrafooTester"


def _rutas():
    """Rutas de la prueba (se calculan al correr, no al importar)."""
    sb = os.path.join(SANDBOX, "zebra")
    appdata, local, pd = os.environ["APPDATA"], os.environ["LOCALAPPDATA"], os.environ["ProgramData"]
    start = os.path.join(appdata, r"Microsoft\Windows\Start Menu\Programs")
    fake_pf, fake_desk = os.path.join(sb, "Program Files"), os.path.join(sb, "Desktop")
    c = {
        "pf_app": os.path.join(fake_pf, "Zebrafoo Tester"), "appdata": os.path.join(appdata, "Zebrafoo Tester"),
        "local_pub": os.path.join(local, "Zebrafoo Labs"), "pd": os.path.join(pd, "Zebrafoo Tester"),
        "start_dir": os.path.join(start, "Zebrafoo Tester"),
        "desk_orphan": os.path.join(fake_desk, "Zebrafoo Tester.lnk"),
        "decoy_common": os.path.join(fake_pf, "Common Files", "Zebrafoo Tester"),
        "decoy_ms": os.path.join(fake_pf, "Microsoft"), "decoy_brand": os.path.join(fake_pf, "Zebrafoo"),
        "decoy_zebra": os.path.join(fake_pf, "Zebra Tools"),
        "decoy_desk_ok": os.path.join(fake_desk, "Zebrafoo Notas.lnk"),
    }
    return sb, start, fake_pf, fake_desk, c


def _mklnk(path, target):
    import pythoncom
    import win32com.client
    pythoncom.CoInitialize()
    sc = win32com.client.Dispatch("WScript.Shell").CreateShortcut(path)
    sc.TargetPath = target
    sc.Save()


@unittest.skipUnless(os.name == "nt", "necesita Windows (registro y accesos directos)")
class TestResiduos(unittest.TestCase):
    def setUp(self):
        saltar_sin_pantalla()
        import winreg

        from pcmc import history, leftovers, restore
        self.winreg = winreg
        self.sb, self.start, self.fake_pf, self.fake_desk, self.c = _rutas()
        self.addCleanup(self._limpiar)
        carpeta_sandbox()
        self._crear()
        permitido = [self.sb] + [self.c[k] for k in ("appdata", "local_pub", "pd", "start_dir")]
        self.fuera = []

        def borrar_en_prueba(path):
            if not any(os.path.normcase(path).startswith(os.path.normcase(a)) for a in permitido):
                self.fuera.append(path)
                return False, "fuera de la prueba"
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
            return True, ""

        real_bases = leftovers._bases
        for p in (mock.patch.object(history, "HIST_FILE", os.path.join(SANDBOX, "historial.json")),
                  mock.patch.object(history, "LOG_DIR", SANDBOX),
                  mock.patch.object(leftovers, "_bases", lambda: {**real_bases(), "program_files": [self.fake_pf]}),
                  mock.patch.object(leftovers, "_shortcut_dirs",
                                    lambda: {"desktop": [self.fake_desk], "start_menu": [self.start]}),
                  mock.patch.object(leftovers, "send_to_recycle_bin", borrar_en_prueba),
                  mock.patch.object(restore, "protection_enabled", lambda d="C": True),
                  mock.patch.object(restore, "create_point", lambda description="": (
                      True, "ok", "ok", {"seq": 7, "desc": "PRUEBA", "date": None}, ""))):
            p.start()
            self.addCleanup(p.stop)
        self.app = nueva_app(admin=True, geometry="1280x800+40+20")
        self.addCleanup(cerrar, self.app)

    def _crear(self):
        c, winreg = self.c, self.winreg
        shutil.rmtree(self.sb, ignore_errors=True)
        for k in ("pf_app", "appdata", "pd", "start_dir", "decoy_common", "decoy_ms", "decoy_brand", "decoy_zebra"):
            os.makedirs(c[k], exist_ok=True)
        os.makedirs(os.path.join(c["local_pub"], "cache"), exist_ok=True)
        os.makedirs(self.fake_desk, exist_ok=True)
        exe = os.path.join(c["pf_app"], "zebrafoo.exe")
        for p in (exe, os.path.join(c["pf_app"], "config.ini"), os.path.join(c["appdata"], "settings.json"),
                  os.path.join(c["local_pub"], "cache", "c.bin"), os.path.join(c["pd"], "data.db"),
                  os.path.join(c["decoy_common"], "s.dll"), os.path.join(c["decoy_ms"], "x.dll"),
                  os.path.join(c["decoy_brand"], "b.dat"), os.path.join(c["decoy_zebra"], "z.dat")):
            with open(p, "wb") as f:
                f.write(b"z" * 20000)
        _mklnk(os.path.join(c["start_dir"], "Zebrafoo Tester.lnk"), exe)
        _mklnk(c["desk_orphan"], exe)
        _mklnk(c["decoy_desk_ok"], r"C:\Windows\notepad.exe")
        cmd = os.path.join(self.sb, "uninstall.cmd")
        with open(cmd, "w") as f:  # sale enseguida; un proceso hijo termina el trabajo 4 s después
            f.write('@echo off\r\nstart "" /min cmd /c "ping -n 5 127.0.0.1 >nul & del /f /q \"%s\" & '
                    'reg delete HKCU\\%s /f >nul"\r\nexit /b 0\r\n' % (exe, KEY))
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as k:
            for n, v in (("DisplayName", "Zebrafoo Tester 2.1"), ("Publisher", "Zebrafoo Labs"),
                         ("UninstallString", f'cmd /c "{cmd}"'), ("InstallLocation", c["pf_app"])):
                winreg.SetValueEx(k, n, 0, winreg.REG_SZ, v)

    def _limpiar(self):
        for k in ("appdata", "local_pub", "pd", "start_dir"):
            shutil.rmtree(self.c[k], ignore_errors=True)
        shutil.rmtree(self.sb, ignore_errors=True)
        try:
            self.winreg.DeleteKey(self.winreg.HKEY_CURRENT_USER, KEY)
        except OSError:
            pass

    def test_desinstalar_buscar_residuos_y_sin_residuos(self):
        import pcmc.ui_pages as up
        from pcmc.i18n import _
        app, C = self.app, self.c
        res, vencidos, st = {}, [], {}
        self.addCleanup(setattr, up, "ask_app_name", up.ask_app_name)

        def dialogo(nombre):
            return lambda: next((t for t in ventanas(app) if type(t).__name__ == nombre and hasattr(t, "btn")), None)

        def titulado(texto):
            return lambda: next((t for t in ventanas(app) if texto in t.title()), None)

        def esperar(cond, luego, etiqueta):
            cuando(app, cond, luego, etiqueta=etiqueta, al_vencer=vencidos.append)

        def p1():
            app.show("apps")
            st["page"] = app.pages["apps"]
            esperar(lambda: any("Zebrafoo" in a.name for a in st["page"].apps), p2, "lista")

        def p2(_r):
            page = st["page"]
            idx = next(i for i, a in enumerate(page.apps) if "Zebrafoo" in a.name)
            page.tree.selection_set(str(idx))
            cuando(app, titulado(_("¿Desinstalar?")), lambda d: presionar(d, _("Abrir desinstalador")))
            page.uninstall()
            esperar(dialogo("LeftoversDialog"), p3, "residuos")

        def p3(dlg):
            i = next(i for i, it in enumerate(dlg.items) if it.path == C["appdata"])
            dlg.toggle(i)  # se desmarca el de AppData: no debe borrarse
            cuando(app, titulado(_("¿Eliminar los residuos?")), lambda d: presionar(d, _("Eliminar")))
            presionar(dlg, _("Eliminar seleccionados"))
            esperar(titulado(_("Residuos eliminados")), p4, "resultado")

        def p4(w):
            presionar(w, _("Aceptar"))
            res["A"] = {k: os.path.exists(v) for k, v in C.items()}
            up.ask_app_name = lambda parent: "Zebrafoo Tester"
            app.after(600, st["page"].find_leftovers)
            esperar(dialogo("LeftoversDialog"), p5, "residuos B")

        def p5(dlg):
            cuando(app, titulado(_("¿Eliminar los residuos?")), lambda d: presionar(d, _("Eliminar")))
            presionar(dlg, _("Eliminar seleccionados"))
            esperar(titulado(_("Residuos eliminados")), p6, "resultado B")

        def p6(w):
            presionar(w, _("Aceptar"))
            res["B"] = not os.path.exists(C["appdata"])
            up.ask_app_name = lambda parent: "Qwertyzx Demo"
            app.after(600, st["page"].find_leftovers)
            esperar(titulado(_("Sin residuos")), p7, "sin residuos")

        def p7(w):
            presionar(w, _("Aceptar"))
            res["C"] = True
            app.after(300, app.destroy)

        app.after(1200, p1)
        app.mainloop()

        self.assertEqual(vencidos, [], f"se venció el tiempo esperando: {vencidos}")
        self.assertEqual(self.fuera, [], "intentó borrar algo fuera de la prueba")
        ex = res["A"]
        # A: desinstalar + desmarcar AppData → se borra todo lo demás de la app; los señuelos quedan
        self.assertFalse(ex["pf_app"] or ex["local_pub"] or ex["pd"] or ex["start_dir"] or ex["desk_orphan"], ex)
        self.assertTrue(ex["appdata"], "lo desmarcado no se borra")
        self.assertTrue(all(ex[k] for k in C if k.startswith("decoy")), ex)
        self.assertTrue(res["B"], "«Buscar residuos» encuentra y borra lo que quedó")
        self.assertTrue(res["C"], "una app sin residuos lo dice")


if __name__ == "__main__":
    unittest.main()
