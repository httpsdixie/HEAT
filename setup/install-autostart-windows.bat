@echo off
setlocal
cd /d "%~dp0.."

:: ============================================================
:: ORCHID — Windows Auto-Start Installer
:: Registers a Task Scheduler task that starts ORCHID
:: automatically every time this user logs in.
::
:: Run this file ONCE as a normal user (no administrator rights
:: needed for a user-level task).
::
:: To remove auto-start:  run uninstall-autostart-windows.bat
:: Or open Task Scheduler and delete the "ORCHID Dashboard" task.
:: ============================================================

set "TASK_NAME=ORCHID Dashboard"
set "BACKUP_TASK_NAME=ORCHID Monthly Backup"
set "ORCHID_DIR=%cd%"
set "BAT_FILE=%ORCHID_DIR%\start-dashboard.bat"

echo.
echo   ORCHID - Windows Auto-Start Installer
echo   =======================================
echo.

:: Check the start script exists
if not exist "%BAT_FILE%" (
    echo   ERROR: start-dashboard.bat not found at:
    echo          %BAT_FILE%
    echo.
    echo   Run this installer from inside the ORCHID folder.
    pause
    exit /b 1
)

:: Delete any existing task with this name before re-registering
schtasks /delete /tn "%TASK_NAME%" /f >nul 2>nul

:: Register the task:
::   - Trigger: at logon of the current user
::   - Action:  run start-dashboard.bat with a minimised window
::   - Run whether or not the user is logged on is NOT set
::     (user-level task only — no elevation, no stored password)
schtasks /create ^
  /tn "%TASK_NAME%" ^
  /tr "cmd /c start \"ORCHID\" /min \"%BAT_FILE%\"" ^
  /sc onlogon ^
  /ru "%USERDOMAIN%\%USERNAME%" ^
  /rl limited ^
  /delay 0000:30 ^
  /f >nul

if errorlevel 1 (
    echo   ERROR: Could not register the scheduled task.
    echo   Try running this script from a Command Prompt.
    pause
    exit /b 1
)

:: Register a separate monthly database backup task.
:: It runs on the 1st of every month at 02:00.
set "BACKUP_TR="
if exist "%ORCHID_DIR%\python-runtime\python.exe" (
    set "BACKUP_TR=\"%ORCHID_DIR%\python-runtime\python.exe\" \"%ORCHID_DIR%\scripts\backup_db.py\" --monthly"
) else (
    set "BACKUP_TR=py -3 \"%ORCHID_DIR%\scripts\backup_db.py\" --monthly"
)

schtasks /delete /tn "%BACKUP_TASK_NAME%" /f >nul 2>nul
schtasks /create ^
  /tn "%BACKUP_TASK_NAME%" ^
  /tr "%BACKUP_TR%" ^
  /sc monthly ^
  /mo 1 ^
  /d 1 ^
  /st 02:00 ^
  /ru "%USERDOMAIN%\%USERNAME%" ^
  /rl limited ^
  /f >nul

if errorlevel 1 (
    echo   ERROR: Could not register the monthly backup task.
    pause
    exit /b 1
)

echo   Done.  ORCHID will start automatically when you log in.
echo   A database backup will run monthly on the 1st at 02:00.
echo.
echo   The task is named "%TASK_NAME%" in Task Scheduler.
echo   To remove it, run setup\uninstall-autostart-windows.bat
echo   or open Task Scheduler and delete the task manually.
echo.
pause
