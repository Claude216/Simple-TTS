"""
Diagnostic script to understand TTS API behavior and failure cases
"""

import os
import sys
from dotenv import load_dotenv

# Load environment - go up two levels from demo/test to Simple-TTS root
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env')
load_dotenv(env_path)

api_key = os.getenv('QWEN3TTS_API_KEY_CN')
if not api_key:
    print("ERROR: QWEN3TTS_API_KEY_CN not found in .env")
    sys.exit(1)

print("=" * 80)
print("TTS API DIAGNOSTIC")
print("=" * 80)

# Test 1: Check SDK version and available methods
print("\n1. Checking Dashscope SDK...")
try:
    import dashscope
    print(f"✓ dashscope version: {dashscope.__version__ if hasattr(dashscope, '__version__') else 'unknown'}")
    print(f"✓ API key loaded: {api_key[:10]}...{api_key[-10:]}")
    dashscope.api_key = api_key
except ImportError as e:
    print(f"✗ Failed to import dashscope: {e}")
    sys.exit(1)

# Test 2: Check available TTS imports
print("\n2. Checking TTS imports...")
try:
    from dashscope.audio.tts_v2 import SpeechSynthesizer, AudioFormat
    print("✓ Found tts_v2 API (NEW)")
    use_v2 = True
except ImportError:
    print("✗ tts_v2 not available")
    use_v2 = False

try:
    from dashscope.audio.qwen_tts import SpeechSynthesizer as OldSynthesizer
    print("✓ Found qwen_tts API (OLD)")
    use_old = True
except ImportError:
    print("✗ qwen_tts not available")
    use_old = False

if not use_v2 and not use_old:
    print("\n✗ No TTS API available!")
    sys.exit(1)

# Test 3: Test simple text generation
test_texts = [
    "Hello world",
    "Conversation one.",
    "Conversation one....",  # This is what's failing!
    "Question one. What is your name?",
    "1",
    "one",
]

print("\n3. Testing TTS generation with different text inputs...")
print("=" * 80)

for i, text in enumerate(test_texts):
    print(f"\nTest {i+1}: '{text}'")
    print("-" * 40)
    
    # Try v2 API first
    if use_v2:
        print("Using tts_v2 API...")
        try:
            from dashscope.audio.tts_v2 import SpeechSynthesizer, AudioFormat
            
            synthesizer = SpeechSynthesizer(
                model="cosyvoice-v1",
                voice="Serena",
                format=AudioFormat.WAV_24000HZ_MONO_16BIT
            )
            
            result = synthesizer.call(text)
            
            print(f"  Result type: {type(result)}")
            print(f"  Result: {result}")
            
            if result:
                print(f"  ✓ SUCCESS: Audio data length: {len(result)} bytes")
            else:
                print(f"  ✗ FAILED: No audio data returned")
                
        except Exception as e:
            print(f"  ✗ EXCEPTION: {e}")
            import traceback
            traceback.print_exc()
    
    # Try old API if v2 failed or not available
    if use_old and (not use_v2 or not result):
        print("Using qwen_tts API...")
        try:
            from dashscope.audio.qwen_tts import SpeechSynthesizer as OldSynthesizer
            
            response = OldSynthesizer.call(
                model="cosyvoice-v1",
                text=text,
                voice="Serena"
            )
            
            print(f"  Response type: {type(response)}")
            print(f"  Response attributes: {dir(response)}")
            
            if hasattr(response, 'status_code'):
                print(f"  Status code: {response.status_code}")
            
            if hasattr(response, 'output'):
                print(f"  Has output: True")
                print(f"  Output type: {type(response.output)}")
                print(f"  Output: {response.output}")
                
                if hasattr(response.output, 'audio_url'):
                    print(f"  ✓ Found audio_url: {response.output.audio_url[:50]}")
                elif hasattr(response.output, 'audio'):
                    print(f"  ✓ Found audio: {type(response.output.audio)}")
                else:
                    print(f"  ✗ No audio_url or audio field in output")
            else:
                print(f"  ✗ No output field in response")
                
        except Exception as e:
            print(f"  ✗ EXCEPTION: {e}")
            import traceback
            traceback.print_exc()

print("\n" + "=" * 80)
print("DIAGNOSTIC COMPLETE")
print("=" * 80)

# Summary
print("\nKEY FINDINGS:")
print("1. Which API is available? ", "tts_v2" if use_v2 else "qwen_tts" if use_old else "NONE")
print("2. Which texts succeeded?")
print("3. Which texts failed?")
print("4. What response structure do we get?")
print("\nUse this info to fix tts_generator.py!")
