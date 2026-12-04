"""Limpieza REAL de las categorías de programas, pero dentro de una copia de prueba de AppData/LocalAppData/Steam.
Se crean cachés y también archivos PROTEGIDOS (juegos, partidas, mensajes, música sin conexión, sesiones,
documentos de Office). Al final, las cachés deben desaparecer y lo protegido debe seguir intacto.

v1.0.30: importar este módulo no hace nada. APPDATA/LOCALAPPDATA se cambian solo mientras corre la prueba
(mock.patch.dict) y las rutas que el limpiador calcula al importarse se cambian con mock.patch.

Ejecutar:  python -m unittest discover -s tests -p "test_limpieza_programas.py"   (desde la carpeta del proyecto)
"""
import os
import shutil
import sys
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "src"))

CACHE = [
    ("STEAM", r"appcache\httpcache\00\a.bin"), ("STEAM", r"logs\console_log.txt"), ("STEAM", r"dumps\crash.dmp"),
    ("LOC", r"Steam\htmlcache\Default\Cache\Cache_Data\f_000001"),
    ("ROAM", r"discord\Cache\Cache_Data\f_1"), ("ROAM", r"discord\Code Cache\js\x"),
    ("ROAM", r"discord\GPUCache\data_0"),
    ("LOC", r"Packages\SpotifyAB.SpotifyMusic_zpdnekdrzrea0\LocalCache\Spotify\Data\aa\track.file"),
    ("LOC", r"Spotify\Browser\Cache\Cache_Data\f_2"),
    ("ROAM", r"Zoom\logs\zoom.log"), ("ROAM", r"Zoom\Temp\t.tmp"),
    ("ROAM", r"Microsoft\Teams\Cache\f_3"), ("ROAM", r"Microsoft\Teams\tmp\x.tmp"),
    ("LOC", r"Packages\MSTeams_8wekyb3d8bbwe\LocalCache\Microsoft\MSTeams\EBWebView\Default\Cache\Cache_Data\f_4"),
    ("LOC", r"Packages\Microsoft.WindowsStore_8wekyb3d8bbwe\LocalCache\c.dat"),
    ("LOC", r"Microsoft\OneDrive\logs\Personal\a.odl"),
    ("LOC", r"Microsoft\Windows\INetCache\IE\ABC\page.htm"),
    ("LOC", r"Microsoft\Office\16.0\Wef\cache\addin.js"),
    ("LOC", r"Microsoft\Office\16.0\Wef\webview2\abc_LiveId\2\EBWebView\Default\Cache\Cache_Data\f_5"),
    ("LOC", r"Microsoft\Office\OTele\t.dat"),
]
PROTECTED = [
    ("STEAM", r"steamapps\common\MiJuego\game.exe"), ("STEAM", r"userdata\123\remote\partida.sav"),
    ("STEAM", r"appcache\appinfo.vdf"),
    ("LOC", r"Steam\htmlcache\Default\Cookies"),
    ("ROAM", r"discord\Local Storage\leveldb\000003.log"), ("ROAM", r"discord\settings.json"),
    ("LOC", r"Packages\SpotifyAB.SpotifyMusic_zpdnekdrzrea0\LocalCache\Spotify\Storage\offline\cancion.file"),
    ("LOC", r"Packages\SpotifyAB.SpotifyMusic_zpdnekdrzrea0\LocalCache\Spotify\Users\me-user\prefs"),
    ("ROAM", r"Zoom\data\zoomus.enc.db"),
    ("ROAM", r"Microsoft\Teams\Local Storage\leveldb\x.log"),
    ("LOC", r"Packages\Microsoft.WindowsStore_8wekyb3d8bbwe\LocalState\settings.dat"),
    ("LOC", r"Microsoft\OneDrive\settings\Personal\global.ini"),
    ("LOC", r"Microsoft\Windows\INetCookies\c.txt"),
    ("LOC", r"Microsoft\Office\16.0\Wef\webview2\abc_LiveId\2\EBWebView\Default\Login Data"),
    ("LOC", r"Microsoft\Office\16.0\Wef\webview2\abc_LiveId\2\EBWebView\Default\Cookies"),
    ("LOC", r"Microsoft\Office\16.0\OfficeFileCache\documento_sin_subir.fsd"),
]


