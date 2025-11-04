# learning/admin.py

from django.contrib import admin
from .models import UserProfile, Exercise, UserProgress


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'level', 'learning_language', 'llm_mode', 'progress_score', 'created_at']
    list_filter = ['level', 'learning_language', 'llm_mode']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ['user', 'exercise_type', 'difficulty_level', 'score', 'completed', 'date_created']
    list_filter = ['exercise_type', 'completed', 'difficulty_level']
    search_fields = ['user__username']
    readonly_fields = ['date_created', 'date_completed']
    date_hierarchy = 'date_created'


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'metric_name', 'metric_value', 'exercise_type', 'timestamp']
    list_filter = ['metric_name', 'exercise_type']
    search_fields = ['user__username']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'