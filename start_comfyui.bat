@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
  echo [ERROR] venv not found. Run install.ps1 first.
  pause
  exit /b 1
)

call "venv\Scripts\activate.bat"
echo Starting ComfyUI at http://127.0.0.1:8188 ...
python main.py --listen 127.0.0.1 --port 8188

echo.
echo ComfyUI stopped. Press any key to close.
pause >nul
