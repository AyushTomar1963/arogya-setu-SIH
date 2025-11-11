# translator.py
import os
from google.cloud import translate_v2 as translate

class TranslationService:
    def __init__(self, project_id="project-api-465507"):
        # EXPLICITLY set the project ID
        self.project_id = project_id
        
        # Set environment variable to force project selection
        os.environ["GOOGLE_CLOUD_PROJECT"] = self.project_id
        os.environ["CLOUDSDK_CORE_PROJECT"] = self.project_id
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.expanduser("~/.config/gcloud/application_default_credentials.json")
        try:
            # Initialize with explicit project
            self.translate_client = translate.Client(project=self.project_id)
            print(f"✓ Translation service initialized for project: {self.project_id}")
        except Exception as e:
            print(f"❌ Error initializing translation service: {e}")
            raise
    
    def detect_language(self, text: str) -> str:
        """Detect the language of input text"""
        try:
            result = self.translate_client.detect_language(text)
            detected_lang = result['language']
            confidence = result['confidence']
            print(f"Detected language: {detected_lang} (confidence: {confidence}) [Project: {self.project_id}]")
            return detected_lang
        except Exception as e:
            print(f"Error detecting language: {e}")
            return 'en'  # Default to English if detection fails
    
    def translate_to_english(self, text: str, source_language: str = None) -> str:
        """Translate text to English for RAG processing"""
        try:
            # If source language not provided, detect it
            if not source_language:
                source_language = self.detect_language(text)
            
            # If already in English, return as-is
            if source_language == 'en':
                return text
            
            # Translate to English
            result = self.translate_client.translate(
                text, 
                target_language='en', 
                source_language=source_language,
                model='base'  # Use base model to avoid quota issues
            )
            translated_text = result['translatedText']
            print(f"Translated to English: '{text}' -> '{translated_text}' [Project: {self.project_id}]")
            return translated_text
            
        except Exception as e:
            print(f"Error translating to English: {e}")
            return text  # Return original text if translation fails
    
    def translate_to_hindi(self, text: str) -> str:
        """Translate English response back to Hindi"""
        try:
            result = self.translate_client.translate(
                text, 
                target_language='hi',  # 'hi' is the language code for Hindi
                source_language='en',
                model='base'  # Use base model to avoid quota issues
            )
            translated_text = result['translatedText']
            print(f"Translated to Hindi: '{text}' -> '{translated_text}' [Project: {self.project_id}]")
            return translated_text
            
        except Exception as e:
            print(f"Error translating to Hindi: {e}")
            return text  # Return original text if translation fails

    def is_hindi_text(self, text: str) -> bool:
        """Check if text is in Hindi"""
        detected_lang = self.detect_language(text)
        return detected_lang == 'hi'
