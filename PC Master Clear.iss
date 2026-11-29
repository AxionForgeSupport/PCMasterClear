; PC Master Clear - Script de instalador para Inno Setup
; El .exe compilado lleva la version en el nombre; instalado se llama siempre igual, para que los
; accesos directos y la tarea programada sigan sirviendo al actualizar.
; Guardar como: PC Master Clear.iss  (en la carpeta PC Master Clear)
; Luego: Build > Compile  (o Ctrl+F9)  -> genera dist\installer\PC Master Clear Setup <version>.exe

#define MyAppName "PC Master Clear"
#define MyAppVersion "1.0.22"
#define MyAppPublisher "AxionForge"
#define MyAppExeName "PC Master Clear.exe"

[Setup]
AppId={{51AE9A5D-6D8C-4DB8-8D0A-B5A3FAB1B14F}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
OutputDir=dist\installer
OutputBaseFilename=PC Master Clear Setup {#MyAppVersion}
SetupIconFile=src\assets\icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
VersionInfoVersion={#MyAppVersion}.0
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\{#MyAppName} {#MyAppVersion}.exe"; DestDir: "{app}"; DestName: "{#MyAppExeName}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent