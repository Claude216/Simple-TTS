# Installation Guide

## Quick Start

1. **Install Dependencies**
   ```bash
   cd /Users/claudeli/Project/Simple-TTS/demo
   pip install -r requirements.txt
   ```

2. **Verify Installation**
   ```bash
   cd test
   python test_setup.py
   ```

## Required Packages

The following packages will be installed:

### Core Dependencies
- `docx2python>=2.0.0` - Document extraction
- `requests>=2.31.0` - HTTP client
- `python-dotenv>=1.0.0` - Environment variables

### AI and TTS Services
- `openai>=1.0.0` - DeepSeek API client (for prescanner)
- `dashscope>=1.14.0` - Qwen-TTS SDK (for text-to-speech)

### Audio Processing
- `lameenc>=1.7.0` - MP3 encoding (pure Python, no system dependencies)

## API Keys Setup

Create `.env` file in the parent directory (`/Users/claudeli/Project/Simple-TTS/.env`):

```bash
DEEPSEEK_API_KEY=your_deepseek_api_key_here
QWEN3TTS_API_KEY_CN=your_dashscope_api_key_here
```

## Troubleshooting

### Import Errors

If you see "Import could not be resolved" warnings in VS Code:
- These are expected before installing packages
- Run `pip install -r requirements.txt` to install all dependencies
- VS Code should automatically recognize the packages after installation

### lameenc Installation Issues

If `lameenc` fails to install:
- On macOS: `brew install lame` first, then `pip install lameenc`
- On Ubuntu: `apt-get install libmp3lame-dev` first
- On Windows: May need to install from wheel file

### Dashscope SDK Issues

If Dashscope installation fails:
```bash
pip install --upgrade dashscope
```

Or install from specific version:
```bash
pip install dashscope==1.14.0
```

## Testing After Installation

```bash
cd test
python run_all_tests.py
```

Expected results:
- **Extractor**: 4/4 tests pass
- **Audio Processor**: 5/5 tests pass  
- **TTS Generator**: 5/5 tests pass (requires API key)
- **Prescanner**: 5/5 tests pass (requires API key)
- **Setup**: All dependencies verified
