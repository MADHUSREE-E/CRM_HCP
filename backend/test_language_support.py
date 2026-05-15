"""
Integration tests for multi-language support in the HCP CRM application.

This test file demonstrates:
1. Language detection accuracy
2. Translation functionality
3. Form field extraction in multiple languages
4. End-to-end chat processing with language support
"""

import unittest
from unittest.mock import patch, MagicMock
from app.utils.language_processor import (
    LanguageDetector,
    LanguageTranslator,
    LanguageProcessor,
    Language,
)


class TestLanguageDetector(unittest.TestCase):
    """Tests for language detection functionality."""

    def setUp(self):
        self.detector = LanguageDetector()

    def test_english_detection(self):
        """Test detection of English text."""
        text = "Met Dr. Patel at Apollo Hospital today at 2pm."
        lang, confidence = self.detector.detect_language(text)
        self.assertEqual(lang, Language.ENGLISH)
        self.assertGreater(confidence, 0.5)

    def test_telugu_detection(self):
        """Test detection of Telugu text."""
        # Telugu: "I met Dr. Rajesh today"
        text = "నేను ఈ రోజు డాక్టర్ రాజేష్‌ను కలిసాను"
        lang, confidence = self.detector.detect_language(text)
        self.assertEqual(lang, Language.TELUGU)
        self.assertGreater(confidence, 0.5)

    def test_hindi_detection(self):
        """Test detection of Hindi text."""
        # Hindi: "I met Dr. Vaishnavi today"
        text = "मैं आज डॉ. वैष्णवी से मिला"
        lang, confidence = self.detector.detect_language(text)
        self.assertEqual(lang, Language.HINDI)
        self.assertGreater(confidence, 0.5)

    def test_mixed_language_detection(self):
        """Test detection of mixed language text."""
        # Mix of English and Telugu
        text = "Met Dr. Rajesh - నేను సిటీ హాస్పిటల్‌లో కలిసాను"
        lang, confidence = self.detector.detect_language(text)
        # Should detect based on dominant language
        self.assertIn(lang, [Language.ENGLISH, Language.TELUGU])

    def test_empty_string_handling(self):
        """Test handling of empty strings."""
        lang, confidence = self.detector.detect_language("")
        self.assertEqual(lang, Language.ENGLISH)
        self.assertLessEqual(confidence, 0.5)

    def test_short_text_handling(self):
        """Test handling of very short text."""
        lang, confidence = self.detector.detect_language("hi")
        # Should not crash
        self.assertIsInstance(lang, Language)
        self.assertIsInstance(confidence, float)


