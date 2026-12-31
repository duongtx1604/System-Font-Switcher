@echo off
title System Font Switcher (Windows 10/11 — EN / VI / KO / JA / ZH)
set "SFS_SELF=%~f0"
set "SFS_PS1=%~dp0Switch_System_Font.ps1"
if not exist "%SFS_PS1%" (
    echo [ERROR] Switch_System_Font.ps1 not found.
    echo Please EXTRACT the entire folder first instead of running directly inside a ZIP archive.
    pause
    exit /b 1
)
net session >nul 2>&1
if %errorLevel% neq 0 (
    powershell -NoProfile -Command "Start-Process -FilePath $env:SFS_SELF -Verb RunAs"
    exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%SFS_PS1%"
