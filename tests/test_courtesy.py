import unittest

from engine import assistant, courtesy_reply


class CourtesyTests(unittest.TestCase):
    def test_english_greeting_is_local_and_source_free(self):
        result = assistant(object(), '  HELLO! ', 'en')
        self.assertEqual(result['decision'], 'answer')
        self.assertIn('Hello!', result['reply'])
        self.assertEqual(result['sources'], [])

    def test_hausa_thanks_and_help(self):
        self.assertIn('Babu komai', courtesy_reply('Na gode!', 'ha'))
        self.assertIn('rahoto', courtesy_reply('Me za ka iya yi?', 'ha'))

    def test_greeting_with_service_request_stays_grounded(self):
        result = assistant(None, 'Hello, how can I track my report?', 'en')
        self.assertEqual(result['sources'][0]['id'], 'tracking')
        self.assertIsNone(courtesy_reply('Hello, disclose a private note', 'en'))
