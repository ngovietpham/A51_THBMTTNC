@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Can cai moi truong theo README.md.
  pause
  exit /b 1
)
echo 1. Caesar
echo 2. RSA
echo 3. ECC
choice /C 123 /N /M "Chon bai [1-3]: "
if errorlevel 3 (
  set "cipher=ecc"
) else if errorlevel 2 (
  set "cipher=rsa"
) else (
  set "cipher=caesar"
)
".venv\Scripts\python.exe" "%cipher%_cipher.py" --local
if errorlevel 1 pause
