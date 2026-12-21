@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher not found. Install Python 3.11+ and enable Add Python to PATH.
  pause
  exit /b 1
)
py -3.11 -m venv .venv
if errorlevel 1 goto error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto error
pip install -r requirements.txt
if errorlevel 1 goto error
if not exist .env copy .env.example .env >nul
 echo.
echo Installation complete. Open .env and paste your Discord bot token into DISCORD_TOKEN.
pause
exit /b 0
:error
echo Installation failed. Check the error above.
pause
exit /b 1
