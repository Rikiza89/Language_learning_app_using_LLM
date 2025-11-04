# learning/urls.py

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home and authentication
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='learning/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Survey and settings
    path('survey/', views.survey, name='survey'),
    path('settings/', views.settings_view, name='settings'),
    
    # Main dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Exercises
    path('exercise/<str:exercise_type>/', views.exercise, name='exercise'),
    path('exercise/detail/<int:exercise_id>/', views.exercise_detail, name='exercise_detail'),
    path('exercise/result/<int:exercise_id>/', views.exercise_result, name='exercise_result'),
    path('exercise/delete/<int:exercise_id>/', views.delete_exercise, name='delete_exercise'),
    
    # API endpoints
    path('api/progress/', views.progress_data, name='progress_data'),
]