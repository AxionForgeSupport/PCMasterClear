"""v1.0.57: residuos también en el registro de Windows (claves huérfanas de una app desinstalada).

- Coincidencia de nombres (la misma regla de las carpetas), exclusiones genéricas y del sistema, HKLM solo con
  permisos de administrador, nunca una app que sigue instalada, nunca una clave que apunte a algo que existe.
- El respaldo .reg se crea ANTES de borrar cada clave; sin respaldo no se borra; si no se deja borrar, se salta.
- Una prueba con el registro real (solo HKCU, una clave de prueba que se borra siempre).

El registro de la mayoría de las pruebas es falso (un diccionario): no toca el de esta PC.
Ejecutar:  python -m unittest discover -s tests -p "test_leftovers_registry.py"   (desde la carpeta del proyecto)
"""
import os
import shutil
import sys
import tempfile
import unittest
import winreg
from types import SimpleNamespace
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))
sys.path.insert(0, AQUI)

from pcmc import leftovers, leftovers_registry as LR  # noqa: E402

HKCU, HKLM, V64, V32 = LR.HKCU, LR.HKLM, LR.V64, LR.V32
UN = LR.UNINSTALL


class RegistroFalso:
    """Registro en un diccionario. `eventos` anota el orden de las operaciones (respaldo antes de borrar)."""

    def __init__(self):
        self.claves = {}   # (hive, vista, ruta en minúsculas) -> {"ruta": original, "valores": [(n, v)]}
        self.eventos = []
        self.export_ok = True
        self.delete_ok = True

    def add(self, hive, ruta, valores=(), view=0):
        partes = ruta.split("\\")
        for i in range(1, len(partes) + 1):  # crea también las claves padre
            r = "\\".join(partes[:i])
            self.claves.setdefault((hive, view, r.lower()), {"ruta": r, "valores": []})
        self.claves[(hive, view, ruta.lower())]["valores"] = list(valores)

    def _vista(self, hive, sub, view):
        # HKLM en vista de 64 bits y la 32 (Wow6432Node) se guardan aparte
        return (hive, view, sub.lower())

    def subkeys(self, hive, sub, view):
        pref = sub.lower() + "\\"
        out = []
        for (h, v, r), d in self.claves.items():
            if h == hive and v == view and r.startswith(pref) and "\\" not in r[len(pref):]:
                out.append(d["ruta"].split("\\")[-1])
        return out

    def values(self, hive, sub, view):
        d = self.claves.get(self._vista(hive, sub, view))
        return list(d["valores"]) if d else []

    def exists(self, hive, sub, view):
        return self._vista(hive, sub, view) in self.claves

    def export(self, hive, sub, view, dest):
        self.eventos.append(("export", hive, sub))
        if not self.export_ok or not self.exists(hive, sub, view):
            return False
        with open(dest, "w", encoding="utf-8") as f:
            f.write("Windows Registry Editor Version 5.00\n[" + LR.full_path(hive, sub) + "]\n")
        return True

    def delete_tree(self, hive, sub, view, _depth=0):
        self.eventos.append(("delete", hive, sub))
        if not self.delete_ok:
            return False, "sin permiso"
        pref = sub.lower()
        for k in [k for k in self.claves if k[0] == hive and k[1] == view and (k[2] == pref or k[2].startswith(pref + "\\"))]:
            del self.claves[k]
        return True, ""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pcmc_reg_")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.pd = os.path.join(self.tmp, "pd")
        env = mock.patch.dict(os.environ, {"ProgramData": self.pd})
        env.start()
        self.addCleanup(env.stop)
        self.reg = RegistroFalso()
        vacias = {k: [os.path.join(self.tmp, "vacia_" + k)] for k in
                  ("program_files", "appdata", "localappdata", "programdata", "documents")}
        for v in vacias.values():
            os.makedirs(v[0], exist_ok=True)
        self.bases = vacias
        self.cortos = {"desktop": [], "start_menu": []}

    def scanner(self, nombre="Zebrafoo Tester", editor="Zebrafoo Labs", instaladas=(), elevated=True):
        return leftovers.Scanner(nombre, editor, "", list(instaladas), bases=self.bases, shortcut_dirs=self.cortos,
                                 registro=self.reg, elevated=elevated)

    def claves(self, sc):
        return {x.path: x for x in sc.scan() if x.is_registry}


