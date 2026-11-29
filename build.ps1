# Compila dist\PC Master Clear <version>.exe y su instalador.
# La version sale de APP_VERSION en src\pcmc\util.py (nombre y propiedades del archivo).
Set-Location $PSScriptRoot
$v = python tools\sync_version.py
if ($LASTEXITCODE -ne 0) { exit 1 }
python -m PyInstaller --noconfirm --clean --onefile --windowed `
  --name "PC Master Clear $v" `
  --icon "src\assets\icon.ico" `
  --add-data "src\assets;assets" `
  --collect-data customtkinter `
  --hidden-import win32timezone `
  --version-file version_info.txt `
  --paths src `
  src\main.py
if ($LASTEXITCODE -ne 0) { exit 1 }
$iscc = @("$env:ProgramFiles\Inno Setup 7\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe") |
  Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { Write-Output "Inno Setup no esta instalado: se omite el instalador."; exit 0 }
& $iscc /Q "PC Master Clear.iss"
exit $LASTEXITCODE
