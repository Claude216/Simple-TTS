# Simple-TTS Streamlit App

A simple and beautiful Streamlit web interface for local testing of the Simple-TTS pipeline.

## Quick Start

```bash
# Option 1: Use the start script (easiest)
bash start_streamlit.sh

# Option 2: Manual start
pip install streamlit
streamlit run web/streamlit_app.py
```

Visit: `http://localhost:8501`

## Features

### User Interface
- 🎨 **Beautiful Design** - Gradient headers, clean layout
- � **User API Keys** - Secure password inputs for your API keys
- �📤 **Easy Upload** - Simple file uploader with drag-and-drop support
- 📊 **Real-time Progress** - Progress bar and status updates
- 🎵 **Audio Preview** - Built-in audio player
- ⬇️ **Download** - One-click MP3 download

### Functionality
- ✅ Uses the enhanced pipeline from `demo/`
- ✅ AI-powered document analysis
- ✅ Multiple natural voices (Ethan, Cherry, Serena)
- ✅ Automatic repetition detection
- ✅ Perfect pause structure
- ✅ Number-to-word conversion
- ✅ MP3 output

### Tabs
1. **🎵 Generate Audio** - Upload and process documents
2. **📖 Features** - Feature showcase and details
3. **❓ Help** - Instructions and troubleshooting

## Screenshots

### Main Interface
- Gradient header with project branding
- API key inputs with registration links
- File uploader with size and type display
- Generate button with processing status

### Processing
- Progress bar with percentage
- Status updates (Initializing → Extracting → Processing → Complete)
- Spinner for long operations

### Results
- Audio player for immediate preview
- File size and name display
- Download button for MP3 file

## Configuration

### API Keys (Required)
You need to provide your own API keys in the sidebar:

- **DeepSeek API Key** - Get yours at [platform.deepseek.com/api_keys](https://platform.deepseek.com/api_keys)
- **Qwen TTS API Key (DashScope)** - Get yours at [Alibaba Cloud DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/activate-dashscope-and-create-an-api-key)

> **Note:** Keys are stored only in your browser session and are not saved anywhere. You'll need to re-enter them each time you start a new session.

### API Key Status
The sidebar shows validation status:
- ✅ Green checkmark = Both keys provided
- ⚠️ Yellow warning = One or both keys missing
- ℹ️ Info = Waiting for keys

## Usage

1. **Start the app**
   ```bash
   bash start_streamlit.sh
   ```

2. **Open browser**
   - Navigate to `http://localhost:8501`
   
3. **Enter API Keys**
   - In the sidebar, paste your DeepSeek API key
   - Paste your Qwen TTS API key
   - Click the links if you need to register for API keys

4. **Upload document**
   - Click "Browse files" or drag and drop
   - Select a DOCX file

5. **Generate audio**
   - Click "🎵 Generate Audio" button
   - Wait 2-5 minutes for processing

6. **Preview and download**
   - Listen to audio in the player
   - Click "⬇️ Download MP3" to save

## Advantages vs Flask App

| Feature | Streamlit | Flask |
|---------|-----------|-------|
| **Setup** | 1 command | Multiple files |
| **Development** | Hot reload | Manual restart |
| **UI** | Built-in components | Custom HTML/CSS |
| **Best For** | Local testing | Production deployment |
| **Ease of Use** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |

## File Structure

```
streamlit_app.py          # Main Streamlit application
start_streamlit.sh        # Quick start script
streamlit_outputs/        # Generated MP3 files (auto-created)
```

## Technical Details

### Session State
- `processing` - Whether a job is currently running
- `output_file` - Path to generated MP3
- `error` - Error message if generation fails

### Processing Flow
1. Upload file → Temporary directory
2. Initialize pipeline from `demo/`
3. Process document with progress updates
4. Save MP3 to `streamlit_outputs/`
5. Show player and download button

### Output Location
Generated files are saved to `streamlit_outputs/` with timestamp:
- Format: `output_YYYYMMDD_HHMMSS.mp3`
- Automatically created if doesn't exist
- Gitignored (not tracked)

## Troubleshooting

### Issue: "Import streamlit could not be resolved"
**Solution:**
```bash
pip install streamlit
```

### Issue: "API key missing"
**Solution:**
1. Create `.env` file in project root
2. Add API keys (see Configuration above)
3. Restart Streamlit

### Issue: "Pipeline not found"
**Solution:**
Ensure `demo/` directory exists with all files:
- `pipeline.py`
- `prescanner.py`
- `tts_generator.py`
- `audio_processor.py`
- `extractor.py`
- `config.json`

### Issue: Page doesn't auto-refresh after processing
**Solution:**
Click anywhere on the page to trigger rerun

### Issue: Audio player shows error
**Solution:**
Check that the MP3 file was successfully generated in `streamlit_outputs/`

## Customization

### Change Port
```bash
streamlit run streamlit_app.py --server.port 8502
```

### Disable Auto-open Browser
```bash
streamlit run streamlit_app.py --server.headless true
```

### Change Theme
Create `.streamlit/config.toml`:
```toml
[theme]
primaryColor="#667eea"
backgroundColor="#ffffff"
secondaryBackgroundColor="#f8f9ff"
textColor="#262730"
font="sans serif"
```

## Comparison: Streamlit vs Web App (Flask)

### Streamlit (This App)
✅ **Pros:**
- Extremely easy to set up (1 command)
- Hot reload during development
- Built-in UI components
- Perfect for local testing
- No HTML/CSS/JavaScript needed

❌ **Cons:**
- Not ideal for production at scale
- Single user at a time (per instance)
- Less control over UI

### Flask Web App (webapp.py)
✅ **Pros:**
- Production-ready
- Multiple concurrent users
- Full control over UI/UX
- Better for deployment
- RESTful API available

❌ **Cons:**
- More setup required
- Need to write HTML/CSS
- More complex architecture

## Recommendation

- **Use Streamlit** (`streamlit_app.py`) for:
  - Quick local testing
  - Personal use
  - Demos
  - Development

- **Use Flask** (`webapp.py`) for:
  - Production deployment
  - Multiple users
  - Cloud hosting
  - API access

## Performance

- **Startup Time:** < 5 seconds
- **Processing Time:** 2-5 minutes (same as CLI/Flask)
- **Memory Usage:** ~500MB during processing
- **File Size Limit:** 200MB (Streamlit default)

## Tips

1. **Keep browser tab open** during processing
2. **Don't refresh** while generating audio
3. **Check sidebar** for API key status before uploading
4. **Use Help tab** for troubleshooting
5. **Generated files** stay in `streamlit_outputs/` until manually deleted

## Support

For issues:
1. Check the **❓ Help** tab in the app
2. Verify API keys in sidebar
3. Check console output for errors
4. See main project documentation

## What's Next?

After testing locally with Streamlit:
1. Use Flask app (`webapp.py`) for production
2. Deploy to cloud (see `README_WEBAPP.md`)
3. Share with others via hosted URL

---

**Enjoy testing Simple-TTS locally! 🎧**
