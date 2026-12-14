@echo off
taskkill /f /im pythonw.exe >nul 2>&1
echo Food Sector stopped.
timeout /t 2 >nul
