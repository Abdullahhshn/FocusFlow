@echo off
cd /d "%~dp0"
python -m venv .venv || goto :error
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements-dev.txt || goto :error
echo.
echo Setup complete. Run run.bat
pause
exit /b 0
:error
echo Setup failed.
pause
exit /b 1
