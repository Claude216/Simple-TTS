# API Keys Update - User-Provided Keys

## Overview

The Simple-TTS web applications (both Flask and Streamlit) have been updated to require users to provide their own API keys instead of using server-side keys. This improves security and prevents abuse of the service.

## What Changed

### 1. Pipeline (`demo/pipeline.py`)
- Added optional parameters to `__init__()`: `deepseek_api_key` and `dashscope_api_key`
- Keys can now be passed as parameters OR loaded from environment variables (backward compatible)
- This allows both CLI usage (with .env file) and web usage (with user-provided keys)

**New signature:**
```python
def __init__(self, config_path: str = 'config.json', 
             deepseek_api_key: str = None, 
             dashscope_api_key: str = None):
```

### 2. Streamlit App (`web/streamlit_app.py`)
- **Sidebar:** Added two password input fields for API keys
- **Links:** Added registration links to DeepSeek and Alibaba Cloud DashScope
- **Validation:** Shows status indicators (✅/⚠️/ℹ️) for key validation
- **Session State:** Keys stored in session state for the duration of the session
- **Pipeline Call:** Keys passed to pipeline during initialization

**User Experience:**
1. Open app at http://localhost:8501
2. Enter DeepSeek API key in sidebar (password field)
3. Enter Qwen TTS API key in sidebar (password field)
4. See green checkmark when both keys are provided
5. Upload file and generate audio

### 3. Flask Web App (`web/webapp.py`)
- **Form Data:** API keys accepted via POST request body
- **Validation:** Checks for both keys before processing
- **Background Task:** Keys passed to pipeline in background thread

**HTML Template (`web/templates/index.html`):**
- Added API keys section above file upload
- Two password input fields with labels
- Links to API key registration pages
- JavaScript validation before upload
- Keys included in FormData on submission

**User Experience:**
1. Open app at http://localhost:5000
2. Enter DeepSeek API key (password field)
3. Enter Qwen TTS API key (password field)
4. See validation status update
5. Upload file and generate audio

### 4. Documentation Updates
Updated the following documentation files:
- `README.md` - Main readme with new API key requirements
- `docs/README_WEBAPP.md` - Flask app documentation
- `docs/README_STREAMLIT.md` - Streamlit app documentation

## API Key Registration

Users need to register for API keys at:

### DeepSeek API
- URL: https://platform.deepseek.com/api_keys
- Used for: AI document analysis and intelligent parsing
- Cost: Pay-as-you-go pricing

### Qwen TTS API (DashScope)
- URL: https://help.aliyun.com/zh/dashscope/developer-reference/activate-dashscope-and-create-an-api-key
- Used for: Text-to-speech generation
- Cost: Pay-as-you-go pricing

## Security Benefits

1. **No Server-Side Keys:** Server doesn't store or manage API keys
2. **User Responsibility:** Each user uses their own quota and pays for their usage
3. **No Abuse Risk:** Can't abuse server's API keys since they don't exist
4. **Session Only:** Keys stored only in browser session (Streamlit) or sent per-request (Flask)

## Backward Compatibility

The CLI usage remains unchanged and still uses `.env` file:

```bash
# Create .env file with your keys
DEEPSEEK_API_KEY=sk-your-key
QWEN3TTS_API_KEY_CN=sk-your-key

# Run pipeline
cd demo
python pipeline.py path/to/exam.docx
```

The pipeline will:
1. First check if keys were passed as parameters (for web apps)
2. Fall back to environment variables (for CLI usage)
3. Raise error if neither method provides valid keys

## Testing

### Test Streamlit App
```bash
bash start_streamlit.sh
# Open http://localhost:8501
# Enter API keys in sidebar
# Upload a test DOCX file
# Verify audio generation works
```

### Test Flask App
```bash
bash start_webapp.sh
# Open http://localhost:5000
# Enter API keys in form
# Upload a test DOCX file
# Verify audio generation works
```

### Test CLI (unchanged)
```bash
cd demo
python pipeline.py example_inputs/listening_problem.docx
# Should work with keys from .env file
```

## Migration Guide for Existing Deployments

If you have an existing deployment with server-side API keys:

1. **Docker/Cloud Deployments:**
   - You can still use environment variables for now
   - Users can also provide their own keys which will override env vars
   - Consider removing env vars in future updates for security

2. **Update Documentation:**
   - Inform users they need their own API keys
   - Provide registration links
   - Update any deployment instructions

3. **Remove Environment Variables (optional):**
   - If you want to force user keys only
   - Remove `DEEPSEEK_API_KEY` and `QWEN3TTS_API_KEY_CN` from your deployment
   - Pipeline will only work with user-provided keys

## Files Modified

### Core Pipeline
- `demo/pipeline.py` - Added optional API key parameters

### Web Applications
- `web/streamlit_app.py` - Added API key inputs and validation
- `web/webapp.py` - Added API key form fields and validation
- `web/templates/index.html` - Added API key input UI

### Documentation
- `README.md` - Updated with user API key requirements
- `docs/README_WEBAPP.md` - Updated Flask app documentation
- `docs/README_STREAMLIT.md` - Updated Streamlit app documentation
- `docs/API_KEYS_UPDATE.md` - This file

## Summary

✅ Pipeline supports both parameter-based and environment-based API keys
✅ Streamlit app requires user to provide API keys in sidebar
✅ Flask app requires user to provide API keys in web form
✅ Both apps include links to API key registration pages
✅ CLI usage remains unchanged (uses .env file)
✅ Documentation updated to reflect new requirements
✅ Backward compatible with existing deployments
