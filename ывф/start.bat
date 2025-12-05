@echo off
title Ultimate Telegram Spammer
color 0b

echo Checking dependencies...
:: Try using 'py' launcher first (standard on Windows)
py -m pip install rich telethon >nul 2>&1
if %errorlevel% equ 0 goto start

:: Fallback to 'python' if 'py' fails
python -m pip install rich telethon >nul 2>&1
if %errorlevel% neq 0 (
    echo Error installing dependencies! 
    echo Python is not found. Please install Python from python.org
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit
)

:start
echo Starting Spammer...
:: Try 'py' first
py main.py
if %errorlevel% neq 0 (
    :: Fallback to 'python'
    python main.py
)

pause
