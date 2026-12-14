@echo off
cd /d "%~dp0"
title Bag Shop Billing Server - keep this window open

where py >nul 2>nul
if %errorlevel%==0 (
  py server.py
  goto :done
)
where python >nul 2>nul
if %errorlevel%==0 (
  python server.py
  goto :done
)

echo.
echo   Python is not installed on this computer.
echo   Please install it once from  https://www.python.org/downloads/
echo   (tick "Add python.exe to PATH" on the first screen), then run this file again.
echo.

:done
pause
