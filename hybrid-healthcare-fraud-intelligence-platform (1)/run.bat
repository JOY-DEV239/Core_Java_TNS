@echo off
title Hybrid Healthcare Fraud Intelligence Platform Launcher
echo ==========================================================
echo Starting Hybrid Healthcare Fraud Intelligence Platform...
echo ==========================================================

echo.
echo [1] Starting React + Vite Frontend (Port 5173 / Node)
start "React Frontend" cmd /k "npm run dev"

echo.
echo [2] Starting Python Backend Server (FastAPI on Port 8000)
start "Python Backend" cmd /k "cd python-backend && if exist venv (venv\Scripts\activate & uvicorn main:app --reload --port 8000) else (uvicorn main:app --reload --port 8000)"

echo.
echo [3] Starting Python Prototype API (FastAPI on Port 8001)
start "Prototype API" cmd /k "cd python-prototype && if exist venv (venv\Scripts\activate & uvicorn api:app --reload --port 8001) else (uvicorn api:app --reload --port 8001)"

echo.
echo [4] Starting Streamlit Dashboard 
start "Streamlit Dashboard" cmd /k "cd python-prototype && if exist venv (venv\Scripts\activate & streamlit run app.py) else (streamlit run app.py)"

echo.
echo ==========================================================
echo All services are launching in separate command windows.
echo Please allow a few seconds for all servers to start up.
echo ==========================================================
pause
