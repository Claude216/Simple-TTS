"""
Main Pipeline Orchestrator
Coordinates document extraction, AI analysis, TTS generation, and audio merging
"""

import os
import json
import logging
from typing import Dict, List, Any
from dotenv import load_dotenv

# Handle both direct execution and module imports
try:
    from .extractor import DocumentExtractor
    from .prescanner import Prescanner
    from .tts_generator import RateLimitedTTS, TTSTask
    from .audio_processor import ChunkedAudioMerger, AudioProcessor
except ImportError:
    try:
        from demo.extractor import DocumentExtractor
        from demo.prescanner import Prescanner
        from demo.tts_generator import RateLimitedTTS, TTSTask
        from demo.audio_processor import ChunkedAudioMerger, AudioProcessor
    except ImportError:
        from extractor import DocumentExtractor
        from prescanner import Prescanner
        from tts_generator import RateLimitedTTS, TTSTask
        from audio_processor import ChunkedAudioMerger, AudioProcessor

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TTSPipeline:
    """Complete TTS audio generation pipeline"""
    
    def __init__(self, config_path: str = 'config.json', deepseek_api_key: str = None, dashscope_api_key: str = None, voice_mapping: Dict[str, str] = None):
        """
        Initialize pipeline with configuration
        
        Args:
            config_path: Path to configuration file
            deepseek_api_key: DeepSeek API key (optional, will use env var if not provided)
            dashscope_api_key: Dashscope/Qwen TTS API key (optional, will use env var if not provided)
            voice_mapping: Optional custom voice mapping dict (e.g., {'man': 'Ethan', 'woman': 'Cherry', 'narrator': 'Serena'})
        """
        # Load environment variables from parent directory (root) or current directory
        env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
        if os.path.exists(env_path):
            load_dotenv(env_path)
            logger.info(f"Loaded .env from: {env_path}")
        else:
            load_dotenv()  # Try current directory
            logger.info("Loaded .env from current directory")
        
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = json.load(f)
            
        # Get API keys - prioritize passed parameters, fall back to environment
        self.deepseek_api_key = deepseek_api_key or os.getenv('DEEPSEEK_API_KEY')
        self.dashscope_api_key = dashscope_api_key or os.getenv('DASHSCOPE_API_KEY') or os.getenv('QWEN3TTS_API_KEY_CN')
        
        if not self.deepseek_api_key:
            raise ValueError("DEEPSEEK_API_KEY not found in environment or parameters")
        if not self.dashscope_api_key:
            raise ValueError("DASHSCOPE_API_KEY (or QWEN3TTS_API_KEY_CN) not found in environment or parameters")
            
        # Initialize components
        self.prescanner = Prescanner(self.deepseek_api_key)
        self.tts = RateLimitedTTS(self.dashscope_api_key, self.config, voice_mapping)
        self.audio_processor = AudioProcessor()
        
        logger.info("Pipeline initialized successfully")
        
    def process_document(self, docx_path: str, output_dir: str = 'output', custom_prompt: str = None) -> str:
        """
        Process a docx file and generate final audio
        
        Args:
            docx_path: Path to input docx file
            output_dir: Directory for output files
            custom_prompt: Optional custom instructions for AI processing
            
        Returns:
            Path to final MP3 file
        """
        try:
            # Step 1: Extract document
            logger.info("=" * 80)
            logger.info("STEP 1: Document Extraction")
            logger.info("=" * 80)
            
            extractor = DocumentExtractor(docx_path)
            extraction = extractor.extract()
            text_content = extraction['text']
            
            logger.info(f"Extracted {len(text_content)} characters")
            
            # Step 2: Analyze with AI
            logger.info("\n" + "=" * 80)
            logger.info("STEP 2: AI Content Analysis")
            logger.info("=" * 80)
            
            if custom_prompt:
                logger.info(f"Using custom instructions: {custom_prompt}")
            
            analysis = self.prescanner.analyze_document(
                text_content,
                structured_input=extraction.get('structure'),
                custom_prompt=custom_prompt
            )
            
            tasks = analysis.get('tasks', [])
            summary = analysis.get('analysis_summary', {})
            
            logger.info(f"Analysis complete: {len(tasks)} tasks")
            logger.info(f"Summary: {json.dumps(summary, indent=2)}")
            
            # Validate tasks
            validation = self.prescanner.validate_tasks(tasks)
            logger.info(f"Validation: {validation['low_confidence_count']}/{validation['total_tasks']} "
                       f"low confidence tasks")
            
            # Step 3: Generate TTS audio
            logger.info("\n" + "=" * 80)
            logger.info("STEP 3: TTS Audio Generation")
            logger.info("=" * 80)
            
            audio_files = self._generate_audio_files(tasks, output_dir)
            
            logger.info(f"Generated {len(audio_files)} audio files")
            
            # Step 4: Merge audio
            logger.info("\n" + "=" * 80)
            logger.info("STEP 4: Audio Merging")
            logger.info("=" * 80)
            
            final_output = os.path.join(output_dir, 'final.mp3')
            merger = ChunkedAudioMerger(output_dir, self.audio_processor)
            
            success = merger.merge_all(audio_files, final_output)
            
            if success:
                logger.info(f"✅ Final audio saved to: {final_output}")
                
                # Get file size
                file_size = os.path.getsize(final_output) / (1024 * 1024)
                logger.info(f"File size: {file_size:.2f} MB")
                
                return final_output
            else:
                raise Exception("Failed to merge audio files")
                
        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            raise
            
    def _generate_audio_files(self, tasks: List[Dict], output_dir: str) -> List[str]:
        """
        Generate audio files for all tasks
        
        Note: Tasks are processed sequentially. The AI prescanner is responsible for
        duplicating tasks if passages need to be repeated, and inserting separator
        tasks with 5-second pauses between repetitions.
        
        Args:
            tasks: List of TTS tasks
            output_dir: Output directory
            
        Returns:
            List of audio file paths
        """
        chunks_dir = os.path.join(output_dir, 'chunks')
        os.makedirs(chunks_dir, exist_ok=True)
        
        audio_files = []
        file_index = 0
        
        # Process all tasks sequentially
        for i, task_dict in enumerate(tasks):
            logger.info(f"\nProcessing task {i+1}/{len(tasks)}")
            logger.info(f"  Type: {task_dict.get('segment_type')}")
            logger.info(f"  Role: {task_dict.get('role')}")
            
            content = task_dict.get('content', '').strip()
            pause_duration = task_dict.get('pause', 0.8)
            
            # Check if this is a separator task (empty content = silence only)
            is_separator = not content or task_dict.get('segment_type') in [
                'repetition_separator', 
                'conversation_separator', 
                'end_of_section'
            ]
            
            if is_separator:
                # Separator task: just add silence, no TTS
                logger.info(f"  Content: [SEPARATOR - {pause_duration}s silence]")
                file_index += 1
                pause_file = os.path.join(chunks_dir, f'pause_{file_index:04d}.wav')
                self.audio_processor.generate_silence(pause_duration, pause_file)
                audio_files.append(pause_file)
                logger.info(f"  ✓ Added {pause_duration}s silence separator")
                continue
            
            # Regular task with content
            logger.info(f"  Content: {content[:80]}...")
            
            # Create TTS task
            tts_task = TTSTask(
                text=content,
                voice=task_dict['role'],
                speaker_type=task_dict['role'],
                pause_after=pause_duration,
                metadata=task_dict
            )
            
            # Generate audio (will raise exception if fails)
            try:
                results = self.tts.generate_audio(tts_task)
            except Exception as e:
                logger.error(f"CRITICAL: TTS generation failed")
                logger.error(f"Failed content: {content[:200]}")
                logger.error(f"Error: {e}")
                raise Exception(f"Pipeline aborted: TTS generation failed. No incomplete audio will be generated.") from e
            
            # Download audio chunks
            for j, result in enumerate(results):
                file_index += 1
                audio_file = os.path.join(chunks_dir, f'chunk_{file_index:04d}.wav')
                
                if self.tts.download_audio(result.audio_url, audio_file):
                    audio_files.append(audio_file)
                    logger.info(f"  ✓ Saved: {audio_file}")
                else:
                    error_msg = f"Failed to download audio chunk {j+1} from {result.audio_url}"
                    logger.error(error_msg)
                    raise Exception(f"Pipeline aborted: {error_msg}")
            
            # Add pause after task
            if tts_task.pause_after > 0:
                file_index += 1
                pause_file = os.path.join(chunks_dir, f'pause_{file_index:04d}.wav')
                self.audio_processor.generate_silence(tts_task.pause_after, pause_file)
                audio_files.append(pause_file)
                logger.info(f"  ✓ Added pause: {tts_task.pause_after}s")
        
        return audio_files
        
    def cleanup_intermediate_files(self, output_dir: str, keep_chunks: bool = False):
        """
        Clean up intermediate files
        
        Args:
            output_dir: Output directory
            keep_chunks: Whether to keep chunk files
        """
        if not keep_chunks:
            chunks_dir = os.path.join(output_dir, 'chunks')
            if os.path.exists(chunks_dir):
                import shutil
                shutil.rmtree(chunks_dir)
                logger.info(f"Cleaned up chunks directory: {chunks_dir}")


