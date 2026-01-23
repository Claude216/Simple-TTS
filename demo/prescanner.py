"""
Enhanced Prescanner Module
AI-powered content analysis for TTS generation using DeepSeek API
Accepts structured input from extractor and adds numbering
"""

import json
import logging
import time
from typing import Dict, List, Any, Optional
from openai import OpenAI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Prescanner:
    """Analyze document content and assign voices with DeepSeek AI"""
    
    def __init__(self, api_key: str):
        """
        Initialize prescanner with DeepSeek API
        
        Args:
            api_key: DeepSeek API key
        """
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com"
        )
        
    def analyze_document(self, text_content: str, 
                        structured_input: Optional[Dict] = None,
                        custom_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze document and create TTS tasks using two-phase approach
        
        Phase 1: Split document into sections
        Phase 2: Process each section individually to avoid token limits
        
        Args:
            text_content: Raw text content from document
            structured_input: Optional structured data from extractor
            custom_prompt: Optional custom instructions from user
            
        Returns:
            Dictionary with tasks and analysis summary
        """
        logger.info("Starting two-phase document analysis...")
        
        # Phase 1: Split into sections
        sections = self._split_into_sections(text_content)
        logger.info(f"Phase 1 complete: Split into {len(sections)} sections")
        
        # Phase 2: Process each section
        all_tasks = []
        for i, section in enumerate(sections, 1):
            logger.info(f"Phase 2: Processing section {i}/{len(sections)}...")
            section_result = self._analyze_section(
                section, 
                structured_input=structured_input,
                custom_prompt=custom_prompt
            )
            
            if 'tasks' in section_result:
                all_tasks.extend(section_result['tasks'])
        
        # Post-process all tasks
        for task in all_tasks:
            if 'content' in task:
                task['content'] = self._convert_numbers_to_words(task['content'])
                task['content'] = self._remove_speaker_markers(task['content'])
        
        # Generate summary
        analysis_summary = {
            'total_tasks': len(all_tasks),
            'sections_processed': len(sections),
            'dialogue_count': sum(1 for t in all_tasks if t.get('segment_type') == 'dialogue'),
            'question_count': sum(1 for t in all_tasks if t.get('segment_type') == 'question'),
        }
        
        logger.info(f"Analysis complete! Generated {len(all_tasks)} tasks from {len(sections)} sections")
        
        return {
            'tasks': all_tasks,
            'analysis_summary': analysis_summary
        }
    
    def _split_into_sections(self, text_content: str) -> List[Dict[str, str]]:
        """
        Phase 1: Split document into manageable sections
        
        Args:
            text_content: Full document text
            
        Returns:
            List of section dictionaries with metadata
        """
        system_prompt = """You are a document analyzer. Split the English listening exam document into logical sections.

Identify major sections like:
- Section A, Section B, Section C
- Part I, Part II, Part III
- Different question groups

For each section, provide:
- section_id: "A", "B", "C" or "1", "2", "3"
- section_title: "Section A", "Part One", etc.
- start_marker: First few words to identify where section starts
- end_marker: Last few words before next section
- content_type: "conversations", "questions", "passages", or "mixed"

Output JSON format:
{
  "sections": [
    {
      "section_id": "A",
      "section_title": "Section A",
      "start_marker": "Text 1",
      "content_type": "conversations",
      "estimated_length": "short/medium/long"
    }
  ]
}"""

        user_message = f"""Analyze this document and split it into logical sections:

{text_content}

Identify all major sections and provide metadata for each."""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=2048  # Lightweight splitting doesn't need much
            )
            
            split_result = json.loads(response.choices[0].message.content)
            
            # Extract sections from the document based on markers
            sections = []
            lines = text_content.split('\n')
            
            if 'sections' in split_result:
                for section_meta in split_result['sections']:
                    # Find section content by start marker
                    start_marker = section_meta.get('start_marker', '')
                    section_content = []
                    capturing = False
                    
                    for line in lines:
                        # Simple matching - if line contains start marker, start capturing
                        if not capturing and start_marker and start_marker.lower() in line.lower():
                            capturing = True
                        
                        if capturing:
                            section_content.append(line)
                            
                            # Stop at next section marker (Section X, Part X, etc.)
                            if len(section_content) > 5 and any(
                                marker in line for marker in ['Section ', 'Part ', 'Text ']
                            ) and line != section_content[0]:
                                # Check if this is a new section
                                current_section_id = section_meta.get('section_id', '')
                                if current_section_id not in line:
                                    section_content.pop()  # Remove the new section line
                                    break
                    
                    if section_content:
                        sections.append({
                            'metadata': section_meta,
                            'content': '\n'.join(section_content)
                        })
            
            # Fallback: If no sections found or splitting failed, treat as one section
            if not sections:
                logger.warning("Section splitting unclear, processing as single section")
                sections = [{
                    'metadata': {'section_id': '1', 'content_type': 'mixed'},
                    'content': text_content
                }]
            
            return sections
            
        except Exception as e:
            logger.warning(f"Section splitting failed: {e}, treating as single section")
            return [{
                'metadata': {'section_id': '1', 'content_type': 'mixed'},
                'content': text_content
            }]
    
    def _analyze_section(self, section: Dict[str, str],
                        structured_input: Optional[Dict] = None,
                        custom_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Phase 2: Analyze a single section in detail
        
        Args:
            section: Section dictionary with metadata and content
            structured_input: Optional structured data from extractor
            custom_prompt: Optional custom instructions from user
            
        Returns:
            Dictionary with tasks for this section
        """
        system_prompt = self._get_system_prompt()
        
        # Add custom prompt to system prompt if provided
        if custom_prompt:
            system_prompt += f"\n\nADDITIONAL USER INSTRUCTIONS:\n{custom_prompt}"
        
        section_content = section['content']
        section_metadata = section.get('metadata', {})
        
        # Prepare input message
        user_message = f"""Parse this section of an English listening exam:

SECTION INFO: {json.dumps(section_metadata)}

IMPORTANT: Output MUST be pure English text. Convert all numbers to English words (1 → "one", 2 → "two", etc.)

SECTION CONTENT:
{section_content}

Parse into audio tasks with proper voice assignments and numbering. Remember: Use English words for all numbers."""
            
        try:
            logger.info(f"Analyzing section (content length: {len(section_content)} chars)...")
            
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=8192
            )
            
            response_content = response.choices[0].message.content
            logger.info(f"Received response: {len(response_content)} characters")
            
            # Check if response was truncated
            if response.choices[0].finish_reason == "length":
                logger.warning("Section response was truncated! Consider further splitting.")
                # Try to salvage the response by fixing truncated JSON
                response_content = self._fix_truncated_json(response_content)
            
            # Validate JSON before parsing
            try:
                result = json.loads(response_content)
            except json.JSONDecodeError as json_err:
                logger.error(f"JSON parsing error at position {json_err.pos}")
                logger.error(f"Response length: {len(response_content)} chars")
                logger.error(f"Last 200 chars: {response_content[-200:]}")
                
                # Try to fix common JSON issues
                fixed_content = self._fix_truncated_json(response_content)
                result = json.loads(fixed_content)
            
            return result
            
        except Exception as e:
            logger.error(f"Section analysis error: {e}")
            # Return empty result instead of failing completely
            return {'tasks': [], 'analysis_summary': {'error': str(e)}}
            
        try:
            logger.info("Analyzing document with DeepSeek AI...")
            
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=8192  # DeepSeek API maximum
            )
            
            response_content = response.choices[0].message.content
            logger.info(f"Received response: {len(response_content)} characters")
            
            # Check if response was truncated
            if response.choices[0].finish_reason == "length":
                logger.warning("Response was truncated due to max_tokens limit!")
                # Try to salvage the response by fixing truncated JSON
                response_content = self._fix_truncated_json(response_content)
            
            # Validate JSON before parsing
            try:
                result = json.loads(response_content)
            except json.JSONDecodeError as json_err:
                logger.error(f"JSON parsing error at position {json_err.pos}")
                logger.error(f"Response length: {len(response_content)} chars")
                logger.error(f"Last 200 chars: {response_content[-200:]}")
                
                # Try to fix common JSON issues
                fixed_content = self._fix_truncated_json(response_content)
                result = json.loads(fixed_content)
            
            logger.info("Analysis complete!")
            
            # Post-process tasks to ensure English numbers
            if 'tasks' in result:
                for task in result['tasks']:
                    if 'content' in task:
                        # Convert any remaining digit numbers to words
                        task['content'] = self._convert_numbers_to_words(task['content'])
                        # Remove speaker markers (M:, W:, etc.)
                        task['content'] = self._remove_speaker_markers(task['content'])
            
            return result
            
        except Exception as e:
            logger.error(f"DeepSeek API error: {e}")
            raise
            
    def _get_system_prompt(self) -> str:
        """Get the comprehensive system prompt for analysis"""
        return """You are an expert at analyzing English listening exam documents. 
Parse document into audio tasks with voice assignments.

CRITICAL: ALL OUTPUT TEXT MUST BE IN PURE ENGLISH
- Write numbers as English words: "one", "two", "three" (NOT as digits 1, 2, 3)
- Write "Question one" NOT "Question 1" or "问题1"
- Write "Conversation one" NOT "Conversation 1"
- Remove ALL Chinese characters or mixed language text
- Ensure numbers like "1)", "2)", "3)" become "one", "two", "three" in spoken text

ROLES:
- narrator: Section headers, directions, questions, passages
- man: First speaker in dialogues (standard male voice)
- woman: Second speaker in dialogues (standard female voice)
- ryan, elias, jada, dylan: Additional voices for multi-way conversations (choose contextually)

CRITICAL FORMATTING HANDLING:
1. Word documents may use automatic numbering (1., 2., 3.) stored as XML list formatting
2. If conversation numbers are visible in Word but missing from extracted text, ADD them:
   - Section A: Prepend "Conversation one.", "Conversation two.", "Conversation three." to dialogue starts
   - Section B/C: Prepend "Question one.", "Question two." to "Q:" entries
3. If directions say "5 conversations" but only 3 exist, USE ACTUAL COUNT from text
4. Never invent missing content - work with what's actually present
5. Track conversation boundaries by topic changes and speaker patterns

AUTO-NUMBERING RULES:
1. Add "Conversation one.", "Conversation two.", etc. before each dialogue section (use English words for numbers)
2. Add "Question one.", "Question two.", etc. before each question (use English words for numbers)
3. Numbers should be spoken by the narrator role
4. Insert as separate task or prepend to content
5. ALWAYS write numbers as English words in the "content" field

SEGMENT TYPES (Use these exact types):
- section_title: "Section A", "Section B", "Part one" (5s pause)
- section_description: Directions/instructions at start of section (5s pause)
- conversation_header: "Conversation one.", "Conversation two." (3s pause)
- dialogue: Individual M:/W: lines (0.8s pause)
- question: "Question one. [text]" (5s pause)
- question_description: "Questions one to five" group headers (5s pause)
- passage: Long narrative/monologue text (1.5s pause)
- repetition_separator: Empty task for 5s pause between repetitions
- conversation_separator: Empty task for 5s pause between different conversations
- end_of_section: Empty task for 10s pause at end of section (before next section title)

DETECTION RULES:
1. Detect sections (Section A/B/C, Part I/II) → create section_title + section_description tasks
2. Identify conversation starts by speaker alternation (M: then W:) → create conversation_header
3. After last conversation/content in section → insert end_of_section (10s pause) before next section
4. Between different conversations (not repetitions) → insert conversation_separator (5s pause)
5. Mark questions with narrator: "Question one. [text]" → 5s pause
6. Dialogue lines → 0.8s pause after each
7. For Section A: Auto-infer conversation numbers based on M:W: pattern and topic changes
8. Always separate section title from description with 5s pause
9. Always separate section description from first content with 5s pause

REPETITION DETECTION (CRITICAL):
1. Look for phrases like "twice", "two times", "three times", "you will hear X twice" in directions
2. When a passage/speech should be repeated, GENERATE DUPLICATE TASKS (don't use a "repeat" field)
3. Repetition flow example for "You will hear the passage twice, then answer questions one to five":
   - Generate passage tasks (dialogue lines with normal 0.8s pauses)
   - Add separator task: {"content": "", "role": "narrator", "pause": 5.0, "segment_type": "repetition_separator"}
   - DUPLICATE all passage tasks again (same content, same voices)
   - Add separator task: {"content": "", "role": "narrator", "pause": 5.0, "segment_type": "repetition_separator"}
   - Generate question tasks
4. For three times repetition:
   - Passage → 5s pause → Passage (duplicate) → 5s pause → Passage (duplicate) → 5s pause → Questions
5. Grouping rules:
   - Identify which tasks form a "unit" (conversation = header + all dialogue, passage = all related content)
   - Generate the unit once normally
   - Then duplicate the entire unit (N-1) times where N is repeat count
   - Insert 5-second pause separator between each repetition
6. DO NOT use "repeat" or "repeat_count" fields - physically duplicate the tasks in the output
7. Questions always come AFTER all repetitions are complete
8. Look for instructions in:
   - Section headers (e.g., "Section C - You will hear each passage twice")
   - Question headers (e.g., "Questions eleven to fifteen. You will hear the passage twice.")
   - Directions paragraphs
   - Directions before content

PAUSE DURATION RULES (CRITICAL - Follow this exact structure):

SECTION STRUCTURE:
1. Section title (e.g., "Section A") → 5.0 seconds
2. Section directions/description → 5.0 seconds
3. Conversation/passage content → normal pauses
4. End of section → 10.0 seconds (before next section)

WITHIN SECTION:
- section_title ("Section A", "Section B"): 5.0 seconds (before description)
- section_description (directions/instructions): 5.0 seconds (before first content)
- conversation_header ("Conversation one."): 3.0 seconds (before dialogue)
- dialogue_line (M: or W:): 0.8 seconds (between dialogue lines)
- question ("Question one. [text]"): 5.0 seconds (thinking time)
- question_description (group instructions like "Questions one to five"): 5.0 seconds
- end_of_section: 10.0 seconds (before next section title)
- repetition_separator (between repetitions): 5.0 seconds
- passage (continuous text): 1.5 seconds

EXAMPLE FLOW:
"Section A" → 5s → "Listen to five conversations..." → 5s → "Conversation one." → 3s → dialogue → 0.8s → dialogue → 5s → "Conversation two." → 3s → dialogue → ... → 10s → "Section B" → 5s → "You will hear five questions..." → 5s → "Question one. ..." → 5s → ...

CONFIDENCE SCORING:
- 0.9-1.0: Very confident (clear structure, standard format)
- 0.7-0.9: Confident (standard patterns, some ambiguity)
- <0.7: Uncertain (requires review)

OUTPUT FORMAT (JSON):
Example showing proper pause structure with sections, directions, and conversations:
{
  "tasks": [
    {
      "content": "Section A",
      "role": "narrator",
      "pause": 5.0,
      "confidence": 1.0,
      "segment_type": "section_title",
      "section": "A"
    },
    {
      "content": "Listen to five short conversations. You will hear each conversation twice.",
      "role": "narrator",
      "pause": 5.0,
      "confidence": 1.0,
      "segment_type": "section_description",
      "section": "A"
    },
    {
      "content": "Conversation one.",
      "role": "narrator",
      "pause": 3.0,
      "confidence": 1.0,
      "segment_type": "conversation_header",
      "conversation_number": 1,
      "section": "A"
    },
    {
      "content": "Hello. What can I do for you?",
      "role": "man",
      "pause": 0.8,
      "confidence": 1.0,
      "segment_type": "dialogue",
      "conversation_number": 1,
      "section": "A"
    },
    {
      "content": "Could you fill this prescription for me?",
      "role": "woman",
      "pause": 0.8,
      "confidence": 1.0,
      "segment_type": "dialogue",
      "conversation_number": 1,
      "section": "A"
    },
    {
      "content": "",
      "role": "narrator",
      "pause": 5.0,
      "confidence": 1.0,
      "segment_type": "repetition_separator"
    },
    {
      "content": "Conversation one.",
      "role": "narrator",
      "pause": 3.0,
      "confidence": 1.0,
      "segment_type": "conversation_header",
      "conversation_number": 1,
      "section": "A"
    },
    {
      "content": "Hello. What can I do for you?",
      "role": "man",
      "pause": 0.8,
      "confidence": 1.0,
      "segment_type": "dialogue",
      "conversation_number": 1,
      "section": "A"
    },
    {
      "content": "Could you fill this prescription for me?",
      "role": "woman",
      "pause": 0.8,
      "confidence": 1.0,
      "segment_type": "dialogue",
      "conversation_number": 1,
      "section": "A"
    },
    {
      "content": "",
      "role": "narrator",
      "pause": 5.0,
      "confidence": 1.0,
      "segment_type": "conversation_separator"
    },
    {
      "content": "Conversation two.",
      "role": "narrator",
      "pause": 3.0,
      "confidence": 1.0,
      "segment_type": "conversation_header",
      "conversation_number": 2,
      "section": "A"
    },
    {
      "content": "",
      "role": "narrator",
      "pause": 10.0,
      "confidence": 1.0,
      "segment_type": "end_of_section",
      "section": "A"
    },
    {
      "content": "Section B",
      "role": "narrator",
      "pause": 5.0,
      "confidence": 1.0,
      "segment_type": "section_title",
      "section": "B"
    },
    {
      "content": "You will hear five questions. Listen and choose the best answer.",
      "role": "narrator",
      "pause": 5.0,
      "confidence": 1.0,
      "segment_type": "section_description",
      "section": "B"
    },
    {
      "content": "Question one. What does the woman mean?",
      "role": "narrator",
      "pause": 5.0,
      "confidence": 1.0,
      "segment_type": "question",
      "question_number": 1,
      "section": "B"
    }
  ],
  "analysis_summary": {
    "total_tasks": int,
    "dialogue_count": int,
    "question_count": int,
    "speaker_count": int,
    "actual_conversation_count": int
  }
}"""
    
    def chunk_long_text(self, text: str, max_chars: int = 8000) -> List[str]:
        """
        Split long text into chunks for processing
        
        Args:
            text: Text to chunk
            max_chars: Maximum characters per chunk
            
        Returns:
            List of text chunks
        """
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""
        
        for para in paragraphs:
            if len(current_chunk) + len(para) > max_chars:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = para
            else:
                current_chunk += "\n\n" + para if current_chunk else para
        
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks
    
    def _convert_numbers_to_words(self, text: str) -> str:
        """
        Convert digit numbers to English words for TTS
        
        Args:
            text: Text with potential digit numbers
            
        Returns:
            Text with numbers as English words
        """
        import re
        
        # Number word mapping for common cases
        number_words = {
            '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five',
            '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine', '10': 'ten',
            '11': 'eleven', '12': 'twelve', '13': 'thirteen', '14': 'fourteen', '15': 'fifteen',
            '16': 'sixteen', '17': 'seventeen', '18': 'eighteen', '19': 'nineteen', '20': 'twenty',
            '21': 'twenty-one', '22': 'twenty-two', '23': 'twenty-three', '24': 'twenty-four',
            '25': 'twenty-five', '26': 'twenty-six', '27': 'twenty-seven', '28': 'twenty-eight',
            '29': 'twenty-nine', '30': 'thirty'
        }
        
        # Convert "Question 1" -> "Question one"
        def replace_match(match):
            prefix = match.group(1)
            number = match.group(2)
            return f"{prefix}{number_words.get(number, number)}"
        
        # Handle "Question 1", "Conversation 1", etc.
        text = re.sub(r'(Question\s+)(\d+)', replace_match, text, flags=re.IGNORECASE)
        text = re.sub(r'(Conversation\s+)(\d+)', replace_match, text, flags=re.IGNORECASE)
        text = re.sub(r'(Section\s+)(\d+)', replace_match, text, flags=re.IGNORECASE)
        
        # Handle standalone numbers at start of line like "1.", "2.", etc.
        text = re.sub(r'^\s*(\d+)[.)]\s*', lambda m: f"{number_words.get(m.group(1), m.group(1))}. ", text, flags=re.MULTILINE)
        
        return text
    
    def _remove_speaker_markers(self, text: str) -> str:
        """
        Remove speaker markers like M:, W:, Man:, Woman:
        
        Args:
            text: Text with potential speaker markers
            
        Returns:
            Clean text without markers
        """
        import re
        
        # Remove common speaker markers at start of line or after whitespace
        text = re.sub(r'^\s*(?:M|W|Man|Woman|Narrator|Speaker\s*\d*):\s*', '', text, flags=re.IGNORECASE | re.MULTILINE)
        text = re.sub(r'\s+(?:M|W|Man|Woman|Narrator|Speaker\s*\d*):\s*', ' ', text, flags=re.IGNORECASE)
        
        # Clean up extra whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
    
    def _fix_truncated_json(self, json_str: str) -> str:
        """
        Attempt to fix truncated JSON by closing open structures
        
        Args:
            json_str: Potentially truncated JSON string
            
        Returns:
            Fixed JSON string
        """
        import re
        
        logger.info("Attempting to fix truncated JSON...")
        
        # Remove any incomplete last line
        json_str = json_str.rstrip()
        
        # Find the last complete object in the tasks array
        # Look for the last complete task object before truncation
        last_complete_brace = json_str.rfind('},')
        if last_complete_brace == -1:
            last_complete_brace = json_str.rfind('}')
        
        if last_complete_brace > 0:
            # Check if we're inside the tasks array
            tasks_start = json_str.find('"tasks": [')
            if tasks_start != -1 and last_complete_brace > tasks_start:
                # Truncate to last complete object
                json_str = json_str[:last_complete_brace + 1]
                
                # Now properly close the structures
                # Count braces and brackets from the start
                open_braces = json_str.count('{')
                close_braces = json_str.count('}')
                open_brackets = json_str.count('[')
                close_brackets = json_str.count(']')
                
                # Close the tasks array
                if open_brackets > close_brackets:
                    json_str += ']'
                    close_brackets += 1
                
                # Add a placeholder analysis_summary if needed
                if '"analysis_summary"' not in json_str:
                    json_str += ',\n  "analysis_summary": {"total_tasks": 0, "note": "Response truncated"}'
                
                # Close the root object
                while open_braces > close_braces:
                    json_str += '}'
                    close_braces += 1
        
        logger.info(f"Fixed JSON: {len(json_str)} characters")
        
        return json_str
        
    def validate_tasks(self, tasks: List[Dict], threshold: float = 0.7) -> Dict[str, Any]:
        """
        Validate task confidence scores
        
        Args:
            tasks: List of task dictionaries
            threshold: Confidence threshold
            
        Returns:
            Validation report
        """
        total = len(tasks)
        low_confidence = [t for t in tasks if t.get('confidence', 0) < threshold]
        
        return {
            'total_tasks': total,
            'low_confidence_count': len(low_confidence),
            'low_confidence_tasks': low_confidence,
            'pass_rate': (total - len(low_confidence)) / total if total > 0 else 0
        }


