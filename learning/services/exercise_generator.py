# learning/services/exercise_generator.py

from .llm_service import get_llm_service


class ExerciseGenerator:
    """Generate adaptive language learning exercises"""
    
    PROMPT_TEMPLATES = {
        'reading': {
            'en': """You are a language teacher.
Create a reading comprehension exercise for a {level} learner of {learning_language}.
Include a short text (80-120 words) about {goal_topic}, followed by 3 comprehension questions.
Output format:
Text:
[short text]

Questions:
1. [question 1]
2. [question 2]
3. [question 3]""",
            
            'ja': """あなたは言語教師です。
{learning_language}を学ぶ{level}レベルの学習者向けに読解練習を作成してください。
テーマは{goal_topic}にしてください。
80〜120語の短文と、3つの読解質問を出力してください。

出力形式:
本文:
[短文]

質問:
1. [質問1]
2. [質問2]
3. [質問3]"""
        },
        
        'listening': {
            'en': """You are a language teacher.
Create a listening comprehension exercise for a {level} learner of {learning_language}.
Write a short script (spoken dialogue, 5-6 sentences) about {goal_topic}.
Then, provide 3 multiple-choice questions to test understanding.
Output format:
Script:
[dialogue lines]

Questions:
1. [question] (A)... (B)... (C)...
2. [question] (A)... (B)... (C)...
3. [question] (A)... (B)... (C)...""",
            
            'ja': """あなたは言語教師です。
{learning_language}を学ぶ{level}レベルの学習者のためにリスニング練習を作成してください。
{goal_topic}に関する5〜6文の会話スクリプトを書き、その内容理解を確認する3つの選択問題を出力してください。
出力形式:
スクリプト:
[会話文]

質問:
1. [質問] (A)... (B)... (C)...
2. [質問] (A)... (B)... (C)...
3. [質問] (A)... (B)... (C)..."""
        },
        
        'speaking': {
            'en': """You are a speaking coach.
Create a speaking exercise for a {level} learner of {learning_language}.
Provide a conversation scenario, a role description for the learner, and 3 sample sentences to practice.
Then, ask one open-ended question to encourage the learner to respond freely.
Output format:
Scenario:
[context]

Your Role:
[learner role]

Practice Sentences:
1. [sentence 1]
2. [sentence 2]
3. [sentence 3]

Final Question:
[open-ended question]""",
            
            'ja': """あなたはスピーキングコーチです。
{learning_language}を学ぶ{level}レベルの学習者向けにスピーキング練習を作成してください。
会話シナリオ、学習者の役割、練習文3つ、自由回答を促す質問1つを提示してください。

出力形式:
シナリオ:
[内容]

あなたの役割:
[説明]

練習文:
1. [練習文1]
2. [練習文2]
3. [練習文3]

最後の質問:
[質問]"""
        }
    }
    
    def __init__(self, user_profile):
        self.user_profile = user_profile
        self.llm_service = get_llm_service(user_profile)
    
    def generate_exercise(self, exercise_type):
        """
        Generate an exercise based on user profile and type
        
        Args:
            exercise_type (str): 'reading', 'listening', or 'speaking'
            
        Returns:
            tuple: (prompt, llm_response)
        """
        # Get the appropriate prompt template
        template = self.PROMPT_TEMPLATES.get(exercise_type, {}).get(
            self.user_profile.preferred_language,
            self.PROMPT_TEMPLATES[exercise_type]['en']
        )
        
        # Format the prompt with user context
        prompt = self._format_prompt(template, exercise_type)
        
        # Generate the exercise using LLM
        response = self.llm_service.generate(prompt, max_tokens=800)
        
        return prompt, response
    
    def _format_prompt(self, template, exercise_type):
        """Format the prompt template with user-specific context"""
        
        # Extract topic from goals
        goal_topic = self._extract_topic_from_goals()
        
        # Map learning language to full name
        language_map = {
            'en': 'English',
            'ja': 'Japanese'
        }
        
        learning_language_full = language_map.get(
            self.user_profile.learning_language,
            self.user_profile.learning_language
        )
        
        # Format the template
        formatted_prompt = template.format(
            level=self.user_profile.level,
            learning_language=learning_language_full,
            goal_topic=goal_topic
        )
        
        return formatted_prompt
    
    def _extract_topic_from_goals(self):
        """Extract a relevant topic from user goals"""
        goals = self.user_profile.goals.lower()
        
        # Common topics based on keywords in goals
        topic_keywords = {
            'travel': 'travel and tourism',
            'business': 'business and work',
            'conversation': 'daily conversation',
            'grammar': 'grammar and sentence structure',
            'culture': 'culture and traditions',
            'food': 'food and dining',
            'shopping': 'shopping and services',
            'health': 'health and wellness',
        }
        
        for keyword, topic in topic_keywords.items():
            if keyword in goals:
                return topic
        
        # Default topic
        return 'everyday life'
    
    def get_exercise_instructions(self, exercise_type):
        """Get user-facing instructions for the exercise type"""
        instructions = {
            'reading': {
                'en': 'Read the text carefully and answer the comprehension questions.',
                'ja': '本文を注意深く読んで、理解度を確認する質問に答えてください。'
            },
            'listening': {
                'en': 'Listen to the audio (or read the script) and answer the questions.',
                'ja': '音声を聴いて（またはスクリプトを読んで）、質問に答えてください。'
            },
            'speaking': {
                'en': 'Practice the sample sentences, then answer the question using your voice or by typing.',
                'ja': '例文を練習してから、音声またはテキストで質問に答えてください。'
            }
        }
        
        return instructions.get(exercise_type, {}).get(
            self.user_profile.preferred_language,
            instructions[exercise_type]['en']
        )