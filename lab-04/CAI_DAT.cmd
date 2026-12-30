@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (set "PYTHON=py -3") else (set "PYTHON=python")
if not exist ".venv\Scripts\python.exe" %PYTHON% -m venv .venv
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
echo Cai dat hoan tat. Mo CHAY.cmd de su dung.
pause
exit /b 0
:fail
echo Khong cai duoc. Can Python 3.11 tro len va ket noi Internet.
pause
exit /b 1
