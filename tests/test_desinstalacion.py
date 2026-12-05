"""Desinstalación robusta (v1.0.22) con MOCKS: no abre ventanas, no toca el registro real ni borra nada.

Cubre: reintentos y cuándo se ofrece «Forzar», el .exe del desinstalador, el chequeo de seguridad que prohíbe
forzar en ubicaciones peligrosas, la espera de 3 minutos al registro (con reloj falso), el forzado (con un winreg
simulado: solo debe borrar la clave exacta), los textos en inglés y la versión.

Ejecutar:  python -m unittest tests/test_desinstalacion.py   (desde la carpeta del proyecto)
"""
import ast
import os
import re
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "src"))

from pcmc import leftovers, safety, uninstall_flow  # noqa: E402

# ----------------------------------------------------------------- reglas de decisión
class TestDecisiones(unittest.TestCase):
    def test_reintentos_maximo_tres_intentos_en_total(self):
        self.assertTrue(uninstall_flow.can_retry(1))
        self.assertTrue(uninstall_flow.can_retry(2))
        self.assertFalse(uninstall_flow.can_retry(3))

    def test_forzar_solo_tras_dos_fallos_y_con_ubicacion_segura(self):
        self.assertFalse(uninstall_flow.can_force(1, True))
        self.assertFalse(uninstall_flow.can_force(2, False))
        self.assertTrue(uninstall_flow.can_force(2, True))
        self.assertTrue(uninstall_flow.can_force(3, True))

    def test_botones_del_dialogo(self):
        self.assertEqual(uninstall_flow.dialog_options(1, 1, True), ["retry", "cancel"])  # primer fallo: sin forzar
        self.assertEqual(uninstall_flow.dialog_options(2, 2, True), ["retry", "force", "cancel"])
        self.assertEqual(uninstall_flow.dialog_options(2, 2, False), ["retry", "cancel"])
        self.assertEqual(uninstall_flow.dialog_options(3, 3, True), ["force", "cancel"])  # 3.er intento: sin reintentar
        self.assertEqual(uninstall_flow.dialog_options(3, 2, False), ["cancel"])

    def test_constantes(self):
        self.assertEqual(uninstall_flow.MAX_ATTEMPTS, 3)
        self.assertEqual(uninstall_flow.FORCE_AFTER_FAILS, 2)
        self.assertEqual(uninstall_flow.REGISTRY_WAIT_SECONDS, 180)


class TestUninstallerExe(unittest.TestCase):
    def test_roblox_entre_comillas_con_argumento(self):
        cmd = ('"C:\\Users\\pi\\AppData\\Local\\Roblox\\Versions\\version-abc\\RobloxPlayerInstaller.exe" '
               '-uninstall')
        self.assertEqual(uninstall_flow.uninstaller_exe(cmd),
                         "C:\\Users\\pi\\AppData\\Local\\Roblox\\Versions\\version-abc\\RobloxPlayerInstaller.exe")

    def test_sin_comillas_con_espacios_en_la_ruta(self):
        self.assertEqual(uninstall_flow.uninstaller_exe("C:\\Program Files\\Foo\\unins000.exe /SILENT"),
                         "C:\\Program Files\\Foo\\unins000.exe")

    def test_msi_no_se_comprueba_como_archivo(self):
        self.assertEqual(uninstall_flow.uninstaller_exe("MsiExec.exe /X{1A2B-3C4D}"), "")
        self.assertEqual(uninstall_flow.uninstaller_exe("msiexec /I{1A2B-3C4D}"), "")

    def test_vacio(self):
        self.assertEqual(uninstall_flow.uninstaller_exe(""), "")
        self.assertEqual(uninstall_flow.uninstaller_exe(None), "")

    def test_comando_del_sistema_no_se_comprueba_como_archivo(self):
        # así lo usan las pruebas antiguas: «cmd /c "...uninstall.cmd"» no debe marcarse como «no existe»
        self.assertEqual(uninstall_flow.uninstaller_exe('cmd /c "C:\\x\\uninstall.cmd"'), "")
        self.assertEqual(uninstall_flow.uninstaller_exe("cmd.exe /c algo"), "")
        self.assertEqual(uninstall_flow.uninstaller_exe("MsiExec.exe /X{1A2B}"), "")


