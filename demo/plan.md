# Simple-TTS Audio Generation Pipeline - Implementation Plan

## Overview
Create a complete pipeline that integrates docx2python extraction, AI-powered content analysis, and TTS audio generation with intelligent chunking.

## Pipeline Architecture

\`\`
docx file → docx2python extraction → prescanner (DeepSeek AI) → structured tasks 
    → TTS generation (Qwen-TTS) → audio chunking → audio merging → final MP3
\`\`

## Components

### 1. Document Extraction (extractor.py)
**Purpose:** Extract text and structure from docx files using docx2python library

**Approach:**
- Use docx2python.docx2python() for robust extraction
- Fallback to python-docx if docx2python fails
- Extract paragraphs, runs, and any list/numbering information
- Preserve conversation/question boundaries

**Output:** Raw structured text with metadata

### 2. AI Content Analysis (prescanner.py)
**Purpose:** Process extracted text with DeepSeek AI to assign voices, add numbering, and determine pauses

**Key Improvements Needed:**
- Enhanced system prompt (already added) for Word formatting handling
- Accept structured input from extractor.py
- Auto-add conversation numbers ("Conversation 1.", "2.", etc.)
- Auto-add question numbers ("Question 1.", "2.", etc.)
- Determine pause durations:
  - Section headers: 10.0s
  - Conversation headers: 3.0s
  - Questions: 5.0s
  - Dialogue: 0.8s
  - Passages: 1.5s

**Output:** Structured tasks for TTS

### 3. TTS Generation (tts_generator.py)
**Purpose:** Generate audio from structured tasks using Qwen-TTS API

**Features:**
- Rate limiting with exponential backoff (avoid 429 errors)
- Intelligent task chunking (500 char limit, respect boundaries)
- Voice mapping (man→Ethan, woman→Cherry, narrator→Serena)
- Download audio from URLs
- Insert pauses between segments
- Error handling and retry logic

**Chunking Strategy:**
- Never break mid-sentence
- Prefer breaks at conversation/question boundaries
- Split long tasks by sentence if necessary

### 4. Audio Processing & Merging (audio_processor.py)
**Purpose:** Process raw audio data and merge chunks

**Features:**
- WAV to PCM extraction
- Silence generation for pauses
- WAV/MP3 encoding (lameenc)
- Audio file merging (pydub)
- Quality control (128kbps bitrate)

**Merging Approach:**
- Concatenate audio segments sequentially
- Add silence between chunks as needed
- Export final as MP3

### 5. Main Pipeline (pipeline.py)
**Purpose:** Orchestrate all components

**Workflow:**
1. Load API credentials from .env
2. Extract document structure (extractor.py)
3. Analyze content with prescanner (DeepSeek)
4. Generate tasks for TTS
5. Process tasks in chunks
6. Merge audio chunks
7. Save final MP3
8. Cleanup intermediate files

**Configuration:**
\`\`json
{
  "tts": {
    "model": "qwen-tts-latest",
    "endpoint": "https://dashscope.aliyuncs.com/api/v1",
    "voice_map": {
      "man": "Ethan",
      "woman": "Cherry",
      "narrator": "Serena",
      "ryan": "Ethan",
      "elias": "Ethan",
      "jada": "Jada",
      "dylan": "Dylan"
    }
  },
  "processing": {
    "max_chars_per_tts_call": 500,
    "rate_limit_delay": 1.0,
    "max_retries": 5,
    "pause_durations": {
      "section_header": 10.0,
      "conversation_header": 3.0,
      "question": 5.0,
      "dialogue": 0.8,
      "passage": 1.5
    }
  }
}
\`\`

## Directory Structure

```
demo/
├── extractor.py          # Document extraction (docx2python)
├── prescanner.py        # AI content analysis (enhanced)
├── tts_generator.py     # TTS API integration
├── audio_processor.py   # Audio handling & merging
├── pipeline.py          # Main orchestration
├── config.json         # Configuration
├── .env.example        # Environment variables template
├── README.md           # Documentation
├── quickstart.sh       # Quick setup script
├── test/               # Test suite
│   ├── run_all_tests.py         # Master test runner
│   ├── test_extractor.py        # Extractor tests
│   ├── test_audio_processor.py  # Audio tests
│   ├── test_tts_generator.py    # TTS tests
│   ├── test_prescanner.py       # Prescanner tests
│   └── test_setup.py            # Setup validation
└── output/             # Output files (created at runtime)
    ├── chunks/
    │   ├── chunk_001.wav
    │   ├── pause_002.wav
    │   └── ...
    └── final.mp3
```

## Implementation Priority

1. **High Priority:**
   - [ ] extractor.py - docx2python integration
   - [ ] tts_generator.py - TTS API with rate limiting
   - [ ] audio_processor.py - WAV/MP3 handling
   - [ ] pipeline.py - orchestration

2. **Medium Priority:**
   - [ ] Prescanner updates to accept structured input
   - [ ] Error handling and logging
   - [ ] Progress tracking and status display

3. **Low Priority:**
   - [ ] Web UI for easier usage
   - [ ] Batch processing support
   - [ ] Configuration validation

## Key Challenges & Solutions

### Challenge 1: Numbering Extraction
**Problem:** Word automatic numbering not in paragraph text
**Solution:** Use docx2python and check for list/numbering styles
**Fallback:** Use test/test2.py patterns as reference

### Challenge 2: API Rate Limits
**Problem:** 429 errors from too many requests
**Solution:** Exponential backoff with 1.0s base delay
**Implementation:** RateLimitedTTS class with retry logic

### Challenge 3: Long Content
**Problem:** TTS character limits (500 chars)
**Solution:** Intelligent chunking at sentence boundaries
**Overlap Strategy:** 0.5s overlap between chunks for smooth audio

### Challenge 4: Audio Quality
**Problem:** Ensuring professional audio output
**Solution:** 
- 128kbps bitrate for good quality
- 48kHz sample rate
- Proper silence insertion

## Testing Strategy

### Phase 1: Unit Testing
- Test extractor.py with known docx
- Test prescanner with sample inputs
- Test TTS generation with single task
- Test audio merging

### Phase 2: Integration Testing
- Run full pipeline with listening_problem.docx
- Verify all 5 conversations are processed
- Verify all 5 questions are numbered
- Verify pauses are correct (10s sections, 5s questions)
- Verify voice assignments

### Phase 3: Comparison
- Compare with existing English_Listening_Test.mp3 (2.1 MB)
- Expected output: ~15-20 MB for complete audio

## Success Criteria

- Complete 5 conversations in Section A (Conv 1-5)
- Complete 5 questions in Section B (Q1-Q5)
- Complete Section C passages with questions
- Correct voice assignments (man/woman/narrator)
- Correct pause durations
- No API rate limit errors (429)
- Single merged MP3 file in test/output/
- File size appropriate (15-20 MB for full exam)
- Clean intermediate files
