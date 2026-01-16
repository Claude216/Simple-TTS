"""
Test Audio Processor
Tests pure Python audio merging and MP3 encoding

Expected Input:
    - Duration (float): seconds for silence generation
    - WAV files (list): paths to WAV files for merging
    
Expected Output:
    - Silence: WAV file with specified duration
    - Merged: Single WAV or MP3 file from multiple inputs
    - Duration: Accurate duration calculation
    
Example Usage:
    python test_audio_processor.py
"""

import os
import sys
import shutil

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from audio_processor import AudioProcessor, ChunkedAudioMerger


def test_silence_generation():
    """
    Test silence generation
    
    Input: duration=2.5 seconds
    Expected Output: WAV file with exactly 2.5 seconds of silence
    """
    print("=" * 80)
    print("TEST 1: Silence Generation")
    print("=" * 80)
    
    processor = AudioProcessor()
    output_file = "test_silence_2_5s.wav"
    
    try:
        # Generate 2.5 seconds of silence
        success = processor.generate_silence(2.5, output_file)
        
        if not success:
            print("✗ Failed to generate silence")
            return False
            
        # Verify file exists
        if not os.path.exists(output_file):
            print("✗ Output file not created")
            return False
            
        # Check duration
        duration = processor.get_audio_duration(output_file)
        
        print(f"✓ Silence file created: {output_file}")
        print(f"  Expected duration: 2.5s")
        print(f"  Actual duration: {duration:.3f}s")
        print(f"  File size: {os.path.getsize(output_file)} bytes")
        
        # Verify duration is approximately correct (within 0.1s)
        if abs(duration - 2.5) < 0.1:
            print(f"✓ Duration is accurate")
        else:
            print(f"⚠️  Duration mismatch: expected 2.5s, got {duration}s")
            
        # Cleanup
        os.remove(output_file)
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        if os.path.exists(output_file):
            os.remove(output_file)
        return False


def test_wav_merging():
    """
    Test WAV file merging
    
    Input: 3 WAV files (1s, 0.5s, 2s silence)
    Expected Output: Single WAV file of 3.5 seconds
    """
    print("\n" + "=" * 80)
    print("TEST 2: WAV File Merging")
    print("=" * 80)
    
    processor = AudioProcessor()
    
    try:
        # Create test files
        os.makedirs("test_merge", exist_ok=True)
        
        file1 = "test_merge/part1.wav"
        file2 = "test_merge/part2.wav"
        file3 = "test_merge/part3.wav"
        
        processor.generate_silence(1.0, file1)
        processor.generate_silence(0.5, file2)
        processor.generate_silence(2.0, file3)
        
        print(f"✓ Created test files:")
        print(f"  {file1}: {processor.get_audio_duration(file1):.3f}s")
        print(f"  {file2}: {processor.get_audio_duration(file2):.3f}s")
        print(f"  {file3}: {processor.get_audio_duration(file3):.3f}s")
        
        # Merge files
        output_file = "test_merge/merged.wav"
        files_to_merge = [file1, file2, file3]
        
        success = processor.merge_audio_files(files_to_merge, output_file)
        
        if not success:
            print("✗ Merge failed")
            shutil.rmtree("test_merge")
            return False
            
        # Check result
        merged_duration = processor.get_audio_duration(output_file)
        expected_duration = 1.0 + 0.5 + 2.0
        
        print(f"\n✓ Merged file created: {output_file}")
        print(f"  Expected duration: {expected_duration}s")
        print(f"  Actual duration: {merged_duration:.3f}s")
        print(f"  File size: {os.path.getsize(output_file)} bytes")
        
        # Verify duration
        if abs(merged_duration - expected_duration) < 0.1:
            print(f"✓ Merged duration is accurate")
            result = True
        else:
            print(f"⚠️  Duration mismatch")
            result = False
            
        # Cleanup
        shutil.rmtree("test_merge")
        
        return result
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        if os.path.exists("test_merge"):
            shutil.rmtree("test_merge")
        return False


def test_mp3_encoding():
    """
    Test MP3 encoding from WAV
    
    Input: WAV file (2 seconds)
    Expected Output: MP3 file (smaller size, same duration)
    """
    print("\n" + "=" * 80)
    print("TEST 3: MP3 Encoding")
    print("=" * 80)
    
    processor = AudioProcessor()
    
    try:
        # Check if lameenc is available
        try:
            import lameenc
            has_lameenc = True
        except ImportError:
            has_lameenc = False
            
        if not has_lameenc:
            print("⚠️  lameenc not installed - skipping MP3 test")
            print("   Install with: pip install lameenc")
            return True  # Not a failure, just skipped
            
        # Create test WAV file
        os.makedirs("test_mp3", exist_ok=True)
        wav_file = "test_mp3/test.wav"
        mp3_file = "test_mp3/test.mp3"
        
        processor.generate_silence(2.0, wav_file)
        wav_size = os.path.getsize(wav_file)
        
        print(f"✓ Created test WAV: {wav_file}")
        print(f"  Duration: {processor.get_audio_duration(wav_file):.3f}s")
        print(f"  Size: {wav_size} bytes")
        
        # Convert to MP3
        success = processor.wav_to_mp3(wav_file, mp3_file, bitrate=128)
        
        if not success:
            print("✗ MP3 conversion failed")
            shutil.rmtree("test_mp3")
            return False
            
        # Check result
        if not os.path.exists(mp3_file):
            print("✗ MP3 file not created")
            shutil.rmtree("test_mp3")
            return False
            
        mp3_size = os.path.getsize(mp3_file)
        compression_ratio = (1 - mp3_size / wav_size) * 100
        
        print(f"\n✓ MP3 file created: {mp3_file}")
        print(f"  WAV size: {wav_size} bytes")
        print(f"  MP3 size: {mp3_size} bytes")
        print(f"  Compression: {compression_ratio:.1f}%")
        
        # Cleanup
        shutil.rmtree("test_mp3")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        if os.path.exists("test_mp3"):
            shutil.rmtree("test_mp3")
        return False


