"""Actualizaciones desde la app (v1.0.25): revisar la última release de GitHub, descargar su instalador y abrirlo.

Solo se conecta a la API pública de GitHub y a la descarga del instalador. No envía ningún dato personal: la
única información que sale es la petición normal de la página (con un agente «PCMasterClear/<versión>").
Este módulo no usa la interfaz: la ventana lo llama desde un hilo en segundo plano.
"""
import json
import os
import re
import tempfile
import urllib.parse
import urllib.request
from dataclasses import dataclass

from .util import APP_VERSION

REPO = "AxionForgeSupport/PCMasterClear"
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
TIMEOUT = 10  # segundos para la revisión (y para cada lectura durante la descarga)
# Solo se descarga desde GitHub (la API devuelve enlaces de github.com que redirigen a su almacenamiento)
_ALLOWED_HOSTS = ("github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com")


@dataclass
class Update:
    version: str   # "1.0.25"
    name: str      # "PC.Master.Clear.Setup.1.0.25.exe"
    url: str       # browser_download_url del asset
    size: int      # bytes, según GitHub


def parse_version(text):
    """'v1.0.25' / '1.0.25' → (1, 0, 25). Devuelve None si no es una versión de números."""
    m = re.fullmatch(r"\s*[vV]?(\d+(?:\.\d+)*)\s*", str(text or ""))
    if not m:
        return None
    return tuple(int(p) for p in m.group(1).split("."))


def is_newer(remote, local=APP_VERSION):
    """True si `remote` es mayor que `local` comparando por números (1.0.25 > 1.0.24; 1.0.10 > 1.0.9)."""
    r, l = parse_version(remote), parse_version(local)
    if r is None or l is None:
        return False
    n = max(len(r), len(l))
    return r + (0,) * (n - len(r)) > l + (0,) * (n - len(l))


def _host_ok(url):
    try:
        p = urllib.parse.urlparse(url)
    except ValueError:
        return False
    return p.scheme == "https" and (p.hostname or "").lower() in _ALLOWED_HOSTS


def pick_asset(release, version):
    """El instalador de la release: primero el nombre exacto `PC.Master.Clear.Setup.<versión>.exe`; si no está,
    el único .exe con «Setup» en el nombre. Debe venir de GitHub y tener tamaño. Si no hay uno claro → None."""
    assets = [a for a in (release.get("assets") or []) if isinstance(a, dict)]
    exes = [a for a in assets if str(a.get("name", "")).lower().endswith(".exe")
            and _host_ok(str(a.get("browser_download_url", ""))) and int(a.get("size") or 0) > 0]
    exact = [a for a in exes if a.get("name") == f"PC.Master.Clear.Setup.{version}.exe"]
    if exact:
        return exact[0]
    setup = [a for a in exes if "setup" in str(a.get("name", "")).lower()]
    return setup[0] if len(setup) == 1 else None


def _request(url):
    return urllib.request.Request(url, headers={"User-Agent": f"PCMasterClear/{APP_VERSION}",
                                                "Accept": "application/vnd.github+json"})


def check(timeout=TIMEOUT, opener=urllib.request.urlopen):
    """Consulta la última release. Devuelve un `Update` si hay una versión más nueva con instalador, o None si ya
    estás en la última. Lanza una excepción si no hay internet, GitHub no responde o la respuesta viene mal."""
    with opener(_request(API_URL), timeout=timeout) as r:
        data = json.loads(r.read(2_000_000).decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("respuesta inesperada")
    tag = data.get("tag_name")
    if parse_version(tag) is None:
        raise ValueError("tag_name no válido")
    version = ".".join(str(n) for n in parse_version(tag))
    if not is_newer(version):
        return None
    asset = pick_asset(data, version)
    if asset is None:
        raise ValueError("la release no tiene instalador")
    return Update(version, str(asset["name"]), str(asset["browser_download_url"]), int(asset["size"]))


class DownloadError(Exception):
    pass


def download(update, progress=None, dest_dir=None, opener=urllib.request.urlopen, timeout=30):
    """Descarga el instalador a la carpeta temporal de Windows. progress(bajados, total) se llama al avanzar.
    Si el tamaño no coincide con el de GitHub, borra el archivo y lanza DownloadError. Devuelve la ruta."""
    dest_dir = dest_dir or tempfile.gettempdir()
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(update.name)) or "PCMasterClearSetup.exe"
    if not safe_name.lower().endswith(".exe"):
        raise DownloadError("el archivo no es un instalador")
    if not _host_ok(update.url):
        raise DownloadError("origen no permitido")
    path = os.path.join(dest_dir, safe_name)
    part = path + ".part"
    got = 0
    try:
        with opener(_request(update.url), timeout=timeout) as r, open(part, "wb") as f:
            final = r.geturl() if hasattr(r, "geturl") else update.url
            if not _host_ok(final):
                raise DownloadError("origen no permitido")
            while True:
                chunk = r.read(256 * 1024)
                if not chunk:
                    break
                got += len(chunk)
                if got > update.size:  # más grande de lo anunciado: no seguir
                    break
                f.write(chunk)
                if progress:
                    progress(got, update.size)
        if got != update.size or os.path.getsize(part) != update.size:
            raise DownloadError("tamaño distinto")
        if os.path.exists(path):
            os.remove(path)
        os.replace(part, path)
        return path
    except Exception as e:
        for p in (part, path):
            try:
                if os.path.exists(p):
                    os.remove(p)
            except OSError:
                pass
        if isinstance(e, DownloadError):
            raise
        raise DownloadError(str(e)) from e


def launch_installer(path):
    """Abre el instalador con su asistente normal (visible). Usa ShellExecute para que Windows pida permisos
    de administrador. Si el usuario dice «No» en ese aviso, lanza OSError y la app NO se cierra."""
    os.startfile(path)  # noqa: S606  (solo existe en Windows)
