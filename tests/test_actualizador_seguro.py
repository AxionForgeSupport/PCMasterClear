"""Actualizador más seguro (v1.0.29) con simulaciones: no se conecta a internet, no instala nada, no abre ventanas.

Cubre: verificación SHA-256 de la descarga (coincide / no coincide y se borra / release sin .sha256 = solo tamaño),
el orden (el instalador corre solo cuando la app vieja ya se cerró, con reloj falso) y la comprobación después de
instalar (si la versión nueva muere al abrir se avisa que hay que reinstalar como administrador).

Ejecutar:  python -m unittest discover -s tests -p "test_actualizador_seguro.py"   (desde la carpeta del proyecto)
"""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "src"))

from pcmc import ayudante, i18n, updates  # noqa: E402

BASE = "https://github.com/AxionForgeSupport/PCMasterClear/releases/download/v9.0.0/"
NOMBRE = "PC.Master.Clear.Setup.9.0.0.exe"
DATOS = b"instalador de prueba " * 50
HASH = hashlib.sha256(DATOS).hexdigest()


class _Resp(io.BytesIO):
    def __init__(self, data, url):
        super().__init__(data)
        self._url = url

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def _opener(rutas):
    """rutas: {url: bytes | Exception}. Cualquier otra URL falla como un 404."""
    pedidas = []

    def op(req, timeout=None):
        pedidas.append(req.full_url)
        r = rutas.get(req.full_url, OSError("404"))
        if isinstance(r, Exception):
            raise r
        return _Resp(r, req.full_url)
    op.pedidas = pedidas
    return op


# ----------------------------------------------------------------- verificación por hash
class TestHash(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="pcmc_hash_")
        self.addCleanup(shutil.rmtree, self.dir, True)

    def _update(self, con_sha=True):
        return updates.Update("9.0.0", NOMBRE, BASE + NOMBRE, len(DATOS),
                              BASE + NOMBRE + ".sha256" if con_sha else "")

    def _restos(self):
        return os.listdir(self.dir)

    def test_la_release_trae_el_sha256(self):
        rel = {"tag_name": "v9.0.0", "assets": [
            {"name": NOMBRE, "browser_download_url": BASE + NOMBRE, "size": len(DATOS)},
            {"name": NOMBRE + ".sha256", "browser_download_url": BASE + NOMBRE + ".sha256", "size": 90}]}
        u = updates.check(opener=lambda req, timeout=None: _Resp(json.dumps(rel).encode(), req.full_url))
        self.assertEqual(u.sha256_url, BASE + NOMBRE + ".sha256")

    def test_release_vieja_sin_sha256(self):
        rel = {"tag_name": "v9.0.0", "assets": [
            {"name": NOMBRE, "browser_download_url": BASE + NOMBRE, "size": len(DATOS)}]}
        u = updates.check(opener=lambda req, timeout=None: _Resp(json.dumps(rel).encode(), req.full_url))
        self.assertEqual(u.sha256_url, "")

    def test_sha256_de_otro_sitio_no_cuenta(self):
        rel = {"assets": [{"name": NOMBRE + ".sha256", "browser_download_url": "https://ejemplo.com/x.sha256"}]}
        self.assertIsNone(updates.pick_sha256(rel, NOMBRE))

    def test_formatos_del_archivo_sha256(self):
        self.assertEqual(updates.parse_sha256(HASH), HASH)
        self.assertEqual(updates.parse_sha256(f"{HASH.upper()}  {NOMBRE}\r\n"), HASH)
        self.assertIsNone(updates.parse_sha256("no hay hash aquí"))
        self.assertIsNone(updates.parse_sha256(HASH + "ab"))  # 66 caracteres: no es un SHA-256

    def test_hash_que_coincide_pasa(self):
        op = _opener({BASE + NOMBRE: DATOS, BASE + NOMBRE + ".sha256": f"{HASH}  {NOMBRE}\n".encode()})
        p = updates.download(self._update(), dest_dir=self.dir, opener=op)
        self.assertEqual(updates.file_sha256(p), HASH)
        self.assertIn(BASE + NOMBRE + ".sha256", op.pedidas)
        self.assertEqual(self._restos(), [os.path.basename(p)])

    def test_hash_que_no_coincide_rechaza_y_borra(self):
        otro = hashlib.sha256(b"otra cosa").hexdigest()
        op = _opener({BASE + NOMBRE: DATOS, BASE + NOMBRE + ".sha256": otro.encode()})
        with self.assertRaises(updates.HashMismatch):
            updates.download(self._update(), dest_dir=self.dir, opener=op)
        self.assertEqual(self._restos(), [], "la descarga que no coincide debe borrarse")

    def test_mismo_tamano_pero_contenido_cambiado_se_rechaza(self):
        cambiado = DATOS[:-1] + b"X"
        op = _opener({BASE + NOMBRE: cambiado, BASE + NOMBRE + ".sha256": HASH.encode()})
        with self.assertRaises(updates.HashMismatch):
            updates.download(self._update(), dest_dir=self.dir, opener=op)
        self.assertEqual(self._restos(), [])

    def test_sin_sha256_solo_tamano(self):
        op = _opener({BASE + NOMBRE: DATOS})
        p = updates.download(self._update(con_sha=False), dest_dir=self.dir, opener=op)
        self.assertTrue(os.path.isfile(p))
        self.assertEqual(op.pedidas, [BASE + NOMBRE], "sin .sha256 en la release no se pide nada más")
        # y el tamaño se sigue comprobando
        with self.assertRaises(updates.DownloadError):
            updates.download(self._update(con_sha=False), dest_dir=self.dir, opener=_opener({BASE + NOMBRE: DATOS[:-5]}))

    def test_sha256_anunciado_pero_ilegible_no_instala(self):
        op = _opener({BASE + NOMBRE: DATOS})  # el .sha256 da 404
        with self.assertRaises(updates.DownloadError):
            updates.download(self._update(), dest_dir=self.dir, opener=op)
        self.assertEqual(self._restos(), [])


