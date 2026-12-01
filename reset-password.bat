@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   ORCHID - Emergency Password Reset
echo ============================================================
echo.
echo   IMPORTANT: Close the ORCHID dashboard before continuing.
echo   If ORCHID is running, close the terminal window first.
echo.
pause

:: Locate Python
set "PYTHON_EXE="
if exist "%~dp0python-runtime\python.exe" (
    set "PYTHON_EXE=%~dp0python-runtime\python.exe"
    goto run
)
where py >nul 2>nul
if not errorlevel 1 ( set "PYTHON_EXE=py -3" & goto run )
where python >nul 2>nul
if not errorlevel 1 ( set "PYTHON_EXE=python" & goto run )

echo ERROR: Python not found.
pause
exit /b 1

:run
%PYTHON_EXE% scripts\reset_password.py
echo.
pause
