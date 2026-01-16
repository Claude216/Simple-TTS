# Simple-TTS Audio Generation Pipeline

Complete pipeline that integrates docx2python extraction, AI-powered content analysis, and TTS audio generation with intelligent chunking.

## Architecture

```
docx file → docx2python extraction → prescanner (DeepSeek AI) → structured tasks 
    → TTS generation (Qwen-TTS) → audio chunking → audio merging → final MP3
```

## Components

- **extractor.py**: Document extraction using docx2python library
- **prescanner.py**: AI content analysis with DeepSeek API (auto-numbering, voice assignment)
- **tts_generator.py**: TTS generation with Qwen-TTS API (rate limiting, chunking)
- **audio_processor.py**: Audio processing and merging (WAV/MP3 handling)
- **pipeline.py**: Main orchestration script
- **config.json**: Configuration for TTS, voices, and processing parameters

## Prerequisites

### Python Packages

Install all required packages:

```bash
pip install -r requirements.txt
```

Or manually install:

```bash
pip install docx2python openai dashscope requests python-dotenv lameenc
```

**Required packages:**
- `docx2python` - Document extraction from DOCX files
- `openai` - DeepSeek API client for content analysis
- `dashscope` - Qwen-TTS SDK for text-to-speech generation
- `requests` - HTTP client for API calls
- `python-dotenv` - Environment variable management
- `lameenc` - Lightweight MP3 encoding (pure Python, no system dependencies)

**Note:** This pipeline uses pure Python for audio processing:
- No system dependencies like ffmpeg required!
- Uses `lameenc` for lightweight MP3 encoding
- Perfect for web applications and lightweight deployments

### API Keys

You need two API keys:

1. **DeepSeek API** (for content analysis)
   - Sign up at https://platform.deepseek.com/
   - Get your API key

2. **Dashscope API** (for TTS generation)
   - Sign up at https://dashscope.aliyun.com/
   - Get your API key

Create a `.env` file in the **parent directory** (`Simple-TTS/.env`):

```bash
DEEPSEEK_API_KEY=your_deepseek_api_key_here
QWEN3TTS_API_KEY_CN=your_dashscope_api_key_here
```

**Note:** The pipeline automatically loads `.env` from the parent directory (`Simple-TTS/.env`), not from the demo directory.

## Usage

### Basic Usage

```bash
cd demo
python pipeline.py path/to/document.docx
```

This will:
1. Extract text from the docx file
2. Analyze content with DeepSeek AI
3. Generate TTS audio for each task
4. Merge audio chunks into final MP3 file
5. Save output to `output/final.mp3`

### Custom Output Directory

```bash
python pipeline.py document.docx custom_output_dir
```

### Running Tests

**Run All Tests:**
```bash
cd test
python run_all_tests.py
```

**Test Specific Component:**
```bash
cd test
python run_all_tests.py --component extractor
python run_all_tests.py --component audio
python run_all_tests.py --component tts
python run_all_tests.py --component prescanner
```

**Individual Test Files:**
```bash
cd test
python test_extractor.py         # Document extraction tests
python test_audio_processor.py   # Audio processing tests
python test_tts_generator.py     # TTS API tests (requires confirmation)
python test_prescanner.py        # AI analysis tests (requires confirmation)
```

**Setup Validation:**
```bash
cd test
python test_setup.py             # Verify dependencies and configuration
```

### Testing Individual Components (Manual)

**Test Extractor:**
```bash
python extractor.py path/to/document.docx
```

**Test Audio Processor:**
```bash
python audio_processor.py
```

**Test TTS Generator:**
```bash
python tts_generator.py  # Requires valid API key
```

**Test Prescanner:**
```bash
python prescanner.py  # Requires valid API key
```

## Configuration

Edit `config.json` to customize:

### TTS Settings

```json
"tts": {
  "model": "qwen-tts-latest",
  "endpoint": "https://dashscope.aliyuncs.com/api/v1",
  "voice_map": {
    "man": "Ethan",
    "woman": "Cherry",
    "narrator": "Serena"
  }
}
```

### Processing Parameters

```json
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
```

### Audio Settings

```json
"audio": {
  "sample_rate": 24000,
  "channels": 1,
  "sample_width": 2,
  "format": "mp3",
  "bitrate": 128
}
```

## Features

### Pure Python Audio Processing
- No system dependencies required (no ffmpeg!)
- Uses Python's built-in wave module for merging
- Uses `lameenc` for MP3 encoding (lightweight C library)
- Perfect for web applications and containers
- Lightweight and portable

### Intelligent Chunking
- Respects sentence boundaries
- Never breaks mid-sentence
- 500 character limit per TTS call
- Smooth transitions between chunks

### Rate Limiting
- Exponential backoff for 429 errors
- 1.0s base delay between requests
- Up to 5 retry attempts

### Auto-Numbering
- Automatically adds "Conversation 1.", "2.", etc.
- Automatically adds "Question 1.", "2.", etc.
- Handles Word automatic numbering issues

### Voice Assignment
- Automatic voice mapping based on speaker roles
- Supports man, woman, narrator, and named voices
- Configurable voice mappings

### Pause Management
- Section headers: 10.0s
- Conversation headers: 3.0s
- Questions: 5.0s
- Dialogue: 0.8s
- Passages: 1.5s

## Output

The pipeline generates:

```
output/
├── chunks/              # Intermediate audio chunks (WAV)
│   ├── chunk_0001.wav
│   ├── pause_0002.wav
│   ├── chunk_0003.wav
│   └── ...
└── final.mp3           # Final merged audio file (MP3 format)
```

You can clean up intermediate files after generation.

## Troubleshooting

### Import Errors

If you see import errors:
```bash
pip install docx2python openai requests python-dotenv lameenc
```

### Audio Processing

If you encounter 429 errors frequently:
- Increase `rate_limit_delay` in config.json
- The pipeline already has exponential backoff

### Low Confidence Tasks

The prescanner marks tasks with confidence scores. If many tasks have low confidence (<0.7):
- Check the document formatting
- Review the extracted text
- Adjust the prescanner system prompt if needed

## Example

Process a listening exam document:

```bash
python pipeline.py ../listening_problem.docx
```

Expected output:
- 5 conversations in Section A (with auto-numbering)
- 5 questions in Section B (with auto-numbering)
- Section C passages with questions
- Final MP3 file (~15-20 MB for full exam)

## License

MIT License - See project root for details.
