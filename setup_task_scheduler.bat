@echo off
REM Script untuk setup Windows Task Scheduler
REM Jalankan sebagai Administrator!

setlocal enabledelayedexpansion

echo ============================================================
echo Copilot Model Auto-Refresh - Task Scheduler Setup
echo ============================================================
echo.

REM Check if running as admin
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: Script harus dijalankan sebagai Administrator!
    echo.
    echo Cara:
    echo 1. Klik kanan file ini
    echo 2. Pilih "Run as Administrator"
    echo.
    pause
    exit /b 1
)

echo ✓ Running as Administrator

REM Path ke Python dan script
setlocal enabledelayedexpansion
set SCRIPT_PATH=%~dp0copilot_model_auto_refresh.py
where python >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_PATH=python
) else (
    echo ERROR: Python tidak ditemukan di PATH.
    echo Silakan install Python 3.10+ dan tambahkan ke PATH.
    pause
    exit /b 1
)

REM Check if Python exists
if not exist "%PYTHON_PATH%" (
    echo ERROR: Python tidak ditemukan.
    echo.
    echo Silakan update PYTHON_PATH di script ini atau tambahkan Python ke PATH
    pause
    exit /b 1
)

if not exist "%SCRIPT_PATH%" (
    echo ERROR: Script tidak ditemukan di: %SCRIPT_PATH%
    pause
    exit /b 1
)

echo ✓ Python ditemukan: %PYTHON_PATH%
echo ✓ Script ditemukan: %SCRIPT_PATH%
echo.

REM Delete existing task if any
echo Menghapus task lama (jika ada)...
taskkill /FI "TASKNAME eq CopilotModelAutoRefresh" /T /F >nul 2>&1
schtasks /delete /tn "CopilotModelAutoRefresh" /f >nul 2>&1

echo.
echo Membuat task baru...
echo.

REM Create task
schtasks /create /tn "CopilotModelAutoRefresh" ^
    /tr "\"%PYTHON_PATH%\" \"%SCRIPT_PATH%\" --daemon" ^
    /sc ONLOGON ^
    /ru "%USERNAME%" ^
    /rl HIGHEST ^
    /f

if %errorLevel% equ 0 (
    echo.
    echo ============================================================
    echo ✓ BERHASIL! Task telah dibuat
    echo ============================================================
    echo.
    echo Task Details:
    echo   Name: CopilotModelAutoRefresh
    echo   Trigger: Saat user login
    echo   Interval: 60 menit (di dalam script)
    echo.
    echo Untuk melihat task:
    echo   1. Tekan Win+R
    echo   2. Ketik: taskschd.msc
    echo   3. Cari "CopilotModelAutoRefresh"
    echo.
    echo Script akan otomatis update copilot-instructions.md setiap 60 menit
    echo Log: logs\copilot_model_refresh.log
    echo.
) else (
    echo.
    echo ============================================================
    echo ✗ GAGAL membuat task!
    echo ============================================================
    echo.
    echo Silakan cek:
    echo   - Apakah Python path benar?
    echo   - Apakah script path benar?
    echo   - Apakah running sebagai Administrator?
    echo.
)

pause
