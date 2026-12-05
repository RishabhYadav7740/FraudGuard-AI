@echo off
cd /d "%~dp0.."
set "TEMP=%CD%\.cache\tmp"
set "TMP=%TEMP%"
set "PLAYWRIGHT_BROWSERS_PATH=%CD%\.cache\playwright"
.venv\Scripts\python.exe scripts\browser_check.py > logs\browser-native.log 2>&1
if errorlevel 1 pause