# ----------------------------------------------------------------- chequeo de seguridad para forzar
HOME = r"C:\Users\pi"
REGLAS = dict(
    home=HOME,
    users_root=r"C:\Users",
    roots=[r"C:\Program Files", r"C:\Program Files (x86)", r"C:\ProgramData", r"C:\Users\pi\AppData\Local",
           r"C:\Users\pi\AppData\Local\Programs", r"C:\Users\pi\AppData\Roaming", r"C:\Users\pi\AppData"],
    forbidden_trees=[r"C:\Windows", r"C:\System Volume Information", r"C:\Recovery", r"C:\$Recycle.Bin",
                     r"C:\Boot", r"C:\EFI"],
    personal=[r"C:\Users\pi\Documents", r"C:\Users\pi\Desktop", r"C:\Users\pi\Downloads",
              r"C:\Users\pi\Pictures", r"C:\Users\pi\Videos", r"C:\Users\pi\Music", r"C:\Users\pi\OneDrive",
              r"C:\Users\Public\Documents", r"C:\Users\Public\Desktop"],
)


def forzable(p):
    return safety.forceable_location(p, **REGLAS)


class TestChequeoDeSeguridad(unittest.TestCase):
    def test_carpetas_de_programas_se_pueden(self):
        for p in [r"C:\Program Files\Roblox", r"C:\Program Files (x86)\Zebrafoo",
                  r"C:\Users\pi\AppData\Local\Roblox", r"C:\ProgramData\Zebrafoo\Tools",
                  r"D:\Juegos\Mi Juego", r"C:\Program Files\Roblox\\", r"C:\Program Files\Roblox\..\Zebra"]:
            with self.subTest(p=p):
                self.assertTrue(forzable(p))

    def test_nunca_raiz_de_unidad_ni_vacio_ni_relativo_ni_red(self):
        for p in [None, "", "C:\\", "C:", "D:\\", "Program Files\\Foo", "\\\\servidor\\compartida\\App"]:
            with self.subTest(p=p):
                self.assertFalse(forzable(p))

    def test_nunca_windows(self):
        for p in [r"C:\Windows", r"C:\Windows\System32\x", r"C:\Program Files\..\Windows"]:
            with self.subTest(p=p):
                self.assertFalse(forzable(p))

    def test_nunca_raices_de_archivos_de_programa_programdata_appdata(self):
        for p in [r"C:\Program Files", r"c:\program files (x86)\\", r"C:\ProgramData",
                  r"C:\Users\pi\AppData", r"C:\Users\pi\AppData\Local", r"C:\Users\pi\AppData\Local\Programs",
                  r"C:\Users\pi\AppData\Roaming"]:
            with self.subTest(p=p):
                self.assertFalse(forzable(p))

    def test_nunca_el_perfil_ni_sus_padres(self):
        for p in [r"C:\Users\pi", r"C:\Users\pi\\", r"C:\Users", r"C:\Users\pi\Roblox"]:
            with self.subTest(p=p):  # el último: hijo directo del perfil
                self.assertFalse(forzable(p))

    def test_nunca_documentos_escritorio_descargas_ni_sus_subcarpetas(self):
        for p in [r"C:\Users\pi\Documents", r"C:\Users\pi\Documents\Proyecto", r"C:\Users\pi\Desktop\x",
                  r"C:\Users\pi\Downloads\Cosa", r"C:\Users\Public\Documents\Y"]:
            with self.subTest(p=p):
                self.assertFalse(forzable(p))

    def test_nunca_el_perfil_de_otro_usuario(self):
        self.assertFalse(forzable(r"C:\Users\otro\AppData\Local\X"))
        self.assertFalse(forzable(r"C:\Users\otro"))

    def test_nunca_carpetas_del_sistema(self):
        for p in [r"C:\System Volume Information\x", r"C:\Recovery", r"C:\$Recycle.Bin\x"]:
            with self.subTest(p=p):
                self.assertFalse(forzable(p))

    def test_nombre_generico_se_bloquea(self):
        self.assertTrue(uninstall_flow.name_blocked(r"C:\ProgramData\Microsoft"))
        self.assertTrue(uninstall_flow.name_blocked(r"C:\Program Files\Common Files"))
        self.assertFalse(uninstall_flow.name_blocked(r"C:\Program Files\Zebrafoo"))


