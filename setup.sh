#!/bin/bash
# setup.sh - Automated setup script for Language Learning Platform

echo "🌐 Setting up Language Learning Platform..."

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
if (( $(echo "$python_version < 3.10" | bc -l) )); then
    echo "❌ Python 3.10 or higher is required. You have Python $python_version"
    exit 1
fi
echo "✅ Python $python_version detected"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "Creating directory structure..."
mkdir -p learning/services
mkdir -p learning/templates/learning
mkdir -p learning/static/learning
mkdir -p media/audio

# Create __init__.py files
touch learning/__init__.py
touch learning/services/__init__.py

# Copy environment file
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
else
    echo "✅ .env file already exists"
fi

# Run migrations
echo "Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Create static files directory
echo "Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Create superuser: python manage.py createsuperuser"
echo "3. (Optional) Install Ollama: https://ollama.ai"
echo "4. Run server: python manage.py runserver"
echo ""
echo "Happy learning! 🚀"