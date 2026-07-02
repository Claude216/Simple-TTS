"""
Deterministic Structure Parser
Cleans up docx extraction artifacts and splits standard listening-exam
documents into sections without an LLM call.

Handles the two common document layouts:
  1. Sectioned exams:  Part I / Section A / Section B / Section C
  2. Labeled dialogues: Text 1, Text 2, ... Text N

Documents that match neither layout return None from split_sections(), and
the caller (prescanner) falls back to AI-based splitting.
"""

import re
import logging
from typing import Dict, List, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# --- Text normalization -----------------------------------------------------

# docx2python image/media placeholders, e.g. ----media/image1.png----
_MEDIA_MARKER_RE = re.compile(r'^-{2,}media/.*?-{2,}\s*$', re.MULTILINE)

# Line-wrap hyphenation artifact from the source document: "conversa- tion"
_HYPHEN_BREAK_RE = re.compile(r'([a-z])-\s+([a-z])')

# Spaced clock times: "7: 45" -> "7:45"
_TIME_RE = re.compile(r'(\d)\s*:\s*(\d{2})\b')

# Spaced meridiem abbreviations: "p. m." -> "p.m."
_MERIDIEM_RE = re.compile(r'\b([ap])\.\s*m\.', re.IGNORECASE)


def normalize_text(text: str) -> str:
    """
    Clean up common docx extraction artifacts so downstream AI parsing and
    TTS output work with well-formed text.
    """
    if not text:
        return text

    text = _MEDIA_MARKER_RE.sub('', text)
    text = _HYPHEN_BREAK_RE.sub(r'\1\2', text)
    text = _TIME_RE.sub(r'\1:\2', text)
    text = _MERIDIEM_RE.sub(r'\1.m.', text)

    # Tabs (e.g. after auto-numbered "1)") become a single space
    text = re.sub(r'\t+', ' ', text)
    # Trailing whitespace per line, then collapse 3+ blank lines to one blank line
    text = re.sub(r'[ \t]+$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


# --- Deterministic section splitting -----------------------------------------

# "Section A" / "Part II" style headers on their own line (optionally followed
# by a short suffix like "(30 points)" or "- Short Conversations")
_SECTION_HEADER_RE = re.compile(
    r'^[ \t]*(?P<marker>(?:Section|Part)\s+(?P<id>[A-Z]\b|[IVX]+\b|\d+\b))(?P<suffix>[^\n]*)$',
    re.MULTILINE | re.IGNORECASE
)

# "Text 1" style dialogue labels on their own line
_TEXT_LABEL_RE = re.compile(
    r'^[ \t]*(?P<marker>Text\s+(?P<id>\d+))[ \t]*$',
    re.MULTILINE | re.IGNORECASE
)

_DIALOGUE_LINE_RE = re.compile(r'^\s*(?:\d+\)\s*)?[MW]:', re.MULTILINE)
_QUESTION_LINE_RE = re.compile(r'^\s*(?:Q:|\d+\))', re.MULTILINE)
_DIRECTIONS_RE = re.compile(r'^\s*Directions\b', re.IGNORECASE)


def _estimated_tokens(content: str) -> str:
    if len(content) < 800:
        return 'small'
    if len(content) <= 1500:
        return 'medium'
    return 'large'


def _infer_content_type(content: str) -> str:
    """Classify section content the same way the AI splitter is asked to"""
    has_dialogue = bool(_DIALOGUE_LINE_RE.search(content))
    has_questions = bool(_QUESTION_LINE_RE.search(content))
    # Directions paragraphs are exam boilerplate, not spoken passages
    has_passage = any(
        len(p.strip()) > 300
        and not _DIALOGUE_LINE_RE.search(p)
        and not _DIRECTIONS_RE.match(p.strip())
        for p in content.split('\n\n')
    )

    if has_passage and (has_dialogue or has_questions):
        return 'mixed'
    if has_passage:
        return 'passages'
    if has_dialogue:
        return 'conversations'
    if has_questions:
        return 'questions'
    return 'mixed'


def _make_section(section_id: str, title: str, marker: str, content: str) -> Dict:
    """Build a section dict in the same shape the AI splitter produces"""
    return {
        'metadata': {
            'section_id': section_id,
            'section_title': title,
            'start_marker': ' '.join(content.split()[:8]),
            'content_type': _infer_content_type(content),
            'original_marker': marker,
            'estimated_tokens': _estimated_tokens(content),
        },
        'content': content,
    }


def _split_by_matches(text: str, matches: List[re.Match]) -> List[Dict]:
    """
    Slice the document at each header match. All text is preserved: content
    before the first header (e.g. "Part I Listening Comprehension") becomes a
    preamble section instead of being dropped.
    """
    sections = []

    preamble = text[:matches[0].start()].strip()
    if preamble:
        sections.append(_make_section('0', preamble.splitlines()[0].strip(), '', preamble))

    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        content = text[match.start():end].strip()
        if not content:
            continue
        marker = ' '.join(match.group('marker').split())
        sections.append(_make_section(match.group('id'), marker, marker, content))

    return sections


def split_sections(text: str) -> Optional[List[Dict]]:
    """
    Deterministically split a document into sections.

    Returns a list of section dicts (same shape as the AI splitter output),
    or None when the document has no recognizable explicit structure and
    AI-based splitting should be used instead.
    """
    section_matches = list(_SECTION_HEADER_RE.finditer(text))

    # "Part I ..." often precedes "Section A" as an exam title; when both kinds
    # of markers exist, split by Section and let Part headers land in preamble
    only_sections = [m for m in section_matches if m.group('marker').lower().startswith('section')]
    if only_sections:
        section_matches = only_sections

    if section_matches:
        logger.info(f"Deterministic split: {len(section_matches)} section header(s) found")
        return _split_by_matches(text, section_matches)

    text_matches = list(_TEXT_LABEL_RE.finditer(text))
    if len(text_matches) > 1:
        logger.info(f"Deterministic split: {len(text_matches)} 'Text N' label(s) found")
        return _split_by_matches(text, text_matches)

    logger.info("No explicit structure markers found; AI splitting required")
    return None
