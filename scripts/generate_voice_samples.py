"""
Generate Voice Samples Script
Pre-generates sample audio for all available voices using Qwen TTS API
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from web.voice_config import get_all_voices, get_sample_text

# Load environment variables
load_dotenv()


def generate_voice_sample(voice_id: str, api_key: str, output_dir: str) -> bool:
    """
    Generate a voice sample and save it locally
    
    Args:
        voice_id: Voice ID to generate sample for
        api_key: Qwen TTS API key
        output_dir: Directory to save the sample
        
    Returns:
        True if successful, False otherwise
    """
    try:
        import dashscope
        
        dashscope.api_key = api_key
        dashscope.base_http_api_url = 'https://dashscope.aliyuncs.com/api/v1'
        
        sample_text = get_sample_text()
        
        print(f"Generating sample for {voice_id}...")
        
        response = dashscope.MultiModalConversation.call(
            model="qwen3-tts-flash",
            api_key=api_key,
            text=sample_text,
            voice=voice_id,
            language_type="English",
            stream=False
        )
        
        if hasattr(response, 'status_code') and response.status_code == 200:
            if response.output and hasattr(response.output, 'audio') and response.output.audio:
                audio_url = response.output.audio.url
                
                # Download audio
                audio_response = requests.get(audio_url, timeout=30)
                if audio_response.status_code == 200:
                    output_path = os.path.join(output_dir, f"{voice_id}_sample.mp3")
                    with open(output_path, 'wb') as f:
                        f.write(audio_response.content)
                    print(f"  ✓ Saved to {output_path}")
                    return True
                else:
                    print(f"  ✗ Failed to download audio: {audio_response.status_code}")
            else:
                print(f"  ✗ No audio in response")
        else:
            error_code = response.code if hasattr(response, 'code') else 'unknown'
            error_msg = response.message if hasattr(response, 'message') else 'unknown'
            print(f"  ✗ API error: {error_code} - {error_msg}")
        
        return False
        
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False


def main():
    """Main function to generate all voice samples"""
    
    # Get API key
    api_key = (
        os.getenv('QWEN3TTS_API_KEY_CN') or 
        os.getenv('QWEN3TTS_API_KEY_US') or 
        os.getenv('DASHSCOPE_API_KEY')
    )
    
    if not api_key:
        print("❌ No API key found. Please set QWEN3TTS_API_KEY_CN in your .env file")
        sys.exit(1)
    
    print("✅ API key found")
    print(f"📝 Sample text: '{get_sample_text()}'")
    
    # Create output directory
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'web', 'voice_samples')
    os.makedirs(output_dir, exist_ok=True)
    print(f"📁 Output directory: {output_dir}")
    
    # Get all voices
    voices = get_all_voices()
    print(f"\n🎙️ Generating samples for {len(voices)} voices...\n")
    
    success_count = 0
    failed_voices = []
    
    for voice in voices:
        if generate_voice_sample(voice.id, api_key, output_dir):
            success_count += 1
        else:
            failed_voices.append(voice.id)
    
    print(f"\n{'='*50}")
    print(f"✅ Successfully generated: {success_count}/{len(voices)} samples")
    
    if failed_voices:
        print(f"❌ Failed: {', '.join(failed_voices)}")
    
    print(f"\nSamples saved in: {output_dir}")


if __name__ == "__main__":
    main()
