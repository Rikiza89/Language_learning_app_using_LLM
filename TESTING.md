# 🧪 Testing Guide - Language Learning Platform

## Manual Testing Checklist

### 1. User Registration & Authentication

**Test Case 1.1: Sign Up**
- [ ] Navigate to `/signup/`
- [ ] Fill in username, email, password
- [ ] Submit form
- [ ] Verify redirect to survey page
- [ ] Check user profile created in database

**Test Case 1.2: Login**
- [ ] Navigate to `/login/`
- [ ] Enter credentials
- [ ] Verify redirect to dashboard
- [ ] Check session maintained

**Test Case 1.3: Logout**
- [ ] Click logout button
- [ ] Verify redirect to home
- [ ] Check session cleared

---

### 2. Survey & Profile Setup

**Test Case 2.1: Complete Survey**
- [ ] Select proficiency level (Beginner/Intermediate/Advanced)
- [ ] Choose preferred language (English/Japanese)
- [ ] Choose learning language (English/Japanese)
- [ ] Select learning style
- [ ] Enter learning goals
- [ ] Submit form
- [ ] Verify profile saved in database

**Test Case 2.2: Update Settings**
- [ ] Navigate to `/settings/`
- [ ] Change LLM mode (Ollama/Gemini)
- [ ] Update learning goals
- [ ] Save changes
- [ ] Verify changes persist

---

### 3. Exercise Generation

**Test Case 3.1: Reading Exercise (Ollama)**
- [ ] Set LLM mode to 'ollama' in settings
- [ ] Ensure Ollama is running (`ollama serve`)
- [ ] Click "New Reading Exercise"
- [ ] Wait for generation (may take 10-30 seconds)
- [ ] Verify exercise content displayed
- [ ] Check exercise saved in database

**Test Case 3.2: Reading Exercise (Gemini)**
- [ ] Set LLM mode to 'gemini' in settings
- [ ] Ensure GEMINI_API_KEY is set in .env
- [ ] Click "New Reading Exercise"
- [ ] Wait for generation
- [ ] Verify exercise content displayed
- [ ] Compare quality with Ollama output

**Test Case 3.3: Listening Exercise**
- [ ] Generate listening exercise
- [ ] Verify dialogue script displayed
- [ ] Check multiple-choice questions present
- [ ] Verify format matches template

**Test Case 3.4: Speaking Exercise**
- [ ] Generate speaking exercise
- [ ] Verify scenario and role description
- [ ] Check practice sentences present
- [ ] Verify open-ended question included

---

### 4. Exercise Completion

**Test Case 4.1: Submit Answer**
- [ ] Complete an exercise
- [ ] Enter answer in text area
- [ ] Click "Submit Answer"
- [ ] Wait for evaluation
- [ ] Verify score displayed (0-100%)
- [ ] Check feedback message

**Test Case 4.2: View Results**
- [ ] After submitting, verify redirect to results page
- [ ] Check score displayed prominently
- [ ] Verify feedback message appropriate for score
- [ ] Review original exercise and your answer

**Test Case 4.3: Speech Recognition (Speaking)**
- [ ] Open speaking exercise in Chrome/Edge
- [ ] Click "Use Microphone" button
- [ ] Grant microphone permissions
- [ ] Speak your answer
- [ ] Verify text appears in textarea
- [ ] Submit and check evaluation

---

### 5. Progress Tracking

**Test Case 5.1: Dashboard Statistics**
- [ ] Complete 3-5 exercises
- [ ] Navigate to dashboard
- [ ] Verify "Total Exercises" count correct
- [ ] Check "Overall Progress" percentage
- [ ] Verify exercise counts by type

**Test Case 5.2: Progress Chart**
- [ ] Complete at least 5 exercises
- [ ] View dashboard
- [ ] Verify chart displays with data points
- [ ] Check X-axis shows dates
- [ ] Check Y-axis shows scores (0-100%)

**Test Case 5.3: Recent Exercises**
- [ ] View recent exercises table on dashboard
- [ ] Verify correct status (Completed/In Progress)
- [ ] Check scores displayed for completed exercises
- [ ] Click "View" on completed exercise
- [ ] Verify redirect to results page

---

### 6. LLM Service Testing

**Test Case 6.1: Ollama Connection**
```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Test connection
curl http://localhost:11434/api/tags
```
- [ ] Verify Ollama responds
- [ ] Check llama3.2:3b model available
- [ ] Generate exercise with Ollama
- [ ] Verify response time reasonable (<30s)

**Test Case 6.2: Gemini Connection**
- [ ] Set GEMINI_API_KEY in .env
- [ ] Change LLM mode to 'gemini'
- [ ] Generate exercise
- [ ] Verify faster response time than Ollama
- [ ] Check for API errors in logs