# ----------------------------------------------------------------- ayudante con un sistema simulado
class SistemaFalso:
    """Reloj falso + procesos y ventanas simulados. Anota cada paso en self.log con la hora falsa."""

    def __init__(self, app_cierra_en=3.0, codigo=0, nueva="ok", ventana_en=2.0, muere_en=None):
        self.t = 0.0
        self.app_cierra_en = app_cierra_en  # None = la app vieja nunca se cierra
        self.codigo = codigo
        self.nueva = nueva  # "ok" | "muere" | "colgada"
        self.ventana_en = ventana_en
        self.muere_en = muere_en
        self.log = []
        self.lanzado_en = None
        self.mensajes = []

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += s

    def alive(self, pid):
        return self.app_cierra_en is None or self.t < self.app_cierra_en

    def run_installer(self, path):
        self.log.append(("instalador", self.t, any(self.alive(p) for p in (1, 2))))
        self.t += 5
        return self.codigo

    def installed_cmd(self):
        return [r"C:\Program Files (x86)\PC Master Clear\PC Master Clear.exe"]

    def launch(self, cmd):
        self.log.append(("abre", self.t, tuple(cmd)))
        self.lanzado_en = self.t
        return "h"

    def _edad(self):
        return self.t - self.lanzado_en

    def handle_alive(self, h):
        if self.nueva == "muere":
            return self._edad() < 0.1
        if self.muere_en is not None:
            return self._edad() < self.muere_en
        return True

    def window_open(self):
        if self.lanzado_en is None or self.nueva != "ok":
            return False
        if self.muere_en is not None and self._edad() >= self.muere_en:
            return False
        return self._edad() >= self.ventana_en

    def message(self, title, text, error=True):
        self.mensajes.append((title, text, error))


