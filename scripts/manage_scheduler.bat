@echo off
setlocal

:: =====================================================================
:: Task Manager Script - Disable / Enable / Delete Scheduled Tasks
:: This manages the 3 tasks created by setup_scheduler.bat:
::   RunScript_9AM, RunScript_12PM, RunScript_2PM
::
:: Must be run as Administrator (schtasks needs admin rights to
:: modify or delete tasks).
:: =====================================================================

:: ---- Step 1: Check if running as Administrator ----
:: "net session" only succeeds silently when run with admin rights.
:: If it fails, we stop here instead of letting schtasks fail later.
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: Please right-click this file and "Run as administrator".
    pause
    exit /b 1
)

:: ---- Step 2: Show menu ----
:MENU
cls
echo =====================================================================
echo   SCHEDULED TASK MANAGER
echo =====================================================================
echo   The following tasks are managed by this script:
echo     - RunScript_9AM
echo     - RunScript_12PM
echo     - RunScript_2PM
echo =====================================================================
echo   1. View current status of tasks
echo   2. Disable all tasks (keeps them, just stops them from running)
echo   3. Enable all tasks (turns them back on)
echo   4. Delete all tasks (permanently removes them)
echo   5. Exit
echo =====================================================================
set /p CHOICE=Enter your choice (1-5):

if "%CHOICE%"=="1" goto VIEW
if "%CHOICE%"=="2" goto DISABLE
if "%CHOICE%"=="3" goto ENABLE
if "%CHOICE%"=="4" goto DELETE
if "%CHOICE%"=="5" exit /b 0

echo Invalid choice. Try again.
pause
goto MENU

:: ---- Option 1: View status ----
:: /query shows whether each task is Ready (enabled) or Disabled,
:: plus last run time and last result code (0 = success).
:VIEW
echo.
echo --- Task Status ---
schtasks /query /tn "RunScript_9AM"  /fo LIST /v | findstr /i "TaskName Status \"Last Run Time\" \"Last Result\""
echo.
schtasks /query /tn "RunScript_12PM" /fo LIST /v | findstr /i "TaskName Status \"Last Run Time\" \"Last Result\""
echo.
schtasks /query /tn "RunScript_2PM"  /fo LIST /v | findstr /i "TaskName Status \"Last Run Time\" \"Last Result\""
echo.
pause
goto MENU

:: ---- Option 2: Disable tasks ----
:: This pauses the tasks without deleting them. Useful if you want
:: to temporarily stop the script from running (e.g. maintenance)
:: but plan to turn it back on later.
:DISABLE
echo.
echo Disabling all 3 tasks...
schtasks /change /tn "RunScript_9AM"  /disable
schtasks /change /tn "RunScript_12PM" /disable
schtasks /change /tn "RunScript_2PM"  /disable
echo.
echo Done. Tasks are disabled but still exist (see option 1 to confirm).
pause
goto MENU

:: ---- Option 3: Enable tasks ----
:: Turns previously disabled tasks back on. Does nothing harmful
:: if tasks are already enabled.
:ENABLE
echo.
echo Enabling all 3 tasks...
schtasks /change /tn "RunScript_9AM"  /enable
schtasks /change /tn "RunScript_12PM" /enable
schtasks /change /tn "RunScript_2PM"  /enable
echo.
echo Done. Tasks are now enabled and will run at their scheduled times.
pause
goto MENU

:: ---- Option 4: Delete tasks ----
:: Permanently removes the tasks from Task Scheduler. This CANNOT
:: be undone - you would need to rerun setup_scheduler.bat to
:: recreate them. Ask for confirmation before proceeding.
:DELETE
echo.
echo WARNING: This will PERMANENTLY delete all 3 scheduled tasks.
set /p CONFIRM=Type YES to confirm deletion:
if /i not "%CONFIRM%"=="YES" (
    echo Cancelled. No changes made.
    pause
    goto MENU
)

echo Deleting all 3 tasks...
:: /f forces deletion without an extra confirmation prompt from schtasks itself
schtasks /delete /tn "RunScript_9AM"  /f
schtasks /delete /tn "RunScript_12PM" /f
schtasks /delete /tn "RunScript_2PM"  /f
echo.
echo Done. All tasks deleted. Run setup_scheduler.bat again to recreate them.
pause
goto MENU