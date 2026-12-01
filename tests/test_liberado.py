"""Liberado real medido en el disco (v1.0.24). Solo toca carpetas temporales creadas aquí; `disk_free`, el
historial, el punto de restauración y los comandos de Windows se simulan. Necesita Windows.

Ejecutar:  python -m unittest discover -s tests -p "test_liberado.py"   (también sirve con pytest)
"""
import ast
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from pcmc import cleaner, i18n, medicion, programada, ui_clean  # noqa: E402

MB = 1024 * 1024


def nada(*_a, **_k):
    return None


class Base(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pcmc_lib_")
        self.addCleanup(shutil.rmtree, self.d, True)
        p = mock.patch.object(i18n, "LANG", "es")
        p.start()
        self.addCleanup(p.stop)


class TestOldWindows(Base):
    def _clean(self, libres, quitar=True):
        w = os.path.join(self.d, "Windows.old")
        os.mkdir(w)
        with open(os.path.join(w, "a.dll"), "wb") as f:
            f.write(b"x" * 1000)
        self.run = mock.Mock(return_value=(0, ""))
        cat = cleaner.OldWindows()
        cat.items = [cleaner.Item(w, 20_000, "tree")]
        with mock.patch.object(cleaner, "SYSDRIVE", self.d), mock.patch.object(cleaner, "run", self.run), \
                mock.patch.object(cleaner, "disk_free", side_effect=libres):
            if quitar:
                return cat.clean(nada, nada, lambda: False), w
            with mock.patch.object(cleaner.shutil, "rmtree"):
                return cat.clean(nada, nada, lambda: False), w

    def test_exito_reporta_lo_medido_no_lo_escaneado(self):
        r, w = self._clean([100_000, 105_000])
        self.assertFalse(os.path.exists(w))
        self.assertEqual(r.freed, 5_000)

    def test_nunca_negativo(self):
        self.assertEqual(self._clean([100_000, 90_000])[0].freed, 0)

    def test_parcial_queda_como_estaba(self):
        r, w = self._clean([100_000, 100_000], quitar=False)
        self.assertTrue(os.path.exists(w))
        self.assertEqual(r.freed, 19_000)

    def test_un_enlace_hacia_afuera_no_se_sigue_ni_se_cambian_permisos(self):
        fuera = os.path.join(self.d, "viva")
        os.mkdir(fuera)
        archivo = os.path.join(fuera, "importante.txt")
        open(archivo, "w").close()
        w = os.path.join(self.d, "$Windows.~BT")
        os.mkdir(w)
        subprocess.run(f'mklink /J "{os.path.join(w, "enlace")}" "{fuera}"', shell=True, capture_output=True, check=True)
        antes = subprocess.run(["icacls", archivo], capture_output=True).stdout
        cat = cleaner.OldWindows()
        cat.items = [cleaner.Item(w, 1, "tree")]
        with mock.patch.object(cleaner, "SYSDRIVE", self.d), mock.patch.object(cleaner, "run") as run:
            cat.clean(nada, nada, lambda: False)
        run.assert_not_called()  # nada de «icacls /T», que sigue los enlaces
        self.assertFalse(os.path.exists(w))
        self.assertTrue(os.path.exists(archivo))
        self.assertEqual(subprocess.run(["icacls", archivo], capture_output=True).stdout, antes)


class TestWindowsUpdate(unittest.TestCase):
    def test_vuelve_a_arrancar_los_servicios(self):
        with mock.patch.object(cleaner, "run", return_value=(0, "")) as run, \
                mock.patch.object(cleaner, "_service_running", return_value=True):
            cleaner.WindowsUpdate().after_clean(nada)
        self.assertEqual([c.args[0] for c in run.call_args_list],
                         [["net", "start", "bits"], ["net", "start", "wuauserv"]])

    def test_ninguna_funcion_pisa_al_traductor(self):
        malas = []
        for f in glob.glob(os.path.join(RAIZ, "src", "pcmc", "*.py")):
            with open(f, encoding="utf-8") as fh:
                arbol = ast.parse(fh.read())
            for fn in ast.walk(arbol):
                if not isinstance(fn, ast.FunctionDef):
                    continue
                guarda = usa = False
                pila = list(fn.body)
                while pila:
                    n = pila.pop()
                    if isinstance(n, (ast.FunctionDef, ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp,
                                      ast.GeneratorExp)):
                        continue
                    if isinstance(n, ast.Name) and n.id == "_":
                        guarda |= isinstance(n.ctx, ast.Store)
                        usa |= isinstance(n.ctx, ast.Load)
                    pila.extend(ast.iter_child_nodes(n))
                if guarda and usa:
                    malas.append(f"{os.path.basename(f)}:{fn.lineno} {fn.name}")
        self.assertEqual(malas, [])


class _Log:
    path = "registro.log"

    def __init__(self, *_a):
        self.lineas = []

    def write(self, t):
        self.lineas.append(t)

    def close(self):
        pass


class TestTotal(Base):
    def _enlaces_duros(self):
        raiz = os.path.join(self.d, "temp")
        os.mkdir(raiz)
        base = os.path.join(raiz, "a0.bin")
        with open(base, "wb") as f:
            f.write(b"x" * 100_000)
        for i in range(1, 10):
            os.link(base, os.path.join(raiz, f"a{i}.bin"))
        cat = cleaner.Category()
        cat.name = "Prueba"
        cat.roots = lambda: [raiz]
        cat.scan(set())
        self.assertEqual(cat.size, 1_000_000)  # 10 rutas, un solo archivo de 100 KB en el disco
        return cat

    def _interfaz(self, libres):
        """Corre el worker real de CleanPage.start_clean, sin ventana."""
        log, hecho = _Log(), []
        fake = SimpleNamespace(
            set_busy=nada, progress=SimpleNamespace(set=nada), _set_status=nada, log=nada, _cancel=False,
            _clean_done=hecho.append, _clean_failed=lambda e: self.fail(e),
            worker=SimpleNamespace(post=nada, start=lambda work, ok, _err: ok(work())))
        with mock.patch.object(ui_clean, "disk_free", side_effect=libres), \
                mock.patch.object(ui_clean.history, "SessionLog", lambda *_a: log), \
                mock.patch.object(ui_clean.history, "add_entry") as hist:
            ui_clean.CleanPage.start_clean(fake, [self._enlaces_duros()], mode="no_point")
        return hecho[0], log.lineas, hist

    def _programada(self, libres):
        log, cat = _Log(), self._enlaces_duros()
        punto = (True, "ok", "", {"seq": 1, "desc": "x", "date": None}, "")
        with mock.patch.object(programada, "disk_free", side_effect=libres), \
                mock.patch.object(programada, "selected_categories", lambda _c: [cat]), \
                mock.patch.object(programada, "is_admin", lambda: True), \
                mock.patch.object(programada.restore, "create_point", lambda *_a: punto), \
                mock.patch.object(programada.cleaner, "_running", lambda _e: []), \
                mock.patch.object(programada.history, "add_entry") as hist:
            programada._clean_silently({}, log)
        return log.lineas, hist

    def test_el_total_es_lo_medido_aunque_la_suma_sea_mayor(self):
        r, lineas, hist = self._interfaz([50 * MB, 50 * MB + 100_000])
        m = r[2]
        self.assertEqual((m.liberado, m.suma, m.se_lleno), (100_000, 1_000_000, False))
        self.assertEqual(hist.call_args.args[1], 100_000)
        texto = "\n".join(lineas)
        self.assertIn("Total liberado: 98 KB", texto)
        self.assertIn("Liberado real (medido en el disco): 98 KB", texto)
        self.assertIn("Suma de tamaños de archivos borrados: 977 KB", texto)
        self.assertNotIn("se llenó", texto)

    def test_disco_que_se_llena_da_cero_con_nota(self):
        r, lineas, hist = self._interfaz([50 * MB, 40 * MB])
        self.assertEqual(r[2].liberado, 0)
        self.assertEqual(hist.call_args.args[1], 0)
        self.assertIn("El disco se llenó durante la limpieza", hist.call_args.kwargs["extra"])
        self.assertIn("Total liberado: 0 B", "\n".join(lineas))
        self.assertTrue(medicion.texto_liberado(r[2]).endswith(": 0 B"))

    def test_sin_cambio_da_cero_sin_nota(self):
        m = medicion.medir(5, 5, [{"liberado": 9}])
        self.assertEqual((m.liberado, medicion.nota_lleno(m)), (0, ""))

    def test_limpieza_programada_usa_lo_medido(self):
        lineas, hist = self._programada([50 * MB, 50 * MB + 100_000])
        self.assertEqual(hist.call_args.args[1], 100_000)
        self.assertIn("Suma de tamaños de archivos borrados: 977 KB", "\n".join(lineas))

    def test_limpieza_programada_con_disco_lleno(self):
        lineas, hist = self._programada([50 * MB, 40 * MB])
        self.assertEqual(hist.call_args.args[1], 0)
        self.assertIn("El disco se llenó", "\n".join(lineas))


class TestTextos(unittest.TestCase):
    def test_textos_nuevos_en_ingles(self):
        from pcmc.i18n_en import EN
        for t in ("Liberado real (medido en el disco): {size}", "Suma de tamaños de archivos borrados: {size}",
                  "Tamaño total encontrado (estimación)", "Tamaño borrado"):
            self.assertIn(t, EN)
        with mock.patch.object(i18n, "LANG", "en"):
            self.assertIn("disk filled up", medicion.nota_lleno(medicion.Medicion(0, 1, True)))


if __name__ == "__main__":
    unittest.main()
