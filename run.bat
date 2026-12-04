
@echo off
cd /d "%~dp0"

echo ========================================
echo       VOICEGUARD AI
echo ========================================

echo.
echo Starting Backend...
start "VoiceGuard Backend" cmd /k "cd /d "%~dp0" && call .venv\Scripts\activate.bat && python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000"

echo Waiting for Backend...
timeout /t 5 /nobreak >nul

echo.
echo Running Sample Evaluation...
.venv\Scripts\python.exe -m src.run_evaluation

if errorlevel 1 (
    echo.
    echo Evaluation failed. Check the backend window.
    pause
    exit /b 1
)

echo.
echo Starting Frontend...
start "VoiceGuard Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo ========================================
echo VoiceGuard AI is starting.
echo.
echo Frontend: http://localhost:5173
echo Backend:  http://127.0.0.1:8000
echo API Docs: http://127.0.0.1:8000/docs
echo ========================================
echo.
pause
