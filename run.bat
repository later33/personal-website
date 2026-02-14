@echo off
setlocal

cd /d "%~dp0"

echo [1/3] Checking Python...
where py >nul 2>nul
if %errorlevel%==0 (
  set "PY_CMD=py"
) else (
  where python >nul 2>nul
  if %errorlevel%==0 (
    set "PY_CMD=python"
  ) else (
    echo Error: Python not found.
    echo Please install Python 3.10+ and check "Add Python to PATH".
    pause
    exit /b 1
  )
)

echo [2/3] Installing dependencies...
%PY_CMD% -m pip install -r requirements.txt
if errorlevel 1 (
  echo Failed to install dependencies.
  pause
  exit /b 1
)

echo [3/3] Starting app...
echo Open http://localhost:8501 in your browser.
%PY_CMD% -m streamlit run app.py

if errorlevel 1 (
  echo Failed to start Streamlit.
  pause
  exit /b 1
)

endlocal
