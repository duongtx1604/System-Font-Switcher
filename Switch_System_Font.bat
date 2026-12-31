@echo off
title System Font Switcher (Anh - Han - Viet)
set "SFS_SELF=%~f0"
set "SFS_PS1=%~dp0Switch_System_Font.ps1"
if not exist "%SFS_PS1%" (
    echo Khong thay Switch_System_Font.ps1. Hay GIAI NEN ca thu muc roi chay lai, dung chay ngay trong file zip.
    pause
    exit /b 1
)
net session >nul 2>&1
if %errorLevel% neq 0 (
    powershell -NoProfile -Command "Start-Process -FilePath $env:SFS_SELF -Verb RunAs"
    exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%SFS_PS1%"
