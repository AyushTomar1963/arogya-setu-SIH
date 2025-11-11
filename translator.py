"""
Translation Service for Arogya Sahayak
Handles Hindi <-> English translation using Google Cloud Translation API
"""

import os
import sys
from google.cloud import translate_v2 as translate


class TranslationService:
    """Wrapper for Google Cloud Translation API"""

    def __init__(self, project_id="project-api-465507"):
        """
        Initialize translation service

        Args:
            project_id: Google Cloud project ID
        """
        self.project_id = project_id

        # Set up credentials path
        if sys.platform.startswith('win') and os.getenv('APPDATA'):
            cred_path = os.path.join(
                os.getenv('APPDATA'),
                'gcloud',
                'application_default_credentials.json'
            )
        else:
            cred_path = os.path.expanduser(
                "~/.config/gcloud/application_default_credentials.json"
            )

        # Configure environment
        os.environ["GOOGLE_CLOUD_PROJECT"] = self.project_id
        os.environ["CLOUDSDK_CORE_PROJECT"] = self.project_id
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cred_path

        try:
            self.translate_client = translate.Client(project=self.project_id)
            print(f"✓ Translation service initialized")
        except Exception as e:
            print(f"❌ Error initializing translation service: {e}")
            raise

    def detect_language(self, text: str) -> str:
        """
        Detect the language of input text

        Args:
            text: Text to analyze

        Returns:
            Language code (e.g., 'en', 'hi')
        """
        try:
            result = self.translate_client.detect_language(text)
            detected_lang = result['language']
            confidence = result['confidence']
            print(f"Detected: {detected_lang} (confidence: {confidence:.2f})")
            return detected_lang
        except Exception as e:
            print(f"Error detecting language: {e}")
            return 'en'

    def translate_to_english(self, text: str, source_language: str = None) -> str:
        """
        Translate text to English

        Args:
            text: Text to translate
            source_language: Source language code (auto-detect if None)

        Returns:
            Translated text in English
        """
        try:
            if not source_language:
                source_language = self.detect_language(text)

            if source_language == 'en':
                return text

            result = self.translate_client.translate(
                text,
                target_language='en',
                source_language=source_language,
                model='base'
            )

            translated_text = result['translatedText']
            print(f"Translated to EN: {text[:50]}... -> {translated_text[:50]}...")
            return translated_text

        except Exception as e:
            print(f"Error translating to English: {e}")
            return text

    def translate_to_hindi(self, text: str) -> str:
        """
        Translate English text to Hindi

        Args:
            text: English text to translate

        Returns:
            Translated text in Hindi
        """
        try:
            result = self.translate_client.translate(
                text,
                target_language='hi',
                source_language='en',
                model='base'
            )

            translated_text = result['translatedText']
            print(f"Translated to HI: {text[:50]}... -> {translated_text[:50]}...")
            return translated_text

        except Exception as e:
            print(f"Error translating to Hindi: {e}")
            return text

    def is_hindi_text(self, text: str) -> bool:
        """
        Check if text is in Hindi

        Args:
            text: Text to check

        Returns:
            True if text is Hindi, False otherwise
        """
        detected_lang = self.detect_language(text)
        return detected_lang == 'hi'


if __name__ == "__main__":
    # Test the translation service
    try:
        translator = TranslationService()

        # Test English to Hindi
        en_text = "Hello, how are you?"
        hi_text = translator.translate_to_hindi(en_text)
        print(f"\nEN -> HI: {en_text} -> {hi_text}")

        # Test Hindi to English
        hi_text = "नमस्ते, आप कैसे हैं?"
        en_text = translator.translate_to_english(hi_text)
        print(f"\nHI -> EN: {hi_text} -> {en_text}")

        print("\n✓ Translation service test successful")

    except Exception as e:
        print(f"\n❌ Translation service test failed: {e}")
