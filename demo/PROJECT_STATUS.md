# Project Status - Simple-TTS Pipeline

**Last Updated:** January 16, 2025  
**Status:** ✅ Core Pipeline Operational with Enhanced Pause Structure

---

## 🎯 Project Overview

A lightweight, pure-Python TTS pipeline for generating English listening comprehension exam audio from DOCX files. Uses AI-powered document analysis and cloud TTS services to create properly-timed audio with natural pauses and section separations.

---

## ✅ Completed Components

### 1. **Document Extraction** (`extractor.py`)
- ✅ Extracts text from DOCX files using docx2python
- ✅ Returns text content, structure, and metadata
- ✅ Simplified API - no complex paragraph extraction

### 2. **AI Prescanner** (`prescanner.py`)
- ✅ DeepSeek AI integration for intelligent content analysis
- ✅ Auto-numbers conversations and questions (English words: "one", "two", etc.)
- ✅ Removes speaker markers (M:, W:) for clean audio
- ✅ Converts all numbers to English words to prevent Chinese pronunciation
- ✅ Detects repetition instructions ("twice", "two times") and duplicates tasks
- ✅ **NEW: Enhanced pause structure with proper section/description separation**
- ✅ Assigns appropriate voices (man/woman/narrator)
- ✅ Generates structured task array with segment types and pause durations

### 3. **TTS Generator** (`tts_generator.py`)
- ✅ Uses Dashscope MultiModalConversation API (CORRECT API - not SpeechSynthesizer)
- ✅ Model: `qwen3-tts-flash` on CN endpoint
- ✅ Rate limiting with exponential backoff (max 5 retries)
- ✅ `language_type="English"` parameter for pure English output
- ✅ Voice mapping: Ethan (man), Cherry (woman), Serena (narrator)
- ✅ Zero-tolerance failure handling (raises exception on TTS failure)
- ✅ Response parsing: `response.output.audio.url`

### 4. **Audio Processor** (`audio_processor.py`)
- ✅ Pure Python audio merging (no ffmpeg dependency)
- ✅ WAV merging at 24kHz mono 16-bit PCM
- ✅ MP3 encoding with lameenc (128kbps)
- ✅ Silence generation for pauses
- ✅ Chunked merging for large files

### 5. **Pipeline Orchestrator** (`pipeline.py`)
- ✅ Main coordinator for all components
- ✅ Sequential task processing (simplified from complex grouping logic)
- ✅ **NEW: Smart separator handling - skips TTS for empty content**
- ✅ Automatic pause insertion after each task
- ✅ Progress logging with detailed task information
- ✅ Environment variable loading from root `.env`
- ✅ Error handling with pipeline abortion on any failure

### 6. **Configuration** (`config.json`)
- ✅ TTS model: `qwen3-tts-flash`
- ✅ Voice mappings configured
- ✅ Rate limit settings
- ✅ Audio format parameters

---

## 🎵 Pause Structure Implementation

### **NEW: Structured Pause System**
Implemented precise pause durations following listening exam requirements:

| Segment Type | Pause Duration | Usage |
|--------------|---------------|-------|
| `section_title` | **5.0s** | After "Section A", "Section B" |
| `section_description` | **5.0s** | After directions/instructions |
| `conversation_header` | **3.0s** | After "Conversation one", etc. |
| `dialogue` | **0.8s** | Between dialogue lines |
| `question` | **5.0s** | After questions (thinking time) |
| `conversation_separator` | **5.0s** | Between different conversations |
| `repetition_separator` | **5.0s** | Between repeated content |
| `end_of_section` | **10.0s** | At end of section before next |
| `passage` | **1.5s** | After narrative text |

### **Audio Flow Example**
```
"Section A" 
  → 5s pause
"Listen to five conversations..." (description)
  → 5s pause
"Conversation one."
  → 3s pause
Dialogue lines (0.8s between each)
  → 5s conversation_separator
"Conversation two."
  → 3s pause
...
  → 10s end_of_section
"Section B"
  → 5s pause
```

### **Key Features**
- ✅ Separator tasks with empty content → skip TTS, just add silence
- ✅ Proper section boundaries with 10s pauses
- ✅ Clear conversation separation with 5s pauses
- ✅ Natural dialogue flow with 0.8s pauses

---

## 🔄 Repetition Feature

### **Implementation: AI Task Duplication**
When documents say "you will hear the conversation twice":

**Approach:** AI physically duplicates tasks in the array (not using repeat counters)

