@echo off
setlocal
cd /d "%~dp0"

REM Find a working Python interpreter. Prefer the Windows Python Launcher.
set "PYTHON_CMD="
where py >nul 2>nul
if not errorlevel 1 (
    py -3 --version >nul 2>nul
    if not errorlevel 1 set "PYTHON_CMD=py -3"
)

REM Fall back to the python command if the launcher is unavailable.
if not defined PYTHON_CMD (
    where python >nul 2>nul
    if not errorlevel 1 (
        python --version >nul 2>nul
        if not errorlevel 1 set "PYTHON_CMD=python"
    )
)

if not defined PYTHON_CMD goto no_python

if not exist "venv\Scripts\python.exe" (
    echo [1/4] Creating virtual environment...
    %PYTHON_CMD% -m venv venv
    if errorlevel 1 goto error
) else (
    echo [1/4] Virtual environment already exists.
)

echo [2/4] Installing dependencies...
"venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto error
"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error

echo [3/4] Applying database migrations...
"venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 goto error

echo [4/4] Starting Django development server...
"venv\Scripts\python.exe" manage.py runserver
goto end

:no_python
echo.
echo Python 3 was not found on this computer.
echo.
echo Install Python 3.12 or newer from https://www.python.org/downloads/windows/
echo During installation, CHECK the box "Add python.exe to PATH".
echo After installation, close this window and run start.bat again.
echo.
echo You can also check installation by opening Command Prompt and typing: py --version
pause
goto end

:error
echo.
echo An error occurred during project setup.
echo Check the message above. For the first setup, an Internet connection is required.
pause

:end
endlocal
