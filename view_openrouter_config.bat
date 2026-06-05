@echo off
REM Quick OpenRouter Config Viewer
REM Show current OpenRouter configuration

echo ============================================================
echo OpenRouter Configuration Status
echo ============================================================
echo.

set CONFIG_FILE=%~dp0openrouter_config.json

if exist "%CONFIG_FILE%" (
    echo ✓ Config file found: %CONFIG_FILE%
    echo.
    echo Contents:
    echo ============================================================
    type "%CONFIG_FILE%"
    echo.
    echo ============================================================
    echo.
    echo To edit:
    echo   1. Right-click: %CONFIG_FILE%
    echo   2. Open with: Notepad
    echo   3. Edit API keys
    echo   4. Save and restart VS Code
    echo.
) else (
    echo ✗ Config file NOT FOUND
    echo.
    echo Expected location: %CONFIG_FILE%
    echo.
    echo Create it using:
    echo   python copilot_fallback_manager.py --setup
    echo.
)

pause
