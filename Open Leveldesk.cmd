@echo off
cd /d "%~dp0"
py -3 leveldesk.py open
if errorlevel 1 pause
