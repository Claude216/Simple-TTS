"""
Test script to determine TTS character limit
Tests incrementally with English text and saves 80% safe limit
Uses the new MultiModalConversation interface (DashScope SDK 1.24.6+)
"""

import os
import time
import dashscope
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration - Load US and CN keys with their corresponding URLs
US_API_KEY = os.getenv('QWEN3TTS_API_KEY_US')
CN_API_KEY = os.getenv('QWEN3TTS_API_KEY_CN')
US_BASE_URL = os.getenv('QWEN3TTS_API_BASE_URL')
CN_BASE_URL = os.getenv('QWEN3TTS_API_CN_URL')

# Clean up values (remove quotes if present)
if US_API_KEY:
    US_API_KEY = US_API_KEY.strip('"\'')
if CN_API_KEY:
    CN_API_KEY = CN_API_KEY.strip('"\'')
if US_BASE_URL:
    US_BASE_URL = US_BASE_URL.strip('"\'')
if CN_BASE_URL:
    CN_BASE_URL = CN_BASE_URL.strip('"\'')
    # Fix CN endpoint URL (remove /compatible-mode, use /api/v1)
    CN_BASE_URL = CN_BASE_URL.replace('/compatible-mode/v1', '/api/v1')

# Initialize variables
API_KEY = None
BASE_URL = None

# Try CN API key first (as fallback)
if CN_API_KEY and CN_BASE_URL:
    API_KEY = CN_API_KEY
    BASE_URL = CN_BASE_URL
    print(f"\nUsing CN API key: {API_KEY[:20]}...")
    print(f"CN Base URL (corrected): {BASE_URL}")
elif US_API_KEY and US_BASE_URL:
    API_KEY = US_API_KEY
    BASE_URL = US_BASE_URL
    print(f"\nUsing US API key: {API_KEY[:20]}...")
    print(f"US Base URL: {BASE_URL}")
else:
    raise ValueError("No API key found in environment variables")

# Set API key and endpoint (always load from .env)
if API_KEY:
    dashscope.api_key = API_KEY
    dashscope.base_http_api_url = BASE_URL

    print(f"API Key: {API_KEY[:20]}...")
    print(f"Base URL (from .env): {BASE_URL}")
else:
    raise ValueError("API_KEY is None!")

# Test configuration
# Use working demo configuration
TEST_SIZES = [500, 600, 700, 800, 1000, 1500, 2000]
VOICE = "Ethan"  # Male voice (from demo config)
MODEL = "cosyvoice-v1"  # Model that works with demo config


def generate_test_text(length):
    """Generate English test text of specified length"""
    base_sentence = "This is a test sentence for text to speech synthesis. We are checking the character limit. "
    
    repeat_count = (length // len(base_sentence)) + 1
    text = base_sentence * repeat_count
    return text[:length]


def test_tts_limit():
    """Test TTS with incrementally longer text"""
    
    print(f"\nTesting TTS character limit...")
    print(f"Model: {MODEL}")
    print(f"Voice: {VOICE}")
    print("-" * 60)
    
    max_successful = 0
    
    for test_size in TEST_SIZES:
        print(f"\nTesting with {test_size} characters...")
        
        # Generate test text
        test_text = generate_test_text(test_size)
        print(f"  Text length: {len(test_text)}")
        
        try:
            # Try using the new MultiModalConversation interface
            import dashscope
            
            start_time = time.time()
            
            # Debug: print what we're sending
            print(f"  Calling API with MultiModalConversation:")
            print(f"    model: {MODEL}")
            print(f"    voice: {VOICE}")
            print(f"    api_key: {API_KEY[:20] if API_KEY else 'None'}")
            print(f"    base_url: {dashscope.base_http_api_url}")
            
            response = dashscope.MultiModalConversation.call(
                model=MODEL,
                text=test_text,
                voice=VOICE,
                stream=False
            )
            elapsed = time.time() - start_time
            
            # Print response to understand structure
            print(f"  Response: {response}")
            print(f"  Response str: {str(response)[:500]}")
            
            # Try to get audio URL from response
            audio_url = None
            try:
                # The response object might have different structure
                # Try common patterns
                if hasattr(response, 'output'):
                    print(f"  Has 'output' attribute")
                    output_val = response.output
                    if output_val:
                        print(f"  Output value type: {type(output_val).__name__}")
                        if hasattr(output_val, 'audio_url'):
                            audio_url = output_val.audio_url
                        elif hasattr(output_val, 'audio'):
                            audio_obj = output_val.audio
                            if hasattr(audio_obj, 'url'):
                                audio_url = audio_obj.url
                # Also check if response is a dict-like object
                response_dict = response.get() if hasattr(response, 'get') else None
                if response_dict:
                    print(f"  Response dict: {response_dict}")
            except Exception as debug_e:
                print(f"  Debug error: {debug_e}")
            
            if audio_url:
                print(f"  ✓ SUCCESS - Got audio URL: {audio_url[:50]}...")
                print(f"  Time taken: {elapsed:.2f}s")
                max_successful = test_size
            else:
                print(f"  ✗ FAILED - No audio URL found")
                break
                
        except Exception as e:
            error_msg = str(e)
            print(f"  ✗ FAILED - Error: {error_msg[:150]}")
            # Check if it's a size limit error
            if "exceeds" in error_msg.lower() or "limit" in error_msg.lower() or "max" in error_msg.lower():
                print(f"    -> Reached character limit")
                break
        
        # Small delay between tests to avoid rate limiting
        time.sleep(2)
    
    # Calculate 80% safe limit
    safe_limit = int(max_successful * 0.8)
    
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"Maximum successful: {max_successful} characters")
    print(f"80% Safe limit: {safe_limit} characters")
    print("=" * 60)
    
    # Save to file
    output_file = "tts_char_limit.txt"
    with open(output_file, 'w') as f:
        f.write(str(safe_limit))
    
    print(f"\n✓ Safe limit saved to: {output_file}")
    
    return safe_limit


if __name__ == "__main__":
    try:
        safe_limit = test_tts_limit()
        print(f"\n✓ Test complete. Use {safe_limit} characters as the safe limit for TTS generation.")
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        raise
