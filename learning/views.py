# learning/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json

from .models import UserProfile, Exercise, UserProgress
from .forms import SignUpForm, SurveyForm, SettingsForm, ExerciseAnswerForm
from .services.exercise_generator import ExerciseGenerator
from .services.evaluation_service import EvaluationService


def home(request):
    """Home page view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'learning/home.html')


def signup(request):
    """User registration view"""
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! Please complete the survey.')
            return redirect('survey')
    else:
        form = SignUpForm()
    return render(request, 'learning/signup.html', {'form': form})


@login_required
def survey(request):
    """Initial survey for new users"""
    profile = request.user.profile
    
    if request.method == 'POST':
        form = SurveyForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('dashboard')
    else:
        form = SurveyForm(instance=profile)
    
    return render(request, 'learning/survey.html', {'form': form})


@login_required
def dashboard(request):
    """Main dashboard view"""
    profile = request.user.profile
    evaluation_service = EvaluationService(profile)
    progress_summary = evaluation_service.get_progress_summary()
    
    # Get recent exercises
    recent_exercises = Exercise.objects.filter(
        user=request.user
    ).order_by('-date_created')[:5]
    
    context = {
        'profile': profile,
        'progress_summary': progress_summary,
        'recent_exercises': recent_exercises,
    }
    
    return render(request, 'learning/dashboard.html', context)


@login_required
def exercise(request, exercise_type):
    """Exercise view - generate and display exercises"""
    if exercise_type not in ['reading', 'listening', 'speaking']:
        messages.error(request, 'Invalid exercise type.')
        return redirect('dashboard')
    
    profile = request.user.profile
    
    # Check if we need to generate a new exercise
    if request.method == 'GET' and 'generate' in request.GET:
        # Generate new exercise
        generator = ExerciseGenerator(profile)
        prompt, response = generator.generate_exercise(exercise_type)
        
        # Create exercise record
        exercise_obj = Exercise.objects.create(
            user=request.user,
            exercise_type=exercise_type,
            prompt=prompt,
            llm_response=response,
            difficulty_level=profile.level
        )
        
        return redirect('exercise_detail', exercise_id=exercise_obj.id)
    
    # Get the most recent incomplete exercise of this type
    exercise_obj = Exercise.objects.filter(
        user=request.user,
        exercise_type=exercise_type,
        completed=False
    ).order_by('-date_created').first()
    
    if not exercise_obj:
        # Generate a new one
        generator = ExerciseGenerator(profile)
        prompt, response = generator.generate_exercise(exercise_type)
        
        exercise_obj = Exercise.objects.create(
            user=request.user,
            exercise_type=exercise_type,
            prompt=prompt,
            llm_response=response,
            difficulty_level=profile.level
        )
    
    return redirect('exercise_detail', exercise_id=exercise_obj.id)


@login_required
def exercise_detail(request, exercise_id):
    """View and submit answers for a specific exercise"""
    exercise_obj = get_object_or_404(Exercise, id=exercise_id, user=request.user)
    profile = request.user.profile
    
    if request.method == 'POST':
        form = ExerciseAnswerForm(request.POST)
        if form.is_valid():
            user_answer = form.cleaned_data['answer']
            
            # Evaluate the answer
            evaluation_service = EvaluationService(profile)
            result = evaluation_service.evaluate_exercise(exercise_obj, user_answer)
            
            messages.success(request, f'Exercise completed! Score: {result["score"]:.1%}')
            return redirect('exercise_result', exercise_id=exercise_obj.id)
    else:
        form = ExerciseAnswerForm()
    
    # Get instructions
    generator = ExerciseGenerator(profile)
    instructions = generator.get_exercise_instructions(exercise_obj.exercise_type)
    
    context = {
        'exercise': exercise_obj,
        'form': form,
        'instructions': instructions,
    }
    
    return render(request, 'learning/exercise.html', context)


@login_required
def exercise_result(request, exercise_id):
    """Display exercise results"""
    exercise_obj = get_object_or_404(Exercise, id=exercise_id, user=request.user)
    
    if not exercise_obj.completed:
        messages.warning(request, 'This exercise has not been completed yet.')
        return redirect('exercise_detail', exercise_id=exercise_id)
    
    context = {
        'exercise': exercise_obj,
    }
    
    return render(request, 'learning/result.html', context)


@login_required
def settings_view(request):
    """User settings view"""
    profile = request.user.profile
    
    if request.method == 'POST':
        form = SettingsForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Settings updated successfully!')
            return redirect('settings')
    else:
        form = SettingsForm(instance=profile)
    
    context = {
        'form': form,
        'profile': profile,
    }
    
    return render(request, 'learning/settings.html', context)


@login_required
def progress_data(request):
    """API endpoint for progress data (JSON)"""
    profile = request.user.profile
    evaluation_service = EvaluationService(profile)
    progress_summary = evaluation_service.get_progress_summary()
    
    return JsonResponse(progress_summary)


@login_required
@require_POST
def delete_exercise(request, exercise_id):
    """Delete an exercise"""
    exercise_obj = get_object_or_404(Exercise, id=exercise_id, user=request.user)
    exercise_type = exercise_obj.exercise_type
    exercise_obj.delete()
    
    messages.success(request, 'Exercise deleted successfully.')
    return redirect('dashboard')


def logout_view(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')