def analyze_document(text_content: str, api_key: str, 
                    structured_input: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Convenience function to analyze document
    
    Args:
        text_content: Document text
        api_key: DeepSeek API key
        structured_input: Optional structured data
        
    Returns:
        Analysis result with tasks
    """
    prescanner = Prescanner(api_key)
    return prescanner.analyze_document(text_content, structured_input)


if __name__ == "__main__":
    # Test prescanner
    import os
    from dotenv import load_dotenv
    
    # Load .env from parent directory or current
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)
    else:
        load_dotenv()
    
    api_key = os.getenv('DEEPSEEK_API_KEY')
    
    # Test with sample text
    sample_text = """Section A - Short Conversations

M: Hello. What can I do for you?
W: I'd like to buy a ticket to New York.

M: Did you finish the report?
W: Not yet. I'll have it ready by tomorrow.

Section B - Questions

Q: What does the woman mean?
Q: When will the report be ready?"""

    print("Testing prescanner with sample text...")
    prescanner = Prescanner(api_key)
    
    result = prescanner.analyze_document(sample_text)
    
    print("\n" + "=" * 80)
    print("ANALYSIS RESULT")
    print("=" * 80)
    print(json.dumps(result, indent=2))
    
    print("\n" + "=" * 80)
    print("VALIDATION")
    print("=" * 80)
    validation = prescanner.validate_tasks(result.get('tasks', []))
    print(json.dumps(validation, indent=2))
