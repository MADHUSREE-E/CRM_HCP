"""
Language Processing Module for Multi-Language Support
Supports: Telugu, English, Hindi
Provides language detection, translation, and text processing utilities.
"""

import os
from typing import Dict, Tuple, Optional
from enum import Enum
import re
from dotenv import load_dotenv

load_dotenv()

# Try to import language detection and translation libraries
try:
    from langdetect import detect, DetectorFactory
    DetectorFactory.seed = 0  # For consistent results
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False
    print("Warning: langdetect not installed. Language detection will be limited.")

try:
    from google.cloud import translate_v2
    GOOGLE_TRANSLATE_AVAILABLE = True
except ImportError:
    GOOGLE_TRANSLATE_AVAILABLE = False
    print("Warning: Google Cloud Translation not available. Using fallback translation.")

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


class Language(Enum):
    """Supported languages"""
    ENGLISH = "en"
    TELUGU = "te"
    HINDI = "hi"


class LanguageDetector:
    """Detects language of input text"""
    
    SUPPORTED_LANGS = {Language.ENGLISH.value, Language.TELUGU.value, Language.HINDI.value}
    
    # Common Telugu words for pattern matching
    TELUGU_WORDS = {
        'ఛీ', 'ఏమ', 'ఏది', 'ఇది', 'ఈ', 'అది', 'ఆ', 'అవి', 'వీ', 'ఆయన', 
        'ఆమె', 'వారు', 'నేను', 'నీవు', 'మీరు', 'చేసారు', 'చేశారు', 'ఉన్నారు',
        'ఉండిన', 'ఎన్ని', 'ఎక్కువ', 'తక్కువ', 'చిన్న', 'పెద్ద', 'డాక్టర్',
        'ఆసుపత్రి', 'రోగి', 'మందు', 'చిట్కా', 'కలిసిన', 'మీట్', 'సమావేశం'
    }
    
    # Common Hindi words for pattern matching
    HINDI_WORDS = {
        'क', 'ख', 'ग', 'अ', 'आ', 'इ', 'ई', 'उ', 'ऊ', 'ए', 'ऐ', 'ओ', 'औ',
        'यह', 'वह', 'मैं', 'आप', 'हम', 'वे', 'है', 'हैं', 'था', 'थे', 'होना',
        'करना', 'डॉक्टर', 'अस्पताल', 'रोगी', 'दवा', 'मिलना', 'बात', 'चर्चा'
    }
    
    @staticmethod
    def detect_language(text: str) -> Tuple[Language, float]:
        """
        Detect the language of input text
        Returns: (Language, confidence_score)
        """
        if not text or len(text.strip()) < 2:
            return Language.ENGLISH, 0.5
        
        # Method 1: Pattern-based detection for Telugu and Hindi
        telugu_count = sum(1 for char in text if '\u0c00' <= char <= '\u0c7f')
        hindi_count = sum(1 for char in text if '\u0900' <= char <= '\u097f')
        
        total_chars = len(text)
        telugu_ratio = telugu_count / total_chars if total_chars > 0 else 0
        hindi_ratio = hindi_count / total_chars if total_chars > 0 else 0
        
        # If significant Telugu characters found
        if telugu_ratio > 0.3:
            return Language.TELUGU, min(0.95, telugu_ratio * 1.2)
        
        # If significant Hindi characters found
        if hindi_ratio > 0.3:
            return Language.HINDI, min(0.95, hindi_ratio * 1.2)
        
        # Method 2: Use langdetect if available
        if LANGDETECT_AVAILABLE:
            try:
                detected = detect(text)
                confidence = 0.8
                if detected in LanguageDetector.SUPPORTED_LANGS:
                    lang = Language(detected)
                    return lang, confidence
                # If detected language not supported, try to infer from text patterns
            except Exception as e:
                print(f"Langdetect error: {e}")
        
        # Method 3: Keyword-based fallback
        lower_text = text.lower()
        
        # Telugu keywords
        telugu_keywords = ['మీట్', 'చేసారు', 'ఆసుపత్రి', 'డాక్టర్', 'అని']
        telugu_score = sum(1 for kw in telugu_keywords if kw in text)
        
        # Hindi keywords
        hindi_keywords = ['मीट', 'किया', 'अस्पताल', 'डॉक्टर', 'ने']
        hindi_score = sum(1 for kw in hindi_keywords if kw in text)
        
        if telugu_score > hindi_score:
            return Language.TELUGU, 0.6
        elif hindi_score > 0:
            return Language.HINDI, 0.6
        
        # Default to English
        return Language.ENGLISH, 0.5
    
    @staticmethod
    def detect_mixed_language(text: str) -> Dict[Language, float]:
        """
        Detect multiple languages in text and return confidence scores for each
        """
        result = {Language.ENGLISH: 0, Language.TELUGU: 0, Language.HINDI: 0}
        
        # Count characters by script
        telugu_count = sum(1 for char in text if '\u0c00' <= char <= '\u0c7f')
        hindi_count = sum(1 for char in text if '\u0900' <= char <= '\u097f')
        english_count = sum(1 for char in text if ord(char) < 128 and char.isalnum())
        
        total = max(telugu_count + hindi_count + english_count, 1)
        
        result[Language.TELUGU] = telugu_count / total
        result[Language.HINDI] = hindi_count / total
        result[Language.ENGLISH] = english_count / total
        
        return result


