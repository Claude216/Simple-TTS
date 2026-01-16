"""
Diagnostic script v2 - Test qwen3-tts-flash with English voices
"""

import os
import sys
from dotenv import load_dotenv

# Load environment
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env')
load_dotenv(env_path)

print("=" * 80)
print("TTS API DIAGNOSTIC V2 - Testing qwen3-tts-flash")
print("=" * 80)

# Check both API keys
cn_key = os.getenv('QWEN3TTS_API_KEY_CN')
us_key = os.getenv('QWEN3TTS_API_KEY_US')

print("\nAPI Keys:")
print(f"  CN Key: {cn_key[:10] if cn_key else 'NOT FOUND'}...{cn_key[-10:] if cn_key else ''}")
print(f"  US Key: {us_key[:10] if us_key else 'NOT FOUND'}...{us_key[-10:] if us_key else ''}")

# Try both keys with correct endpoints
for key_name, api_key, base_url in [
    ("US (International)", us_key, "https://dashscope-intl.aliyuncs.com/api/v1"),
    ("CN (China)", cn_key, "https://dashscope.aliyuncs.com/api/v1"),
]:
    if not api_key:
        print(f"\n✗ {key_name}: Key not found, skipping")
        continue
        
    print("\n" + "=" * 80)
    print(f"Testing with {key_name} API")
    print(f"Base URL: {base_url}")
    print("=" * 80)
    
    try:
        import dashscope
        
        dashscope.api_key = api_key
        dashscope.base_http_api_url = base_url
        print(f"✓ SDK configured")
    except ImportError as e:
        print(f"✗ Failed to import: {e}")
        continue
    
    # Test different voices with qwen3-tts-flash using MultiModalConversation
    test_configs = [
        {"voice": "Serena", "desc": "Narrator (female)"},
        {"voice": "Ethan", "desc": "Man (male)"},
        {"voice": "Cherry", "desc": "Woman (female)"},
    ]
    
    test_text = "Hello world"
    
    for i, config in enumerate(test_configs):
        print(f"\nTest {i+1}: {config['desc']}")
        print(f"  Model: qwen3-tts-flash")
        print(f"  Voice: {config['voice']}")
        print(f"  Text: '{test_text}'")
        print("-" * 40)
        
        try:
            # Use MultiModalConversation.call (correct API for qwen3-tts-flash)
            response = dashscope.MultiModalConversation.call(
                model="qwen3-tts-flash",
                api_key=api_key,
                text=test_text,
                voice=config['voice'],
                language_type="English",
                stream=False
            )
            
            print(f"  Response: {response}")
            print(f"  Response type: {type(response)}")
            
            # Check response status
            if hasattr(response, 'status_code'):
                print(f"  Status code: {response.status_code}")
            
            # Try to get audio from response
            if hasattr(response, 'output') and response.output:
                print(f"  Has output: True")
                output = response.output
                print(f"  Output type: {type(output)}")
                
                # Check for audio.url (not audio_url!)
                if hasattr(output, 'audio') and output.audio:
                    audio = output.audio
                    if hasattr(audio, 'url'):
                        audio_url = audio.url
                        print(f"  ✓ SUCCESS! Audio URL: {audio_url[:80]}...")
                        
                        # Download and save
                        import requests
                        audio_data = requests.get(audio_url).content
                        key_suffix = "us" if key_name.startswith("US") else "cn"
                        output_file = f"test_audio_{key_suffix}_{config['voice']}.wav"
                        with open(output_file, 'wb') as f:
                            f.write(audio_data)
                        print(f"  ✓ Saved to: {output_file} ({len(audio_data)} bytes)")
                    else:
                        print(f"  ✗ No url in audio")
                        print(f"  Audio attributes: {dir(audio)}")
                else:
                    print(f"  ✗ No audio in output")
                    print(f"  Output attributes: {dir(output)}")
            else:
                print(f"  ✗ No output in response")
                
        except Exception as e:
            print(f"  ✗ EXCEPTION: {e}")

print("\n" + "=" * 80)
print("DIAGNOSTIC COMPLETE")
print("=" * 80)

print("\n📋 KEY FINDINGS:")
print("1. Which API key works (US or CN)?")
print("2. Which voices work with qwen3-tts-flash?")
print("3. Use the working combination in config.json and tts_generator.py")
