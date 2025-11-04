# learning/models.py

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    """Extended user profile with learning preferences"""
    
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    LLM_MODE_CHOICES = [
        ('ollama', 'Local (Ollama)'),
        ('gemini', 'Online (Gemini Flash 2.0)'),
    ]
    
    LANGUAGE_CHOICES = [
        ('en', 'English'),
        ('ja', 'Japanese'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    goals = models.TextField(help_text="Learning goals (e.g., conversation, grammar, travel)")
    preferred_language = models.CharField(
        max_length=5, 
        choices=LANGUAGE_CHOICES, 
        default='en',
        help_text="Interface language"
    )
    learning_language = models.CharField(
        max_length=5, 
        choices=LANGUAGE_CHOICES, 
        default='ja',
        help_text="Target learning language"
    )
    llm_mode = models.CharField(
        max_length=10, 
        choices=LLM_MODE_CHOICES, 
        default='ollama'
    )
    progress_score = models.FloatField(default=0.0)
    learning_style = models.CharField(
        max_length=50, 
        default='text',
        help_text="Preferred learning style (text, audio, visual)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"


class Exercise(models.Model):
    """Generated exercises for users"""
    
    EXERCISE_TYPES = [
        ('reading', '🧾 Reading'),
        ('listening', '🔊 Listening'),
        ('speaking', '🗣️ Speaking'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exercises')
    exercise_type = models.CharField(max_length=20, choices=EXERCISE_TYPES)
    prompt = models.TextField(help_text="Prompt sent to LLM")
    llm_response = models.TextField(help_text="LLM generated content")
    user_answer = models.TextField(blank=True, null=True)
    score = models.FloatField(default=0.0, help_text="Exercise score (0-1)")
    feedback = models.TextField(blank=True, null=True)
    audio_file = models.FileField(upload_to='audio/', blank=True, null=True)
    difficulty_level = models.CharField(max_length=20, default='beginner')
    completed = models.BooleanField(default=False)
    date_created = models.DateTimeField(auto_now_add=True)
    date_completed = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.exercise_type.title()} Exercise for {self.user.username}"
    
    class Meta:
        ordering = ['-date_created']
        verbose_name = "Exercise"
        verbose_name_plural = "Exercises"


class UserProgress(models.Model):
    """Track user progress metrics over time"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')
    metric_name = models.CharField(max_length=100, help_text="Name of the metric")
    metric_value = models.FloatField(help_text="Value of the metric (0-1)")
    exercise_type = models.CharField(max_length=20, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.metric_name}: {self.metric_value}"
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "User Progress"
        verbose_name_plural = "User Progress Records"


# Signal to create UserProfile automatically
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()