class LanguageTranslator:
    """Translates text between supported languages"""
    
    def __init__(self):
        self.google_translate_client = None
        if GOOGLE_TRANSLATE_AVAILABLE:
            try:
                self.google_translate_client = translate_v2.Client()
            except Exception as e:
                print(f"Google Translate init error: {e}")
    
    def translate(self, text: str, source_lang: Language, target_lang: Language = Language.ENGLISH) -> str:
        """
        Translate text from source language to target language
        Returns: Translated text or original text if translation fails
        """
        if source_lang == target_lang or not text:
            return text
        
        # Try Google Translate first
        if self.google_translate_client:
            try:
                result = self.google_translate_client.translate_text(
                    text,
                    source_language=source_lang.value,
                    target_language=target_lang.value
                )
                return result.get('translatedText', text)
            except Exception as e:
                print(f"Google Translate error: {e}")
        
        # Fallback to LibreTranslate API (free, no auth needed)
        return self._translate_with_libre_translate(text, source_lang, target_lang)
    
    def _translate_with_libre_translate(
        self, 
        text: str, 
        source_lang: Language, 
        target_lang: Language
    ) -> str:
        """
        Fallback translation using LibreTranslate API (free service)
        """
        if not REQUESTS_AVAILABLE:
            return text
        
        try:
            # Map language enums to LibreTranslate codes
            lang_map = {
                Language.ENGLISH: "en",
                Language.TELUGU: "te",
                Language.HINDI: "hi"
            }
            
            url = "https://libretranslate.de/translate"
            payload = {
                "q": text,
                "source": lang_map[source_lang],
                "target": lang_map[target_lang]
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                result = response.json()
                return result.get("translatedText", text)
        except Exception as e:
            print(f"LibreTranslate error: {e}")
        
        # If all translation methods fail, return original text
        return text
    
    def batch_translate(
        self, 
        texts: list, 
        source_lang: Language, 
        target_lang: Language = Language.ENGLISH
    ) -> list:
        """Translate multiple texts at once"""
        return [self.translate(text, source_lang, target_lang) for text in texts]


class LanguageProcessor:
    """Main processor combining detection and translation"""
    
    def __init__(self):
        self.detector = LanguageDetector()
        self.translator = LanguageTranslator()
    
    def process_input(self, text: str) -> Dict:
        """
        Process input text: detect language and translate to English
        Returns: {
            'original_text': str,
            'detected_language': Language,
            'confidence': float,
            'translated_text': str,
            'is_translated': bool
        }
        """
        detected_lang, confidence = self.detector.detect_language(text)
        
        # Translate to English if not already in English
        translated_text = self.translator.translate(text, detected_lang, Language.ENGLISH)
        is_translated = detected_lang != Language.ENGLISH
        
        return {
            'original_text': text,
            'detected_language': detected_lang.value,
            'language_name': detected_lang.name,
            'confidence': confidence,
            'translated_text': translated_text,
            'is_translated': is_translated
        }
    
    def process_extracted_fields(self, fields: dict, target_language: Language = Language.ENGLISH) -> dict:
        """
        Process extracted form fields and translate to target language if needed
        """
        if target_language == Language.ENGLISH:
            return fields
        
        translated_fields = fields.copy()
        
        # Fields that should be translated
        translatable_fields = [
            'hcp_name', 'location', 'topics_discussed', 'objectives', 'notes',
            'ai_summary', 'follow_up_actions', 'next_steps'
        ]
        
        for field in translatable_fields:
            if field in translated_fields and translated_fields[field]:
                value = translated_fields[field]
                if isinstance(value, str):
                    translated_fields[field] = self.translator.translate(
                        value, Language.ENGLISH, target_language
                    )
                elif isinstance(value, list):
                    translated_fields[field] = [
                        self.translator.translate(item, Language.ENGLISH, target_language)
                        for item in value if isinstance(item, str)
                    ]
        
        return translated_fields


# Global instance
_language_processor = None


def get_language_processor() -> LanguageProcessor:
    """Get or create global language processor instance"""
    global _language_processor
    if _language_processor is None:
        _language_processor = LanguageProcessor()
    return _language_processor