class TestOrden(unittest.TestCase):
    def setUp(self):
        i18n.LANG = "es"

    def test_instalador_solo_despues_de_que_la_app_se_cerro(self):
        so = SistemaFalso(app_cierra_en=7.3)
        r = ayudante.run([1, 2], r"C:\Temp\setup.exe", ["viejo.exe"], so)
        self.assertEqual(r, ayudante.OK)
        inst = [x for x in so.log if x[0] == "instalador"]
        self.assertEqual(len(inst), 1)
        _n, hora, app_viva = inst[0]
        self.assertFalse(app_viva, "el instalador nunca debe correr con la app vieja viva")
        self.assertGreaterEqual(hora, 7.3 + ayudante.GRACE_S, "espera ~2 s más después de que la app salió")
        self.assertEqual(so.mensajes, [])

    def test_si_la_app_no_se_cierra_no_instala(self):
        so = SistemaFalso(app_cierra_en=None)
        r = ayudante.run([1], r"C:\Temp\setup.exe", ["viejo.exe"], so)
        self.assertEqual(r, ayudante.NO_CERRO)
        self.assertFalse([x for x in so.log if x[0] == "instalador"])
        self.assertEqual(len(so.mensajes), 1)

    def test_instalador_cancelado_vuelve_a_abrir_la_version_de_antes(self):
        so = SistemaFalso(codigo=None)  # permiso de Windows rechazado
        r = ayudante.run([1], r"C:\Temp\setup.exe", ["viejo.exe"], so)
        self.assertEqual(r, ayudante.NO_INSTALADO)
        self.assertIn(("abre", so.log[-1][1], ("viejo.exe",)), so.log)
        self.assertIn("No se instaló", so.mensajes[0][1])

    def test_la_app_cierra_antes_de_lanzar_el_ayudante(self):
        """En la app: se abre el ayudante y después la ventana se cierra (el ayudante es quien instala)."""
        from pcmc import app as appmod
        fake = mock.Mock()
        with mock.patch.object(appmod.ayudante, "start_helper") as start:
            appmod.App._update_downloaded(fake, r"C:\Temp\setup.exe")
        start.assert_called_once_with(r"C:\Temp\setup.exe")
        fake.after.assert_called_once_with(300, fake.destroy)
        fake._update_failed.assert_not_called()

    def test_si_el_ayudante_no_abre_la_app_sigue(self):
        from pcmc import app as appmod
        fake = mock.Mock()
        with mock.patch.object(appmod.ayudante, "start_helper", side_effect=OSError("no")):
            appmod.App._update_downloaded(fake, r"C:\Temp\setup.exe")
        fake.after.assert_not_called()
        fake._update_failed.assert_called_once()

    def test_hash_distinto_mensaje_claro_y_no_cierra(self):
        from pcmc import app as appmod
        fake = mock.Mock()
        with mock.patch.object(appmod.ayudante, "start_helper") as start:
            appmod.App._update_downloaded(fake, "hash")
        start.assert_not_called()
        fake.after.assert_not_called()
        self.assertIn("SHA-256", fake._update_failed.call_args[0][0])


class TestDespuesDeInstalar(unittest.TestCase):
    def setUp(self):
        i18n.LANG = "es"

    def test_si_se_queda_abierta_es_exito(self):
        so = SistemaFalso(nueva="ok")
        self.assertEqual(ayudante.run([1], r"C:\Temp\setup.exe", ["viejo.exe"], so), ayudante.OK)
        self.assertEqual(so.mensajes, [])
        abre = [x for x in so.log if x[0] == "abre"]
        self.assertEqual(abre[0][2], tuple(so.installed_cmd()), "abre el .exe instalado")

    def test_si_muere_al_abrir_es_fallida_con_mensaje_de_reinstalar(self):
        so = SistemaFalso(nueva="muere")
        r = ayudante.run([1], r"C:\Temp\setup.exe", ["viejo.exe"], so)
        self.assertEqual(r, ayudante.NO_ABRE)
        titulo, texto, error = so.mensajes[0]
        self.assertTrue(error)
        self.assertIn("Ejecutar como administrador", texto)
        self.assertIn("clic derecho", texto)
        self.assertIn(r"C:\Temp\setup.exe", texto)

    def test_si_se_cuelga_sin_ventana_es_fallida(self):
        """Por ejemplo, el aviso «Failed to load Python DLL»: el proceso sigue vivo pero la app nunca aparece."""
        so = SistemaFalso(nueva="colgada")
        self.assertEqual(ayudante.run([1], "setup.exe", ["viejo.exe"], so), ayudante.NO_ABRE)
        self.assertGreaterEqual(so.t - so.lanzado_en, ayudante.OPEN_TIMEOUT_S)

    def test_si_abre_y_se_cierra_a_los_pocos_segundos_es_fallida(self):
        so = SistemaFalso(nueva="ok", ventana_en=1.0, muere_en=2.0)
        self.assertEqual(ayudante.run([1], "setup.exe", ["viejo.exe"], so), ayudante.NO_ABRE)

    def test_mensaje_en_ingles(self):
        i18n.LANG = "en"
        try:
            so = SistemaFalso(nueva="muere")
            ayudante.run([1], "setup.exe", ["viejo.exe"], so)
            self.assertIn("Run as administrator", so.mensajes[0][1])
        finally:
            i18n.LANG = "es"


