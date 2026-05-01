@echo off
title SmartClaim AI
echo ========================================================
echo         SmartClaim AI - Startup and Execution
echo ========================================================
echo.

echo Installing requirements...
pip install -r requirements.txt
echo.

echo [1/3] Generating Simulated Healthcare Claims Data...
python src\data_simulator.py
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Data simulation failed! Make sure Python is installed and in your PATH.
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo [2/3] Training Multi-Model AI (RF, XGBoost, IsoForest)...
python src\model_trainer.py
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Model training failed!
    pause
    exit /b %ERRORLEVEL%
)
echo.

echo [3/3] Launching the Streamlit Dashboard...
streamlit run app.py
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to launch Streamlit!
    pause
    exit /b %ERRORLEVEL%
)