class TestCoincidencia(Base):
    def test_encuentra_la_clave_de_la_app_y_la_de_la_app_dentro_del_editor(self):
        self.reg.add(HKCU, r"Software\Zebrafoo Tester", [("Idioma", "es")])
        self.reg.add(HKCU, r"Software\Zebrafoo Tester\Config")
        self.reg.add(HKCU, r"Software\Zebrafoo Labs\Zebrafoo Tester", [("a", 1)])
        self.reg.add(HKCU, r"Software\Zebrafoo Labs\Otro Programa", [("a", 1)])
        encontradas = self.claves(self.scanner())
        self.assertIn(r"HKEY_CURRENT_USER\Software\Zebrafoo Tester", encontradas)
        self.assertIn(r"HKEY_CURRENT_USER\Software\Zebrafoo Labs\Zebrafoo Tester", encontradas)
        # nunca la clave del editor entera (la comparten sus otros programas) ni las de otros programas
        self.assertNotIn(r"HKEY_CURRENT_USER\Software\Zebrafoo Labs", encontradas)
        self.assertNotIn(r"HKEY_CURRENT_USER\Software\Zebrafoo Labs\Otro Programa", encontradas)
        # y no se duplica la subclave de la que ya se marcó
        self.assertEqual(len(encontradas), 2)
        for x in encontradas.values():
            self.assertEqual(x.kind, "clave del registro")
            self.assertEqual(x.size, 0)

    def test_nombres_parecidos_pero_no_claros_no_coinciden(self):
        for n in ("Zebrafoo", "Zebra Tools", "Zebrafoo Testers Club", "Tester", "Zebra"):
            self.reg.add(HKCU, r"Software" + chr(92) + n, [("a", 1)])
        self.assertEqual(self.claves(self.scanner()), {}, "ante la duda, no coincide")

    def test_con_version_en_el_nombre_si_coincide(self):
        self.reg.add(HKCU, r"Software\Zebrafoo Tester 2.0", [("a", 1)])
        self.assertIn(r"HKEY_CURRENT_USER\Software\Zebrafoo Tester 2.0", self.claves(self.scanner()))

    def test_hklm_solo_si_la_app_corre_como_administrador(self):
        self.reg.add(HKLM, r"Software\Zebrafoo Tester", [("a", 1)], view=V64)
        self.reg.add(HKLM, r"Software\WOW6432Node\Zebrafoo Tester", [("a", 1)], view=V64)
        sin = self.claves(self.scanner(elevated=False))
        self.assertEqual(sin, {}, "sin permisos se salta HKLM, sin error")
        con = self.claves(self.scanner(elevated=True))
        self.assertIn(r"HKEY_LOCAL_MACHINE\Software\Zebrafoo Tester", con)
        self.assertIn(r"HKEY_LOCAL_MACHINE\Software\WOW6432Node\Zebrafoo Tester", con)


