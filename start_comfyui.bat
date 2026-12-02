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
rem --use-sage-attention: uses the SageAttention GPU kernel (~1.3x faster SeedVR2 on RTX 40)
python main.py --listen 127.0.0.1 --port 8188 --use-sage-attention

echo.
echo ComfyUI stopped. Press any key to close.
pause >nul
