@echo off
echo Testing WhatsApp Bot...
cd /d "%~dp0"
timeout /t 2 /nobreak >nul
python test_bot.py
echo.
echo Press any key to exit...
pause >nul
