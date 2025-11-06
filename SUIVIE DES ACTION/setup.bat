@echo off
echo ========================================
echo   Database Setup - Stock Portfolio
echo ========================================
echo.
echo This script will:
echo 1. Test MySQL connection
echo 2. Create database and tables
echo 3. Optionally insert sample data
echo.
pause

python setup_db.py

echo.
echo ========================================
pause