class TestLanzarAyudante(unittest.TestCase):
    def _instalado_como_carpeta(self):
        """Programa instalado como carpeta (v1.0.31): el .exe y _internal con la DLL de Python."""
        pf = tempfile.mkdtemp(prefix="pcmc_pf_")
        self.addCleanup(shutil.rmtree, pf, True)
        exe = os.path.join(pf, "PC Master Clear.exe")
        os.makedirs(os.path.join(pf, "_internal"))
        for p, datos in ((exe, b"MZ exe"), (os.path.join(pf, "_internal", "python314.dll"), b"dll")):
            with open(p, "wb") as f:
                f.write(datos)
        return pf, exe

    def test_compilado_como_carpeta_copia_la_carpeta_entera(self):
        """v1.0.31: un .exe solo no arranca sin su carpeta _internal: el ayudante copia la carpeta completa."""
        pf, exe = self._instalado_como_carpeta()
        d = tempfile.mkdtemp(prefix="pcmc_ayud_")
        self.addCleanup(shutil.rmtree, d, True)
        cmd = ayudante.helper_command(r"C:\Temp\setup.exe", [10], [exe], frozen=True, executable=exe, copy_dir=d,
                                      onefile=False)
        copia = os.path.join(d, "app")
        self.assertEqual(cmd[0], os.path.join(copia, "PC Master Clear.exe"))
        self.assertTrue(os.path.isfile(os.path.join(copia, "_internal", "python314.dll")), "falta _internal")
        self.assertNotEqual(os.path.normcase(os.path.dirname(cmd[0])), os.path.normcase(pf),
                            "nunca el programa instalado: el instalador tiene que poder reemplazarlo")
        self.assertEqual(cmd[1], ayudante.FLAG)
        self.assertEqual(json.loads(cmd[2]), {"pids": [10], "instalador": r"C:\Temp\setup.exe", "app": [exe]})
        # Una segunda actualización reemplaza la copia anterior (no se acumulan carpetas)
        cmd2 = ayudante.helper_command(r"C:\Temp\setup.exe", [10], [exe], frozen=True, executable=exe, copy_dir=d,
                                       onefile=False)
        self.assertEqual(cmd2[0], cmd[0])

    def test_un_solo_archivo_copia_solo_el_exe(self):
        """Versiones viejas (hasta la 1.0.30, --onefile): basta copiar el .exe."""
        d = tempfile.mkdtemp(prefix="pcmc_ayud_")
        self.addCleanup(shutil.rmtree, d, True)
        copias = []
        cmd = ayudante.helper_command(r"C:\Temp\setup.exe", [10, 11], [r"C:\PF\PC Master Clear.exe"], frozen=True,
                                      executable=r"C:\PF\PC Master Clear.exe", copy_dir=d, onefile=True,
                                      copy=lambda a, b: copias.append((a, b)))
        self.assertEqual(copias, [(r"C:\PF\PC Master Clear.exe", os.path.join(d, "PCMasterClear-ayudante.exe"))])
        self.assertEqual(cmd[0], os.path.join(d, "PCMasterClear-ayudante.exe"), "nunca el .exe instalado")

    def test_la_copia_no_va_a_temp(self):
        with mock.patch.dict(os.environ, {"LOCALAPPDATA": r"C:\Users\x\AppData\Local"}):
            self.assertEqual(ayudante._carpeta_ayudante(), r"C:\Users\x\AppData\Local\PCMasterClear\ayudante")

    def test_como_reconoce_el_empaque(self):
        pf = r"C:\Program Files (x86)\PC Master Clear"
        exe = pf + r"\PC Master Clear.exe"
        self.assertFalse(ayudante.es_un_solo_archivo(True, pf + r"\_internal", exe), "carpeta (--onedir)")
        self.assertTrue(ayudante.es_un_solo_archivo(True, r"C:\Users\x\AppData\Local\Temp\_MEI12345", exe),
                        "un solo archivo (--onefile)")
        self.assertFalse(ayudante.es_un_solo_archivo(False, None, exe), "sin compilar")

    def test_como_carpeta_espera_solo_a_su_proceso(self):
        """Como carpeta no hay proceso «cargador»: el padre es el Explorador y no hay que esperarlo."""
        with mock.patch.object(sys, "frozen", True, create=True), \
                mock.patch.object(ayudante, "es_un_solo_archivo", return_value=False):
            pids, cmd = ayudante.current_app()
        self.assertEqual(pids, [os.getpid()])
        self.assertEqual(cmd, [sys.executable])
        with mock.patch.object(sys, "frozen", True, create=True), \
                mock.patch.object(ayudante, "es_un_solo_archivo", return_value=True):
            pids, _cmd = ayudante.current_app()
        self.assertEqual(pids, [os.getpid(), os.getppid()])

    def test_main_py_entra_en_modo_ayudante_sin_abrir_la_app(self):
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "src", "main.py"), ayudante.FLAG, "no-es-json"],
                           capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
