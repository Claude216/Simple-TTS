"""
TTS Generator Module
Handles Qwen-TTS API integration with rate limiting and intelligent chunking
"""

import os
import time
import logging
import requests
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class TTSTask:
    """Represents a single TTS generation task"""
    text: str
    voice: str
    speaker_type: str  # man, woman, narrator, etc.
    pause_after: float = 0.0
    metadata: Dict[str, Any] = None


@dataclass
class TTSResult:
    """Result from TTS API call"""
    audio_url: str
    duration: float
    task: TTSTask


class RateLimitedTTS:
    """TTS generator with rate limiting and retry logic"""
    
    def __init__(self, api_key: str, config: Dict[str, Any], custom_voice_map: Dict[str, str] = None):
        """
        Initialize TTS generator
        
        Args:
            api_key: Dashscope API key
            config: Configuration dictionary
            custom_voice_map: Optional custom voice mapping to override config
        """
        self.api_key = api_key
        self.config = config
        self.endpoint = config['tts']['endpoint']
        self.model = config['tts']['model']
        # Use custom voice mapping if provided, otherwise use config
        self.voice_map = custom_voice_map if custom_voice_map else config['tts']['voice_map']
        self.base_delay = config['processing']['rate_limit_delay']
        self.max_retries = config['processing']['max_retries']
        self.max_chars = config['processing']['max_chars_per_tts_call']
        
        self.last_request_time = 0
        
    def _wait_for_rate_limit(self):
        """Enforce rate limiting between requests"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.base_delay:
            wait_time = self.base_delay - elapsed
            logger.debug(f"Rate limiting: waiting {wait_time:.2f}s")
            time.sleep(wait_time)
        self.last_request_time = time.time()
        
    def _map_voice(self, speaker_type: str) -> str:
        """
        Map speaker type to TTS voice
        
        Args:
            speaker_type: Speaker type (man, woman, narrator, etc.)
            
        Returns:
            Voice name for TTS API
        """
        voice = self.voice_map.get(speaker_type.lower(), "Serena")
        logger.debug(f"Mapping speaker '{speaker_type}' to voice '{voice}'")
        return voice
        
    def _chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks respecting sentence boundaries
        
        Args:
            text: Text to chunk
            
        Returns:
            List of text chunks
        """
        if len(text) <= self.max_chars:
            return [text]
            
        chunks = []
        sentences = text.replace('! ', '!|').replace('? ', '?|').replace('. ', '.|').split('|')
        
        current_chunk = ""
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # If adding this sentence would exceed limit, save current chunk
            if current_chunk and len(current_chunk) + len(sentence) + 1 > self.max_chars:
                chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                    
        # Add remaining text
        if current_chunk:
            chunks.append(current_chunk.strip())
            
        logger.info(f"Chunked text ({len(text)} chars) into {len(chunks)} chunks")
        return chunks
        
    def generate_audio(self, task: TTSTask) -> List[TTSResult]:
        """
        Generate audio for a single task with chunking if needed
        
        CRITICAL: Raises exception if ANY chunk fails to generate.
        Will NOT return empty list or None - either all chunks succeed or exception is raised.
        
        Args:
            task: TTS task to process
            
        Returns:
            List of TTS results (one per chunk)
            
        Raises:
            Exception: If any chunk fails to generate after retries
        """
        chunks = self._chunk_text(task.text)
        results = []
        
        for i, chunk in enumerate(chunks):
            logger.info(f"Processing chunk {i+1}/{len(chunks)} ({len(chunk)} chars)")
            
            # Create chunk task
            chunk_task = TTSTask(
                text=chunk,
                voice=task.voice,
                speaker_type=task.speaker_type,
                pause_after=task.pause_after if i == len(chunks) - 1 else 0.5,  # Small pause between chunks
                metadata={'chunk': i+1, 'total_chunks': len(chunks)}
            )
            
            result = self._generate_single(chunk_task)
            if result:
                results.append(result)
            else:
                # CRITICAL: Chunk generation failed - abort entire task
                error_msg = f"Failed to generate audio for chunk {i+1}/{len(chunks)}: {chunk[:100]}"
                logger.error(error_msg)
                raise Exception(error_msg)
        
        if not results:
            raise Exception(f"No audio generated for task: {task.text[:100]}")
                
        return results
        
    def _generate_single(self, task: TTSTask) -> Optional[TTSResult]:
        """
        Generate audio for a single chunk with retry logic
        
        Args:
            task: TTS task for a single chunk
            
        Returns:
            TTS result or None if failed
        """
        voice = self._map_voice(task.speaker_type)
        
        for attempt in range(self.max_retries):
            try:
                self._wait_for_rate_limit()
                
                logger.debug(f"Attempt {attempt+1}/{self.max_retries} for TTS generation")
                logger.info(f"Generating TTS for text: '{task.text[:100]}...' with voice: {voice}")
                
                # Use MultiModalConversation.call (correct API for qwen3-tts-flash)
                try:
                    import dashscope
                    
                    dashscope.api_key = self.api_key
                    
                    # Use CN endpoint
                    dashscope.base_http_api_url = 'https://dashscope.aliyuncs.com/api/v1'
                    
                    response = dashscope.MultiModalConversation.call(
                        model=self.model,
                        api_key=self.api_key,
                        text=task.text,
                        voice=voice,
                        language_type="English",  # Force English pronunciation
                        stream=False
                    )
                    
                    logger.info(f"Response status: {response.status_code if hasattr(response, 'status_code') else 'unknown'}")
                    
                    # Check for successful response
                    if hasattr(response, 'status_code') and response.status_code == 200:
                        if response.output and hasattr(response.output, 'audio') and response.output.audio:
                            audio_url = response.output.audio.url
                            duration = 0  # Duration not provided
                            
                            logger.info(f"TTS generation successful via MultiModalConversation API")
                            return TTSResult(
                                audio_url=audio_url,
                                duration=duration,
                                task=task
                            )
                        else:
                            logger.error(f"Response OK but no audio in output")
                            if attempt < self.max_retries - 1:
                                time.sleep(self.base_delay * (attempt + 1))
                            continue
                    else:
                        error_code = response.code if hasattr(response, 'code') else 'unknown'
                        error_msg = response.message if hasattr(response, 'message') else 'unknown'
                        logger.error(f"API error: {response.status_code} - {error_code}: {error_msg}")
                        if attempt < self.max_retries - 1:
                            time.sleep(self.base_delay * (attempt + 1))
                        continue
                        
                except ImportError:
                    logger.error("dashscope SDK not installed. Install with: pip install dashscope")
                    return None
                    
                except Exception as e:
                    logger.error(f"Unexpected error during TTS generation: {e}")
                    if attempt < self.max_retries - 1:
                        time.sleep(self.base_delay * (attempt + 1))
                    continue
                    
            except Exception as outer_e:
                logger.error(f"Outer exception: {outer_e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.base_delay)
                    
        logger.error(f"Failed to generate audio after {self.max_retries} attempts")
        return None
        
    def download_audio(self, url: str, output_path: str) -> bool:
        """
        Download audio file from URL
        
        Args:
            url: Audio file URL
            output_path: Path to save audio file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Downloading audio from {url}")
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                logger.info(f"Audio saved to {output_path}")
                return True
            else:
                logger.error(f"Failed to download audio: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error downloading audio: {e}")
            return False


if __name__ == "__main__":
    # Test TTS generation
    import json
    from dotenv import load_dotenv
    
    # Load .env from parent directory or current
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)
    else:
        load_dotenv()
    
    api_key = os.getenv('DASHSCOPE_API_KEY') or os.getenv('QWEN3TTS_API_KEY_CN')
    
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
        
    tts = RateLimitedTTS(api_key, config)
    
    # Test task
    task = TTSTask(
        text="Hello, this is a test of the text-to-speech system.",
        voice="Serena",
        speaker_type="narrator",
        pause_after=1.0
    )
    
    results = tts.generate_audio(task)
    
    if results:
        print(f"\nGenerated {len(results)} audio chunks")
        for i, result in enumerate(results):
            print(f"Chunk {i+1}: {result.duration}s - {result.audio_url}")
            
            # Download first chunk as test
            if i == 0:
                tts.download_audio(result.audio_url, 'test_audio.wav')
