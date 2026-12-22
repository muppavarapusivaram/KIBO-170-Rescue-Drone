@echo off
setlocal
title KIBO-170 Autonomous Rescue Simulator (UE 5.8 + Live Local AI Brain)
color 0B
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [FIRST RUN] AI environment not installed yet. Running 1_Setup_KIBO170_AI.bat...
    call "1_Setup_KIBO170_AI.bat"
    if not exist ".venv\Scripts\python.exe" exit /b 1
)

set "SIM_EXE=%~dp0Simulator\Kibo170Sim.exe"
if not exist "%SIM_EXE%" (
    set "SIM_EXE=%~dp0Simulator\Windows\Kibo170Sim.exe"
)

if not exist "%SIM_EXE%" (
    echo [ERROR] Standalone Kibo170Sim.exe not found inside .\Simulator\
    echo Download the complete Windows Simulator Release ZIP from:
    echo   https://muppavarapusivaram.github.io/KIBO-170-Rescue-Drone/
    echo.
    pause
    exit /b 1
)

echo ===========================================================================
echo   LAUNCHING KIBO-170 AUTONOMOUS RESCUE DIGITAL TWIN
echo   [1/2] Starting Local AI Brain ^(DAgger Pilot v6 + YOLOv8-416 + FLIR 36.5C^)...
echo ===========================================================================
start "KIBO-170 Local AI Brain" /MIN "%~dp0.venv\Scripts\python.exe" "%~dp0ai_brain\kibo_ai_brain.py"

timeout /t 2 /nobreak >nul
echo   [2/2] Starting Unreal Engine 5.8 Photogrammetry 2-Floor Disaster Simulator...
echo         ^(Press [P] inside simulator to toggle Autonomous AI Pilot / Manual^)
echo ===========================================================================
"%SIM_EXE%" -ResX=1280 -ResY=720 -WINDOWED

echo.
echo Simulator closed. Stopping background AI Brain...
taskkill /FI "WINDOWTITLE eq KIBO-170 Local AI Brain*" /T /F >nul 2>&1
echo Done!
