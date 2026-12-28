@echo off
setlocal
title Proof Over Tests
cd /d "%~dp0" || exit /b 1
echo Preparing Proof Over Tests dashboard...
if exist ".venv-ui\Scripts\python.exe" goto dependencies
py -3.12 -c "import sys; assert sys.version_info[:2] == (3,12)" >nul 2>&1
if not errorlevel 1 (
    py -3.12 -m venv .venv-ui
    if errorlevel 1 goto failed
    goto dependencies
)
python -c "import sys; assert sys.version_info[:2] == (3,12)" >nul 2>&1
if errorlevel 1 (
    echo Install Python 3.12 from https://www.python.org/downloads/ first.
    echo You can still open dashboard\index.html to view the saved report.
    pause
    exit /b 1
)
python -m venv .venv-ui
if errorlevel 1 goto failed

:dependencies
set "PY=.venv-ui\Scripts\python.exe"
"%PY%" -c "import importlib.metadata as m; assert m.version('pytest') == '9.2.0' and m.version('hypothesis') == '6.179.0'" >nul 2>&1
if not errorlevel 1 goto launch
echo Installing the two test dependencies. Internet is needed the first time.
"%PY%" -m pip install -r requirements-ui.txt
if errorlevel 1 goto failed

:launch
echo Your browser will open automatically. Keep this window open.
"%PY%" dashboard_server.py
if errorlevel 1 goto failed
exit /b 0

:failed
echo Dashboard could not start. See the error above.
pause
exit /b 1
