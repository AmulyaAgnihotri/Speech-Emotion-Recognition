@goto :eof
@echo off
REM Development helper script for Windows

if "%1"=="" (
    echo Usage: dev.bat [command]
    echo.
    echo Commands:
    echo   dev.bat setup          - Install all dependencies
    echo   dev.bat frontend       - Start frontend dev server
    echo   dev.bat backend        - Start backend server
    echo   dev.bat clean          - Clean build artifacts
    echo   dev.bat help           - Show this help message
    echo.
    exit /b 1
)

if "%1"=="setup" (
    echo Installing frontend dependencies...
    cd app
    call npm install
    cd ..
    echo.
    echo Installing backend dependencies...
    cd backend
    pip install -r requirements.txt
    cd ..
    echo Setup complete!
    exit /b 0
)

if "%1"=="frontend" (
    echo Starting frontend dev server...
    cd app
    call npm run dev
    exit /b 0
)

if "%1"=="backend" (
    echo Starting backend server...
    cd backend
    python app.py
    exit /b 0
)

if "%1"=="clean" (
    echo Cleaning build artifacts...
    if exist app\dist rmdir /s /q app\dist
    if exist app\.vite rmdir /s /q app\.vite
    if exist backend\__pycache__ rmdir /s /q backend\__pycache__
    echo Clean complete!
    exit /b 0
)

if "%1"=="help" (
    echo Usage: dev.bat [command]
    echo.
    echo Commands:
    echo   setup    - Install all dependencies
    echo   frontend - Start frontend dev server
    echo   backend  - Start backend server
    echo   clean    - Clean build artifacts
    echo   help     - Show this help message
    exit /b 0
)

echo Unknown command: %1
exit /b 1
