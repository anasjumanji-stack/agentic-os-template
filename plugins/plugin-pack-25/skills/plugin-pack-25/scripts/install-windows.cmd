@echo off
rem Double-click to install or repair the plugin pack. Add -Check to only report.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" -InstallUv %*
pause
