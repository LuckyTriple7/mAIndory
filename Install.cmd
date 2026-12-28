@echo off
rem Installs or updates mAIndory. Arguments are passed on, e.g. -Target D:\mAIndory -ZImage -Yes
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-mAIndory.ps1" %*
echo.
pause
