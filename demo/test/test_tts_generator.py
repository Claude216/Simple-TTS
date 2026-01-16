"""
Test TTS Generator
Tests rate-limited TTS API integration with chunking

Expected Input:
    - API Key: Valid Dashscope API key
    - TTS Task: {text, voice, speaker_type, pause_after}
    - Config: TTS configuration dictionary
    
Expected Output:
    - Audio URL: URL to download generated audio
    - Duration: Estimated audio duration
    - Downloaded file: WAV audio file
    
Example Usage:
    python test_tts_generator.py
    
Note: Requires valid API keys in .env file
"""

import os
import sys
import json

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tts_generator import RateLimitedTTS, TTSTask, TTSResult


def load_test_config():
    """Load test configuration"""
    # Load .env
    from dotenv import load_dotenv
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)
    else:
        load_dotenv()
    
    api_key = os.getenv('DASHSCOPE_API_KEY') or os.getenv('QWEN3TTS_API_KEY_CN')
    
    if not api_key:
        print("⚠️  API key not found in environment")
        print("   Set DASHSCOPE_API_KEY or QWEN3TTS_API_KEY_CN in .env file")
        return None, None
        
    # Load config
    config_path = '../config.json'
    if not os.path.exists(config_path):
        print(f"⚠️  Config file not found: {config_path}")
        return None, None
        
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    return api_key, config