# ----------------------------------------------------------------- espera al registro (reloj falso)
class RelojFalso:
    def __init__(self):
        self.t = 0.0

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += s


class TestEsperaDelRegistro(unittest.TestCase):
    def test_no_se_rinde_a_los_45_segundos(self):
        reloj = RelojFalso()
        # el programa sigue registrado hasta el segundo 100 (algunos desinstaladores tardan)
        salio = leftovers.wait_while(lambda: reloj.now() < 100, 180, poll=2, clock=reloj.now, sleep=reloj.sleep)
        self.assertTrue(salio)
        self.assertGreaterEqual(reloj.now(), 100)
        self.assertLess(reloj.now(), 104)

    def test_se_agota_a_los_3_minutos(self):
        reloj = RelojFalso()
        salio = leftovers.wait_while(lambda: True, uninstall_flow.REGISTRY_WAIT_SECONDS, poll=2,
                                     clock=reloj.now, sleep=reloj.sleep)
        self.assertFalse(salio)
        self.assertGreaterEqual(reloj.now(), 180)
        self.assertLess(reloj.now(), 182)

    def test_sale_enseguida_si_ya_no_esta_registrado(self):
        reloj = RelojFalso()
        self.assertTrue(leftovers.wait_while(lambda: False, 180, poll=2, clock=reloj.now, sleep=reloj.sleep))
        self.assertEqual(reloj.now(), 0)


# ----------------------------------------------------------------- forzar (winreg simulado)
HKCU, HKLM = 0x80000001, 0x80000002
KEY_READ, KEY_WOW64_64KEY, KEY_WOW64_32KEY = 0x20019, 0x100, 0x200
UN = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"


class FakeWinreg:
    """Registro falso: (hive, ruta) -> valores. Registra qué claves se borraron y con qué vista."""

    HKEY_CURRENT_USER, HKEY_LOCAL_MACHINE = HKCU, HKLM
    KEY_READ, KEY_WOW64_64KEY, KEY_WOW64_32KEY = KEY_READ, KEY_WOW64_64KEY, KEY_WOW64_32KEY

    def __init__(self, entradas):
        self.claves = {k: dict(v) for k, v in entradas.items()}
        self.borradas = []

    def OpenKey(self, hive, path, reserved, access):
        if (hive, path) not in self.claves:
            raise OSError("no existe")
        return _Clave(self, hive, path)

    def QueryValueEx(self, clave, name):
        vals = self.claves[(clave.hive, clave.path)]
        if name not in vals:
            raise OSError("sin valor")
        return (vals[name], 1)

    def EnumKey(self, clave, i):
        hijos = [p[len(clave.path) + 1:] for (h, p) in self.claves
                 if h == clave.hive and p.startswith(clave.path + "\\") and "\\" not in p[len(clave.path) + 1:]]
        if i >= len(hijos):
            raise OSError("fin")
        return hijos[i]

    def DeleteKeyEx(self, hive, path, view, reserved):
        if (hive, path) not in self.claves:
            raise OSError("no existe")
        del self.claves[(hive, path)]
        self.borradas.append((hive, path, view))


class _Clave:
    def __init__(self, reg, hive, path):
        self.reg, self.hive, self.path = reg, hive, path

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _app(**kw):
    base = dict(name="Zebrafoo", publisher="Zebra", uninstall='"C:\\x\\u.exe"', location="", key="ZEB",
                hive=HKCU, view=0, version="1", size=0)
    base.update(kw)
    return SimpleNamespace(**base)


