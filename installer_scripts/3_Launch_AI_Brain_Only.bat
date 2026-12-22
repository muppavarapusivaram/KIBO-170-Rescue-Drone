@echo off
setlocal
title KIBO-170 Local AI Brain (TCP Bridge :9900)
cd /d "%~dp0.."

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" "ai_brain\kibo_ai_brain.py"
) else (
    python "ai_brain\kibo_ai_brain.py"
)
pause