@unittest.skipUnless(os.name == "nt", "necesita Windows")
class TestLimpiezaProgramas(unittest.TestCase):
    def setUp(self):
        # Fuera del Escritorio: PC Master Clear se niega (con razón) a limpiar nada dentro de carpetas personales
        raiz = os.path.join(os.environ["LOCALAPPDATA"], "PCMC_pruebas")
        self.sb = os.path.join(raiz, "apps113")
        shutil.rmtree(raiz, ignore_errors=True)
        self.addCleanup(shutil.rmtree, raiz, True)
        self.base = {k: os.path.join(self.sb, x) for k, x in (("ROAM", "Roaming"), ("LOC", "Local"),
                                                                ("STEAM", "Steam"))}
        for base, rel in CACHE + PROTECTED:
            path = os.path.join(self.base[base], rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(b"x" * 4096)
        from pcmc import cleaner
        self.cleaner = cleaner
        env = mock.patch.dict(os.environ, {"APPDATA": self.base["ROAM"], "LOCALAPPDATA": self.base["LOC"]})
        env.start()
        self.addCleanup(env.stop)
        # Rutas que cleaner calcula al importarse (con las variables reales): se cambian solo durante la prueba
        for nombre, valor in (("ROAMING", self.base["ROAM"]), ("LOCAL", self.base["LOC"]),
                              ("APPDATA", self.base["ROAM"]), ("LOCALAPPDATA", self.base["LOC"])):
            if hasattr(cleaner, nombre):
                p = mock.patch.object(cleaner, nombre, valor)
                p.start()
                self.addCleanup(p.stop)
        p = mock.patch.object(cleaner, "_steam_dir", lambda: self.base["STEAM"])
        p.start()
        self.addCleanup(p.stop)

    def _existe(self, base, rel):
        return os.path.exists(os.path.join(self.base[base], rel))

    def test_caches_se_borran_y_lo_protegido_queda(self):
        c = self.cleaner
        nuevas = [c.SteamCache(), c.DiscordCache(), c.SpotifyCache(), c.ZoomCache(), c.TeamsCache(),
                  c.StoreCache(), c.OneDriveCache(), c.InternetTemp(), c.OfficeCache()]
        seen = set()
        fuera = []
        for cat in nuevas:
            cat.scan(seen)
            r = cat.clean(lambda line: None, lambda i, n: None, lambda: False)
            fuera += [p for p, _s in r.deleted if not p.startswith(self.sb)]
        self.assertEqual(fuera, [], "no debe borrar nada fuera de la carpeta de prueba")
        self.assertEqual([rel for base, rel in CACHE if self._existe(base, rel)], [], "cachés que quedaron")
        self.assertEqual([rel for base, rel in PROTECTED if not self._existe(base, rel)], [], "protegidos perdidos")

    def test_hibernacion_desmarcada_y_comando_simulado(self):
        c = self.cleaner
        h = c.Hibernation()
        h.scan(set())
        self.assertFalse(h.default, "la hibernación viene desmarcada")
        self.assertTrue(h.warning)
        calls = []
        with mock.patch.object(c, "run", lambda cmd, timeout=None, input_text=None: (calls.append(cmd) or (0, ""))):
            h.items = [c.Item(r"C:\hiberfil_prueba_inexistente.sys", 123, "file")]
            r = h.clean(lambda line: None, lambda i, n: None, lambda: False)
        self.assertEqual(calls[0][1:], ["/hibernate", "off"])
        self.assertEqual(r.freed, 123)


if __name__ == "__main__":
    unittest.main()
