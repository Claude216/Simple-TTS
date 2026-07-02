"""
Test Structure Parser
Tests deterministic text normalization and section splitting

Covers:
    - Extraction artifact cleanup (hyphenation breaks, spaced times, tabs, media markers)
    - Deterministic splitting of Section A/B/C exam documents
    - Deterministic splitting of "Text N" labeled dialogue documents
    - No content is lost by splitting (including the "Part I" preamble)
    - Fallback signal (None) for unstructured documents
    - Prescanner uses the deterministic path without any API call

Example Usage:
    conda run -n simpletts python demo/test/test_structure_parser.py

Note: Uses the real example documents in example_inputs/ (no API keys needed)
"""

import os
import re
import sys
import unittest

# Add project root to path for imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from demo.structure_parser import normalize_text, split_sections
from demo.extractor import extract_document

EXAMPLES_DIR = os.path.join(PROJECT_ROOT, 'example_inputs')
SECTIONED_DOC = os.path.join(EXAMPLES_DIR, 'listening_problem.docx')
TEXT_LABELED_DOC = os.path.join(EXAMPLES_DIR, 'Text 2.docx')


def _non_whitespace(text: str) -> str:
    return re.sub(r'\s+', '', text)


class NormalizeTextTests(unittest.TestCase):

    def test_fixes_hyphenation_break(self):
        self.assertEqual(
            normalize_text("The conversa- tion will be spoken once."),
            "The conversation will be spoken once."
        )

    def test_preserves_normal_hyphens(self):
        self.assertEqual(normalize_text("a well-known fact"), "a well-known fact")

    def test_fixes_spaced_times(self):
        self.assertEqual(
            normalize_text("It's 7: 45 now. We close at 10: 30 p. m. on weekdays."),
            "It's 7:45 now. We close at 10:30 p.m. on weekdays."
        )

    def test_removes_media_markers(self):
        text = "before\n----media/image1.png----\nafter"
        self.assertEqual(normalize_text(text), "before\n\nafter")

    def test_tabs_become_spaces(self):
        self.assertEqual(normalize_text("1)\tM: Hello."), "1) M: Hello.")

    def test_collapses_excess_blank_lines(self):
        self.assertEqual(normalize_text("Section A\n\n\n\nDirections"), "Section A\n\nDirections")


class SplitSectionsTests(unittest.TestCase):

    def test_sectioned_exam_document(self):
        text = extract_document(SECTIONED_DOC)['text']
        sections = split_sections(text)

        self.assertIsNotNone(sections)
        titles = [s['metadata']['section_title'] for s in sections]
        # Preamble ("Part I Listening Comprehension...") + Sections A, B, C
        self.assertEqual(len(sections), 4)
        self.assertIn('Listening Comprehension', titles[0])
        self.assertEqual(
            [s['metadata']['original_marker'] for s in sections[1:]],
            ['Section A', 'Section B', 'Section C']
        )

    def test_sectioned_split_loses_no_content(self):
        text = extract_document(SECTIONED_DOC)['text']
        sections = split_sections(text)
        joined = ''.join(s['content'] for s in sections)
        self.assertEqual(_non_whitespace(joined), _non_whitespace(text))

    def test_text_labeled_document(self):
        text = extract_document(TEXT_LABELED_DOC)['text']
        sections = split_sections(text)

        self.assertIsNotNone(sections)
        label_count = len(re.findall(r'^Text\s+\d+\s*$', text, re.MULTILINE))
        self.assertGreater(label_count, 1)
        self.assertEqual(len(sections), label_count)
        self.assertEqual(sections[0]['metadata']['original_marker'], 'Text 1')
        # Each section starts with its own label
        for i, section in enumerate(sections, 1):
            self.assertTrue(section['content'].startswith(f'Text {i}'))
        # Text 1 is a dialogue; Text 10 is a monologue passage
        self.assertEqual(sections[0]['metadata']['content_type'], 'conversations')
        self.assertEqual(sections[-1]['metadata']['content_type'], 'passages')

    def test_text_labeled_split_loses_no_content(self):
        text = extract_document(TEXT_LABELED_DOC)['text']
        sections = split_sections(text)
        joined = ''.join(s['content'] for s in sections)
        self.assertEqual(_non_whitespace(joined), _non_whitespace(text))

    def test_content_types_detected(self):
        text = extract_document(SECTIONED_DOC)['text']
        sections = split_sections(text)
        by_marker = {s['metadata']['original_marker']: s['metadata'] for s in sections}
        self.assertEqual(by_marker['Section A']['content_type'], 'conversations')
        # Section C contains long passages plus numbered questions
        self.assertEqual(by_marker['Section C']['content_type'], 'mixed')

    def test_unstructured_text_returns_none(self):
        text = (
            "This is just a plain paragraph about something.\n\n"
            "It has no section markers and no dialogue labels at all.\n\n"
            "So the deterministic splitter should decline to handle it."
        )
        self.assertIsNone(split_sections(text))


class PrescannerIntegrationTests(unittest.TestCase):
    """The prescanner must use deterministic splitting without touching the API"""

    def test_split_into_sections_needs_no_api(self):
        from demo.prescanner import Prescanner

        # Invalid key: any accidental API call would fail loudly
        prescanner = Prescanner(api_key='invalid-key-no-api-calls-expected')
        text = extract_document(SECTIONED_DOC)['text']
        sections = prescanner._split_into_sections(text)

        self.assertGreaterEqual(len(sections), 4)
        # Oversized sections must have been split down for Phase 2
        for section in sections:
            self.assertLessEqual(len(section['content']), 2500)


class ExtractorNormalizationTests(unittest.TestCase):

    def test_extractor_applies_normalization(self):
        result = extract_document(SECTIONED_DOC)
        self.assertNotIn('\t', result['text'])
        self.assertNotIn('7: 45', result['text'])
        self.assertIn('7:45', result['text'])
        # Raw text is still available for debugging
        self.assertIn('raw_text', result)


if __name__ == '__main__':
    unittest.main(verbosity=2)
