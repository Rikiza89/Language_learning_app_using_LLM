# 🌐 Multilingual LLM-Powered Language Learning Platform

A Django-based adaptive language learning application that uses AI (Ollama or Gemini Flash 2.0) to generate personalized exercises for reading, listening, and speaking practice.

## ✨ Features

- 🧠 **AI-Powered Exercises**: Generate adaptive content using local (Ollama) or cloud (Gemini) LLMs
- 📚 **Three Exercise Types**: Reading comprehension, listening comprehension, and speaking practice
- 🌍 **Bilingual Support**: Interface and exercises in English and Japanese
- 📊 **Progress Tracking**: Visual dashboards with charts showing improvement over time
- 🎯 **Personalized Learning**: Exercises adapt to user's level, goals, and learning style
- 🔒 **Privacy Options**: Choose between local AI (private) or cloud AI (powerful)
- 🎤 **Speech Recognition**: Browser-based voice input for speaking exercises

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip
- (Optional) Ollama installed locally for offline AI

### Installation

1. **Clone or create the project structure**

```bash
# Create project directory
mkdir language_learning
cd language_learning
```

2. **Install Python dependencies**

```bash
pip install -r requirements.txt
```

3. **Set up environment variables**

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your configuration
nano .env
```

Required environment variables:
```env
DJANGO_SECRET_KEY=your-secret-key-here
LLM_MODE=ollama  # or 'gemini'
GEMINI_API_KEY=your-api-key  # Only needed if using Gemini
```

4. **Create necessary directories**

```bash
# Create services directory
mkdir -p learning/services
touch learning/services/__init__.py

# Create templates directory
mkdir -p learning/templates/learning

# Create static directory
mkdir -p learning/static/learning

# Create media directory
mkdir -p media/audio
```

5. **Run Django migrations**

```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create a superuser (admin)**

```bash
python manage.py createsuperuser
```

7. **Collect static files**

```bash
python manage.py collectstatic --noinput
```

8. **Run the development server**

```bash
python manage.py runserver
```

9. **Access the application**

Open your browser and navigate to: `http://localhost:8000`

## 🤖 Setting Up LLM Backends

### Option 1: Ollama (Local, Privacy-Focused)

1. **Install Ollama**

Visit [https://ollama.ai](https://ollama.ai) and download for your OS

2. **Pull the required model**

```bash
ollama pull llama3.2:3b
```

3. **Start Ollama server**

```bash
ollama serve
```

4. **Set environment variable**

```env
LLM_MODE=ollama
OLLAMA_URL=http://localhost:11434
```

### Option 2: Gemini Flash 2.0 (Cloud, Powerful)

1. **Get API Key**

- Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
- Create a new API key

2. **Set environment variable**

```env
LLM_MODE=gemini
GEMINI_API_KEY=your-api-key-here
```

## 📁 Project Structure

```
language_learning/
├── manage.py
├── requirements.txt
├── .env
├── .env.example
├── README.md
├── db.sqlite3
├── language_learning/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── learning/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── llm_service.py
│   │   ├── exercise_generator.py
│   │   └── evaluation_service.py
│   ├── templates/learning/
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── signup.html
│   │   ├── login.html
│   │   ├── survey.html
│   │   ├── dashboard.html
│   │   ├── exercise.html
│   │   ├── result.html
│   │   └── settings.html
│   └── static/learning/
│       └── style.css
└── media/
    └── audio/
```

## 🎯 Usage Guide

### For New Users

1. **Sign Up**: Create an account at `/signup/`
2. **Complete Survey**: Fill in your learning preferences
3. **Choose Exercise Type**: Select Reading, Listening, or Speaking
4. **Complete Exercise**: Answer the generated questions
5. **View Results**: Get instant feedback with scores
6. **Track Progress**: Monitor improvement on your dashboard

### Switching Between LLMs

1. Go to **Settings** page
2. Under "AI Model", select:
   - **Local (Ollama)**: For privacy and offline use
   - **Online (Gemini Flash 2.0)**: For more powerful AI
3. Save settings

## 📊 Features Overview

### Exercise Types

#### 🧾 Reading Comprehension
- Short texts (80-120 words)
- 3 comprehension questions
- Adapts to user's proficiency level

#### 🔊 Listening Comprehension
- Dialogue scripts (5-6 sentences)
- Multiple-choice questions
- Context-based understanding

#### 🗣️ Speaking Practice
- Conversation scenarios
- Sample sentences to practice
- Open-ended questions
- Optional voice recording (Chrome/Edge)

### Progress Tracking

- **Overall Progress Score**: Average of recent exercises
- **Exercise History**: View all completed exercises
- **Visual Charts**: Line graph showing improvement over time
- **Category Breakdown**: Separate scores for each exercise type

## 🔧 Configuration Options

### User Profile Settings

- **Proficiency Level**: Beginner, Intermediate, Advanced
- **Learning Goals**: Custom text field
- **Interface Language**: English or Japanese
- **Target Language**: Language you want to learn
- **Learning Style**: Text, Audio, Visual, or Mixed
- **AI Model**: Ollama (local) or Gemini (cloud)

## 🎨 Customization

### Adding New Languages

Edit `learning/models.py`:

```python
LANGUAGE_CHOICES = [
    ('en', 'English'),
    ('ja', 'Japanese'),
    ('es', 'Spanish'),  # Add new language
    # Add more...
]
```

### Modifying Exercise Prompts

Edit `learning/services/exercise_generator.py` to customize prompt templates.

## 🐛 Troubleshooting

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
ollama serve
```

### Gemini API Errors

- Verify your API key is correct in `.env`
- Check API quota at Google AI Studio
- Ensure `google-generativeai` package is installed

### Database Issues

```bash
# Reset database
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

## 📝 Development

### Running Tests

```bash
python manage.py test learning
```

### Creating Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Accessing Admin Panel

1. Go to `http://localhost:8000/admin/`
2. Login with superuser credentials
3. Manage users, exercises, and progress

## 🔐 Security Notes

- Change `DJANGO_SECRET_KEY` in production
- Set `DEBUG=False` in production
- Use HTTPS in production
- Secure your API keys
- Never commit `.env` file to git

## 📄 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 📧 Support

For issues and questions, please open an issue on the repository.

---

**Built with Django, powered by AI** 🚀