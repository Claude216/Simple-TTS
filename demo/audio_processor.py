"""
Audio Processor Module
Handles WAV processing, silence generation, and audio merging
Pure Python implementation with optional MP3 encoding
"""

import os
import wave
import struct
import logging
from typing import List, Optional
import io

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Optional MP3 encoder
try:
    import lameenc
    HAS_LAMEENC = True
except ImportError:
    HAS_LAMEENC = False
    logger.warning("lameenc not installed - MP3 encoding unavailable")


class AudioProcessor:
    """Process and merge audio files using pure Python wave module"""
    
    def __init__(self, sample_rate: int = 24000, channels: int = 1, sample_width: int = 2):
        """
        Initialize audio processor
        
        Args:
            sample_rate: Sample rate in Hz (default 24000)
            channels: Number of audio channels (default 1 for mono)
            sample_width: Sample width in bytes (default 2 for 16-bit)
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.sample_width = sample_width
        
    def generate_silence(self, duration: float, output_path: str) -> bool:
        """
        Generate a silent audio file
        
        Args:
            duration: Duration in seconds
            output_path: Path to save the silence file
            
        Returns:
            True if successful
        """
        try:
            logger.info(f"Generating {duration}s of silence")
            
            # Calculate number of frames
            num_frames = int(duration * self.sample_rate)
            
            # Create silence data (zeros)
            silence_data = b'\x00' * (num_frames * self.channels * self.sample_width)
            
            # Write WAV file
            with wave.open(output_path, 'wb') as wav_file:
                wav_file.setnchannels(self.channels)
                wav_file.setsampwidth(self.sample_width)
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(silence_data)
            
            logger.info(f"Silence saved to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating silence: {e}")
            return False
            
    def merge_audio_files(self, audio_files: List[str], output_path: str) -> bool:
        """
        Merge multiple WAV files into one
        
        Args:
            audio_files: List of WAV file paths to merge
            output_path: Output WAV file path
            
        Returns:
            True if successful
        """
        try:
            if not audio_files:
                logger.error("No audio files to merge")
                return False
                
            logger.info(f"Merging {len(audio_files)} audio files")
            
            # Read first file to get audio parameters
            with wave.open(audio_files[0], 'rb') as first_wav:
                params = first_wav.getparams()
                self.channels = params.nchannels
                self.sample_width = params.sampwidth
                self.sample_rate = params.framerate
                
            logger.info(f"Audio params: {self.sample_rate}Hz, {self.channels}ch, {self.sample_width*8}bit")
            
            # Merge all audio data
            merged_data = bytearray()
            
            for i, audio_file in enumerate(audio_files):
                logger.info(f"Processing {i+1}/{len(audio_files)}: {audio_file}")
                
                with wave.open(audio_file, 'rb') as wav_file:
                    # Verify parameters match
                    file_params = wav_file.getparams()
                    if (file_params.nchannels != self.channels or 
                        file_params.sampwidth != self.sample_width or 
                        file_params.framerate != self.sample_rate):
                        logger.warning(f"Audio parameters mismatch in {audio_file}, attempting to process anyway")
                    
                    # Read and append audio data
                    frames = wav_file.readframes(wav_file.getnframes())
                    merged_data.extend(frames)
                    
                duration_ms = (len(merged_data) / (self.sample_rate * self.channels * self.sample_width)) * 1000
                logger.info(f"Total duration: {duration_ms:.0f}ms")
            
            # Write merged audio
            logger.info(f"Writing merged audio to {output_path}")
            with wave.open(output_path, 'wb') as output_wav:
                output_wav.setnchannels(self.channels)
                output_wav.setsampwidth(self.sample_width)
                output_wav.setframerate(self.sample_rate)
                output_wav.writeframes(bytes(merged_data))
            
            file_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
            logger.info(f"Merge complete! File: {output_path} ({file_size:.2f} MB)")
            return True
            
        except Exception as e:
            logger.error(f"Error merging audio files: {e}")
            return False
            
    def get_audio_duration(self, audio_path: str) -> Optional[float]:
        """
        Get duration of WAV file in seconds
        
        Args:
            audio_path: Path to WAV file
            
        Returns:
            Duration in seconds, or None if error
        """
        try:
            with wave.open(audio_path, 'rb') as wav_file:
                frames = wav_file.getnframes()
                rate = wav_file.getframerate()
                duration = frames / float(rate)
                return duration
        except Exception as e:
            logger.error(f"Error getting audio duration: {e}")
            return None
            
    def wav_to_mp3(self, wav_path: str, mp3_path: str, bitrate: int = 128) -> bool:
        """
        Convert WAV file to MP3
        
        Args:
            wav_path: Input WAV file path
            mp3_path: Output MP3 file path
            bitrate: MP3 bitrate in kbps (default 128)
            
        Returns:
            True if successful
        """
        if not HAS_LAMEENC:
            logger.error("lameenc not installed. Install with: pip install lameenc")
            logger.info(f"Copying WAV to output instead: {mp3_path}")
            # Fallback: just copy the WAV file with .mp3 extension
            import shutil
            shutil.copy(wav_path, mp3_path.replace('.mp3', '.wav'))
            return False
            
        try:
            logger.info(f"Converting WAV to MP3 ({bitrate}kbps): {wav_path}")
            
            # Read WAV file
            with wave.open(wav_path, 'rb') as wav_file:
                params = wav_file.getparams()
                pcm_data = wav_file.readframes(wav_file.getnframes())
                
            # Initialize MP3 encoder
            encoder = lameenc.Encoder()
            encoder.set_bit_rate(bitrate)
            encoder.set_in_sample_rate(params.framerate)
            encoder.set_channels(params.nchannels)
            encoder.set_quality(2)  # 2 = high quality
            
            # Encode to MP3
            mp3_data = encoder.encode(pcm_data)
            mp3_data += encoder.flush()
            
            # Write MP3 file
            with open(mp3_path, 'wb') as mp3_file:
                mp3_file.write(mp3_data)
                
            file_size = os.path.getsize(mp3_path) / (1024 * 1024)
            logger.info(f"MP3 conversion complete: {mp3_path} ({file_size:.2f} MB)")
            return True
            
        except Exception as e:
            logger.error(f"Error converting to MP3: {e}")
            return False


class ChunkedAudioMerger:
    """Specialized merger for handling chunked TTS output"""
    
    def __init__(self, output_dir: str, processor: Optional[AudioProcessor] = None):
        """
        Initialize chunked audio merger
        
        Args:
            output_dir: Directory for output files
            processor: AudioProcessor instance (creates new if None)
        """
        self.output_dir = output_dir
        self.processor = processor or AudioProcessor()
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'chunks'), exist_ok=True)
        
    def add_pause_file(self, duration: float, index: int) -> str:
        """
        Create a pause/silence file
        
        Args:
            duration: Pause duration in seconds
            index: File index for naming
            
        Returns:
            Path to pause file
        """
        pause_file = os.path.join(self.output_dir, 'chunks', f'pause_{index:04d}.wav')
        self.processor.generate_silence(duration, pause_file)
        return pause_file
        
    def merge_all(self, audio_files: List[str], final_output: str, 
                 convert_to_mp3: bool = True) -> bool:
        """
        Merge all audio files into final output
        
        Args:
            audio_files: List of audio file paths (in order)
            final_output: Path for final output file (.mp3 or .wav)
            convert_to_mp3: Whether to convert final output to MP3 (default True)
            
        Returns:
            True if successful
        """
        # First merge to WAV
        if final_output.endswith('.mp3'):
            wav_output = final_output.replace('.mp3', '.wav')
        else:
            wav_output = final_output
            
        success = self.processor.merge_audio_files(audio_files, wav_output)
        
        if not success:
            return False
            
        # Convert to MP3 if requested
        if convert_to_mp3 and final_output.endswith('.mp3'):
            mp3_success = self.processor.wav_to_mp3(wav_output, final_output)
            
            # Clean up intermediate WAV if MP3 conversion succeeded
            if mp3_success and os.path.exists(wav_output):
                os.remove(wav_output)
                logger.info(f"Removed intermediate WAV: {wav_output}")
                
            return mp3_success
        
        return True


if __name__ == "__main__":
    # Test audio processing
    processor = AudioProcessor()
    
    # Test silence generation
    print("Testing silence generation...")
    silence_file = "test_silence.wav"
    if processor.generate_silence(2.0, silence_file):
        print(f"✓ Generated {silence_file}")
        duration = processor.get_audio_duration(silence_file)
        print(f"  Duration: {duration}s")
        
        # Clean up
        if os.path.exists(silence_file):
            os.remove(silence_file)
            
    # Test merger
    print("\nTesting ChunkedAudioMerger...")
    merger = ChunkedAudioMerger("test_output")
    print(f"✓ Created merger with output dir: {merger.output_dir}")
    
    # Create test pause
    pause = merger.add_pause_file(1.0, 1)
    print(f"✓ Created pause file: {pause}")
    
    # Test merging multiple pauses
    pause2 = merger.add_pause_file(0.5, 2)
    test_files = [pause, pause2]
    
    # Test WAV output
    output_wav = os.path.join("test_output", "merged.wav")
    if merger.merge_all(test_files, output_wav, convert_to_mp3=False):
        print(f"✓ Merged audio (WAV): {output_wav}")
        duration = processor.get_audio_duration(output_wav)
        print(f"  Total duration: {duration}s")
    
    # Test MP3 output
    if HAS_LAMEENC:
        output_mp3 = os.path.join("test_output", "merged.mp3")
        if merger.merge_all(test_files, output_mp3, convert_to_mp3=True):
            print(f"✓ Merged audio (MP3): {output_mp3}")
    else:
        print("ℹ️  Skipping MP3 test (lameenc not installed)")
    
    # Clean up
    import shutil
    if os.path.exists("test_output"):
        shutil.rmtree("test_output")
        print("✓ Cleaned up test files")
