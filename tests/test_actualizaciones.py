"""Actualizaciones desde la app (v1.0.25) con respuestas SIMULADAS: no se conecta a internet ni abre ventanas.

Cubre: comparación de versiones por números, lectura de la release de GitHub, elección del instalador, errores
(sin internet, respuesta mal formada, release sin instalador), descarga con verificación de tamaño (y borrado si
no coincide) y que solo se descargue desde GitHub.

Ejecutar:  python -m unittest tests/test_actualizaciones.py   (desde la carpeta del proyecto)
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))

from pcmc import updates  # noqa: E402

URL = "https://github.com/AxionForgeSupport/PCMasterClear/releases/download/v1.0.30/PC.Master.Clear.Setup.1.0.30.exe"


class _Resp(io.BytesIO):
    def __init__(self, data, url=None):
        super().__init__(data)
        self._url = url

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def _release(tag="v1.0.30", assets=None):
    if assets is None:
        assets = [{"name": "PC.Master.Clear.Setup.1.0.30.exe", "browser_download_url": URL, "size": 1000}]
    return {"tag_name": tag, "assets": assets}


def _opener(payload, captured=None):
    def op(req, timeout=None):
        if captured is not None:
            captured.append((req.full_url, timeout))
        if isinstance(payload, Exception):
            raise payload
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        return _Resp(data, req.full_url)
    return op


class TestVersiones(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(updates.parse_version("v1.0.25"), (1, 0, 25))
        self.assertEqual(updates.parse_version("1.0.25"), (1, 0, 25))
        self.assertIsNone(updates.parse_version("latest"))
        self.assertIsNone(updates.parse_version(None))
        self.assertIsNone(updates.parse_version("v1.0.25-beta"))

    def test_comparacion_por_numeros(self):
        self.assertTrue(updates.is_newer("v1.0.25", "1.0.24"))
        self.assertTrue(updates.is_newer("1.0.10", "1.0.9"))      # no como texto
        self.assertTrue(updates.is_newer("1.1", "1.0.99"))
        self.assertFalse(updates.is_newer("v1.0.24", "1.0.24"))
        self.assertFalse(updates.is_newer("1.0.23", "1.0.24"))
        self.assertFalse(updates.is_newer("1.0", "1.0.0"))
        self.assertFalse(updates.is_newer("basura", "1.0.24"))


class TestRevision(unittest.TestCase):
    def test_hay_version_nueva(self):
        llamadas = []
        u = updates.check(opener=_opener(_release(), llamadas))
        self.assertEqual((u.version, u.name, u.url, u.size), ("1.0.30", "PC.Master.Clear.Setup.1.0.30.exe", URL, 1000))
        self.assertEqual(llamadas, [(updates.API_URL, 10)])  # la API correcta, con 10 s de espera máxima
        self.assertEqual(updates.API_URL,
                         "https://api.github.com/repos/AxionForgeSupport/PCMasterClear/releases/latest")

    def test_ya_esta_en_la_ultima(self):
        tag = "v" + updates.APP_VERSION
        self.assertIsNone(updates.check(opener=_opener(_release(tag=tag))))
        self.assertIsNone(updates.check(opener=_opener(_release(tag="v1.0.1"))))

    def test_errores_lanzan_excepcion_para_fallar_en_silencio(self):
        for payload in (OSError("sin internet"), TimeoutError(), b"<html>no es json", ["lista"],
                        {"sin": "tag"}, _release(tag="algo"), _release(assets=[])):
            with self.assertRaises(Exception, msg=repr(payload)[:60]):
                updates.check(opener=_opener(payload))

    def test_eleccion_del_instalador(self):
        otro = {"name": "notas.txt", "browser_download_url": URL.replace(".exe", ".txt"), "size": 5}
        exacto = {"name": "PC.Master.Clear.Setup.1.0.30.exe", "browser_download_url": URL, "size": 1000}
        setup = {"name": "PC.Master.Clear.Setup.exe", "browser_download_url": URL, "size": 900}
        self.assertEqual(updates.pick_asset(_release(assets=[otro, setup, exacto]), "1.0.30"), exacto)
        self.assertEqual(updates.pick_asset(_release(assets=[otro, setup]), "1.0.30"), setup)
        self.assertIsNone(updates.pick_asset(_release(assets=[otro]), "1.0.30"))
        malo = dict(exacto, browser_download_url="https://ejemplo.com/PC.Master.Clear.Setup.1.0.30.exe")
        self.assertIsNone(updates.pick_asset(_release(assets=[malo]), "1.0.30"))   # solo desde GitHub
        http = dict(exacto, browser_download_url=URL.replace("https:", "http:"))
        self.assertIsNone(updates.pick_asset(_release(assets=[http]), "1.0.30"))   # solo https
        vacio = dict(exacto, size=0)
        self.assertIsNone(updates.pick_asset(_release(assets=[vacio]), "1.0.30"))


class TestDescarga(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="pcmc_upd_")
        self.u = updates.Update("1.0.30", "PC.Master.Clear.Setup.1.0.30.exe", URL, 1000)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_descarga_correcta(self):
        avance = []
        p = updates.download(self.u, lambda a, b: avance.append((a, b)), dest_dir=self.dir,
                             opener=_opener(b"x" * 1000))
        self.assertEqual(p, os.path.join(self.dir, "PC.Master.Clear.Setup.1.0.30.exe"))
        self.assertEqual(os.path.getsize(p), 1000)
        self.assertEqual(avance[-1], (1000, 1000))
        self.assertEqual(os.listdir(self.dir), ["PC.Master.Clear.Setup.1.0.30.exe"])  # sin .part

    def test_tamano_distinto_borra_el_archivo(self):
        for datos in (b"x" * 999, b"x" * 1001, b""):
            with self.assertRaises(updates.DownloadError):
                updates.download(self.u, dest_dir=self.dir, opener=_opener(datos))
            self.assertEqual(os.listdir(self.dir), [], len(datos))

    def test_error_de_red_borra_el_archivo(self):
        with self.assertRaises(updates.DownloadError):
            updates.download(self.u, dest_dir=self.dir, opener=_opener(OSError("se cortó")))
        self.assertEqual(os.listdir(self.dir), [])

    def test_solo_desde_github(self):
        malo = updates.Update("1.0.30", self.u.name, "https://ejemplo.com/x.exe", 1000)
        with self.assertRaises(updates.DownloadError):
            updates.download(malo, dest_dir=self.dir, opener=_opener(b"x" * 1000))

        def redirige_afuera(req, timeout=None):
            return _Resp(b"x" * 1000, "https://ejemplo.com/x.exe")
        with self.assertRaises(updates.DownloadError):
            updates.download(self.u, dest_dir=self.dir, opener=redirige_afuera)
        self.assertEqual(os.listdir(self.dir), [])

    def test_nombre_raro_no_sale_de_la_carpeta(self):
        raro = updates.Update("1.0.30", "..\\..\\Windows\\PC Master Setup.exe", URL, 3)
        p = updates.download(raro, dest_dir=self.dir, opener=_opener(b"abc"))
        self.assertEqual(os.path.dirname(p), self.dir)
        noexe = updates.Update("1.0.30", "PC.Master.Clear.Setup.1.0.30.zip", URL, 3)
        with self.assertRaises(updates.DownloadError):
            updates.download(noexe, dest_dir=self.dir, opener=_opener(b"abc"))


if __name__ == "__main__":
    unittest.main()