class TestForzar(unittest.TestCase):
    def _run(self, fake, app, **kw):
        with mock.patch.dict(sys.modules, {"winreg": fake}):
            return uninstall_flow.force_remove(app, **kw)

    def test_borra_solo_la_clave_exacta_de_ese_hive_y_vista(self):
        fake = FakeWinreg({
            (HKCU, UN + r"\ZEB"): {"DisplayName": "Zebrafoo"},
            (HKCU, UN + r"\OTRA"): {"DisplayName": "Zebrafoo"},          # otra entrada con el mismo nombre
            (HKLM, UN + r"\ZEB"): {"DisplayName": "Zebrafoo"},           # mismo nombre de clave, otro hive
            (HKCU, UN + r"\ZEB2"): {"DisplayName": "Zebrafoo Dos"},
        })
        res = self._run(fake, _app(), shortcut_dirs=[])
        self.assertTrue(res["key_ok"])
        self.assertEqual(fake.borradas, [(HKCU, UN + r"\ZEB", 0)])
        self.assertIn((HKLM, UN + r"\ZEB"), fake.claves)
        self.assertIn((HKCU, UN + r"\OTRA"), fake.claves)
        self.assertIn((HKCU, UN + r"\ZEB2"), fake.claves)

    def test_respeta_la_vista_de_64_bits_de_hklm(self):
        fake = FakeWinreg({(HKLM, UN + r"\ZEB"): {"DisplayName": "Zebrafoo"}})
        res = self._run(fake, _app(hive=HKLM, view=KEY_WOW64_64KEY), shortcut_dirs=[])
        self.assertTrue(res["key_ok"])
        self.assertEqual(fake.borradas, [(HKLM, UN + r"\ZEB", KEY_WOW64_64KEY)])

    def test_si_el_nombre_cambio_no_borra_nada(self):
        fake = FakeWinreg({(HKCU, UN + r"\ZEB"): {"DisplayName": "Otro programa"}})
        res = self._run(fake, _app(), shortcut_dirs=[])
        self.assertFalse(res["key_ok"])
        self.assertTrue(res["key_error"])
        self.assertEqual(fake.borradas, [])

    def test_clave_invalida_no_toca_el_registro(self):
        for key in ["", "..", "ZEB\\..\\X", "a\\b"]:
            with self.subTest(key=key):
                fake = FakeWinreg({(HKCU, UN): {}})
                res = self._run(fake, _app(key=key), shortcut_dirs=[])
                self.assertFalse(res["key_ok"])
                self.assertEqual(fake.borradas, [])

    def test_carpeta_permitida_va_a_la_papelera(self):
        carpeta = tempfile.mkdtemp(prefix="pcmc_zeb_")
        try:
            fake = FakeWinreg({(HKCU, UN + r"\ZEB"): {"DisplayName": "Zebrafoo"}})
            enviados = []
            res = self._run(fake, _app(location=carpeta), check_location=lambda p: True,
                            to_bin=lambda p: (enviados.append(p) or (True, "")), shortcut_dirs=[])
            self.assertTrue(res["folder"])
            self.assertEqual(enviados, [carpeta])
        finally:
            shutil.rmtree(carpeta, ignore_errors=True)

    def test_carpeta_no_permitida_no_se_borra(self):
        carpeta = tempfile.mkdtemp(prefix="pcmc_zeb_")
        try:
            fake = FakeWinreg({(HKCU, UN + r"\ZEB"): {"DisplayName": "Zebrafoo"}})
            enviados = []
            res = self._run(fake, _app(location=carpeta), check_location=lambda p: False,
                            to_bin=lambda p: (enviados.append(p) or (True, "")), shortcut_dirs=[])
            self.assertTrue(res["key_ok"])            # la entrada sí se quitó
            self.assertFalse(res["folder"])           # pero la carpeta no
            self.assertEqual(enviados, [])
            self.assertTrue(os.path.isdir(carpeta))
        finally:
            shutil.rmtree(carpeta, ignore_errors=True)

    def test_accesos_directos_solo_si_apuntan_a_la_carpeta(self):
        carpeta = tempfile.mkdtemp(prefix="pcmc_zeb_")
        atajos = tempfile.mkdtemp(prefix="pcmc_lnk_")
        try:
            a_lnk = os.path.join(atajos, "Zebrafoo.lnk")
            b_lnk = os.path.join(atajos, "Notas.lnk")
            for p in (a_lnk, b_lnk):
                open(p, "wb").close()
            destinos = {a_lnk: os.path.join(carpeta, "zebrafoo.exe"), b_lnk: r"C:\Otra\notas.exe"}
            fake = FakeWinreg({(HKCU, UN + r"\ZEB"): {"DisplayName": "Zebrafoo"}})
            enviados = []
            # safety.is_within usa separadores de Windows: fuera de Windows se sustituye por una versión con «/»
            dentro = safety.is_within if os.name == "nt" else lambda p, r: p == r or p.startswith(r.rstrip("/") + "/")  # noqa: E731
            with mock.patch.object(safety, "is_within", dentro):
                res = self._run(fake, _app(location=carpeta), check_location=lambda p: True,
                                to_bin=lambda p: (enviados.append(p) or (True, "")), shortcut_dirs=[atajos],
                                lnk_target=lambda p: destinos[p])
            self.assertEqual(res["shortcuts"], [a_lnk])
            self.assertIn(a_lnk, enviados)
            self.assertNotIn(b_lnk, enviados)
        finally:
            shutil.rmtree(carpeta, ignore_errors=True)
            shutil.rmtree(atajos, ignore_errors=True)


