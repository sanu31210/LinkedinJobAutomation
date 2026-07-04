@echo off
setlocal enabledelayedexpansion

:: =====================================================================
:: Portable Task Scheduler Setup for Python Script
:: Run this .bat file (as Administrator) on any Windows machine.
:: It auto-detects Python and expects your .py script in the SAME
:: folder as this .bat file.
:: =====================================================================

:: ---- CONFIG: change only this line if your script name differs ----
set SCRIPT_NAME=LinkedInScrapper.py

:: ---- Get the folder this .bat file is running from (portable) ----
set SCRIPT_DIR=%~dp0
set SCRIPT_PATH=%SCRIPT_DIR%%SCRIPT_NAME%
set LOG_DIR=%SCRIPT_DIR%logs

:: ---- Check admin rights ----
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: Please right-click this file and "Run as administrator".
    pause
    exit /b 1
)

:: ---- Check the target script exists ----
if not exist "%SCRIPT_PATH%" (
    echo ERROR: Could not find %SCRIPT_NAME% in %SCRIPT_DIR%
    echo Place this .bat file in the SAME folder as your Python script.
    pause
    exit /b 1
)

:: ---- Create logs folder if missing ----
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"

:: ---- Auto-detect Python executable ----
set PYTHON_EXE=
for /f "delims=" %%P in ('where python 2^>nul') do (
    if not defined PYTHON_EXE set PYTHON_EXE=%%P
)

if not defined PYTHON_EXE (
    echo ERROR: Python not found in PATH on this machine.
    echo Install Python and ensure "python" works from Command Prompt.
    pause
    exit /b 1
)

echo Detected Python: %PYTHON_EXE%
echo Detected Script: %SCRIPT_PATH%
echo Logs will be saved to: %LOG_DIR%
echo.

:: ---- Create a wrapper .bat that runs the script AND logs output ----
set WRAPPER=%SCRIPT_DIR%run_script_with_log.bat
(
    echo @echo off
    echo set TIMESTAMP=%%date:~-4%%-%%date:~4,2%%-%%date:~7,2%%_%%time:~0,2%%-%%time:~3,2%%
    echo set TIMESTAMP=%%TIMESTAMP: =0%%
    echo "%PYTHON_EXE%" "%SCRIPT_PATH%" ^>^> "%LOG_DIR%\run_%%TIMESTAMP%%.log" 2^>^&1
) > "%WRAPPER%"

echo Created wrapper script: %WRAPPER%
echo.

:: ---- Remove existing tasks with same names (safe re-run) ----
schtasks /delete /tn "RunScript_9AM" /f >nul 2>&1
schtasks /delete /tn "RunScript_12PM" /f >nul 2>&1
schtasks /delete /tn "RunScript_2PM" /f >nul 2>&1

:: ---- Create the 3 scheduled tasks ----
schtasks /create /tn "RunScript_9AM"  /tr "\"%WRAPPER%\"" /sc daily /st 09:00 /rl HIGHEST /f
schtasks /create /tn "RunScript_12PM" /tr "\"%WRAPPER%\"" /sc daily /st 12:00 /rl HIGHEST /f
schtasks /create /tn "RunScript_2PM"  /tr "\"%WRAPPER%\"" /sc daily /st 14:00 /rl HIGHEST /f

echo.
echo =====================================================================
echo SUCCESS! Scheduled tasks created:
echo   - RunScript_9AM   at 09:00
echo   - RunScript_12PM  at 12:00
echo   - RunScript_2PM   at 14:00
echo.
echo Each run will log output to: %LOG_DIR%
echo =====================================================================
pause