class TestExclusiones(Base):
    def test_nada_generico_ni_del_sistema(self):
        for ruta in (r"Software\Microsoft\Zebrafoo Tester", r"Software\Classes\Zebrafoo Tester",
                     r"Software\Policies\Zebrafoo Tester", r"Software\Microsoft\Windows\CurrentVersion\Zebrafoo Tester",
                     r"Software\Wow6432Node\Zebrafoo Tester", r"Software\Google\Zebrafoo Tester"):
            self.reg.add(HKCU, ruta, [("a", 1)])
        self.assertEqual(self.claves(self.scanner(editor="")), {})

    def test_una_app_de_nombre_generico_no_marca_nada(self):
        for nombre in ("Microsoft", "Windows", "Google", "Intel", "Software", "Classes", "Policies"):
            self.reg.add(HKCU, r"Software" + chr(92) + nombre, [("a", 1)])
            self.assertEqual(self.claves(self.scanner(nombre=nombre, editor="")), {}, nombre)

    def test_un_editor_generico_no_sirve_para_buscar(self):
        self.reg.add(HKCU, r"Software\Microsoft\Zebrafoo Tester", [("a", 1)])
        self.assertEqual(self.claves(self.scanner(editor="Microsoft Corporation")), {})

    def test_nunca_una_clave_que_apunta_a_un_programa_que_todavia_existe(self):
        exe = os.path.join(self.tmp, "vivo.exe")
        open(exe, "w").close()
        self.reg.add(HKCU, r"Software\Zebrafoo Tester", [("InstallPath", exe)])
        self.assertEqual(self.claves(self.scanner()), {})
        os.remove(exe)  # el programa ya no está: ahora sí es residuo
        self.assertEqual(len(self.claves(self.scanner())), 1)

    def test_claves_enormes_se_saltan(self):
        self.reg.add(HKCU, r"Software\Zebrafoo Tester", [("a", 1)])
        with mock.patch.object(LR, "MAX_SUBKEYS", 0):
            self.reg.add(HKCU, r"Software\Zebrafoo Tester\hija")
            self.assertEqual(self.claves(self.scanner()), {})


class TestAppInstalada(Base):
    def _app(self, nombre, editor="", loc=""):
        return SimpleNamespace(name=nombre, publisher=editor, location=loc, version="1", size=0)

    def test_nunca_se_marca_la_clave_de_una_app_que_sigue_instalada(self):
        self.reg.add(HKCU, r"Software\Zebrafoo Tester", [("a", 1)])
        self.reg.add(HKCU, r"Software\Zebrafoo Tester Notes", [("a", 1)])
        # «Zebrafoo Tester Notes» sigue instalada: su clave es suya, y la de «Zebrafoo Tester» también podría serlo
        sc = self.scanner(instaladas=[self._app("Zebrafoo Tester Notes", "Zebrafoo Labs")])
        encontradas = self.claves(sc)
        self.assertNotIn(r"HKEY_CURRENT_USER\Software\Zebrafoo Tester Notes", encontradas)
        self.assertEqual(encontradas, {}, "la clave que coincide con una app instalada queda fuera")

    def test_si_otro_programa_instalado_es_del_mismo_editor_no_se_busca_por_editor(self):
        self.reg.add(HKCU, r"Software\Zebrafoo Labs\Zebrafoo Tester", [("a", 1)])
        sc = self.scanner(instaladas=[self._app("Zebrafoo Otro", "Zebrafoo Labs")])
        self.assertFalse(sc.publisher_ok)
        self.assertEqual(self.claves(sc), {})

    def test_la_entrada_de_desinstalacion_de_la_misma_app_sin_programa_si_se_marca(self):
        self.reg.add(HKCU, UN + r"\ZebraTester", [("DisplayName", "Zebrafoo Tester"),
                                                  ("UninstallString", r'"C:\no existe\u.exe" /S')])
        self.assertIn(r"HKEY_CURRENT_USER" + chr(92) + UN + r"\ZebraTester", self.claves(self.scanner()))

    def test_la_entrada_de_desinstalacion_con_desinstalador_vivo_o_de_otra_app_no_se_toca(self):
        exe = os.path.join(self.tmp, "unins.exe")
        open(exe, "w").close()
        self.reg.add(HKCU, UN + r"\Viva", [("DisplayName", "Zebrafoo Tester"), ("UninstallString", '"' + exe + '" /S')])
        self.reg.add(HKCU, UN + r"\Msi", [("DisplayName", "Zebrafoo Tester"),
                                          ("UninstallString", "MsiExec.exe /X{AAAA-BBBB}")])
        self.reg.add(HKCU, UN + r"\Otra", [("DisplayName", "Zebrafoo Tester Notes"),
                                           ("UninstallString", r'"C:\no existe\v.exe"')])
        self.reg.add(HKCU, UN + r"\Parecida", [("DisplayName", "Zebrafoo Tester Pro"),
                                               ("UninstallString", r'"C:\no existe\w.exe"')])
        self.assertEqual(self.claves(self.scanner()), {})