class TestLanguageTranslator(unittest.TestCase):
    """Tests for language translation functionality."""

    def setUp(self):
        self.translator = LanguageTranslator()

    def test_english_to_english_no_translation(self):
        """Test that English to English doesn't translate."""
        text = "Met Dr. Patel at hospital"
        result = self.translator.translate(text, Language.ENGLISH, Language.ENGLISH)
        self.assertEqual(result, text)

    def test_empty_text_translation(self):
        """Test translation of empty text."""
        result = self.translator.translate("", Language.TELUGU, Language.ENGLISH)
        self.assertEqual(result, "")

    @patch('app.utils.language_processor.requests.post')
    def test_libre_translate_api_call(self, mock_post):
        """Test LibreTranslate API integration."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'translatedText': 'I met Dr. Rajesh'
        }
        mock_post.return_value = mock_response

        result = self.translator._translate_with_libre_translate(
            "నేను డాక్టర్ రాజేష్‌ను కలిసాను",
            Language.TELUGU,
            Language.ENGLISH
        )
        
        self.assertIsNotNone(result)
        mock_post.assert_called_once()

    @patch('app.utils.language_processor.requests.post')
    def test_translation_failure_fallback(self, mock_post):
        """Test fallback when translation fails."""
        mock_post.side_effect = Exception("API Error")
        
        text = "Telugu text"
        result = self.translator._translate_with_libre_translate(
            text,
            Language.TELUGU,
            Language.ENGLISH
        )
        
        # Should return original text on failure
        self.assertEqual(result, text)

    def test_batch_translation(self):
        """Test batch translation of multiple texts."""
        texts = ["Hello", "నమస్తే", "नमस्ते"]
        results = self.translator.batch_translate(
            texts,
            Language.ENGLISH,
            Language.ENGLISH
        )
        
        self.assertEqual(len(results), len(texts))
        self.assertIsInstance(results, list)


class TestLanguageProcessor(unittest.TestCase):
    """Tests for the main language processor."""

    def setUp(self):
        self.processor = LanguageProcessor()

    def test_english_input_processing(self):
        """Test processing of English input."""
        text = "Met Dr. Patel at hospital today"
        result = self.processor.process_input(text)
        
        self.assertEqual(result['detected_language'], 'en')
        self.assertEqual(result['original_text'], text)
        self.assertFalse(result['is_translated'])
        self.assertGreater(result['confidence'], 0.5)

    def test_telugu_input_processing(self):
        """Test processing of Telugu input."""
        text = "డాక్టర్ రాజేష్‌ను నేను కలిసాను"
        result = self.processor.process_input(text)
        
        self.assertEqual(result['detected_language'], 'te')
        self.assertEqual(result['original_text'], text)
        # May or may not translate depending on service availability
        self.assertIsNotNone(result['translated_text'])

    def test_hindi_input_processing(self):
        """Test processing of Hindi input."""
        text = "मैं डॉ. वैष्णवी से अस्पताल में मिला"
        result = self.processor.process_input(text)
        
        self.assertEqual(result['detected_language'], 'hi')
        self.assertEqual(result['original_text'], text)
        self.assertIsNotNone(result['translated_text'])

    def test_process_input_structure(self):
        """Test that process_input returns correct structure."""
        result = self.processor.process_input("Test input")
        
        expected_keys = [
            'original_text',
            'detected_language',
            'language_name',
            'confidence',
            'translated_text',
            'is_translated'
        ]
        
        for key in expected_keys:
            self.assertIn(key, result)

    def test_extracted_fields_processing(self):
        """Test processing of extracted fields."""
        fields = {
            'hcp_name': 'Dr. Patel',
            'location': 'Apollo Hospital',
            'topics_discussed': 'Discussed cardivex efficacy',
        }
        
        # Process for English (no translation)
        result = self.processor.process_extracted_fields(fields, Language.ENGLISH)
        
        self.assertEqual(result['hcp_name'], 'Dr. Patel')
        self.assertEqual(result['location'], 'Apollo Hospital')


class TestIntegrationScenarios(unittest.TestCase):
    """Integration tests simulating real-world scenarios."""

    def setUp(self):
        self.processor = LanguageProcessor()

    def test_scenario_telugu_interaction_logging(self):
        """Test end-to-end Telugu interaction logging scenario."""
        # User describes interaction in Telugu
        user_input = "రోజు సుబ్బారమయ్య డాక్టర్‌ను సిటీ హాస్పిటల్‌లో కలిసాను. సকాలు 10 గంటలకు కలిసాను. కార్డివెక్స్ మందు గురించి చర్చ చేసాను."
        
        # Process input
        result = self.processor.process_input(user_input)
        
        # Verify detection
        self.assertIn(result['detected_language'], ['te', 'en'])
        self.assertEqual(result['original_text'], user_input)
        
        # Verify translation occurred
        if result['is_translated']:
            self.assertNotEqual(result['translated_text'], user_input)
            self.assertIsNotNone(result['translated_text'])

    def test_scenario_hindi_correction(self):
        """Test end-to-end Hindi correction scenario."""
        # User wants to correct something in Hindi
        correction_input = "समय 2 बजे था, 10 नहीं"
        
        # Process input
        result = self.processor.process_input(correction_input)
        
        # Verify detection
        self.assertEqual(result['detected_language'], 'hi')
        
        # Verify we can extract information
        self.assertIsNotNone(result['translated_text'])

    def test_scenario_english_interaction(self):
        """Test end-to-end English interaction scenario."""
        user_input = "Met Dr. Patel at City Hospital at 2pm today. Discussed Cardivex efficacy with her team. Shared 3 brochures and 5 samples."
        
        result = self.processor.process_input(user_input)
        
        # English should be detected
        self.assertEqual(result['detected_language'], 'en')
        # Should not need translation
        self.assertFalse(result['is_translated'])
        self.assertEqual(result['translated_text'], user_input)

    def test_scenario_multiple_language_messages_in_session(self):
        """Test handling multiple languages in same chat session."""
        messages = [
            ("Met Dr. Patel at hospital", Language.ENGLISH),
            ("డాక్టర్ రాజేష్‌ను కలిసాను", Language.TELUGU),
            ("मैं डॉ. वैष्णवी से मिला", Language.HINDI),
            ("Change the time to 4pm", Language.ENGLISH),
        ]
        
        results = []
        for text, _ in messages:
            result = self.processor.process_input(text)
            results.append(result)
        
        # Verify we got results for all messages
        self.assertEqual(len(results), len(messages))
        
        # Verify each has required fields
        for result in results:
            self.assertIn('detected_language', result)
            self.assertIn('translated_text', result)


class TestEdgeCases(unittest.TestCase):
    """Tests for edge cases and error conditions."""

    def setUp(self):
        self.processor = LanguageProcessor()

    def test_very_long_text_processing(self):
        """Test processing of very long text."""
        long_text = "डॉ. राजेश से मिलना। " * 100  # Repeat Hindi text 100 times
        result = self.processor.process_input(long_text)
        
        self.assertEqual(result['detected_language'], 'hi')
        self.assertIsNotNone(result['translated_text'])

    def test_text_with_special_characters(self):
        """Test processing of text with special characters."""
        text = "Met Dr. Patel @ Apollo Hospital! 🏥 Discussed: Cardivex (new product) & samples..."
        result = self.processor.process_input(text)
        
        self.assertEqual(result['detected_language'], 'en')
        self.assertIsNotNone(result['translated_text'])

    def test_text_with_numbers_and_times(self):
        """Test processing of text with timestamps and numbers."""
        text = "2024-05-10 14:30 - Met Dr. Patel (ID: 12345). Distributed 10 samples."
        result = self.processor.process_input(text)
        
        self.assertIsNotNone(result['detected_language'])
        self.assertIsNotNone(result['translated_text'])

    def test_transliterated_text(self):
        """Test processing of transliterated text (Latin characters for Indian languages)."""
        text = "Namasthe! Mein Dr. Patel se mila. Cardivex ke baare mein baat ki."
        result = self.processor.process_input(text)
        
        # Should detect as English (Latin script)
        self.assertEqual(result['detected_language'], 'en')


if __name__ == '__main__':
    unittest.main()
