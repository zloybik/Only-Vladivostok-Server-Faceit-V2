@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================================
echo   PATHFINDER - Local Release Builder & Publisher
echo ========================================================
echo.

:: Locate Git
set "GIT_EXE="
where git >nul 2>&1
if %errorlevel%==0 set "GIT_EXE=git"
if not defined GIT_EXE if exist "C:\Program Files\Git\cmd\git.exe" set "GIT_EXE=C:\Program Files\Git\cmd\git.exe"
if not defined GIT_EXE (
    echo [ERROR] Git was not found. Install Git for Windows first.
    pause
    exit /b 1
)

:: Locate Python
set "PY_EXE="
where python >nul 2>&1
if %errorlevel%==0 set "PY_EXE=python"
if not defined PY_EXE (
    for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
        if exist "%%D\python.exe" set "PY_EXE=%%D\python.exe"
    )
)
if not defined PY_EXE (
    echo [ERROR] Python 3 was not found.
    pause
    exit /b 1
)

:: [1/5] Syntax and JSON checks
echo [1/5] Running syntax and config checks...
"%PY_EXE%" -m py_compile relay_server.py pc_ctl.py
if errorlevel 1 (
    echo [ERROR] Python syntax check failed!
    pause
    exit /b 1
)
"%PY_EXE%" -m json.tool config.json >nul
if errorlevel 1 (
    echo [ERROR] config.json is not valid JSON!
    pause
    exit /b 1
)

:: Read current APP_VERSION from relay_server.py
set "APP_VER="
for /f "tokens=2 delims==" %%V in ('findstr /b "APP_VERSION" relay_server.py') do set "APP_VER=%%V"
if defined APP_VER (
    set "APP_VER=!APP_VER: =!"
    set "APP_VER=!APP_VER:"=!"
)
if not defined APP_VER set "APP_VER=2.0.3-beta"
set "DEFAULT_TAG=v!APP_VER!"

echo Current APP_VERSION: !APP_VER!
set "REL_TAG="
set /p "REL_TAG=Release tag [Enter = !DEFAULT_TAG!]: "
if not defined REL_TAG set "REL_TAG=!DEFAULT_TAG!"
if /i not "!REL_TAG:~0,1!"=="v" set "REL_TAG=v!REL_TAG!"

echo.
echo [2/5] Building PathfinderRelay.exe locally...
set "BUILD_DIST=release_build\dist_!REL_TAG!"
set "BUILD_WORK=release_build\work_!REL_TAG!"
if exist "!BUILD_DIST!" rmdir /s /q "!BUILD_DIST!" >nul 2>&1
if exist "!BUILD_WORK!" rmdir /s /q "!BUILD_WORK!" >nul 2>&1

"%PY_EXE%" -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onedir ^
    --noupx ^
    --uac-admin ^
    --icon "pathfinder.ico" ^
    --name PathfinderRelay ^
    --distpath "!BUILD_DIST!" ^
    --workpath "!BUILD_WORK!" ^
    --collect-all pydivert ^
    --collect-all geoip2 ^
    --collect-all maxminddb ^
    relay_server.py

if errorlevel 1 (
    echo [ERROR] PyInstaller build failed!
    pause
    exit /b 1
)

echo.
echo [3/5] Packaging EXE + Source ZIP archives (sanitizing personal webhooks)...
set "OUT_APP=!BUILD_DIST!\PathfinderRelay"
set "CLEAN_CFG=release_build\config_clean.json"
"%GIT_EXE%" show HEAD:config.json > "!CLEAN_CFG!"
"%PY_EXE%" -c "import json; d=json.load(open(r'!CLEAN_CFG!','r',encoding='utf-8-sig')); w=d.setdefault('webhook',{}); w['enabled']=False; w['discord_url']=''; w['telegram_token']=''; w['telegram_chat_id']=''; open(r'!CLEAN_CFG!','w',encoding='utf-8').write(json.dumps(d,indent=2,ensure_ascii=False)+'\n')"
copy /y "!CLEAN_CFG!" "!OUT_APP!\config.json" >nul
copy /y "ui.html" "!OUT_APP!\ui.html" >nul
copy /y "pathfinder-upper.png" "!OUT_APP!\pathfinder-upper.png" >nul
if exist "GeoLite2-City.mmdb" copy /y "GeoLite2-City.mmdb" "!OUT_APP!\GeoLite2-City.mmdb" >nul
if exist "assets" xcopy /e /i /y "assets" "!OUT_APP!\assets" >nul

if not exist "release_out" mkdir "release_out"
set "EXE_ZIP=release_out\PathfinderRelay-!REL_TAG!-exe.zip"
set "SRC_ZIP=release_out\PathfinderRelay-!REL_TAG!-source.zip"

powershell -NoProfile -Command "Compress-Archive -Path '!OUT_APP!\*' -DestinationPath '!EXE_ZIP!' -Force"
set "SRC_STAGE=release_build\src_!REL_TAG!"
if exist "!SRC_STAGE!" rmdir /s /q "!SRC_STAGE!" >nul 2>&1
mkdir "!SRC_STAGE!" >nul
for %%F in (relay_server.py pc_ctl.py ui.html pathfinder-upper.png pathfinder.ico start.bat run_no_exe.ps1 README.md RELEASE_NOTES.md LICENSE) do (
    if exist "%%F" copy /y "%%F" "!SRC_STAGE!\%%F" >nul
)
if exist "assets" xcopy /e /i /y "assets" "!SRC_STAGE!\assets" >nul
copy /y "!CLEAN_CFG!" "!SRC_STAGE!\config.json" >nul
powershell -NoProfile -Command "Compress-Archive -Path '!SRC_STAGE!\*' -DestinationPath '!SRC_ZIP!' -Force"

if not exist "!EXE_ZIP!" (
    echo [ERROR] Failed to create !EXE_ZIP!
    pause
    exit /b 1
)
echo       Created: !EXE_ZIP!
echo       Created: !SRC_ZIP!

echo.
echo [4/5] Pushing main branch and tag !REL_TAG!...
"%GIT_EXE%" push origin main
"%GIT_EXE%" tag -f "!REL_TAG!"
"%GIT_EXE%" push -f origin "!REL_TAG!"

echo.
echo [5/5] Copying RELEASE_NOTES.md to clipboard and opening Release page...
if exist "RELEASE_NOTES.md" (
    powershell -NoProfile -Command "Get-Content -Raw -Encoding UTF8 'RELEASE_NOTES.md' | Set-Clipboard"
    echo       RELEASE_NOTES.md copied to clipboard! Just press Ctrl+V on GitHub.
)

start "" explorer "%CD%\release_out"
start "" "https://github.com/zloybik/Only-Vladivostok-Server-Faceit-V2/releases/new?tag=!REL_TAG!&title=!REL_TAG!"

echo.
echo ========================================================
echo   READY!
echo   1. Press Ctrl+V in the GitHub release description box.
echo   2. Drag both ZIP files from the opened folder.
echo   3. Click "Publish release".
echo ========================================================
pause
