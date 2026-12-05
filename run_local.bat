@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r g2\requirements.txt
if errorlevel 1 exit /b 1
if not exist g6\ZAD_Research_Demo.html .venv\Scripts\python.exe g6\build.py
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe g6\serve.py
pause
