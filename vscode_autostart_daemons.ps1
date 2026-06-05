# VS Code watcher for Copilot daemon auto-start
# This script monitors VS Code start and launches the refresh/fallback daemons.

$PythonPath = $env:PYTHON_PATH
if (-not $PythonPath) {
    $PythonPath = "python"
}
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RefreshScript = Join-Path $RepoRoot "copilot_model_auto_refresh.py"
$FallbackScript = Join-Path $RepoRoot "copilot_fallback_manager.py"
$LogFile = $env:VS_CODE_WATCHER_LOG
if (-not $LogFile) {
    $LogFile = Join-Path $RepoRoot "logs\vscode_autostart_daemons.log"
}

function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $entry = "[$timestamp] $Message"
    Add-Content -Path $LogFile -Value $entry
}

function Get-PythonProcesses {
    Get-CimInstance -ClassName Win32_Process -Filter "Name = 'python.exe'" | Select-Object ProcessId,CommandLine
}

function Is-DaemonRunning {
    param([string]$ScriptName)
    $pythonProcs = Get-PythonProcesses
    return $pythonProcs | Where-Object { $_.CommandLine -and $_.CommandLine -like "*${ScriptName}*" } | Measure-Object | Select-Object -ExpandProperty Count
}

function Start-Daemon {
    param([string]$ScriptPath)
    if (-not (Is-DaemonRunning $ScriptPath)) {
        Write-Log "Starting daemon: $ScriptPath"
        Start-Process -FilePath $PythonPath -ArgumentList "`"$ScriptPath`" --daemon" -WindowStyle Hidden -NoNewWindow
    } else {
        Write-Log "Daemon already running: $ScriptPath"
    }
}

function Ensure-Daemons {
    Start-Daemon $RefreshScript
    Start-Daemon $FallbackScript
}

function Get-VSCodeStartTime {
    $vsCodeProcs = Get-Process -Name Code -ErrorAction SilentlyContinue
    if (-not $vsCodeProcs) {
        return $null
    }
    return ($vsCodeProcs | Sort-Object StartTime | Select-Object -First 1).StartTime
}

Write-Log "VSCode watcher started."

$LastVSCodeStartTime = $null

while ($true) {
    $currentVSCodeStart = Get-VSCodeStartTime
    if ($currentVSCodeStart) {
        if (-not $LastVSCodeStartTime -or $currentVSCodeStart -ne $LastVSCodeStartTime) {
            Write-Log "VS Code session detected. StartTime=$currentVSCodeStart"
            Ensure-Daemons
            $LastVSCodeStartTime = $currentVSCodeStart
        }
    } else {
        if ($LastVSCodeStartTime) {
            Write-Log "VS Code exited. Clearing session marker."
            $LastVSCodeStartTime = $null
        }
    }
    Start-Sleep -Seconds 10
}
