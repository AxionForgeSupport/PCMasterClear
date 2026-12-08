# Compila la carpeta dist\PC Master Clear <version>\ (el .exe y _internal), su instalador y el .sha256.
# v1.0.31: --onedir en vez de --onefile. Con --onefile el programa se descomprimia entero en %TEMP%\_MEIxxxx
# cada vez que se abria, y a veces fallaba al cargar python314.dll desde ahi. Como carpeta no descomprime nada.
# La version sale de APP_VERSION en src\pcmc\util.py (nombre y propiedades del archivo).
Set-Location $PSScriptRoot
$v = python tools\sync_version.py
if ($LASTEXITCODE -ne 0) { exit 1 }
python -m PyInstaller --noconfirm --clean --onedir --windowed `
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
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
# Archivo .sha256 para la release (lo verifica el actualizador desde la v1.0.29).
# GitHub cambia los espacios del nombre por puntos: el .sha256 lleva el nombre con puntos.
$inst = Join-Path $PSScriptRoot "dist\installer\$v\PC Master Clear Setup $v.exe"
$dotted = "PC.Master.Clear.Setup.$v.exe"
$h = (Get-FileHash $inst -Algorithm SHA256).Hash.ToLower()
[IO.File]::WriteAllText((Join-Path $PSScriptRoot "dist\installer\$v\$dotted.sha256"), "$h  $dotted`n")
Write-Output "SHA-256: $h  ($dotted.sha256)"
exit 0
