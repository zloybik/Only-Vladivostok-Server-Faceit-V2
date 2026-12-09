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
sc stop WinDivert >nul 2>&1
sc stop WinDivert1.4 >nul 2>&1

:: Use a fresh dist folder name if dist\PathfinderRelay is locked by Windows/WinDivert
set "DIST_ROOT=dist"
if exist "dist\PathfinderRelay" (
    rmdir /s /q "dist\PathfinderRelay" >nul 2>&1
)
if exist "dist\PathfinderRelay" (
    echo NOTE: dist\PathfinderRelay is locked by WinDivert; building into dist_fresh instead.
    set "DIST_ROOT=dist_fresh"
    if exist "dist_fresh\PathfinderRelay" rmdir /s /q "dist_fresh\PathfinderRelay" >nul 2>&1
)
if exist "build" rmdir /s /q "build" >nul 2>&1

python -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onedir ^
    --noupx ^
    --uac-admin ^
    --distpath "%DIST_ROOT%" ^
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

set "OUT_DIR=%DIST_ROOT%\PathfinderRelay"

echo [3/4] Copying runtime assets (config.json, ui.html, pathfinder-upper.png)...
copy /y "config.json" "%OUT_DIR%\config.json" >nul
copy /y "ui.html" "%OUT_DIR%\ui.html" >nul
if exist "pathfinder-upper.png" copy /y "pathfinder-upper.png" "%OUT_DIR%\pathfinder-upper.png" >nul
if exist "GeoLite2-City.mmdb" (
    echo Copying GeoLite2-City.mmdb...
    copy /y "GeoLite2-City.mmdb" "%OUT_DIR%\GeoLite2-City.mmdb" >nul
) else (
    echo NOTE: GeoLite2-City.mmdb not found locally; app will auto-download it on first run.
)

echo [4/4] Creating release zip archives (v2.0.2-beta)...
if not exist "dist" mkdir "dist"
if exist "dist\PathfinderRelay-v2.0.2-beta-exe.zip" del /f /q "dist\PathfinderRelay-v2.0.2-beta-exe.zip"
if exist "dist\PathfinderRelay-v2.0.2-beta-source.zip" del /f /q "dist\PathfinderRelay-v2.0.2-beta-source.zip"
powershell -NoProfile -Command "Compress-Archive -Path '%OUT_DIR%\*' -DestinationPath 'dist\PathfinderRelay-v2.0.2-beta-exe.zip' -Force"
powershell -NoProfile -Command "Compress-Archive -Path @('relay_server.py','pc_ctl.py','config.json','ui.html','pathfinder-upper.png','pathfinder.ico','start.bat','README.md','LICENSE') -DestinationPath 'dist\PathfinderRelay-v2.0.2-beta-source.zip' -Force"

echo.
echo DONE! Built executable : %OUT_DIR%\PathfinderRelay.exe
echo EXE release archive    : dist\PathfinderRelay-v2.0.2-beta-exe.zip
echo Source release archive : dist\PathfinderRelay-v2.0.2-beta-source.zip
pause
