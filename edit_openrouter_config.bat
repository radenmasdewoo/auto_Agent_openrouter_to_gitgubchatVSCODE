@echo off
REM Edit OpenRouter Config File
REM Opens config file dengan Notepad untuk editing

echo ============================================================
echo OpenRouter Config File - Edit
echo ============================================================
echo.

set CONFIG_FILE=%~dp0openrouter_config.json

if exist "%CONFIG_FILE%" (
    echo ✓ Opening config file...
    echo.
    echo File: %CONFIG_FILE%
    echo.
    echo Instructions:
    echo 1. Buka section "accounts"
    echo 2. Cari: "api_key": "sk-or-v1-YOUR_PRIMARY_API_KEY_HERE"
    echo 3. Ganti dengan: "api_key": "sk-or-v1-[PASTE_YOUR_ACTUAL_KEY]"
    echo 4. Cari: "status": "disabled"
    echo 5. Ganti dengan: "status": "enabled"
    echo 6. Lakukan untuk 3 accounts
    echo 7. Save file (Ctrl+S)
    echo 8. Close Notepad
    echo 9. Restart VS Code
    echo.
    echo Press any key to open config file...
    pause >nul
    
    start notepad "%CONFIG_FILE%"
) else (
    echo ✗ Config file NOT FOUND!
    echo.
    echo Expected: %CONFIG_FILE%
    echo.
    echo First, run setup:
    echo   python copilot_fallback_manager.py --update
    echo.
)

pause