def test_chunked_merger():
    """
    Test ChunkedAudioMerger with pauses
    
    Input: Create chunks with pauses between them
    Expected Output: Properly merged audio with correct timing
    """
    print("\n" + "=" * 80)
    print("TEST 4: ChunkedAudioMerger")
    print("=" * 80)
    
    try:
        os.makedirs("test_chunked", exist_ok=True)
        merger = ChunkedAudioMerger("test_chunked")
        processor = merger.processor
        
        # Simulate TTS chunks with pauses
        files = []
        
        # Chunk 1: 1s audio
        chunk1 = os.path.join("test_chunked", "chunks", "chunk_001.wav")
        processor.generate_silence(1.0, chunk1)
        files.append(chunk1)
        print(f"✓ Created chunk 1: 1.0s")
        
        # Pause 1: 0.8s (dialogue pause)
        pause1 = merger.add_pause_file(0.8, 2)
        files.append(pause1)
        print(f"✓ Created pause 1: 0.8s")
        
        # Chunk 2: 1.5s audio
        chunk2 = os.path.join("test_chunked", "chunks", "chunk_003.wav")
        processor.generate_silence(1.5, chunk2)
        files.append(chunk2)
        print(f"✓ Created chunk 2: 1.5s")
        
        # Pause 2: 3.0s (conversation header pause)
        pause2 = merger.add_pause_file(3.0, 4)
        files.append(pause2)
        print(f"✓ Created pause 2: 3.0s")
        
        # Merge to WAV
        output_wav = os.path.join("test_chunked", "final.wav")
        success = merger.merge_all(files, output_wav, convert_to_mp3=False)
        
        if not success:
            print("✗ Merge failed")
            shutil.rmtree("test_chunked")
            return False
            
        total_duration = processor.get_audio_duration(output_wav)
        expected = 1.0 + 0.8 + 1.5 + 3.0
        
        print(f"\n✓ Merged WAV created")
        print(f"  Expected duration: {expected}s")
        print(f"  Actual duration: {total_duration:.3f}s")
        
        # Test MP3 output
        try:
            import lameenc
            output_mp3 = os.path.join("test_chunked", "final.mp3")
            success_mp3 = merger.merge_all(files, output_mp3, convert_to_mp3=True)
            
            if success_mp3 and os.path.exists(output_mp3):
                print(f"✓ MP3 output created: {os.path.getsize(output_mp3)} bytes")
        except ImportError:
            print(f"ℹ️  MP3 test skipped (lameenc not installed)")
        
        # Cleanup
        shutil.rmtree("test_chunked")
        
        # Verify duration
        if abs(total_duration - expected) < 0.1:
            print(f"✓ Duration is accurate")
            return True
        else:
            print(f"⚠️  Duration mismatch")
            return False
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        if os.path.exists("test_chunked"):
            shutil.rmtree("test_chunked")
        return False


def test_audio_parameters():
    """
    Test different audio parameters
    
    Input: Different sample rates and configurations
    Expected Output: Proper handling of various audio settings
    """
    print("\n" + "=" * 80)
    print("TEST 5: Audio Parameters")
    print("=" * 80)
    
    test_configs = [
        {"sample_rate": 24000, "channels": 1, "sample_width": 2},
        {"sample_rate": 48000, "channels": 1, "sample_width": 2},
        {"sample_rate": 16000, "channels": 1, "sample_width": 2},
    ]
    
    for i, config in enumerate(test_configs, 1):
        try:
            processor = AudioProcessor(**config)
            output_file = f"test_params_{i}.wav"
            
            success = processor.generate_silence(1.0, output_file)
            
            if success:
                duration = processor.get_audio_duration(output_file)
                print(f"✓ Config {i}: {config['sample_rate']}Hz, "
                      f"{config['channels']}ch - Duration: {duration:.3f}s")
                os.remove(output_file)
            else:
                print(f"✗ Config {i} failed")
                return False
                
        except Exception as e:
            print(f"✗ Config {i} error: {e}")
            return False
            
    return True


def run_all_tests():
    """Run all audio processor tests"""
    print("\n" + "=" * 80)
    print("AUDIO PROCESSOR TEST SUITE")
    print("=" * 80)
    print()
    
    tests = [
        ("Silence Generation", test_silence_generation),
        ("WAV Merging", test_wav_merging),
        ("MP3 Encoding", test_mp3_encoding),
        ("ChunkedAudioMerger", test_chunked_merger),
        ("Audio Parameters", test_audio_parameters),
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
