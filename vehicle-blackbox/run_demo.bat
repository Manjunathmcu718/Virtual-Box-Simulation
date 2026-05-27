@echo off
REM Run this from anywhere. It will start backend and simulator in new PowerShell windows
REM and open the dashboard pages in your default browser as separate tabs.

:: Resolve script directory
set SCRIPT_DIR=%~dp0
set PYTHON_EXE=%SCRIPT_DIR%..\.venv\Scripts\python.exe
if not exist "%PYTHON_EXE%" set PYTHON_EXE=python

:: Stop any stale listener on port 5050
powershell -NoProfile -Command "try { $pids = Get-NetTCPConnection -LocalPort 5050 -State Listen -ErrorAction Stop ^| Select-Object -ExpandProperty OwningProcess -Unique; foreach ($pid in $pids) { Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue } } catch { }"

:: Start backend in a new PowerShell window and keep it open
start powershell -NoExit -Command "cd '%SCRIPT_DIR%backend'; & '%PYTHON_EXE%' app.py"
:: Give backend a moment to start
timeout /t 3 >nul
:: Start simulator in a new PowerShell window (optional)
start powershell -NoExit -Command "cd '%SCRIPT_DIR%simulator'; & '%PYTHON_EXE%' vehicle_simulator.py"
:: Give simulator a moment
timeout /t 1 >nul
:: Open frontend pages in the default browser as separate tabs
start "" "%SCRIPT_DIR%frontend\index.html"
start "" "%SCRIPT_DIR%frontend\tcp-congestion.html"
start "" "%SCRIPT_DIR%frontend\wireshark-analysis.html"
echo Demo started. Check the new PowerShell windows and browser tabs.
pause
