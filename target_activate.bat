@echo off
set VENV_NAME=.venv
set PY_FILE=target.py

if not exist %VENV_NAME% (
    echo Creating virtual environment...
    python -m venv %VENV_NAME%
)
call %VENV_NAME%\Scripts\activate.bat

python -m pip install --upgrade pip
if not exist %VENV_NAME%\dependencies_installed.txt (
    if exist requirements.txt (
        echo Installing dependencies from requirements.txt...
        pip install -r requirements.txt
    )
    type nul > %VENV_NAME%\dependencies_installed.txt
)

python %PY_FILE%
deactivate