@echo off
echo ========================================
echo   Stock Portfolio Manager - Launcher
echo ========================================
echo.

REM Check if MySQL is running
echo Checking XAMPP MySQL status...
netstat -an | findstr ":3306" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] MySQL appears to be running on port 3306
) else (
    echo [WARNING] MySQL doesn't appear to be running!
    echo Please start MySQL from XAMPP Control Panel
    echo.
    pause
    exit /b 1
)

echo.
echo Starting Flask application...
echo.
python app.py

pause