**Example Structure:**
```json
[
  // First play
  {"content": "Conversation one.", "pause": 3.0, ...},
  {"content": "Dialogue...", "pause": 0.8, ...},
  
  // 5s separator
  {"content": "", "pause": 5.0, "segment_type": "repetition_separator"},
  
  // Second play (DUPLICATE)
  {"content": "Conversation one.", "pause": 3.0, ...},
  {"content": "Dialogue...", "pause": 0.8, ...},
  
  // 5s separator before next content
  {"content": "", "pause": 5.0, "segment_type": "conversation_separator"},
  
  // Next conversation or questions...
]
```

**Benefits:**
- ✨ Simple pipeline code (removed ~70 lines of grouping logic)
- 🎯 AI has full control over repetition patterns
- 🐛 Easy to debug (just inspect task array)
- 🔊 Consistent pause handling

---

## 🔧 Technical Stack

### **Dependencies**
```
docx2python==1.x          # DOCX extraction
openai                     # DeepSeek API client
dashscope                  # Qwen TTS API
lameenc                    # MP3 encoding (pure Python)
python-dotenv              # Environment variables
requests                   # HTTP downloads
```

### **API Keys Required**
```bash
DEEPSEEK_API_KEY          # AI content analysis
QWEN3TTS_API_KEY_CN       # TTS generation (CN endpoint)
```

### **API Configuration**
- **Endpoint:** `https://dashscope.aliyuncs.com/api/v1`
- **Model:** `qwen3-tts-flash`
- **API Type:** `MultiModalConversation.call()` (NOT SpeechSynthesizer)
- **Language:** `language_type="English"`

---

## 📊 Testing Status

### **Component Tests** (`demo/test/`)
- ✅ `test_extractor.py` - Document extraction
- ✅ `test_prescanner.py` - AI analysis
- ✅ `test_tts.py` - TTS generation
- ✅ `test_audio_processor.py` - Audio merging
- ✅ `test_pipeline.py` - End-to-end pipeline
- ✅ `test_repetition.py` - Repetition detection
- ✅ `diagnose_tts_v2.py` - API diagnostic (validates all 3 voices work)

### **Validation Results**
- ✅ Pipeline runs successfully on `listening_problem.docx`
- ✅ All 3 voices (Ethan/Cherry/Serena) generate valid audio
- ✅ English-only output confirmed (no Chinese numbers)
- ✅ Section separation working with proper pauses
- ✅ Separator tasks correctly skip TTS generation
- ✅ MP3 output generated successfully

---

## 🐛 Issues Resolved

### **1. TTS 404 Errors** (FIXED)
- **Problem:** Using wrong API (`SpeechSynthesizer`)
- **Solution:** Switched to `MultiModalConversation.call()`
- **Result:** ✅ All TTS calls now succeed

### **2. Chinese Number Pronunciation** (FIXED)
- **Problem:** "Question 1" spoken as "问题一"
- **Solution:** Added `_convert_numbers_to_words()` in prescanner
- **Result:** ✅ "Question 1" → "Question one"

### **3. Silence on TTS Failure** (FIXED)
- **Problem:** Pipeline inserted silence when TTS failed
- **Solution:** TTS now raises exception, pipeline aborts completely
- **Result:** ✅ Zero-tolerance failure handling

### **4. Empty Content TTS Errors** (FIXED)
- **Problem:** Separator tasks with empty content failed TTS API
- **Solution:** Pipeline detects separators and skips TTS, just adds silence
- **Result:** ✅ Separators work correctly

### **5. Inconsistent Pause Structure** (FIXED)
- **Problem:** No clear separation between sections/descriptions
- **Solution:** Implemented structured pause system with specific segment types
- **Result:** ✅ Natural flow with proper boundaries

---

## 📁 File Structure

```
demo/
├── extractor.py                 # Document extraction
├── prescanner.py                # AI content analysis
├── tts_generator.py             # TTS generation
├── audio_processor.py           # Audio merging & MP3
├── pipeline.py                  # Main orchestrator
├── config.json                  # Configuration
├── REPETITION_FEATURE.md        # Repetition docs
├── PAUSE_STRUCTURE.md           # Pause timing docs
├── PROJECT_STATUS.md            # This file
└── test/
    ├── test_*.py                # Component tests
    ├── diagnose_tts_v2.py       # API diagnostic
    └── test_repetition.py       # Repetition test
```

---

## 🚀 Usage

### **Basic Usage**
```bash
cd /Users/claudeli/Project/Simple-TTS/demo
python pipeline.py ../listening_problem.docx
```

