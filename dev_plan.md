# Simple-TTS Development Plan

## Project Overview
Rebuild app.py for English listening exam audio generation with proper modular architecture.

## Architecture

```
┌─────────────────┐    ┌─────────────┐    ┌──────────────┐    ┌──────────────┐    ┌─────────────┐
│   Extractor    │ -> │ Prescanner  │ -> │ TTS Generator│ -> │Audio Processor│ -> │   app.py    │
│  (docx2python) │    │ (DeepSeek)   │    │ (Qwen3-TTS)  │    │ (WAV->MP3)     │    │ (Streamlit) │
└─────────────────┘    └─────────────┘    └──────────────┘    └──────────────┘    └─────────────┘
```

## Critical Requirements

### 1. Voice Differentiation
- **Male speaker**: `gary` voice
- **Female speaker**: `cherry` voice
- **Narrator**: `betty` voice (headers, directions, questions)
- Students must distinguish speakers by voice

### 2. Question Numbers
- Questions must include numbers: "Question 1. What does the woman mean?"
- Spoken by narrator voice
- Prepend question number to question content

### 3. Structured Pause Intervals
- **Between Sections** (Section A → Section B): **10.0 seconds**
- **Between Conversations** within same section: **5.0 seconds**
- **After Question descriptions**: **5.0 seconds**
- **Dialogue lines**: **0.8 seconds**

### 4. Critical Demo Issues to Fix
1. ❌ **No silent periods on failure** - Raise exception, don't proceed
2. ❌ **English language** - Add `language_type="English"` parameter
3. ❌ **Strip speaker labels** - Remove M:, W:, Man:, Woman:, Q: from content
4. ❌ **Robust retry logic** - 5 attempts with exponential backoff

## Development Tasks

### Phase 1: Setup & Testing
- [x] Create test directory structure
- [ ] **Test TTS character limit** (`test/test_tts_limit.py`)
  - [ ] Determine max characters per request
  - [ ] Save 80% safe limit to `tts_char_limit.txt`
  - [ ] STATUS: ⏳ IN PROGRESS - API authentication issue (401 Unauthorized)

### Phase 2: Core Modules
- [ ] **Extractor Module** (`extractor.py`)
  - [ ] Use `docx2python` to extract text
  - [ ] Return raw text string

- [ ] **Prescanner Module** (`prescanner.py`)
  - [ ] Use DeepSeek API to parse document
  - [ ] Strip ALL speaker labels (M:, W:, Man:, Woman:, Q:)
  - [ ] Add conversation headers ("Conversation 1.", "Conversation 2.")
  - [ ] Prepend question numbers ("Question 1. ", "Question 2. ")
  - [ ] Assign proper pause durations based on segment type
  - [ ] Output JSON with: content, role, pause, confidence, segment_type
  - [ ] Post-validation to check for remaining labels

- [ ] **TTS Generator Module** (`tts_generator.py`)
  - [ ] Load char limit from test result
  - [ ] Map roles to voices: man→gary, woman→cherry, narrator→betty
  - [ ] Chunk text at 80% limit
  - [ ] Call Dashscope API with `language_type="English"`
  - [ ] Robust retry logic: 5 attempts, exponential backoff
  - [ ] On failure: Raise exception (NEVER use silence)
  - [ ] Download audio chunks to temp folder
  - [ ] Generate silence WAV files for pauses

- [ ] **Audio Processor Module** (`audio_processor.py`)
  - [ ] Generate silence WAV files
  - [ ] Merge all WAV files in order
  - [ ] Convert final WAV to MP3 using lameenc

### Phase 3: Main Application
- [ ] **Rebuild app.py** (`app.py`)
  - [ ] Streamlit UI with API key inputs
  - [ ] File uploader for docx
  - [ ] Progress bar for each step
  - [ ] Clear error messages (no silent failures)
  - [ ] Preview tasks (roles, pauses, voices)
  - [ ] MP3 download button
  - [ ] Option to retry on failure

### Phase 4: Configuration & Dependencies
- [ ] Update `requirements.txt`
  - [ ] Add `docx2python`
- [ ] Ensure all config loaded from `.env` (no hardcoded values)

## Configuration

### Environment Variables (.env)
- `QWEN3TTS_API_KEY_US`: International endpoint API key
- `QWEN3TTS_API_BASE_URL`: https://dashscope-intl.aliyuncs.com/compatible-mode/v1
- `QWEN3TTS_API_KEY_CN`: China endpoint API key
- `QWEN3TTS_API_CN_URL`: https://dashscope.aliyuncs.com/compatible-mode/v1
- `DEEPSEEK_API_KEY`: DeepSeek API key
- `DEEPSEEK_API_BASE_URL`: https://api.deepseek.com/v1

### Voice Mapping
```python
VOICE_CONFIG = {
    "man": "gary",
    "woman": "cherry",
    "narrator": "betty",
}
```

### Prescanner Pause Rules
- `section_header`: 10.0s
- `conversation_header`: 5.0s
- `dialogue`: 0.8s
- `question`: 5.0s
- `directions`: 2.0s
- `passage`: 1.5s

## Notes

### API Authentication Issue (⚠️ BLOCKING)
- Current: 401 Unauthorized error with Qwen3-TTS API
- API key from .env: `sk-5dfa3fcdbe3440778bd9d5f27f7b0c72`
- Endpoint: `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`
- Need to verify API key validity or check if using correct endpoint

### Files Created
- [x] `test/test_tts_limit.py` - TTS character limit test script
- [x] `dev_plan.md` - This development plan

### Files to Create
- [ ] `extractor.py` - Document extraction module
- [ ] `prescanner.py` - AI-powered document parser
- [ ] `tts_generator.py` - TTS audio generation with chunking
- [ ] `audio_processor.py` - WAV merging and MP3 conversion
- [ ] `app.py` (rebuild) - Main Streamlit application

### Files to Update
- [ ] `requirements.txt` - Add docx2python dependency

## Progress Tracking

**Current Status**: Phase 1 - Testing TTS character limit
**Blocked by**: API authentication issue (401 Unauthorized)
**Next Step**: Resolve API key authentication, complete TTS limit test
