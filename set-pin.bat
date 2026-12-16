@echo off
cd /d "%~dp0"
title Set the shop PIN - owner only

where py >nul 2>nul
if %errorlevel%==0 (
  py server.py --set-pin
  goto :done
)
where python >nul 2>nul
if %errorlevel%==0 (
  python server.py --set-pin
  goto :done
)

echo.
echo   Python is not installed on this computer.
echo.

:done
echo.
pause