**Test Case 6.3: Error Handling**
- [ ] Stop Ollama service
- [ ] Try to generate exercise with Ollama mode
- [ ] Verify error message displayed
- [ ] Set invalid Gemini API key
- [ ] Try to generate with Gemini mode
- [ ] Verify appropriate error message

---

### 7. Evaluation Service Testing

**Test Case 7.1: Score Accuracy**
- [ ] Submit perfect answer
- [ ] Verify high score (>80%)
- [ ] Submit poor answer
- [ ] Verify low score (<50%)
- [ ] Submit partial answer
- [ ] Verify medium score (50-80%)

**Test Case 7.2: Feedback Messages**
- [ ] Score >90%: Check for "Excellent work! 🌟"
- [ ] Score 70-90%: Check for "Good job! 👍"
- [ ] Score 50-70%: Check for "Nice effort! Keep practicing. 💪"
- [ ] Score <50%: Check for "Keep working on it! 📚"

**Test Case 7.3: Progress Recording**
- [ ] Complete exercise
- [ ] Check UserProgress records created
- [ ] Verify metrics: accuracy, fluency, completeness, overall
- [ ] Confirm timestamp recorded

---

### 8. Bilingual Testing

**Test Case 8.1: English Interface**
- [ ] Set preferred language to English
- [ ] Navigate all pages
- [ ] Verify all text in English
- [ ] Generate exercises in English

**Test Case 8.2: Japanese Interface**
- [ ] Set preferred language to Japanese
- [ ] Navigate all pages
- [ ] Verify Japanese prompts used
- [ ] Generate exercises with Japanese templates

---

### 9. Edge Cases & Error Handling

**Test Case 9.1: Empty Answers**
- [ ] Try to submit empty answer
- [ ] Verify validation error

**Test Case 9.2: Very Long Answers**
- [ ] Submit answer >1000 words
- [ ] Verify evaluation still works

**Test Case 9.3: Database Errors**
- [ ] Delete db.sqlite3
- [ ] Try to access site
- [ ] Run migrations
- [ ] Verify recovery

**Test Case 9.4: Missing Environment Variables**
- [ ] Remove GEMINI_API_KEY from .env
- [ ] Set mode to 'gemini'
- [ ] Try to generate exercise
- [ ] Verify graceful error handling

---

## Automated Testing

### Unit Tests

Create `learning/tests.py`:

```python
from django.test import TestCase, Client
from django.contrib.auth.models import User
from learning.models import UserProfile, Exercise
from learning.services import LLMService

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_user_profile_created(self):
        """Test that UserProfile is created with User"""
        self.assertTrue(hasattr(self.user, 'profile'))
        self.assertEqual(self.user.profile.level, 'beginner')
    
    def test_exercise_creation(self):
        """Test exercise creation"""
        exercise = Exercise.objects.create(
            user=self.user,
            exercise_type='reading',
            prompt='Test prompt',
            llm_response='Test response'
        )
        self.assertEqual(exercise.user, self.user)
        self.assertFalse(exercise.completed)

class ViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_home_page(self):
        """Test home page loads"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_dashboard_requires_login(self):
        """Test dashboard redirects if not logged in"""
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 302)
    
    def test_dashboard_with_login(self):
        """Test dashboard loads when logged in"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
```

Run tests:
```bash
python manage.py test learning
```

---

## Performance Testing

### Load Testing

Test concurrent users:

```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Test home page
ab -n 100 -c 10 http://localhost:8000/

# Results to check:
# - Requests per second > 50
# - Mean time per request < 200ms
# - No failed requests
```

### LLM Response Time

Benchmark exercise generation:

```python
import time
from learning.services import LLMService

# Ollama test
start = time.time()
llm = LLMService('ollama')
response = llm.generate("Hello, how are you?")
print(f"Ollama time: {time.time() - start:.2f}s")

# Gemini test
start = time.time()
llm = LLMService('gemini')
response = llm.generate("Hello, how are you?")
print(f"Gemini time: {time.time() - start:.2f}s")
```

Expected times:
- Ollama: 5-30 seconds
- Gemini: 1-5 seconds

---

## Security Testing

**Test Case: SQL Injection**
- [ ] Try SQL injection in login form
- [ ] Verify Django ORM protects against it

**Test Case: XSS**
- [ ] Submit exercise answer with `<script>alert('XSS')</script>`
- [ ] Verify script not executed

**Test Case: CSRF**
- [ ] Try to submit form without CSRF token
- [ ] Verify request rejected

---

## Browser Compatibility

Test in multiple browsers:
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)

Features to verify:
- [ ] Layout responsive
- [ ] Forms submit correctly
- [ ] Charts render
- [ ] Speech recognition (Chrome/Edge only)

---

## Checklist Summary

✅ All test cases passed
✅ No console errors
✅ Database queries optimized
✅ LLM responses within acceptable time
✅ Error handling works correctly
✅ Progress tracking accurate
✅ Security measures in place

---

**Happy Testing! 🧪**