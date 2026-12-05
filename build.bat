@echo off
cd /d "%~dp0"
.venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed --onefile --name FocusFlow main.py
echo.
echo Output: dist\FocusFlow.exe
pause