def main():
    """Main entry point for pipeline"""
    import sys
    
    # Parse arguments
    if len(sys.argv) < 2:
        print("Usage: python pipeline.py <docx_file> [output_dir]")
        sys.exit(1)
        
    docx_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else 'output'
    
    # Verify input file
    if not os.path.exists(docx_path):
        print(f"Error: File not found: {docx_path}")
        sys.exit(1)
        
    print("=" * 80)
    print("Simple-TTS Audio Generation Pipeline")
    print("=" * 80)
    print(f"Input: {docx_path}")
    print(f"Output: {output_dir}/")
    print("=" * 80)
    
    # Initialize and run pipeline
    pipeline = TTSPipeline()
    
    try:
        final_output = pipeline.process_document(docx_path, output_dir)
        
        print("\n" + "=" * 80)
        print("✅ SUCCESS!")
        print("=" * 80)
        print(f"Final audio: {final_output}")
        print("=" * 80)
        
        # Ask about cleanup
        cleanup = input("\nClean up intermediate files? (y/n): ").lower()
        if cleanup == 'y':
            pipeline.cleanup_intermediate_files(output_dir)
            
    except Exception as e:
        print("\n" + "=" * 80)
        print("❌ FAILED!")
        print("=" * 80)
        print(f"Error: {e}")
        print("=" * 80)
        sys.exit(1)


if __name__ == "__main__":
    main()
