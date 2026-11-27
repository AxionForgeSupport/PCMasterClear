"""APPS DE WINDOWS (Microsoft Store / UWP): listar y desinstalar SOLO para el usuario actual.

- Se leen con PowerShell (PackageManager de Windows, equivalente a Get-AppxPackage del usuario actual).
- Nunca se listan las apps críticas del sistema ni las librerías que usan otras apps.
- Se desinstalan con Remove-AppxPackage SIN -AllUsers: se pueden volver a instalar desde la Tienda.
- No se toca el registro de Windows.
"""
import json
import os
import re
from dataclasses import dataclass

from .util import powershell

_LIST_PS = r"""
$null = [Windows.Management.Deployment.PackageManager,Windows.Management.Deployment,ContentType=WindowsRuntime]
$pm = New-Object Windows.Management.Deployment.PackageManager
$out = foreach ($p in $pm.FindPackagesForUser('')) {
  if ($p.IsFramework -or $p.IsResourcePackage) { continue }
  $loc = ''; try { $loc = [string]$p.InstalledLocation.Path } catch {}
  $dn = ''; try { $dn = [string]$p.DisplayName } catch {}
  $pub = ''; try { $pub = [string]$p.PublisherDisplayName } catch {}
  $v = $p.Id.Version
  [pscustomobject]@{ Name=[string]$p.Id.Name; FullName=[string]$p.Id.FullName; Family=[string]$p.Id.FamilyName;
    Display=$dn; Publisher=$pub; Version=('{0}.{1}.{2}.{3}' -f $v.Major,$v.Minor,$v.Build,$v.Revision);
    Sig=[string]$p.SignatureKind; Location=$loc }
}
@($out) | ConvertTo-Json -Compress
"""

# Apps críticas del sistema: NUNCA se muestran ni se pueden desinstalar
CRITICAL_EXACT = {
    "microsoft.windows.shellexperiencehost",   # barra de tareas y menú Inicio
    "microsoft.windows.startmenuexperiencehost",  # menú Inicio
    "microsoft.windowsstore",                  # Microsoft Store (sin ella no se reinstala nada)
    "microsoft.storepurchaseapp",              # compras de la Store
    "microsoft.windows.sechealthui",           # Seguridad de Windows
    "microsoft.sechealthui",                   # Seguridad de Windows (nombre real en Windows 11)
    "microsoft.windows.apprep.chxapp",         # SmartScreen
    "microsoft.desktopappinstaller",           # Instalador de aplicaciones / winget
    "microsoft.winappruntime.ddlm",
    "microsoft.startexperiencesapp",           # parte del menú Inicio de Windows 11
    "microsoft.winget.source",                 # fuente de winget
}
# Se muestran, pero con la marca «Sistema» y confirmación extra
SYSTEM_MARK = {"microsoft.gamingservices", "microsoft.xboxidentityprovider", "microsoft.xbox.tcui",
               "microsoft.applicationcompatibilityenhancements", "microsoft.xboxgamecallableui"}
CRITICAL_PREFIX = (
    "microsoft.ui.xaml", "microsoft.vclibs", "microsoft.net.", "microsoft.windowsappruntime",
    "microsoftcorporationii.winappruntime", "microsoft.services.store.engagement", "microsoft.directxruntime",
    "microsoft.advertising.xaml", "microsoft.widgetsplatformruntime", "microsoftwindows.client.",
    "microsoftwindows.undockeddevkit", "windows.", "microsoft.aad.", "microsoft.windows.cloudexperiencehost",
    "microsoft.windows.contentdeliverymanager", "microsoft.accountscontrol", "microsoft.lockapp",
    "microsoft.ecapp", "microsoft.creddialoghost", "microsoft.bioenrollment",
)
_RUNTIME_WORDS = ("runtime", "framework", "vclibs", "ui.xaml")


@dataclass
class WinApp:
    name: str          # nombre del paquete (Microsoft.BingWeather)
    full_name: str     # nombre completo para Remove-AppxPackage
    family: str
    display: str
    publisher: str
    version: str
    signature: str
    location: str
    system: bool = False
    size: int = 0


def is_critical(name: str, signature: str = "") -> bool:
    n = (name or "").lower()
    if signature == "System":
        return True  # componentes del sistema que Windows marca como no desinstalables
    if n in CRITICAL_EXACT or n.startswith(CRITICAL_PREFIX):
        return True
    if n.startswith("microsoft.windows.") and signature != "Store" and signature != "Developer":
        return True
    return any(w in n for w in _RUNTIME_WORDS)


def looks_system(app: "WinApp") -> bool:
    """Editor Microsoft y nombre con «Windows» o «System» → se marca como «Sistema» (confirmación extra)."""
    pub = (app.publisher or "").lower()
    text = f"{app.name} {app.display}".lower()
    return (app.name or "").lower() in SYSTEM_MARK or         ("microsoft" in pub and ("windows" in text or "system" in text))


def list_apps():
    code, out = powershell(_LIST_PS, timeout=180)
    i = min([x for x in (out.find("["), out.find("{")) if x >= 0], default=-1)
    if i < 0:
        return []
    try:
        data = json.loads(out[i:])
    except ValueError:
        return []
    if isinstance(data, dict):
        data = [data]
    apps = []
    for d in data:
        name = d.get("Name") or ""
        sig = d.get("Sig") or ""
        if not name or is_critical(name, sig):
            continue
        disp = (d.get("Display") or "").strip()
        if not disp or disp.startswith("ms-resource:"):
            disp = name
        a = WinApp(name, d.get("FullName") or "", d.get("Family") or "", disp, (d.get("Publisher") or "").strip(),
                   d.get("Version") or "", sig, d.get("Location") or "")
        a.system = looks_system(a)
        apps.append(a)
    apps.sort(key=lambda a: a.display.lower())
    return apps


def folder_size(path):
    total = 0
    if not path or not os.path.isdir(path):
        return 0
    for dp, dn, fn in os.walk(path):
        for f in fn:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return total


_SAFE_FULLNAME = re.compile(r"^[A-Za-z0-9._~\-]+$")


def uninstall(app: WinApp):
    """Desinstala SOLO para el usuario actual (sin -AllUsers). Devuelve (ok, detalle)."""
    if is_critical(app.name, app.signature):
        return False, "app del sistema protegida"
    if not _SAFE_FULLNAME.match(app.full_name or ""):
        return False, "nombre de paquete no válido"
    code, out = powershell(f"Remove-AppxPackage -Package '{app.full_name}' -ErrorAction Stop", timeout=900)
    still = is_installed(app.full_name)
    return (not still), ("" if not still else out[-400:])


def is_installed(full_name: str) -> bool:
    if not _SAFE_FULLNAME.match(full_name or ""):
        return False
    code, out = powershell(
        f"if (Get-AppxPackage | Where-Object {{ $_.PackageFullName -eq '{full_name}' }}) {{ 'SI' }} else {{ 'NO' }}",
        timeout=120)
    return out.strip().endswith("SI")


def data_folder(app: WinApp):
    """Carpeta de datos de la app en %LOCALAPPDATA%\\Packages\\<familia> (si quedó tras desinstalar)."""
    if not app.family or not _SAFE_FULLNAME.match(app.family):
        return None
    p = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Packages", app.family)
    return p if os.path.isdir(p) else None
