# learning/services/llm_service.py

import requests
import os
import json
from django.conf import settings

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class LLMService:
    """Service for handling LLM interactions (Ollama and Gemini)"""
    
    def __init__(self, mode='ollama'):
        self.mode = mode
        self.ollama_url = settings.OLLAMA_URL
        
        if mode == 'gemini' and GEMINI_AVAILABLE:
            api_key = settings.GEMINI_API_KEY
            if api_key:
                genai.configure(api_key=api_key)
            else:
                raise ValueError("GEMINI_API_KEY not set in environment")
    
    def generate(self, prompt, max_tokens=1000):
        """
        Generate text using the selected LLM
        
        Args:
            prompt (str): The prompt to send to the LLM
            max_tokens (int): Maximum tokens to generate
            
        Returns:
            str: Generated text response
        """
        try:
            if self.mode == 'ollama':
                return self._generate_from_ollama(prompt, max_tokens)
            elif self.mode == 'gemini':
                return self._generate_from_gemini(prompt, max_tokens)
            else:
                raise ValueError(f"Invalid LLM mode: {self.mode}")
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _generate_from_ollama(self, prompt, max_tokens=1000):
        """Generate text using local Ollama"""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": "llama3.2:1b",
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens
                    }
                },
                timeout=60
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "No response generated")
        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to Ollama. Make sure Ollama is running on localhost:11434"
        except requests.exceptions.Timeout:
            return "Error: Request to Ollama timed out"
        except Exception as e:
            return f"Error with Ollama: {str(e)}"
    
    def _generate_from_gemini(self, prompt, max_tokens=1000):
        """Generate text using Google Gemini"""
        if not GEMINI_AVAILABLE:
            return "Error: google-generativeai package not installed"
        
        try:
            model = genai.GenerativeModel("gemini-2.0-flash")
            response = model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    max_output_tokens=max_tokens,
                    temperature=0.7,
                )
            )
            return response.text
        except Exception as e:
            return f"Error with Gemini: {str(e)}"
    
    def evaluate_answer(self, question, user_answer, expected_answer=None):
        """
        Evaluate a user's answer using LLM
        
        Args:
            question (str): The original question
            user_answer (str): User's answer
            expected_answer (str, optional): Expected answer for comparison
            
        Returns:
            dict: Evaluation results with scores
        """
        evaluation_prompt = f"""Evaluate the following student answer based on accuracy, fluency, and completeness.
Respond ONLY with a valid JSON object in this exact format:
{{"accuracy": 0.8, "fluency": 0.9, "completeness": 0.7, "overall": 0.8}}

Question: {question}
Answer: {user_answer}
"""
        
        if expected_answer:
            evaluation_prompt += f"\nExpected answer: {expected_answer}"
        
        evaluation_prompt += "\n\nProvide scores between 0 and 1. Respond with ONLY the JSON object, no other text."
        
        response = self.generate(evaluation_prompt, max_tokens=200)
        
        try:
            # Try to extract JSON from response
            response_clean = response.strip()
            if '```json' in response_clean:
                response_clean = response_clean.split('```json')[1].split('```')[0]
            elif '```' in response_clean:
                response_clean = response_clean.split('```')[1].split('```')[0]
            
            evaluation = json.loads(response_clean)
            
            # Validate the structure
            required_keys = ['accuracy', 'fluency', 'completeness', 'overall']
            if all(key in evaluation for key in required_keys):
                return evaluation
            else:
                # Return default scores if structure is invalid
                return {
                    'accuracy': 0.5,
                    'fluency': 0.5,
                    'completeness': 0.5,
                    'overall': 0.5
                }
        except (json.JSONDecodeError, IndexError):
            # Return default scores if JSON parsing fails
            return {
                'accuracy': 0.5,
                'fluency': 0.5,
                'completeness': 0.5,
                'overall': 0.5
            }


def get_llm_service(user_profile=None):
    """
    Factory function to get the appropriate LLM service
    
    Args:
        user_profile: UserProfile instance (optional)
        
    Returns:
        LLMService: Configured LLM service instance
    """
    if user_profile:
        mode = user_profile.llm_mode
    else:
        mode = settings.LLM_MODE
    
    return LLMService(mode=mode)