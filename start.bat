@echo off
rem Put this in project root. Starts tray controller with NO window.
rem Uses python.exe (pythonw breaks under Esafenet-encrypted pywin32 files),
rem window is hidden by launch.vbs.
cd /d "%~dp0"

set "PY="
for /f "delims=" %%P in ('where python 2^>nul') do (
    echo %%P | findstr /i "WindowsApps" >nul || if not defined PY set "PY=%%P"
)

if not defined PY (
    echo [start.bat] python not found in PATH
    pause
    exit /b 1
)

wscript "%~dp0launch.vbs" "%PY%"
