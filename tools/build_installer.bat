@echo off
setlocal
cd /d "%~dp0\.."

echo =======================================================
echo FlatCAM Windows Installer Builder (PyQt6 / Modernized)
echo =======================================================

:: 1. Detect Python environment
set "PY=python"
if exist ".venvqt6\Scripts\python.exe" (
    set "PY=.venvqt6\Scripts\python.exe"
    echo [INFO] Using virtual environment: .venvqt6
) else if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
    echo [INFO] Using virtual environment: .venv
) else (
    echo [INFO] Using system Python
)

:: 2. Ensure PyInstaller is installed
"%PY%" -m PyInstaller --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [INFO] Installing PyInstaller into selected environment...
    "%PY%" -m pip install pyinstaller
)

echo.
echo [1/2] Freezing FlatCAM with PyInstaller (FlatCAM.spec)...
"%PY%" -m PyInstaller --noconfirm FlatCAM.spec
if %ERRORLEVEL% neq 0 (
    echo [ERROR] PyInstaller build failed!
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [CHECK] Testing native OR-Tools dependencies in the frozen executable...
start "" /wait "dist\FlatCAM\FlatCAM.exe" --check-native-dependencies
if errorlevel 1 (
    echo [ERROR] Frozen native dependency check failed. Installer will not be built.
    pause
    exit /b 1
)

echo [2/2] Checking for Inno Setup compiler...
set "ISCC="
where iscc >nul 2>&1
if %ERRORLEVEL% equ 0 (
    set "ISCC=iscc"
) else if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" (
    set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
) else if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
) else if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
)

if defined ISCC (
    echo [INFO] Compiling installer with Inno Setup...
    "%ISCC%" tools\installer.iss
    echo.
    echo =======================================================
    echo [SUCCESS] Installer generated in 'dist_installer\'!
    echo =======================================================
    goto :done
)

echo [NOTE] Inno Setup 6 is not installed on this computer.
echo [NOTE] The standalone executable folder was created successfully in:
echo        dist\FlatCAM\FlatCAM.exe
echo.
echo [TIP] To create the single-file setup installer:
echo       1. Install Inno Setup 6 from https://jrsoftware.org/isdl.php
echo       2. Or push to GitHub: git push origin main --tags --force
echo          GitHub Actions will automatically build the installer for you!

:done
echo.
pause
