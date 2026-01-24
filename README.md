# Simple-TTS - Listening Comprehension Audio Generator
###### This is a simple tool made for my father. The best English teacher I've known in China.

A sophisticated, AI-powered pipeline for generating professional listening comprehension exam audio from DOCX files. Features intelligent document analysis, natural voice synthesis, and precise pause timing. **Now available as a Windows desktop application!**

![Status](https://img.shields.io/badge/status-production%20ready-brightgreen)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

## 🎯 Choose Your Version

### 🖥️ Windows Desktop App (Recommended for Windows Users)
- **One-click installation** - No Python setup required
- **Standalone executable** - All dependencies bundled
- **User-friendly interface** - Built with Streamlit
- **Auto browser launch** - Opens automatically on startup
- **Download**: [Latest Release](https://github.com/Claude216/Simple-TTS/releases/latest)

### 🐍 Python Version (All Platforms)
- **Cross-platform** - Works on Windows, macOS, Linux
- **CLI & Web interfaces** - Command-line and web apps
- **Customizable** - Full access to source code
- **Installation**: See [Quick Start](#-quick-start) below

## ✨ Features

- 🤖 **AI-Powered Analysis** - DeepSeek AI intelligently parses exam documents
  - **Two-phase processing** - Handles documents of any length without token limits
  - **Structure preservation** - Respects original sections and conversation boundaries
  - **Smart splitting** - Auto-detects passages and question groups
- 🎵 **Natural Voices** - Multiple high-quality voices (Ethan, Cherry, Serena)
- ⏱️ **Perfect Timing** - Structured pause system (0.8s to 10s)
- 🔁 **Smart Repetition** - Auto-detects "twice" instructions and duplicates content
- 📝 **English-Only Output** - Converts numbers to words ("1" → "one")
- 🎧 **MP3 Output** - Pure Python audio processing (no ffmpeg required)
- 🔑 **User API Keys** - Provide your own API keys (no server-side costs)
- 🌐 **Multiple Interfaces** - Desktop app, CLI, Flask, and Streamlit
- 🐳 **Docker Ready** - Easy deployment to any cloud platform

## 🚀 Quick Start

### Windows Desktop App

1. **Download** the latest release: [SimpleTTS.exe](https://github.com/Claude216/Simple-TTS/releases/latest)
2. **Run** SimpleTTS.exe (Windows Defender may show a warning - click "More info" → "Run anyway")
3. **Enter API keys** in the sidebar (get them below)
4. **Upload** your DOCX file and click "Generate Audio"
5. **Download** the generated MP3 from your Documents folder

**Output Location**: `Documents/SimpleTTS_Outputs/`

### Python Installation (All Platforms)

#### Prerequisites

- Python 3.10+
- API Keys (Get your own):
  - **DeepSeek API Key** - Get at [platform.deepseek.com/api_keys](https://platform.deepseek.com/api_keys)
  - **Qwen TTS API Key** - Get at [Alibaba Cloud DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/activate-dashscope-and-create-an-api-key)

#### Installation Steps

```bash
# Clone repository
git clone https://github.com/Claude216/Simple-TTS.git
cd Simple-TTS

# Install dependencies
pip install -r requirements.txt

# For CLI usage, configure environment (optional for web apps)
cp .env.example .env
# Edit .env and add your API keys (only needed for CLI)
```

> **Note:** Web applications require users to provide API keys through the interface. The `.env` file is only needed for command-line usage.

### Usage Options

#### 1. Command Line (Core Pipeline)

```bash
cd demo
python pipeline.py path/to/your/exam.docx
```

Output: `demo/output/final.mp3`

#### 2. Streamlit Web App (Local Testing)

```bash
# Quick start
bash start_streamlit.sh

# Or manually
streamlit run web/streamlit_app.py
```

Visit: `http://localhost:8501`

**Enter your API keys in the sidebar before uploading files.**

#### 3. Flask Web App (Production)

```bash
# Quick start
bash start_webapp.sh

# Or manually
python web/webapp.py
```

Visit: `http://localhost:5000`

**Enter your API keys in the web form before uploading files.**

#### 4. Docker Deployment

```bash
# Using Docker Compose
docker-compose up -d

# Using Docker directly
docker build -t simple-tts .
docker run -p 5000:5000 \
  -e DEEPSEEK_API_KEY=your_key \
  -e QWEN3TTS_API_KEY_CN=your_key \
  simple-tts
```

## 📁 Project Structure

```
Simple-TTS/
├── demo/                      # Core TTS Pipeline
│   ├── pipeline.py           # Main orchestrator
│   ├── extractor.py          # DOCX extraction
│   ├── prescanner.py         # AI document analysis (two-phase)
│   ├── tts_generator.py      # TTS generation
│   ├── audio_processor.py    # Audio merging & MP3
│   ├── config.json           # Configuration
│   └── test/                 # Test suite
│
├── web/                       # Web Applications
│   ├── webapp.py             # Flask app (production)
│   ├── streamlit_app.py      # Streamlit app (local & desktop)
│   └── templates/            # HTML templates
│
├── streamlit_launcher.py      # Desktop app launcher
├── simple_tts.spec            # PyInstaller build config
├── .github/workflows/         # CI/CD automation
│   └── build-windows.yml     # Windows desktop build
│
├── docs/                      # Documentation
│   ├── PROJECT_STATUS.md     # Current status & features
│   ├── PAUSE_STRUCTURE.md    # Pause timing details
│   ├── REPETITION_FEATURE.md # Repetition implementation
│   ├── README_WEBAPP.md      # Flask deployment guide
│   └── README_STREAMLIT.md   # Streamlit usage guide
│
├── example_inputs/            # Sample DOCX files
│   ├── listening_problem.docx # Example with sections
│   └── Text 2.docx           # Example with numbered texts
│
├── requirements.txt          # Python dependencies
├── Dockerfile                # Container definition
├── docker-compose.yml        # Docker Compose config
└── README.md                 # This file
```

## 🎯 How It Works

### Two-Phase Processing Pipeline

```
Phase 1: Document Splitting
DOCX → Extractor → AI Analyzer → Section Boundaries
                       │
                  Identifies:
                  - Explicit sections (A/B/C)
                  - Numbered texts (1-10)
                  - Passage boundaries
                  - Question groups

Phase 2: Section Processing (Parallel)
Each Section → AI Prescanner → TTS Generator → Audio Chunks
                    │               │
              Structured      Multiple voices
              tasks with      & pauses
              timing info

Final Assembly
All Chunks → Audio Processor → Merge & Encode → MP3 Output
```

### Key Processing Steps

1. **Document Extraction** - Extracts text from DOCX files
2. **Phase 1: Intelligent Splitting** (NEW in v1.0.9)
   - Analyzes document structure with DeepSeek AI
   - Preserves original organization (Text 1-10, Section A/B/C)
   - Auto-splits large sections (>2500 chars) by question groups
   - Prevents JSON truncation errors on long documents
3. **Phase 2: Section Analysis** - Each section processed independently
   - Identifies conversations, questions, passages
   - Auto-numbers content in English words
   - Detects repetition instructions ("twice", "two times")
   - Assigns appropriate voices and pause durations
4. **TTS Generation** - Qwen TTS generates audio for each task
   - Multiple voices: Ethan (man), Cherry (woman), Serena (narrator)
   - English-only output with number-to-word conversion
5. **Audio Processing** - Merges chunks with proper pauses
   - Structured pause system (0.8s to 10s)
   - Pure Python processing (no ffmpeg)
   - MP3 encoding with lameenc

### Document Structure Support

✅ **Explicit Sections** (e.g., listening_problem.docx)
```
Section A → Processed as one unit
Section B → Processed as one unit  
Section C → Auto-split into Passage 1 + Passage 2 (if >2500 chars)
```

✅ **Numbered Conversations** (e.g., Text 2.docx)
```
Text 1 → Individual section
Text 2 → Individual section
...
Text 10 → Individual section
```

✅ **Mixed/Unstructured** - Falls back to intelligent paragraph chunking

## 📊 Pause Structure

| Segment Type | Duration | Usage |
|--------------|----------|-------|
| Section Title | 5.0s | After "Section A", "Section B" |
| Section Description | 5.0s | After directions/instructions |
| Conversation Header | 3.0s | After "Conversation one" |
| Dialogue Lines | 0.8s | Between dialogue exchanges |
| Questions | 5.0s | After questions (thinking time) |
| Conversation Separator | 5.0s | Between different conversations |
| Repetition Separator | 5.0s | Between repeated content |
| End of Section | 10.0s | Before next section begins |

## 🔄 Repetition Feature

When documents contain instructions like "you will hear the conversation twice":

- AI **physically duplicates** the conversation tasks in the array
- Inserts **5-second separators** between repetitions
- Pipeline processes sequentially (no special logic needed)
- Example: `[content] → [5s pause] → [content duplicate] → [5s pause] → [questions]`

## 🌐 Web Applications

### Flask App (Production)
- **Purpose**: Production deployment to cloud platforms
- **Features**: REST API, background processing, job tracking
- **Deployment**: AWS, GCP, Azure, Heroku, DigitalOcean
- **Guide**: `docs/README_WEBAPP.md`

### Streamlit App (Local)
- **Purpose**: Easy local testing and personal use
- **Features**: Simple interface, instant feedback
- **Best For**: Quick document processing, development
- **Guide**: `docs/README_STREAMLIT.md`

## ☁️ Cloud Deployment

Detailed deployment guides available for:
- **AWS Elastic Beanstalk** - Easy deployment with EB CLI
- **Google Cloud Run** - Serverless containers
- **Azure App Service** - Managed web hosting
- **Heroku** - Git-based deployment
- **DigitalOcean** - App Platform

See `docs/README_WEBAPP.md` for step-by-step instructions.

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DEEPSEEK_API_KEY` | ✅ Yes | DeepSeek AI API key |
| `QWEN3TTS_API_KEY_CN` | ✅ Yes | Qwen TTS API key (CN endpoint) |
| `SECRET_KEY` | ⚠️ Production | Flask session secret |
| `PORT` | No | Server port (default: 5000) |

### TTS Configuration (`demo/config.json`)

```json
{
  "model": "qwen3-tts-flash",
  "voice_map": {
    "man": "Ethan",
    "woman": "Cherry",
    "narrator": "Serena"
  },
  "audio": {
    "sample_rate": 24000,
    "format": "mp3",
    "bitrate": 128000
  }
}
```

## 📝 Example Usage

### Input DOCX Structure

```
Part I Listening Comprehension

Section A

In this section you will hear five short conversations. 
You will hear each conversation twice.

Conversation 1

M: Hello. What can I do for you?
W: Could you fill this prescription for me?

Section B

Question 1: What does the woman need?
```

### Generated Audio Flow

```
"Part I Listening Comprehension" → 5s
"Section A" → 5s
"In this section you will hear..." → 5s
"Conversation one" → 3s
"Hello. What can I do for you?" (Ethan voice) → 0.8s
"Could you fill this prescription for me?" (Cherry voice) → 0.8s
[5s separator]
"Conversation one" → 3s
[Repeated dialogue] → 0.8s pauses
[10s end of section]
"Section B" → 5s
"Question one. What does the woman need?" (Serena voice) → 5s
```

## 🧪 Testing

```bash
# Run all component tests
cd demo/test
python -m pytest

# Test individual components
python test_prescanner.py
python test_tts.py
python test_audio_processor.py

# Test repetition detection
python test_repetition.py

# Full pipeline test with example files
cd demo
python pipeline.py ../example_inputs/listening_problem.docx
python pipeline.py ../example_inputs/Text\ 2.docx
```

## 🆕 What's New in v1.0.9

### Two-Phase Document Processing
- **Phase 1**: Smart document splitting prevents token limit errors
- **Phase 2**: Process each section independently
- Handles documents of any length without JSON truncation

### Intelligent Structure Preservation
- ✅ Preserves explicit sections (Section A/B/C)
- ✅ Preserves numbered texts (Text 1, Text 2, etc.)
- ✅ Auto-detects passage boundaries by question number gaps
- ✅ Only clusters content when truly no structure exists

### Better Error Handling
- Validates JSON responses before parsing
- Attempts to repair truncated JSON automatically
- Clearer error messages and logging

### Desktop Application
- Windows standalone executable (SimpleTTS.exe)
- No Python installation required
- Auto browser launch on startup
- Saves output to Documents folder

## 📚 Documentation

- **[PROJECT_STATUS.md](docs/PROJECT_STATUS.md)** - Current features, status, and technical details
- **[PAUSE_STRUCTURE.md](docs/PAUSE_STRUCTURE.md)** - Complete pause timing reference
- **[REPETITION_FEATURE.md](docs/REPETITION_FEATURE.md)** - Repetition implementation details
- **[README_WEBAPP.md](docs/README_WEBAPP.md)** - Flask web app deployment guide
- **[README_STREAMLIT.md](docs/README_STREAMLIT.md)** - Streamlit app usage guide

## 🐛 Troubleshooting

### Common Issues

**Windows Defender Warning (Desktop App)**
- This is normal for new executables
- Click "More info" → "Run anyway"
- The app is safe (source code is public)

**TTS API Errors**
- Verify `QWEN3TTS_API_KEY_CN` is valid
- Ensure using CN endpoint (not US)
- Check API endpoint: `https://dashscope.aliyuncs.com/api/v1`

**Document Too Long / JSON Errors**
- v1.0.9+ handles this automatically via two-phase processing
- If still occurring, document may have unusual formatting
- Try splitting document manually into smaller sections

**Import Errors**
- Install all dependencies: `pip install -r requirements.txt`
- Verify Python 3.10+ is installed
- Desktop app users don't need Python

**Empty Audio / No Sound**
- Check that DOCX has proper content structure
- Verify voices are correctly assigned in config.json
- Review pipeline logs for TTS failures

**Memory Issues**
- Increase available memory (min 1GB recommended)
- Desktop app: Close other programs
- Two-phase processing helps with large documents

**Desktop App Won't Start**
- Check if port 8501 is already in use
- Try closing browser and restarting app
- Check Windows firewall settings

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- **DeepSeek AI** - Intelligent document analysis
- **Qwen TTS** - Natural voice synthesis
- **docx2python** - DOCX extraction
- **lameenc** - Pure Python MP3 encoding

## 📞 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Email: llxclaude126@gmail.com
- Check documentation in `docs/` folder
- Review `docs/PROJECT_STATUS.md` for current capabilities

---

**Version**: 1.0.9  
**Status**: Production Ready  
**Platform**: Windows (Desktop) | Windows/macOS/Linux (Python)  
**Last Updated**: January 23, 2026
