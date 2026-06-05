@echo off
REM Setup scheduled task to auto-start Copilot daemons when VS Code starts
REM This task runs at login and watches for Code.exe, then starts the daemons.

setlocal enabledelayedexpansion

set PS_SCRIPT=%~dp0vscode_autostart_daemons.ps1
set TASKNAME=VSCodeAutoStartDaemons

if not exist "%PS_SCRIPT%" (
    echo ERROR: PowerShell script not found: %PS_SCRIPT%
    echo Please make sure the file exists before running this setup.
    pause
    exit /b 1
)

echo Deleting existing task if present...
schtasks /delete /tn "%TASKNAME%" /f >nul 2>&1

echo Creating scheduled task: %TASKNAME%

echo Command: powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "%PS_SCRIPT%"

echo.
schtasks /create /tn "%TASKNAME%" /tr "powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File \"%PS_SCRIPT%\"" /sc ONLOGON /rl LIMITED /f

if %errorlevel% equ 0 (
    echo.
    echo Task created successfully.
    echo The watcher will start at login and auto-launch daemons when VS Code runs.
) else (
    echo.
    echo ERROR: Failed to create scheduled task.
    echo Please run this batch file as your user and ensure Task Scheduler is available.
)

pause
