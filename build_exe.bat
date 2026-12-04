@echo off
setlocal
cd /d "%~dp0"

echo [1/4] Checking Python and PyInstaller...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    pause
    exit /b 1
)

python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo ERROR: Failed to install PyInstaller.
        pause
        exit /b 1
    )
)

echo [2/4] Building PathfinderRelay.exe (--onedir --noupx --uac-admin)...
if exist "dist\PathfinderRelay" rmdir /s /q "dist\PathfinderRelay"
if exist "build" rmdir /s /q "build"

python -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onedir ^
    --noupx ^
    --uac-admin ^
    --icon "pathfinder.ico" ^
    --name PathfinderRelay ^
    --collect-all pydivert ^
    --collect-all geoip2 ^
    --collect-all maxminddb ^
    relay_server.py

if errorlevel 1 (
    echo ERROR: PyInstaller build failed.
    pause
    exit /b 1
)

echo [3/4] Copying runtime assets (config.json, ui.html, pathfinder-upper.png)...
copy /y "config.json" "dist\PathfinderRelay\config.json" >nul
copy /y "ui.html" "dist\PathfinderRelay\ui.html" >nul
if exist "pathfinder-upper.png" copy /y "pathfinder-upper.png" "dist\PathfinderRelay\pathfinder-upper.png" >nul
if exist "GeoLite2-City.mmdb" (
    echo Copying GeoLite2-City.mmdb...
    copy /y "GeoLite2-City.mmdb" "dist\PathfinderRelay\GeoLite2-City.mmdb" >nul
) else (
    echo NOTE: GeoLite2-City.mmdb not found locally; app will auto-download it on first run.
)

echo [4/4] Creating dist\PathfinderRelay.zip...
if exist "dist\PathfinderRelay.zip" del /f /q "dist\PathfinderRelay.zip"
powershell -NoProfile -Command "Compress-Archive -Path 'dist\PathfinderRelay\*' -DestinationPath 'dist\PathfinderRelay.zip' -Force"

echo.
echo DONE! Built folder: dist\PathfinderRelay\PathfinderRelay.exe
echo Ready-to-share zip: dist\PathfinderRelay.zip
pause
