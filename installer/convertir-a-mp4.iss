; Inno Setup 6 para Convertidor de video a MP4.
;
; Compilación (desde la raíz del proyecto):
;   ISCC.exe installer\convertir-a-mp4.iss
; Salida:
;   installer\Output\convertidor-de-video-a-mp4-Setup.exe
;
; Recuerda: el instalador se publica como asset de la Release, no en Git.

; ---------------------------------------------------------------------------
; Datos de la aplicación (deben coincidir con código, README y .spec)
; ---------------------------------------------------------------------------
#define MyAppName "Convertidor de video a MP4"
#define MyAppVersion "1.1.0"
#define MyAppPublisher "Simón Diaz"
#define MyAppExeName "convertidor-de-video-a-mp4.exe"

#define MyAppId "{{1F88C8EB-07D9-4C47-A28E-1528B40381E4}}"

[Setup]
AppId={#MyAppId}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} Setup
VersionInfoProductName={#MyAppName}
VersionInfoVersion={#MyAppVersion}.0

; Instalación por usuario, sin administrador ni UAC.
; {autopf} se traduce a {localappdata}\Programs.
PrivilegesRequired=lowest
DefaultDirName={autopf}\Convertidor de video a MP4
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
AllowNoIcons=yes

; El ejecutable empaquetado es de 64 bits.
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

; Salida y apariencia
OutputDir=Output
OutputBaseFilename=convertidor-de-video-a-mp4-Setup
SetupIconFile=..\assets\icon.ico
LicenseFile=..\LICENSE
WizardStyle=modern
Uninstallable=yes
UninstallDisplayName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}

; Compresión
Compression=lzma2
SolidCompression=yes

; Actualizaciones: cierra la app abierta y la reabre al terminar.
CloseApplications=yes
RestartApplications=yes

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
; Copia toda la salida de PyInstaller (--onedir), incluidas _internal, recursos,
; binarios de FFmpeg y avisos legales.
Source: "..\dist\convertidor-de-video-a-mp4\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

; El desinstalador solo elimina los archivos instalados en {app}. No borra
; datos del usuario ni archivos convertidos.
