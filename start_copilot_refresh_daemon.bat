@echo off
REM Script untuk menjalankan Copilot Model Auto-Refresh sebagai background process
REM Jangan close window ini - biarkan running di background

cd /d %~dp0
echo ============================================================
echo Copilot Model Auto-Refresh - Background Daemon
echo ============================================================
echo.
echo Script akan berjalan setiap 60 menit untuk update model list
echo Jangan close window ini!
echo Press Ctrl+C jika ingin stop.
echo.
echo Log file: %~dp0logs\copilot_model_refresh.log
echo.
echo ============================================================
echo.

python copilot_model_auto_refresh.py --daemon

pause
