@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================================
echo   PATHFINDER - Automated GitHub Release Helper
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

:: [1/4] Pre-flight syntax and JSON checks
echo [1/4] Running syntax and config checks...
"%PY_EXE%" -m py_compile relay_server.py pc_ctl.py
if errorlevel 1 (
    echo [ERROR] Python syntax check failed! Aborting release.
    pause
    exit /b 1
)
"%PY_EXE%" -c "import json; json.load(open('config.json', encoding='utf-8'))"
if errorlevel 1 (
    echo [ERROR] config.json is not valid JSON! Aborting release.
    pause
    exit /b 1
)
echo       OK: relay_server.py, pc_ctl.py, config.json are valid.
echo.

:: Read current APP_VERSION from relay_server.py
set "APP_VER="
for /f "usebackq delims=" %%V in (`"%PY_EXE%" -c "import re; m=re.search(r'APP_VERSION\s*=\s*\"([^\"]+)\"', open('relay_server.py', encoding='utf-8').read()); print(m.group(1) if m else '')"`) do set "APP_VER=%%V"

if not defined APP_VER set "APP_VER=2.0.3-beta"
set "DEFAULT_TAG=v%APP_VER%"

echo Current APP_VERSION in code: %APP_VER%
set "REL_TAG="
set /p "REL_TAG=Release tag to publish [Enter = %DEFAULT_TAG%]: "
if not defined REL_TAG set "REL_TAG=%DEFAULT_TAG%"

:: Ensure tag starts with v
if /i not "%REL_TAG:~0,1%"=="v" set "REL_TAG=v%REL_TAG%"

echo.
echo [2/4] Checking git status...
"%GIT_EXE%" status -s
echo.

set "HAS_CHANGES="
for /f "delims=" %%S in ('"%GIT_EXE%" status --porcelain') do set "HAS_CHANGES=1"

if defined HAS_CHANGES (
    set "DO_COMMIT="
    set /p "DO_COMMIT=Uncommitted changes detected. Commit all tracked changes now? [Y/n]: "
    if /i not "!DO_COMMIT!"=="n" (
        set "COMMIT_MSG="
        set /p "COMMIT_MSG=Commit message [Enter = Release %REL_TAG%]: "
        if not defined COMMIT_MSG set "COMMIT_MSG=Release %REL_TAG%"
        "%GIT_EXE%" add -u
        "%GIT_EXE%" commit -m "!COMMIT_MSG!"
        if errorlevel 1 (
            echo [WARN] Nothing committed or commit failed. Continuing...
        )
    )
)

echo.
echo [3/4] Pushing main branch to GitHub...
"%GIT_EXE%" push origin main
if errorlevel 1 (
    echo [ERROR] git push origin main failed!
    pause
    exit /b 1
)

echo.
echo [4/4] Creating and pushing tag %REL_TAG%...
"%GIT_EXE%" rev-parse -q --verify "refs/tags/%REL_TAG%" >nul 2>&1
if %errorlevel%==0 (
    echo [WARN] Tag %REL_TAG% already exists locally.
    set "FORCE_TAG="
    set /p "FORCE_TAG=Force-move tag %REL_TAG% to current HEAD and re-run release? [y/N]: "
    if /i "!FORCE_TAG!"=="y" (
        "%GIT_EXE%" tag -f "%REL_TAG%"
        "%GIT_EXE%" push -f origin "%REL_TAG%"
    ) else (
        echo Aborted by user.
        pause
        exit /b 0
    )
) else (
    "%GIT_EXE%" tag "%REL_TAG%"
    "%GIT_EXE%" push origin "%REL_TAG%"
)

if errorlevel 1 (
    echo [ERROR] Failed to push tag %REL_TAG%.
    pause
    exit /b 1
)

echo.
echo ========================================================
echo   DONE! Tag %REL_TAG% pushed to GitHub.
echo   GitHub Actions is now building the EXE + Source ZIPs.
echo.
echo   Actions : https://github.com/zloybik/Only-Vladivostok-Server-Faceit-V2/actions
echo   Releases: https://github.com/zloybik/Only-Vladivostok-Server-Faceit-V2/releases
echo ========================================================
echo.
set "OPEN_WEB="
set /p "OPEN_WEB=Open GitHub Actions page in browser? [Y/n]: "
if /i not "%OPEN_WEB%"=="n" (
    start "" "https://github.com/zloybik/Only-Vladivostok-Server-Faceit-V2/actions"
)
pause
