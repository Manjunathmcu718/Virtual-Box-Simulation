# PowerShell demo runner: start backend, simulator, and open browser tabs.
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $scriptDir 'backend'
$simulatorDir = Join-Path $scriptDir 'simulator'
$pythonExe = Join-Path (Split-Path -Parent $scriptDir) '.venv\Scripts\python.exe'
$indexPage = Join-Path $scriptDir 'frontend\index.html'
$tcpPage = Join-Path $scriptDir 'frontend\tcp-congestion.html'
$packetPage = Join-Path $scriptDir 'frontend\wireshark-analysis.html'
$apiHealthUrl = 'http://127.0.0.1:5050/api/stats'

if (-not (Test-Path $pythonExe)) {
    $pythonExe = 'python'
}

function Wait-ForApi {
    param(
        [string]$Url,
        [int]$TimeoutSeconds = 30
    )

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            Invoke-WebRequest -UseBasicParsing -Uri $Url -TimeoutSec 3 | Out-Null
            return $true
        } catch {
            Start-Sleep -Seconds 1
        }
    }

    return $false
}

# Stop any stale listener on port 5050 so the fresh backend can bind.
try {
    $listenerPids = Get-NetTCPConnection -LocalPort 5050 -State Listen -ErrorAction Stop | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($pid in $listenerPids) {
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    }
    Start-Sleep -Seconds 1
} catch {
    # No active listener found or Get-NetTCPConnection unavailable.
}

# Start backend in a new PowerShell window and keep it open.
Start-Process powershell -ArgumentList @('-NoExit', '-Command', "Set-Location '$backendDir'; & '$pythonExe' app.py")

if (-not (Wait-ForApi -Url $apiHealthUrl -TimeoutSeconds 40)) {
    Write-Host 'Backend did not become ready on port 5050.' -ForegroundColor Red
    exit 1
}

# Start simulator in a new PowerShell window (optional).
Start-Process powershell -ArgumentList @('-NoExit', '-Command', "Set-Location '$simulatorDir'; & '$pythonExe' vehicle_simulator.py")
Start-Sleep -Seconds 1