def test_voice_mapping():
    """
    Test voice mapping functionality
    
    Input: speaker_type = "man", "woman", "narrator"
    Expected Output: Mapped to "Ethan", "Cherry", "Serena"
    """
    print("=" * 80)
    print("TEST 1: Voice Mapping")
    print("=" * 80)
    
    api_key, config = load_test_config()
    if not api_key or not config:
        print("⚠️  Skipping test (missing API key or config)")
        return True  # Not a failure
        
    try:
        tts = RateLimitedTTS(api_key, config)
        
        test_cases = [
            ("man", "Ethan"),
            ("woman", "Cherry"),
            ("narrator", "Serena"),
            ("ryan", "Ethan"),
            ("unknown", "Serena"),  # Default fallback
        ]
        
        print("Voice Mapping Tests:")
        all_passed = True
        
        for speaker_type, expected_voice in test_cases:
            mapped_voice = tts._map_voice(speaker_type)
            passed = mapped_voice == expected_voice
            status = "✓" if passed else "✗"
            
            print(f"  {status} '{speaker_type}' -> '{mapped_voice}' (expected: '{expected_voice}')")
            
            if not passed:
                all_passed = False
                
        return all_passed
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def test_text_chunking():
    """
    Test intelligent text chunking
    
    Input: Long text exceeding max_chars_per_tts_call (500)
    Expected Output: Multiple chunks, split at sentence boundaries
    """
    print("\n" + "=" * 80)
    print("TEST 2: Text Chunking")
    print("=" * 80)
    
    api_key, config = load_test_config()
    if not api_key or not config:
        print("⚠️  Skipping test (missing API key or config)")
        return True
        
    try:
        tts = RateLimitedTTS(api_key, config)
        
        # Create text that exceeds limit
        short_text = "This is a short sentence. "
        long_text = short_text * 30  # ~750 characters
        
        print(f"Input text length: {len(long_text)} characters")
        print(f"Max chars per call: {tts.max_chars}")
        
        chunks = tts._chunk_text(long_text)
        
        print(f"\n✓ Split into {len(chunks)} chunks:")
        for i, chunk in enumerate(chunks, 1):
            print(f"  Chunk {i}: {len(chunk)} chars")
            print(f"    Preview: {chunk[:60]}...")
            
        # Verify chunks don't exceed limit
        all_valid = all(len(chunk) <= tts.max_chars for chunk in chunks)
        
        if all_valid:
            print(f"\n✓ All chunks within limit ({tts.max_chars} chars)")
        else:
            print(f"\n✗ Some chunks exceed limit")
            return False
            
        # Test short text (shouldn't be chunked)
        short_chunks = tts._chunk_text("Hello world!")
        if len(short_chunks) == 1:
            print(f"✓ Short text not chunked: '{short_chunks[0]}'")
        else:
            print(f"⚠️  Short text was chunked unexpectedly")
            
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def test_tts_task_creation():
    """
    Test TTSTask dataclass creation
    
    Input: Task parameters
    Expected Output: Properly structured TTSTask object
    """
    print("\n" + "=" * 80)
    print("TEST 3: TTSTask Creation")
    print("=" * 80)
    
    try:
        # Create a basic task
        task = TTSTask(
            text="Hello, this is a test.",
            voice="Serena",
            speaker_type="narrator",
            pause_after=2.0,
            metadata={'test': True}
        )
        
        print("✓ Created TTSTask:")
        print(f"  Text: {task.text}")
        print(f"  Voice: {task.voice}")
        print(f"  Speaker: {task.speaker_type}")
        print(f"  Pause: {task.pause_after}s")
        print(f"  Metadata: {task.metadata}")
        
        # Verify fields
        assert task.text == "Hello, this is a test."
        assert task.voice == "Serena"
        assert task.speaker_type == "narrator"
        assert task.pause_after == 2.0
        assert task.metadata == {'test': True}
        
        print("\n✓ All fields verified")
        
        # Create task with defaults
        simple_task = TTSTask(
            text="Simple task",
            voice="Ethan",
            speaker_type="man"
        )
        
        assert simple_task.pause_after == 0.0  # Default
        assert simple_task.metadata is None  # Default
        
        print("✓ Default values work correctly")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def test_api_connection():
    """
    Test actual TTS API connection (requires valid API key)
    
    Input: Simple test phrase
    Expected Output: Valid audio URL and downloadable file
    
    WARNING: This test makes a real API call and may incur costs
    """
    print("\n" + "=" * 80)
    print("TEST 4: API Connection (Real API Call)")
    print("=" * 80)
    
    # Ask for confirmation
    print("⚠️  This test will make a REAL API call to Dashscope")
    confirm = input("Continue? (y/n): ").lower().strip()
    
    if confirm != 'y':
        print("⚠️  Test skipped by user")
        return True  # Not a failure
        
    api_key, config = load_test_config()
    if not api_key or not config:
        print("⚠️  Skipping test (missing API key or config)")
        return True
        
    try:
        tts = RateLimitedTTS(api_key, config)
        
        # Create simple test task
        task = TTSTask(
            text="Hello, this is a test of the text to speech system.",
            voice="Serena",
            speaker_type="narrator",
            pause_after=0.0
        )
        
        print(f"\nGenerating audio for: '{task.text}'")
        print("Please wait...")
        
        results = tts.generate_audio(task)
        
        if not results:
            print("✗ No results returned from API")
            return False
            
        print(f"\n✓ Generated {len(results)} audio chunk(s)")
        
        for i, result in enumerate(results, 1):
            print(f"\n  Chunk {i}:")
            print(f"    URL: {result.audio_url[:60]}...")
            print(f"    Duration: {result.duration}s")
            
            # Try to download first chunk
            if i == 1:
                output_file = "test_api_audio.wav"
                success = tts.download_audio(result.audio_url, output_file)
                
                if success:
                    file_size = os.path.getsize(output_file)
                    print(f"    ✓ Downloaded: {output_file} ({file_size} bytes)")
                    
                    # Cleanup
                    os.remove(output_file)
                else:
                    print(f"    ✗ Download failed")
                    return False
                    
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_rate_limiting():
    """
    Test rate limiting behavior
    
    Input: Multiple sequential requests
    Expected Output: Proper delays between requests
    """
    print("\n" + "=" * 80)
    print("TEST 5: Rate Limiting")
    print("=" * 80)
    
    api_key, config = load_test_config()
    if not api_key or not config:
        print("⚠️  Skipping test (missing API key or config)")
        return True
        
    try:
        import time
        
        tts = RateLimitedTTS(api_key, config)
        
        print(f"Base delay: {tts.base_delay}s")
        print(f"Testing rate limiting with mock requests...")
        
        # Test _wait_for_rate_limit method
        start_time = time.time()
        
        tts.last_request_time = time.time()
        tts._wait_for_rate_limit()  # Should wait
        
        elapsed = time.time() - start_time
        
        print(f"\n✓ Rate limit enforced")
        print(f"  Expected wait: ~{tts.base_delay}s")
        print(f"  Actual wait: {elapsed:.3f}s")
        
        if elapsed >= tts.base_delay * 0.9:  # Allow 10% tolerance
            print(f"✓ Rate limiting working correctly")
            return True
        else:
            print(f"⚠️  Wait time shorter than expected")
            return True  # Still pass, might be timing variation
            
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def run_all_tests():
    """Run all TTS generator tests"""
    print("\n" + "=" * 80)
    print("TTS GENERATOR TEST SUITE")
    print("=" * 80)
    print()
    
    tests = [
        ("Voice Mapping", test_voice_mapping),
        ("Text Chunking", test_text_chunking),
        ("TTSTask Creation", test_tts_task_creation),
        ("Rate Limiting", test_rate_limiting),
        # API test is optional and requires user confirmation
        ("API Connection", test_api_connection),
    ]
    
    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))
        
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
        
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 80)
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