# ----------------------------------------------------------------- textos y versión
FILES_UI = ["ui_pages.py", "ui_winapps.py", "ui_common.py", "ui_manual.py", "uninstall_flow.py", "leftovers.py",
            "apps.py", "safety.py"]


def _leer(*partes):
    with open(os.path.join(RAIZ, *partes), encoding="utf-8") as f:
        return f.read()


def _textos_sin_traducir():
    from pcmc.i18n_en import EN
    faltan = []
    for f in FILES_UI:
        tree = ast.parse(_leer("src", "pcmc", f))
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_" and n.args:
                a = n.args[0]
                if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value and a.value not in EN:
                    faltan.append((f, a.value))
    # El manual pasa sus párrafos por _(p): se revisan los textos de SECTIONS (título y párrafos) y SAFETY
    tree = ast.parse(_leer("src", "pcmc", "ui_manual.py"))
    textos = []
    for n in tree.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SECTIONS":
            for tupla in n.value.elts:                      # (icono, título, [párrafos])
                textos.append(tupla.elts[1])
                textos.extend(tupla.elts[2].elts)
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SAFETY":
            textos.extend(n.value.elts)
    for c in textos:
        if isinstance(c, ast.Constant) and isinstance(c.value, str) and c.value and c.value not in EN:
            faltan.append(("ui_manual.py", c.value))
    return faltan


class TestTextosEnIngles(unittest.TestCase):
    def test_todas_las_cadenas_nuevas_tienen_ingles(self):
        faltan = _textos_sin_traducir()
        self.assertEqual(faltan, [], "\n".join(f"{f}: {s[:80]}" for f, s in faltan))

    def test_el_diccionario_ingles_no_repite_claves(self):
        src = _leer("src", "pcmc", "i18n_en.py")
        tree = ast.parse(src)
        d = [n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "EN"][0].value
        claves = [k.value for k in d.keys]
        repetidas = sorted({k for k in claves if claves.count(k) > 1})
        self.assertEqual(repetidas, [])


class TestVersion(unittest.TestCase):
    def test_version_1_0_45_en_todos_los_sitios(self):
        from pcmc import util
        self.assertEqual(util.APP_VERSION, "1.0.45")
        iss = _leer("PC Master Clear.iss")
        self.assertIn('#define MyAppVersion "1.0.45"', iss)
        vi = _leer("version_info.txt")
        self.assertIn("filevers=(1,0,45,0), prodvers=(1,0,45,0)", vi)
        self.assertIn("StringStruct('FileVersion', '1.0.45')", vi)
        self.assertIn("StringStruct('ProductVersion', '1.0.45')", vi)
        readme = _leer("README.md")
        self.assertIn("releases/tag/v1.0.45", readme)
        informe = _leer("INFORME.md")
        self.assertTrue(re.search(r"^# PC Master Clear 1\.0\.45\b", informe, re.M))


if __name__ == "__main__":
    unittest.main()
