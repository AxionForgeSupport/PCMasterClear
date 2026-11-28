"""Limpieza REAL de las categorías nuevas, pero dentro de una copia de prueba de AppData/LocalAppData/Steam.
Se crean cachés y también archivos PROTEGIDOS (juegos, partidas, mensajes, música sin conexión, sesiones,
documentos de Office). Al final, las cachés deben desaparecer y lo protegido debe seguir intacto."""
import os
import shutil
import sys

# Fuera del Escritorio: PC Master Clear se niega (con razón) a limpiar nada dentro de carpetas personales
SB = os.path.join(os.environ["LOCALAPPDATA"], "PCMC_pruebas", "apps113")
shutil.rmtree(os.path.dirname(SB), ignore_errors=True)
ROAM, LOC, STEAM = (os.path.join(SB, x) for x in ("Roaming", "Local", "Steam"))
os.environ["APPDATA"], os.environ["LOCALAPPDATA"] = ROAM, LOC
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

CACHE = [
    (STEAM, r"appcache\httpcache\00\a.bin"), (STEAM, r"logs\console_log.txt"), (STEAM, r"dumps\crash.dmp"),
    (LOC, r"Steam\htmlcache\Default\Cache\Cache_Data\f_000001"),
    (ROAM, r"discord\Cache\Cache_Data\f_1"), (ROAM, r"discord\Code Cache\js\x"), (ROAM, r"discord\GPUCache\data_0"),
    (LOC, r"Packages\SpotifyAB.SpotifyMusic_zpdnekdrzrea0\LocalCache\Spotify\Data\aa\track.file"),
    (LOC, r"Spotify\Browser\Cache\Cache_Data\f_2"),
    (ROAM, r"Zoom\logs\zoom.log"), (ROAM, r"Zoom\Temp\t.tmp"),
    (ROAM, r"Microsoft\Teams\Cache\f_3"), (ROAM, r"Microsoft\Teams\tmp\x.tmp"),
    (LOC, r"Packages\MSTeams_8wekyb3d8bbwe\LocalCache\Microsoft\MSTeams\EBWebView\Default\Cache\Cache_Data\f_4"),
    (LOC, r"Packages\Microsoft.WindowsStore_8wekyb3d8bbwe\LocalCache\c.dat"),
    (LOC, r"Microsoft\OneDrive\logs\Personal\a.odl"),
    (LOC, r"Microsoft\Windows\INetCache\IE\ABC\page.htm"),
    (LOC, r"Microsoft\Office\16.0\Wef\cache\addin.js"),
    (LOC, r"Microsoft\Office\16.0\Wef\webview2\abc_LiveId\2\EBWebView\Default\Cache\Cache_Data\f_5"),
    (LOC, r"Microsoft\Office\OTele\t.dat"),
]
PROTECTED = [
    (STEAM, r"steamapps\common\MiJuego\game.exe"), (STEAM, r"userdata\123\remote\partida.sav"),
    (STEAM, r"appcache\appinfo.vdf"),
    (LOC, r"Steam\htmlcache\Default\Cookies"),
    (ROAM, r"discord\Local Storage\leveldb\000003.log"), (ROAM, r"discord\settings.json"),
    (LOC, r"Packages\SpotifyAB.SpotifyMusic_zpdnekdrzrea0\LocalCache\Spotify\Storage\offline\cancion.file"),
    (LOC, r"Packages\SpotifyAB.SpotifyMusic_zpdnekdrzrea0\LocalCache\Spotify\Users\me-user\prefs"),
    (ROAM, r"Zoom\data\zoomus.enc.db"),
    (ROAM, r"Microsoft\Teams\Local Storage\leveldb\x.log"),
    (LOC, r"Packages\Microsoft.WindowsStore_8wekyb3d8bbwe\LocalState\settings.dat"),
    (LOC, r"Microsoft\OneDrive\settings\Personal\global.ini"),
    (LOC, r"Microsoft\Windows\INetCookies\c.txt"),
    (LOC, r"Microsoft\Office\16.0\Wef\webview2\abc_LiveId\2\EBWebView\Default\Login Data"),
    (LOC, r"Microsoft\Office\16.0\Wef\webview2\abc_LiveId\2\EBWebView\Default\Cookies"),
    (LOC, r"Microsoft\Office\16.0\OfficeFileCache\documento_sin_subir.fsd"),
]
for base, rel in CACHE + PROTECTED:
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"x" * 4096)

from pcmc import cleaner  # noqa: E402  (después de cambiar las variables de entorno)

cleaner._steam_dir = lambda: STEAM
new = [cleaner.SteamCache(), cleaner.DiscordCache(), cleaner.SpotifyCache(), cleaner.ZoomCache(), cleaner.TeamsCache(),
       cleaner.StoreCache(), cleaner.OneDriveCache(), cleaner.InternetTemp(), cleaner.OfficeCache()]
seen = set()
for c in new:
    c.scan(seen)
    r = c.clean(lambda line: None, lambda i, n: None, lambda: False)
    outside = [p for p, _s in r.deleted if not p.startswith(SB)]
    print(f"{c.id:11} encontrados={len(c.items)} borrados={len(r.deleted)} saltados={len(r.skipped)} "
          f"fuera_de_prueba={len(outside)}")
left_cache = [rel for base, rel in CACHE if os.path.exists(os.path.join(base, rel))]
lost = [rel for base, rel in PROTECTED if not os.path.exists(os.path.join(base, rel))]
print("cachés que quedaron:", left_cache)
print("protegidos perdidos:", lost)
print("RESULTADO:", "OK" if not left_cache and not lost else "FALLA")

# Hibernación: sin el archivo muestra 0 B; la limpieza llama a powercfg /hibernate off (simulado)
h = cleaner.Hibernation()
h.scan(set())
print("hibernación: desmarcada por defecto =", not h.default, "| aviso =", bool(h.warning), "| tamaño en esta PC =",
      h.size)
calls = []
cleaner.run = lambda cmd, timeout=None, input_text=None: (calls.append(cmd) or (0, ""))
h.items = [cleaner.Item(r"C:\hiberfil_prueba_inexistente.sys", 123, "file")]
r = h.clean(lambda line: None, lambda i, n: None, lambda: False)
print("hibernación simulada: comando =", calls[0][1:] if calls else None, "| liberado =", r.freed)
shutil.rmtree(os.path.dirname(SB), ignore_errors=True)
