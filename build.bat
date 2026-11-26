@echo off
chcp 65001 >nul
rem Сборка dist\smooth_deck_list.ankiaddon
cd /d "%~dp0"
py -3.12 build.py
pause
