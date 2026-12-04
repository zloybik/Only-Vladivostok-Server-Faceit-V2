@echo off
setlocal

:: Request Administrator privileges automatically (required for WinDivert)
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Requesting Administrator privileges...
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b 0
)

cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python 3 is not installed or not in PATH.
    echo Download Python from https://www.python.org/downloads/ and check "Add Python to PATH".
    pause
    exit /b 1
)

python -c "import pydivert, geoip2, requests" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages (pydivert, geoip2, requests)...
    pip install pydivert geoip2 requests
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo Starting PATHFINDER WinDivert Relay + Web UI...
python relay_server.py -c config.json --open-ui
pause
