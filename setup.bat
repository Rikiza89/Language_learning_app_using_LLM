@echo off
REM setup.bat - Windows setup script for Language Learning Platform

echo Setting up Language Learning Platform...
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed. Please install Python 3.10 or higher.
    exit /b 1
)

echo Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo Installing Python packages...
python -m pip install --upgrade pip
pip install -r requirements.txt

echo Creating directory structure...
if not exist "learning\services" mkdir learning\services
if not exist "learning\templates\learning" mkdir learning\templates\learning
if not exist "learning\static\learning" mkdir learning\static\learning
if not exist "media\audio" mkdir media\audio

echo Creating __init__.py files...
type nul > learning\__init__.py
type nul > learning\services\__init__.py

REM Copy environment file
if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env
    echo Please edit .env file with your configuration
) else (
    echo .env file already exists
)

echo Running database migrations...
python manage.py makemigrations
python manage.py migrate

echo Collecting static files...
python manage.py collectstatic --noinput

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Edit .env file with your configuration
echo 2. Create superuser: python manage.py createsuperuser
echo 3. (Optional) Install Ollama from https://ollama.ai
echo 4. Run server: python manage.py runserver
echo.
echo Happy learning!
pause