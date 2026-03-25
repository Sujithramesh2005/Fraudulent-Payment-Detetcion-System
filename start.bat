@echo off
echo ======================================
echo Starting Fraud Detection API
echo ======================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Error: Virtual environment not found.
    echo Please run install.bat first.
    pause
    exit /b 1
)

REM Check if models exist
if not exist "models" (
    echo Error: Model files not found.
    echo Please run install.bat first to train the model.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Start the application
echo Starting Flask application...
echo.
echo The application will be available at:
echo   http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py
