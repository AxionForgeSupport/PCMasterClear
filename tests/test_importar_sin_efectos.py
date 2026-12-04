"""v1.0.30: importar un módulo de tests/ no hace nada (así la suite completa corre junta sin romperse).

Cada módulo se importa en un proceso aparte, sin argumentos, con ProgramData y LOCALAPPDATA apuntando a carpetas
vacías (APPDATA no se cambia: ahí están las librerías de Python instaladas para el usuario). Después del import: las variables de entorno quedan iguales, no se creó ninguna ventana de Tk,
en esas dos carpetas no apareció nada (aparte de la carpeta de datos que el PROGRAMA crea al importar
pcmc.history, que se crea antes de medir) y en tests/ no apareció nada nuevo.

Ejecutar:  python -m unittest discover -s tests -p "test_importar_sin_efectos.py"   (desde la carpeta del proyecto)
"""
import glob
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)

_SONDA = r"""
import json, os, sys
sys.path.insert(0, sys.argv[1])
nombre = sys.argv[2]
carpetas = sys.argv[3:]
sys.argv = [sys.argv[0]]  # como lo importa discover: sin argumentos
# El programa (no las pruebas) crea su carpeta de datos al importar pcmc.history: eso pasa antes de medir
sys.path.insert(0, os.path.join(os.path.dirname(sys.path[0]), "src"))
try:
    import pcmc.history  # noqa: F401
except Exception:
    pass


def listado():
    out = []
    for c in carpetas:
        for raiz, dirs, archivos in os.walk(c):
            out += [os.path.join(raiz, x) for x in dirs + archivos]
    return sorted(out)


antes, archivos_antes = dict(os.environ), listado()
import importlib, tkinter
importlib.import_module(nombre)
despues = dict(os.environ)
cambios = sorted(k for k in set(antes) | set(despues) if antes.get(k) != despues.get(k))
nuevos = sorted(set(listado()) - set(archivos_antes))
print("RESULTADO" + json.dumps({"env": cambios, "tk": tkinter._default_root is not None, "nuevos": nuevos}))
"""


def _modulos():
    return sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(AQUI, "*.py")))


def _listado(carpeta):
    out = set()
    for raiz, dirs, archivos in os.walk(carpeta):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        out |= {os.path.relpath(os.path.join(raiz, x), carpeta) for x in dirs + archivos}
    return out


class TestImportarSinEfectos(unittest.TestCase):
    def test_cada_modulo_de_tests_se_importa_sin_efectos(self):
        tmp = tempfile.mkdtemp(prefix="pcmc_import_")
        self.addCleanup(shutil.rmtree, tmp, True)
        vacias = {k: os.path.join(tmp, k) for k in ("ProgramData", "LOCALAPPDATA")}
        for d in vacias.values():
            os.makedirs(d)
        env = dict(os.environ, **vacias)
        env.pop("PCMC_NO_UPDATE_CHECK", None)
        fallos = []
        for nombre in _modulos():
            antes = _listado(AQUI)
            r = subprocess.run([sys.executable, "-c", _SONDA, AQUI, nombre, *vacias.values()], cwd=RAIZ, env=env,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
            linea = next((x for x in r.stdout.splitlines() if x.startswith("RESULTADO")), None)
            if r.returncode != 0 or linea is None:
                fallos.append(f"{nombre}: no se pudo importar sin argumentos ({r.stderr.strip()[-300:]})")
                continue
            res = json.loads(linea[len("RESULTADO"):])
            if res["env"]:
                fallos.append(f"{nombre}: cambió variables de entorno {res['env']}")
            if res["tk"]:
                fallos.append(f"{nombre}: creó una ventana de Tk al importarse")
            if res["nuevos"]:
                fallos.append(f"{nombre}: escribió en ProgramData/LOCALAPPDATA {res['nuevos'][:5]}")
            nuevos = _listado(AQUI) - antes
            if nuevos:
                fallos.append(f"{nombre}: creó archivos en tests/ {sorted(nuevos)[:5]}")
        self.assertEqual(fallos, [], "\n".join(fallos))

    def test_importar_test_aviso_admin_no_cambia_programdata_ni_localappdata(self):
        """La causa del fallo de la v1.0.29: este módulo cambiaba las dos variables al importarse."""
        if AQUI not in sys.path:
            sys.path.insert(0, AQUI)
        antes = (os.environ.get("ProgramData"), os.environ.get("LOCALAPPDATA"))
        mod = importlib.import_module("test_aviso_admin")
        importlib.reload(mod)  # vuelve a ejecutar el módulo aunque discover ya lo hubiera importado
        self.assertEqual((os.environ.get("ProgramData"), os.environ.get("LOCALAPPDATA")), antes)


if __name__ == "__main__":
    unittest.main()
