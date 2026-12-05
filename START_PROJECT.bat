@echo off
if not exist "%~dp0.venv\Scripts\python.exe" (
  echo Run scripts\setup.ps1 once to create the project environment.
  pause
  exit /b 1
)
"%~dp0.venv\Scripts\python.exe" "%~dp0scripts\manage.py" start
if errorlevel 1 pause
