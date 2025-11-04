# learning/services/__init__.py

"""
Services package for the language learning application.

This package contains:
- llm_service: Interface for LLM interactions (Ollama and Gemini)
- exercise_generator: Generate adaptive learning exercises
- evaluation_service: Evaluate user answers and track progress
"""

from .llm_service import LLMService, get_llm_service
from .exercise_generator import ExerciseGenerator
from .evaluation_service import EvaluationService

__all__ = [
    'LLMService',
    'get_llm_service',
    'ExerciseGenerator',
    'EvaluationService',
]