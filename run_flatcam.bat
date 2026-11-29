@echo off
setlocal

set "ROOT=%~dp0"
set "PYTHON=%ROOT%.venvqt6\Scripts\python.exe"
set "ENTRY=%ROOT%FlatCAM.py"

if not exist "%PYTHON%" (
    echo Khong tim thay Python environment:
    echo %PYTHON%
    pause
    exit /b 1
)

if not exist "%ENTRY%" (
    echo Khong tim thay file chay:
    echo %ENTRY%
    pause
    exit /b 1
)

cd /d "%ROOT%"
"%PYTHON%" "%ENTRY%" %*
set "EXIT_CODE=%ERRORLEVEL%"

if not "%EXIT_CODE%"=="0" pause
exit /b %EXIT_CODE%
