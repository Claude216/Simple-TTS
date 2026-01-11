import dashscope
from dashscope.audio.tts_v2 import SpeechSynthesizer, AudioFormat
import os
import sys

def test_connection():
    api_key = os.getenv("DASHSCOPE_API_KEY")
    
    # Manually load .env if api_key is missing
    if not api_key and os.path.exists(".env"):
        print("Loading .env file manually...")
        with open(".env", "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    key = key.strip()
                    if key in ["DASHSCOPE_API_KEY", "QWEN3TTS_API_KEY_US", "QWEN3TTS_API_KEY_CN"]:
                        api_key = value.strip().strip("'").strip('"')
                        print(f"Loaded {key} from .env")
                        break

    if not api_key:
        print("Please set DASHSCOPE_API_KEY environment variable or ensure it is in your .env file.")
        # specific for this user context, maybe they want to paste it
        if len(sys.argv) > 1:
            api_key = sys.argv[1]
        else:
            print("Usage: python debug_connection.py <API_KEY>")
            return

    # Monkey-patch to increase timeout for valid testing
    original_connect = SpeechSynthesizer._SpeechSynthesizer__connect
    def patched_connect(self, timeout=30):
        print(f"Debug: calling connect with timeout={timeout}s (patched)")
        # It seems __connect takes a positional argument, not keyword 'timeout'
        return original_connect(self, 30)
    SpeechSynthesizer._SpeechSynthesizer__connect = patched_connect

    dashscope.api_key = api_key
    dashscope.base_http_api_url = "https://dashscope-intl.aliyuncs.com/api/v1"
    
    print(f"Testing connectivity with API Key: {api_key[:4]}...{api_key[-4:]}")
    print(f"Using Endpoint: {dashscope.base_http_api_url}")
    
    # Simple short text
    text = "Hello"
    model = "qwen3-tts-flash"
    voice = "gary"
    
    try:
        print(f"Initializing SpeechSynthesizer with model={model}, voice={voice}...")
        synthesizer = SpeechSynthesizer(model=model, voice=voice, format=AudioFormat.WAV_48000HZ_MONO_16BIT)
        
        print("Calling synthesizer...")
        audio_data = synthesizer.call(text)
        
        if audio_data:
            print("Success! Audio data received.")
            print(f"Audio data length: {len(audio_data)} bytes")
        else:
            print("Call returned no audio data but no exception.")
            
    except Exception as e:
        print(f"Caught exception: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_connection()
