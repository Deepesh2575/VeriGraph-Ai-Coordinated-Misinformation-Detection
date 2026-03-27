@echo off
title VeriGraph Ai Launcher
echo =======================================================
echo Starting VeriGraph Ai: Coordinated Misinformation AI
echo =======================================================
echo.

echo [1/2] Starting Python FastAPI Backend Server...
start "VeriGraph Ai Backend (Python)" cmd /k "py api/server.py"

echo [2/2] Starting React Vite Frontend Server...
start "VeriGraph Ai Frontend (Node)" cmd /k "cd frontend && npm run dev"

echo.
echo All startup scripts initiated!
echo The interactive dashboard will be available at: http://localhost:5173/
echo.
pause
