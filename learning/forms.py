# learning/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile


class SignUpForm(UserCreationForm):
    """User registration form"""
    email = forms.EmailField(max_length=254, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class SurveyForm(forms.ModelForm):
    """Initial survey form for user preferences"""
    
    LEARNING_STYLE_CHOICES = [
        ('text', 'Text-based (reading and writing)'),
        ('audio', 'Audio-based (listening and speaking)'),
        ('visual', 'Visual (images and videos)'),
        ('mixed', 'Mixed (all of the above)'),
    ]
    
    learning_style = forms.ChoiceField(
        choices=LEARNING_STYLE_CHOICES,
        widget=forms.RadioSelect,
        required=True
    )
    
    class Meta:
        model = UserProfile
        fields = [
            'level',
            'goals',
            'preferred_language',
            'learning_language',
            'learning_style',
        ]
        widgets = {
            'level': forms.RadioSelect,
            'goals': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'e.g., I want to have conversations with native speakers, learn business terminology, prepare for travel...'
            }),
            'preferred_language': forms.RadioSelect,
            'learning_language': forms.RadioSelect,
        }
        labels = {
            'level': 'What is your current proficiency level?',
            'goals': 'What are your learning goals?',
            'preferred_language': 'What language do you prefer for the interface?',
            'learning_language': 'What language do you want to learn?',
        }


class SettingsForm(forms.ModelForm):
    """User settings form"""
    
    class Meta:
        model = UserProfile
        fields = [
            'level',
            'goals',
            'preferred_language',
            'learning_language',
            'learning_style',
            'llm_mode',
        ]
        widgets = {
            'goals': forms.Textarea(attrs={'rows': 4}),
        }
        labels = {
            'level': 'Proficiency Level',
            'goals': 'Learning Goals',
            'preferred_language': 'Interface Language',
            'learning_language': 'Target Learning Language',
            'learning_style': 'Learning Style',
            'llm_mode': 'AI Model',
        }


class ExerciseAnswerForm(forms.Form):
    """Form for submitting exercise answers"""
    answer = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 6,
            'placeholder': 'Enter your answer here...',
            'class': 'form-control'
        }),
        required=True,
        label='Your Answer'
    )