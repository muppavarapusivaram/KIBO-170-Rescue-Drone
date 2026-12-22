@echo off
setlocal
title KIBO-170 Autonomous Rescue Simulator — 1-Click Installer
color 0B
echo ===========================================================================
echo   KIBO-170 AUTONOMOUS RESCUE DRONE SIMULATOR — ONE-CLICK AI SETUP
echo   Sub-250g Edge-AI Confined-Space Search ^& Rescue Digital Twin (UE 5.8)
echo ===========================================================================
echo.

cd /d "%~dp0"

:: Locate Python 3.10 - 3.12
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python 3.10+ was not found in your PATH!
    echo Please install Python 3.11 or 3.12 from https://www.python.org/downloads/
    echo ^(Check "Add python.exe to PATH" during installation^), then re-run this file.
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYVER=%%i
echo [1/3] Detected %PYVER%

if not exist ".venv\Scripts\python.exe" (
    echo [2/3] Creating isolated Python virtual environment ^(.venv^)...
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment!
        pause
        exit /b 1
    )
) else (
    echo [2/3] Reusing existing virtual environment ^(.venv^)...
)

echo [3/3] Installing AI Brain dependencies ^(PyTorch, Ultralytics YOLOv8, OpenCV, NumPy^)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r "ai_brain\requirements.txt"
if %errorlevel% neq 0 (
    echo [ERROR] Dependency installation failed. Check internet connection and try again.
    pause
    exit /b 1
)

echo.
echo ===========================================================================
echo   SETUP COMPLETE!
echo   Double-click "2_Launch_KIBO170_Simulator.bat" to fly KIBO-170 live!
echo ===========================================================================
echo.
pause
