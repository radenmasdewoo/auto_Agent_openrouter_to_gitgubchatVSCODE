@echo off
REM Setup OpenRouter Auto-Fallback Manager
REM Run this after setting up OpenRouter API keys

echo ============================================================
echo OpenRouter Auto-Fallback Setup
echo ============================================================
echo.

setlocal enabledelayedexpansion

REM Check if running as admin
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ⚠️  Note: Preferably run as Administrator for Task Scheduler
    echo.
)

setlocal enabledelayedexpansion
set SCRIPT_PATH=%~dp0copilot_fallback_manager.py
set CONFIG_PATH=%~dp0openrouter_config.json
where python >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_PATH=python
) else (
    echo ERROR: Python tidak ditemukan di PATH.
    echo Silakan install Python 3.10+ dan jalankan script ini lagi.
    pause
    exit /b 1
)

REM Check if Python exists
if not exist "%PYTHON_PATH%" (
    echo ERROR: Python tidak ditemukan!
    echo.
    echo Update PYTHON_PATH di batch file ini atau tambahkan Python ke PATH
    pause
    exit /b 1
)

if not exist "%SCRIPT_PATH%" (
    echo ERROR: Script tidak ditemukan di: %SCRIPT_PATH%
    pause
    exit /b 1
)

echo ✓ Python: %PYTHON_PATH%
echo ✓ Script: %SCRIPT_PATH%
echo ✓ Config template: %CONFIG_PATH%
echo.

REM Step 1: Initialize
echo [STEP 1] Initializing OpenRouter fallback...
"%PYTHON_PATH%" "%SCRIPT_PATH%" --update

if %errorLevel% neq 0 (
    echo ERROR: Failed to initialize fallback
    pause
    exit /b 1
)

echo.
echo [STEP 2] Setup Instructions:
echo.
echo 1. Go to: https://openrouter.ai/keys
echo.
echo 2. Create/Copy 3 API keys (atau gunakan existing keys)
echo.
echo 3. Edit file: %CONFIG_PATH%
echo.
echo 4. Masukkan 3 API keys:
echo    - Account 1: sk-or-v1-xxxxx
echo    - Account 2: sk-or-v1-xxxxx
echo    - Account 3: sk-or-v1-xxxxx
echo.
echo 5. Change "status" dari "disabled" menjadi "enabled"
echo.
echo 6. Save file
echo.
echo 7. Restart VS Code
echo.
echo ============================================================
echo.

pause
