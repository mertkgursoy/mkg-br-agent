@echo off
REM ─────────────────────────────────────────────────────────────────────────
REM BR Agent — double-click launcher for Windows.
REM Creates a private virtual environment on first run, installs the few
REM dependencies, starts the panel and opens it in your browser.
REM Nothing is installed system-wide; everything lives in .\venv
REM ─────────────────────────────────────────────────────────────────────────
setlocal
cd /d "%~dp0"

set "PORT=%~1"
if "%PORT%"=="" set "PORT=8765"

echo.
echo   BR Agent - starting up
echo   ----------------------

REM 0 - "already running?" is decided by app.py itself: it opens the panel only if the program
REM     on the port proves it holds this install's access key (a bare HTTP 200 could be anyone's).

REM 0b - the folder should live inside your user profile: BR Agent restricts it to your account on
REM      first start, but a folder elsewhere (C:\, a shared drive) may already be readable by others.
REM      (no parenthesised block here: a profile path such as "C:\Users\Ann (Work)" would end it early)
set "HERE=%~dp0"
call set "REST=%%HERE:%USERPROFILE%=%%"
if /I not "%REST%"=="%HERE%" goto :in_profile
echo   ! This folder is outside your user profile.
echo     Other accounts on this PC may be able to read it. Moving it under your profile is safer.
echo.
:in_profile

REM 1 - find Python
where python >nul 2>&1
if errorlevel 1 (
  echo   x Python 3.9+ was not found.
  echo     Install it from https://www.python.org/downloads/ ^(tick "Add python.exe to PATH"^) and run this again.
  echo.
  pause
  exit /b 1
)

REM 2 - virtual environment + dependencies (first run only)
if not exist "venv" (
  echo   - first run: creating a private environment...
  python -m venv venv
  venv\Scripts\python.exe -m pip install --upgrade pip --quiet
  echo   - installing dependencies...
  venv\Scripts\python.exe -m pip install -r requirements.txt --quiet
  if errorlevel 1 (
    rmdir /s /q venv
    echo   x installing the dependencies failed - check the internet connection and run this again.
    echo.
    pause
    exit /b 1
  )
  echo   ok ready
)

REM 3 - a "BR Agent" shortcut on the desktop, once (delete it and it stays deleted)
if not exist ".desktop-shortcut" (
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'BR Agent.lnk')); $s.TargetPath=(Join-Path (Get-Location) 'START.bat'); $s.WorkingDirectory=(Get-Location).Path; $s.Description='Start BR Agent'; $s.Save()" >nul 2>&1
  if errorlevel 1 (echo   ! could not create the desktop shortcut - use START.bat instead) else (echo   ok desktop shortcut created: "BR Agent")
  type nul > ".desktop-shortcut"
)

REM 4 - warn (do not block) if the Claude Code CLI is missing
where claude >nul 2>&1
if errorlevel 1 echo   ! Claude Code CLI not found yet - the Setup window will walk you through it.

echo   - opening http://127.0.0.1:%PORT%
echo.
venv\Scripts\python.exe app.py %PORT%
pause