class TestRespaldoYBorrado(Base):
    def _item(self, sc, ruta=r"Software\Zebrafoo Tester"):
        self.reg.add(HKCU, ruta, [("a", 1)])
        self.reg.add(HKCU, ruta + r"\hija", [("b", 2)])
        self.reg.add(HKCU, ruta + r"\hija\nieta")
        return next(x for x in sc.scan() if x.is_registry)

    def test_el_respaldo_reg_se_crea_antes_de_borrar(self):
        sc = self.scanner()
        it = self._item(sc)
        ok, motivo = leftovers.delete(it, sc)
        self.assertTrue(ok, motivo)
        self.assertEqual([e[0] for e in self.reg.eventos], ["export", "delete"], "primero el respaldo, luego el borrado")
        self.assertTrue(os.path.isfile(it.backup) and it.backup.endswith(".reg"))
        self.assertTrue(it.backup.startswith(os.path.join(self.pd, "PCMasterClear", "respaldos_registro")))
        self.assertEqual(motivo, it.backup)
        with open(it.backup, encoding="utf-8") as f:
            self.assertIn("Zebrafoo Tester", f.read())
        self.assertFalse(self.reg.exists(HKCU, r"Software\Zebrafoo Tester", 0), "la clave ya no está")
        self.assertFalse(self.reg.exists(HKCU, r"Software\Zebrafoo Tester\hija\nieta", 0), "ni sus subclaves")

    def test_sin_respaldo_no_se_borra(self):
        sc = self.scanner()
        it = self._item(sc)
        self.reg.export_ok = False
        ok, motivo = leftovers.delete(it, sc)
        self.assertFalse(ok)
        self.assertIn("respaldo", motivo)
        self.assertTrue(self.reg.exists(HKCU, r"Software\Zebrafoo Tester", 0), "la clave sigue intacta")
        self.assertNotIn("delete", [e[0] for e in self.reg.eventos])

    def test_si_la_clave_no_se_deja_borrar_se_salta_sin_errores(self):
        sc = self.scanner()
        it = self._item(sc)
        self.reg.delete_ok = False
        ok, motivo = leftovers.delete(it, sc)
        self.assertFalse(ok)
        self.assertIn("no se pudo borrar", motivo)
        self.assertTrue(self.reg.exists(HKCU, r"Software\Zebrafoo Tester", 0))

    def test_la_revision_final_rechaza_lo_que_no_es_residuo(self):
        sc = self.scanner()
        base = dict(size=0, kind="clave del registro", reason="x")
        malos = [
            leftovers.Leftover("HKEY_CURRENT_USER" + chr(92) + r"Software\Microsoft", hive=HKCU, subkey=r"Software\Microsoft", **base),
            leftovers.Leftover("x", hive=HKCU, subkey="Software", **base),
            leftovers.Leftover("x", hive=HKCU, subkey=r"Software\Classes\Zebrafoo Tester", **base),
            leftovers.Leftover("x", hive=HKCU, subkey=r"System\CurrentControlSet\Zebrafoo Tester", **base),
            leftovers.Leftover("x", hive=HKCU, subkey=r"Software\Zebrafoo Tester\a\b\c", **base),
            leftovers.Leftover("x", hive=HKCU, subkey=r"Software\Otra Cosa", **base),
            leftovers.Leftover("x", hive=HKLM, subkey=r"Software\Zebrafoo Tester", view=V64, **base),
        ]
        for it in malos:
            self.reg.add(it.hive, it.subkey, [("a", 1)], view=it.view)
        sc.scanner = sc
        sin_admin = self.scanner(elevated=False)
        for it in malos[:-1]:
            self.assertFalse(leftovers.safe_to_delete(it, sc), it.subkey)
        self.assertFalse(leftovers.safe_to_delete(malos[-1], sin_admin), "HKLM sin administrador")
        self.assertEqual(self.reg.eventos, [], "no se exportó ni se borró nada")

    def test_la_entrada_de_desinstalacion_de_otra_app_no_se_borra_aunque_se_pida(self):
        sc = self.scanner()
        self.reg.add(HKCU, UN + r"\Otra", [("DisplayName", "Otra App"), ("UninstallString", r'"C:\no existe\v.exe"')])
        it = leftovers.Leftover("x", 0, "clave del registro", "x", HKCU, UN + r"\Otra", 0)
        self.assertFalse(leftovers.safe_to_delete(it, sc))
        ok, _m = leftovers.delete(it, sc)
        self.assertFalse(ok)
        self.assertTrue(self.reg.exists(HKCU, UN + r"\Otra", 0))

    def test_registro_desactivado_no_marca_claves(self):
        self.reg.add(HKCU, r"Software\Zebrafoo Tester", [("a", 1)])
        sc = leftovers.Scanner("Zebrafoo Tester", "", "", [], bases=self.bases, shortcut_dirs=self.cortos,
                               registro=False)
        self.assertEqual([x for x in sc.scan() if x.is_registry], [])

    def test_las_claves_van_al_final_de_la_lista(self):
        carpeta = os.path.join(self.bases["appdata"][0], "Zebrafoo Tester")
        os.makedirs(carpeta)
        with open(os.path.join(carpeta, "a.txt"), "w") as f:
            f.write("x" * 100)
        self.reg.add(HKCU, r"Software\Zebrafoo Tester", [("a", 1)])
        res = self.scanner().scan()
        self.assertEqual([x.is_registry for x in res], [False, True])


