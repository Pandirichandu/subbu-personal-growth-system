@echo off
title Lifetime Growth Tracker (Auto-Sync to Power BI CSV)
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
  echo Python not found. Opening Quick_Tracker_App.html in offline mode...
  start "" "%~dp0Quick_Tracker_App.html"
  exit /b 0
)
python "%~dp0tracker_server.py"
pause
