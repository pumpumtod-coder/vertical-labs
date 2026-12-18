@echo off
cd /d "%~dp0"
python cloud.py
if errorlevel 1 pause
