# Copilot Auto-Fallback Public Project

A public implementation of the VS Code watcher and Copilot auto-fallback system.

This repository is designed for GitHub distribution:
- No private API keys are committed
- Personal paths are removed
- Runtime config and log files are ignored
- Example configuration is provided separately

## Project overview

This project provides:
- `copilot_model_auto_refresh.py`: refreshes a model list and updates public instructions
- `copilot_fallback_manager.py`: manages OpenRouter fallback and account rotation
- `vscode_autostart_daemons.ps1`: watches for VS Code startup and starts daemons once per session
- Setup helpers: batch files for scheduler and config management
- `openrouter_config.example.json`: safe template for API keys

## Getting started

1. Clone this repository.
2. Open a terminal in the repository root.
3. Install Python 3.10+ if needed.
4. Copy `openrouter_config.example.json` to `openrouter_config.json`.
5. Replace placeholders with your own OpenRouter API keys.

## How to use

### Option 1 — Manual start

```powershell
python copilot_model_auto_refresh.py --daemon
python copilot_fallback_manager.py --daemon
```

### Option 2 — Best: start on VS Code launch

```powershell
.\setup_vscode_autostart_task.bat
```

This creates a scheduled task that runs at login and monitors `Code.exe`.
When VS Code starts, it launches both daemons once per VS Code session.

### Option 3 — Optional: scheduler-only refresh

```powershell
.\setup_task_scheduler.bat
```

This will schedule the refresh script to run on login as a background process.

## Configuration

- Copy `openrouter_config.example.json` to `openrouter_config.json`
- Update the `api_key` entries with your own OpenRouter keys
- Do not commit `openrouter_config.json`; it is ignored by `.gitignore`

## Runtime files

The repository ignores runtime and local files such as:
- `openrouter_config.json`
- `copilot-instructions.md`
- `copilot_models_cache.json`
- `copilot_fallback_status.json`
- `logs/`

## How the watcher works

- `vscode_autostart_daemons.ps1` keeps an eye on VS Code
- When a new `Code.exe` session starts, it launches the daemons
- It only starts them once per VS Code session
- When VS Code exits, it resets and waits for the next session

## Contributing

If you want to extend this project:
- add support for additional OpenRouter models
- add real API polling for model discovery
- improve log rotation and monitoring
- add unit tests for safe config loading

## License

This project is suitable for public GitHub use. Add a license file as needed.
