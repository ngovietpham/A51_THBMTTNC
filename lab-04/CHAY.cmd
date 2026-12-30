@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Chay CAI_DAT.cmd truoc.
 pause
 exit /b 1
)
echo 1. Socket server AES-RSA
echo 2. Socket client AES-RSA
echo 3. DH server
echo 4. DH client
echo 5. MD5 tu cai dat
echo 6. MD5 thu vien
echo 7. SHA-256
echo 8. SHA3-256
echo 9. Blake2b
echo 10. WebSocket server
echo 11. WebSocket client
set /p "BAI=Chon bai: "
if "%BAI%"=="1" ".venv\Scripts\python.exe" aes_rsa_socket\server.py
if "%BAI%"=="2" ".venv\Scripts\python.exe" aes_rsa_socket\client.py
if "%BAI%"=="3" ".venv\Scripts\python.exe" dh_key_pair\server.py
if "%BAI%"=="4" ".venv\Scripts\python.exe" dh_key_pair\client.py
if "%BAI%"=="5" ".venv\Scripts\python.exe" hash\md5_hash.py
if "%BAI%"=="6" ".venv\Scripts\python.exe" hash\md5_library.py
if "%BAI%"=="7" ".venv\Scripts\python.exe" hash\sha-256.py
if "%BAI%"=="8" ".venv\Scripts\python.exe" hash\sha-3.py
if "%BAI%"=="9" ".venv\Scripts\python.exe" hash\blake2.py
if "%BAI%"=="10" ".venv\Scripts\python.exe" websocket\server.py
if "%BAI%"=="11" ".venv\Scripts\python.exe" websocket\client.py
pause
