@echo off
title Car Price Predictor
echo ========================================================
echo             Car Price Predictor Website
echo ========================================================
echo.
cd /d "%~dp0"

netstat -ano | findstr :5000 | findstr LISTENING >nul
if %errorlevel% equ 0 (
    echo [+] Server is already running on port 5000!
) else (
    echo [*] Starting Car Price Predictor web server...
    start "" /b python app.py
    timeout /t 2 /nobreak >nul
)

echo [*] Opening website in browser...
start http://127.0.0.1:5000
timeout /t 2 >nul
exit
