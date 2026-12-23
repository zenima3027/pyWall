@echo off
cd /d "%~dp0"
set PYW="C:\Users\LOQ\AppData\Local\Python\pythoncore-3.11-64\pythonw.exe"
if exist %PYW% (
    start "" %PYW% "main.py"
) else (
    start "" pythonw "main.py"
)
