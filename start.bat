@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

:: Request Administrator privileges safely (handles spaces and Unicode paths via env var)
net session >nul 2>&1
if %errorlevel% neq 0 (
    set "_SELF=%~f0"
    powershell -NoProfile -Command "Start-Process -FilePath $env:_SELF -Verb RunAs"
    exit /b 0
)

cd /d "%~dp0"

:: Locate a real Python 3 executable (avoids Microsoft Store stub and UAC PATH issues)
set "PY_CMD="
python -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>&1
if not errorlevel 1 set "PY_CMD=python"

if not defined PY_CMD (
    py -3 -c "import sys; assert sys.version_info >= (3, 9)" >nul 2>&1
    if not errorlevel 1 set "PY_CMD=py -3"
)

if not defined PY_CMD (
    for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
        if exist "%%~D\python.exe" set "PY_CMD=%%~D\python.exe"
    )
)

if not defined PY_CMD (
    echo ERROR: Python 3.9+ was not found.
    echo Download Python from https://www.python.org/downloads/ and check "Add Python to PATH".
    pause
    exit /b 1
)

echo Using Python: %PY_CMD%

%PY_CMD% -c "import pydivert, geoip2, requests" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages (pydivert, geoip2, requests)...
    %PY_CMD% -m pip install pydivert geoip2 requests
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo Starting PATHFINDER WinDivert Relay + Web UI...
%PY_CMD% relay_server.py -c config.json --open-ui
echo.
pause
