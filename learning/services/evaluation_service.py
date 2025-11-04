# learning/services/evaluation_service.py

from .llm_service import get_llm_service
from ..models import UserProgress, Exercise
from django.utils import timezone


class EvaluationService:
    """Service for evaluating user answers and tracking progress"""
    
    def __init__(self, user_profile):
        self.user_profile = user_profile
        self.llm_service = get_llm_service(user_profile)
    
    def evaluate_exercise(self, exercise, user_answer):
        """
        Evaluate a completed exercise
        
        Args:
            exercise (Exercise): The exercise instance
            user_answer (str): User's answer
            
        Returns:
            dict: Evaluation results with scores and feedback
        """
        # Use LLM to evaluate the answer
        evaluation = self.llm_service.evaluate_answer(
            question=exercise.llm_response,
            user_answer=user_answer
        )
        
        # Update exercise with results
        exercise.user_answer = user_answer
        exercise.score = evaluation.get('overall', 0.0)
        exercise.feedback = self._generate_feedback(evaluation)
        exercise.completed = True
        exercise.date_completed = timezone.now()
        exercise.save()
        
        # Record progress metrics
        self._record_progress(exercise, evaluation)
        
        # Update user's overall progress score
        self._update_overall_progress()
        
        return {
            'score': exercise.score,
            'feedback': exercise.feedback,
            'evaluation': evaluation
        }
    
    def _generate_feedback(self, evaluation):
        """Generate human-readable feedback from evaluation scores"""
        overall = evaluation.get('overall', 0.0)
        accuracy = evaluation.get('accuracy', 0.0)
        fluency = evaluation.get('fluency', 0.0)
        completeness = evaluation.get('completeness', 0.0)
        
        feedback_parts = []
        
        # Overall assessment
        if overall >= 0.9:
            feedback_parts.append("Excellent work! 🌟")
        elif overall >= 0.7:
            feedback_parts.append("Good job! 👍")
        elif overall >= 0.5:
            feedback_parts.append("Nice effort! Keep practicing. 💪")
        else:
            feedback_parts.append("Keep working on it! Practice makes perfect. 📚")
        
        # Specific feedback
        if accuracy < 0.6:
            feedback_parts.append("Focus on accuracy - review the content carefully.")
        
        if fluency < 0.6:
            feedback_parts.append("Work on fluency - practice expressing ideas smoothly.")
        
        if completeness < 0.6:
            feedback_parts.append("Try to provide more complete answers.")
        
        return " ".join(feedback_parts)
    
    def _record_progress(self, exercise, evaluation):
        """Record progress metrics for analytics"""
        # Record overall score
        UserProgress.objects.create(
            user=exercise.user,
            metric_name='overall_score',
            metric_value=evaluation.get('overall', 0.0),
            exercise_type=exercise.exercise_type
        )
        
        # Record individual metrics
        for metric in ['accuracy', 'fluency', 'completeness']:
            if metric in evaluation:
                UserProgress.objects.create(
                    user=exercise.user,
                    metric_name=metric,
                    metric_value=evaluation[metric],
                    exercise_type=exercise.exercise_type
                )
    
    def _update_overall_progress(self):
        """Update the user's overall progress score"""
        # Get recent completed exercises
        recent_exercises = Exercise.objects.filter(
            user=self.user_profile.user,
            completed=True
        ).order_by('-date_completed')[:10]
        
        if recent_exercises:
            # Calculate average score
            total_score = sum(ex.score for ex in recent_exercises)
            avg_score = total_score / len(recent_exercises)
            
            # Update profile
            self.user_profile.progress_score = avg_score
            self.user_profile.save()
    
    def get_progress_summary(self):
        """
        Get a summary of user's progress
        
        Returns:
            dict: Progress summary with statistics
        """
        user = self.user_profile.user
        
        # Get completed exercises count
        total_exercises = Exercise.objects.filter(user=user, completed=True).count()
        
        # Get exercises by type
        reading_count = Exercise.objects.filter(
            user=user, 
            exercise_type='reading', 
            completed=True
        ).count()
        
        listening_count = Exercise.objects.filter(
            user=user, 
            exercise_type='listening', 
            completed=True
        ).count()
        
        speaking_count = Exercise.objects.filter(
            user=user, 
            exercise_type='speaking', 
            completed=True
        ).count()
        
        # Get average scores by type
        avg_scores = {}
        for ex_type in ['reading', 'listening', 'speaking']:
            exercises = Exercise.objects.filter(
                user=user,
                exercise_type=ex_type,
                completed=True
            )
            if exercises:
                avg_scores[ex_type] = sum(ex.score for ex in exercises) / len(exercises)
            else:
                avg_scores[ex_type] = 0.0
        
        # Get recent progress trends
        recent_progress = UserProgress.objects.filter(
            user=user,
            metric_name='overall_score'
        ).order_by('-timestamp')[:20]
        
        progress_data = [
            {
                'timestamp': p.timestamp.isoformat(),
                'value': p.metric_value,
                'type': p.exercise_type
            }
            for p in recent_progress
        ]
        
        return {
            'total_exercises': total_exercises,
            'exercises_by_type': {
                'reading': reading_count,
                'listening': listening_count,
                'speaking': speaking_count,
            },
            'average_scores': avg_scores,
            'overall_progress': self.user_profile.progress_score,
            'progress_data': progress_data,
        }