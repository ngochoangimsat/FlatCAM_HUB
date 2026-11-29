; Inno Setup 6 Script for FlatCAM 8.995 (x64)
; Generates FlatCAM_8.995_Setup_x64.exe

#define MyAppName "FlatCAM"
#define MyAppVersion "8.995"
#define MyAppPublisher "FlatCAM Community & Đào Ngọc Hoàng"
#define MyAppURL "https://github.com/marius-stanciu/FlatCAM"
#define MyAppExeName "FlatCAM.exe"

[Setup]
AppId={{5D9D25DF-8302-4A73-A3B0-8FE72007B2D1}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\FlatCAM
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=..\LICENSE
OutputDir=..\dist_installer
OutputBaseFilename=FlatCAM_{#MyAppVersion}_Setup_x64
SetupIconFile=..\assets\resources\flatcam_icon256.ico
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=auto
ChangesAssociations=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "associate_flatprj"; Description: "Associate .FlatPrj files (FlatCAM Project)"; GroupDescription: "File Associations:"; Flags: checkedonce
Name: "associate_flatscript"; Description: "Associate .FlatScript files (FlatCAM Tcl Script)"; GroupDescription: "File Associations:"; Flags: checkedonce

[Files]
Source: "..\dist\FlatCAM\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\assets\*"; DestDir: "{app}\assets"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\locale\*"; DestDir: "{app}\locale"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\preprocessors\*"; DestDir: "{app}\preprocessors"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\docs\USER_MANUAL.md"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "..\excams\*"; DestDir: "{app}\excams"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\config\*"; DestDir: "{app}\config"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; IconFilename: "{app}\assets\resources\flatcam_icon256.ico"
Name: "{group}\User Manual (Huong Dan Su Dung)"; Filename: "{app}\docs\USER_MANUAL.md"; WorkingDir: "{app}"
Name: "{group}\Example Projects (excams)"; Filename: "{app}\excams"; WorkingDir: "{app}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon; WorkingDir: "{app}"; IconFilename: "{app}\assets\resources\flatcam_icon256.ico"

[Registry]
; .FlatPrj association
Root: HKA; Subkey: "Software\Classes\.FlatPrj"; ValueType: string; ValueName: ""; ValueData: "FlatCAM.Project"; Flags: uninsdeletevalue; Tasks: associate_flatprj
Root: HKA; Subkey: "Software\Classes\FlatCAM.Project"; ValueType: string; ValueName: ""; ValueData: "FlatCAM Project File"; Flags: uninsdeletekey; Tasks: associate_flatprj
Root: HKA; Subkey: "Software\Classes\FlatCAM.Project\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\assets\resources\flatcam_icon256.ico,0"; Flags: uninsdeletekey; Tasks: associate_flatprj
Root: HKA; Subkey: "Software\Classes\FlatCAM.Project\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" --shell-script=""%1"""; Flags: uninsdeletekey; Tasks: associate_flatprj

; .FlatScript association
Root: HKA; Subkey: "Software\Classes\.FlatScript"; ValueType: string; ValueName: ""; ValueData: "FlatCAM.Script"; Flags: uninsdeletevalue; Tasks: associate_flatscript
Root: HKA; Subkey: "Software\Classes\FlatCAM.Script"; ValueType: string; ValueName: ""; ValueData: "FlatCAM Tcl Script File"; Flags: uninsdeletekey; Tasks: associate_flatscript
Root: HKA; Subkey: "Software\Classes\FlatCAM.Script\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\assets\resources\flatcam_icon256.ico,0"; Flags: uninsdeletekey; Tasks: associate_flatscript
Root: HKA; Subkey: "Software\Classes\FlatCAM.Script\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" --shell-script=""%1"""; Flags: uninsdeletekey; Tasks: associate_flatscript

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent
