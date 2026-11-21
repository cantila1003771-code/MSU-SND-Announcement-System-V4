@echo off
setlocal
cd /d "%~dp0"
echo =============================================================
echo   MSU SND Announcement System - Local Development
 echo   Uses MySQL 127.0.0.1:3308. No database reset.
echo =============================================================
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_v4.ps1"
if errorlevel 1 (
  echo.
  echo Startup had an error. Review the message above.
)
echo.
pause
