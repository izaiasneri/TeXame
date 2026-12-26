@echo off
cd /d "%~dp0"
python texame.py
if errorlevel 1 pause
