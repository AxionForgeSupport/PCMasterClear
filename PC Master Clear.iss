; PC Master Clear - Script de instalador para Inno Setup
; El .exe compilado lleva la version en el nombre; instalado se llama siempre igual, para que los
; accesos directos y la tarea programada sigan sirviendo al actualizar.
; Guardar como: PC Master Clear.iss  (en la carpeta PC Master Clear)
; Luego: Build > Compile  (o Ctrl+F9)  -> genera dist\installer\PC Master Clear Setup <version>.exe

#define MyAppName "PC Master Clear"
#define MyAppVersion "1.0.30"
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

[Code]
// v1.0.28: AVISO (no bloqueo) al instalar una version anterior a la que ya esta instalada.
// Si una version nueva sale con un fallo hay que poder volver a la anterior: por eso solo se pregunta,
// y la decision final es del usuario. Sin version instalada, o con una igual o mas vieja, no se dice nada.
// Los acentos van como codigos (#243 = o con tilde, #225 = a con tilde, #191 = signo de pregunta de apertura)
// para que se vean bien aunque el archivo se lea como ANSI o como UTF-8.

const
  // Clave que Inno Setup crea al instalar: {AppId}_is1 (el AppId de [Setup], sin la llave doble)
  UninstKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{51AE9A5D-6D8C-4DB8-8D0A-B5A3FAB1B14F}_is1';

// Saca el primer numero de S ("1.0.27" -> 1, y S queda "0.27"). Lo que no es numero cuenta como 0.
function NextVersionPart(var S: String): Integer;
var
  P: Integer;
begin
  P := Pos('.', S);
  if P = 0 then
  begin
    Result := StrToIntDef(Trim(S), 0);
    S := '';
  end
  else
  begin
    Result := StrToIntDef(Trim(Copy(S, 1, P - 1)), 0);
    S := Copy(S, P + 1, Length(S));
  end;
end;

// Compara por numeros, parte por parte (1.0.10 es mayor que 1.0.9; 1.0 es igual a 1.0.0).
// Devuelve 1 si A es mas nueva que B, -1 si es mas vieja y 0 si son iguales.
function CompareVersions(A, B: String): Integer;
var
  I, X, Y: Integer;
begin
  Result := 0;
  for I := 1 to 4 do
  begin
    X := NextVersionPart(A);
    Y := NextVersionPart(B);
    if X > Y then
    begin
      Result := 1;
      Exit;
    end;
    if X < Y then
    begin
      Result := -1;
      Exit;
    end;
  end;
end;

// Version instalada (DisplayVersion del registro de desinstalacion), o '' si no hay ninguna.
function InstalledVersion(): String;
begin
  Result := '';
  if RegQueryStringValue(HKLM, UninstKey, 'DisplayVersion', Result) then
    Exit;
  if IsWin64 then
    if RegQueryStringValue(HKLM64, UninstKey, 'DisplayVersion', Result) then
      Exit;
  if RegQueryStringValue(HKCU, UninstKey, 'DisplayVersion', Result) then
    Exit;
  Result := '';
end;

function DowngradeMessage(Installed, NewVer: String): String;
begin
  if ActiveLanguage() = 'english' then
    Result := 'You have version ' + Installed + ' installed, which is newer than version ' + NewVer +
      ' that you are about to install. Are you sure you want to install an older version?'
  else
    Result := 'Tienes instalada la versi'#243'n ' + Installed + ', que es m'#225's reciente que la versi'#243'n ' +
      NewVer + ' que vas a instalar. '#191'Seguro que quieres instalar una versi'#243'n anterior?';
end;

function InitializeSetup(): Boolean;
var
  Installed: String;
begin
  Result := True;
  Installed := Trim(InstalledVersion());
  if (Installed <> '') and (CompareVersions(Installed, '{#MyAppVersion}') > 0) then
    // Solo una confirmacion: "Si" instala igual, "No" cancela. En una instalacion silenciosa con
    // /SUPPRESSMSGBOXES se toma "Si" (no se bloquea nunca).
    Result := SuppressibleMsgBox(DowngradeMessage(Installed, '{#MyAppVersion}'), mbConfirmation,
      MB_YESNO, IDYES) = IDYES;
end;
