
@echo off
cd /d "%~dp0"

echo Starting VoiceGuard AI Backend...
start "VoiceGuard Backend" cmd /k "call .venv\Scripts\activate.bat && python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo Starting VoiceGuard AI Frontend...
start "VoiceGuard Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo VoiceGuard AI is starting.
echo Frontend: http://localhost:5173
echo Backend:  http://127.0.0.1:8000
echo API Docs: http://127.0.0.1:8000/docs
echo.
pause
