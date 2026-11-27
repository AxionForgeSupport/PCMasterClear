# Compila PC Master Clear en un solo .exe (dist\PC Master Clear.exe)
Set-Location $PSScriptRoot
python tools\make_icon.py src\assets
python -m PyInstaller --noconfirm --clean --onefile --windowed `
  --name "PC Master Clear" `
  --icon "src\assets\icon.ico" `
  --add-data "src\assets;assets" `
  --collect-data customtkinter `
  --hidden-import win32timezone `
  --version-file version_info.txt `
  --paths src `
  src\main.py