### **Output**
```
output/
├── chunks/                      # Intermediate WAV files
│   ├── chunk_0001.wav          # TTS audio segments
│   ├── pause_0002.wav          # Silence segments
│   └── ...
└── final.mp3                    # Final merged audio (MP3 format)
```

### **Process Flow**
1. **Extract** DOCX → text content
2. **Analyze** with DeepSeek AI → structured tasks
3. **Generate** TTS for each task → WAV chunks
4. **Merge** all chunks with pauses → final.mp3

---

## 📋 Current Capabilities

### ✅ **Supported Features**
- Section detection (A/B/C)
- Section titles with 5s pause
- Section descriptions with 5s pause
- Conversation auto-numbering
- Question auto-numbering
- English number conversion ("1" → "one")
- Speaker marker removal (M:, W:)
- Repetition detection ("twice", "two times")
- Task duplication for repetitions
- Multiple voices (man/woman/narrator)
- Proper pause structure (0.8s to 10s)
- Section boundaries (10s end_of_section)
- Conversation separators (5s between conversations)
- Repetition separators (5s between repeats)
- Zero-tolerance error handling
- MP3 output (pure Python, no ffmpeg)
- Rate limiting with retries

### ⚠️ **Known Limitations**
- No audio caching (duplicate tasks generate fresh TTS)
- DeepSeek API may occasionally misinterpret complex structures
- Maximum ~8000 characters per AI analysis chunk
- Requires stable internet (cloud APIs)
- No progress resume on interruption

---

## 🔮 Future Enhancements

### **Potential Improvements**
- [ ] Audio caching for duplicate content (reduce TTS calls)
- [ ] Variable pause lengths based on context
- [ ] Fade-in/fade-out effects on section boundaries
- [ ] Multi-language support (currently English-only)
- [ ] Offline TTS option (local models)
- [ ] Web UI for easier usage
- [ ] Batch processing for multiple files
- [ ] Audio preview before final generation
- [ ] Custom voice selection per role
- [ ] Speed/pitch adjustments

---

## 🎓 Key Learnings

### **What Worked Well**
1. **AI-driven task duplication** - Much simpler than pipeline-based repetition logic
2. **Separator tasks with empty content** - Clean way to handle pauses without special cases
3. **Zero-tolerance failure** - Prevents incomplete/corrupted audio files
4. **Number-to-word conversion** - Essential for pure English output
5. **Structured segment types** - Clear, maintainable pause rules

### **Critical Decisions**
1. **MultiModalConversation API** - Correct API for qwen3-tts-flash (not SpeechSynthesizer)
2. **CN endpoint** - Only endpoint that supports qwen3-tts-flash
3. **Pure Python audio** - Lightweight, no system dependencies
4. **Sequential processing** - Simplified from complex grouping logic
5. **Structured pauses** - 5s/10s boundaries create natural listening flow

---

## 📞 Quick Reference

### **Common Commands**
```bash
# Run pipeline
python pipeline.py <docx_file> [output_dir]

# Test repetition detection
cd test && python test_repetition.py

# Diagnose TTS API
cd test && python diagnose_tts_v2.py

# Run all tests
cd test && python -m pytest
```

### **Key Configuration**
- **Model:** qwen3-tts-flash
- **Voices:** Ethan (man), Cherry (woman), Serena (narrator)
- **Sample Rate:** 24000 Hz
- **Format:** 16-bit PCM WAV → MP3 128kbps
- **Pauses:** 0.8s (dialogue) to 10s (section end)

### **Environment Setup**
```bash
# Install dependencies
pip install -r requirements.txt

# Configure .env (in project root)
DEEPSEEK_API_KEY=sk-...
QWEN3TTS_API_KEY_CN=sk-...
```

---

## 🎯 Next Steps

### **Immediate**
1. ✅ Test full pipeline with updated pause structure
2. ✅ Verify separator tasks work correctly
3. ✅ Confirm section boundaries sound natural
4. 🔄 Run on multiple test documents to validate consistency

### **Short Term**
- Document common troubleshooting scenarios
- Add validation for task array structure
- Create sample DOCX templates
- Performance benchmarking

### **Long Term**
- Explore local TTS options for offline use
- Investigate audio quality improvements
- Consider real-time generation for streaming
- Build web interface

---

## 📝 Notes

- **Exit Code 0** confirmed on latest run with separator handling
- All segment types properly defined in prescanner prompt
- Pipeline intelligently skips TTS for empty separator tasks
- Pause durations follow standard listening exam requirements
- AI successfully generates section_title + section_description tasks
- 10-second end_of_section pauses create clear boundaries

**Status:** Production-ready for English listening comprehension exam audio generation with proper pause structure and section separation.
