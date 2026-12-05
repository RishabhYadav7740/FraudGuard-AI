@echo off
"%~dp0.venv\Scripts\python.exe" "%~dp0scripts\manage.py" stop
if errorlevel 1 pause
