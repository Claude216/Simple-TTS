# Simple-TTS Desktop Application

## Installation

1. Download `SimpleTTS.exe` from the [Releases page](https://github.com/Claude216/Simple-TTS/releases)
2. Save it to a convenient location (e.g., Desktop or Documents)
3. Double-click to run

## First Run

### Windows Defender Warning
On first run, Windows Defender may block the application because it's not signed:

1. Click **"More info"**
2. Click **"Run anyway"**

Alternatively, add an exception in Windows Security settings.

### Startup Process
- The console window will appear showing startup progress
- Wait 5-10 seconds for the server to initialize
- Your default browser will open automatically
- The application interface will load

## Using the Application

### Required Information
You'll need:
- **DeepSeek API Key**: Get it from [DeepSeek Platform](https://platform.deepseek.com/)
- **Qwen TTS API Key**: Get it from [Alibaba Cloud DashScope](https://dashscope.aliyun.com/)

### Steps
1. Select your language (English/Chinese)
2. Enter your API keys
3. Upload a .docx file with listening exam questions
4. (Optional) Add custom instructions in the prompt field
5. Click "Generate Audio"
6. Wait for processing (progress shown in real-time)
7. Download the generated audio file

## Troubleshooting

### Issue: Multiple browser windows opening
**Solution**: Make sure you're using v1.0.2 or later. Delete old versions and re-download.

### Issue: Application won't start
**Possible causes**:
- Antivirus blocking the executable → Add exception
- Port already in use → Close other local servers
- Missing dependencies → Re-download the latest version

### Issue: "Server failed to start"
**Solutions**:
1. Close the application completely
2. Wait 10 seconds
3. Run again
4. If problem persists, restart your computer

### Issue: Processing fails
**Check**:
- API keys are correct (no extra spaces)
- You have sufficient API credits
- Internet connection is stable
- .docx file is properly formatted

## Technical Details

### What gets installed?
SimpleTTS.exe is a **portable application** - everything is contained in the single executable file:
- Python interpreter
- All required libraries
- Web interface
- Processing pipeline

### What data is stored?
- **Nothing on our servers** - all processing happens locally
- API keys are only used during your session (not saved)
- Generated audio files are saved to your selected location
- No telemetry or usage tracking

### System Requirements
- **OS**: Windows 10 or later (64-bit)
- **RAM**: 2GB minimum, 4GB recommended
- **Disk Space**: 200MB for the application
- **Internet**: Required for API calls

## Closing the Application

To stop SimpleTTS:
1. Close the browser tab
2. Close the console window, OR
3. Press `Ctrl+C` in the console window

## Updates

To update to a new version:
1. Download the latest SimpleTTS.exe from the Releases page
2. Replace the old file with the new one
3. That's it!

## Support

If you encounter issues:
1. Check this README first
2. Look for similar issues in the GitHub Issues tab
3. Create a new issue with:
   - Error message (if any)
   - Windows version
   - Steps to reproduce

## Privacy & Security

- Your API keys are sent directly to DeepSeek and Alibaba Cloud
- We don't intercept, store, or log your keys
- All document processing happens on your machine
- Only AI analysis and TTS generation use external APIs

## Version History

### v1.0.2 (Latest)
- Fixed: Application now runs Streamlit in-process (no subprocess issues)
- Fixed: Browser opens only once after server is ready
- Improved: Better startup reliability

### v1.0.1
- Fixed: Infinite browser window opening
- Added: Server health checking

### v1.0.0
- Initial desktop application release
- Bilingual support (English/Chinese)
- Custom prompt feature
- User-provided API keys