@unittest.skipUnless(os.name == "nt", "necesita Windows")
class TestRegistroReal(unittest.TestCase):
    """Con el registro real de esta PC, pero solo HKCU\\Software\\PCMCZebrafooRegTest (se borra siempre)."""
    NOMBRE = "PCMCZebrafooRegTest"

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pcmc_regreal_")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        env = mock.patch.dict(os.environ, {"ProgramData": os.path.join(self.tmp, "pd")})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(self._limpiar)
        self._limpiar()
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software" + chr(92) + self.NOMBRE) as k:
            winreg.SetValueEx(k, "Idioma", 0, winreg.REG_SZ, "es")
            winreg.SetValueEx(k, "Cuantos", 0, winreg.REG_DWORD, 7)
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software" + chr(92) + self.NOMBRE + r"\Hija\Nieta") as k:
            winreg.SetValueEx(k, "x", 0, winreg.REG_SZ, "y")

    def _limpiar(self):
        def borrar(sub):
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub) as k:
                    hijos = []
                    i = 0
                    while True:
                        try:
                            hijos.append(winreg.EnumKey(k, i))
                            i += 1
                        except OSError:
                            break
                for h in hijos:
                    borrar(sub + chr(92) + h)
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, sub)
            except OSError:
                pass
        borrar(r"Software" + chr(92) + self.NOMBRE)

    def test_buscar_respaldar_y_borrar_una_clave_real(self):
        vacias = {k: [os.path.join(self.tmp, "v_" + k)] for k in ("program_files", "appdata", "localappdata",
                                                                  "programdata", "documents")}
        for v in vacias.values():
            os.makedirs(v[0])
        sc = leftovers.Scanner(self.NOMBRE, "", "", [], bases=vacias, shortcut_dirs={"desktop": [], "start_menu": []},
                               elevated=False)
        encontradas = [x for x in sc.scan() if x.is_registry]
        self.assertEqual([x.subkey for x in encontradas], [r"Software" + chr(92) + self.NOMBRE])
        ok, destino = leftovers.delete(encontradas[0], sc)
        self.assertTrue(ok, destino)
        self.assertTrue(os.path.isfile(destino) and destino.endswith(".reg"))
        with open(destino, "rb") as f:
            datos = f.read()
        texto = datos.decode("utf-16", errors="ignore") if datos[:2] in (b"\xff\xfe", b"\xfe\xff") else datos.decode("latin-1")
        self.assertIn(self.NOMBRE, texto)
        self.assertIn("Nieta", texto, "el respaldo incluye las subclaves")
        with self.assertRaises(OSError):  # la clave ya no existe
            winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software" + chr(92) + self.NOMBRE)


if __name__ == "__main__":
    unittest.main()
