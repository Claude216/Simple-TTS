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
        Analyze document and create TTS tasks
        
        Args:
            text_content: Raw text content from document
            structured_input: Optional structured data from extractor
            custom_prompt: Optional custom instructions from user
            
        Returns:
            Dictionary with tasks and analysis summary
        """
        system_prompt = self._get_system_prompt()
        
        # Add custom prompt to system prompt if provided
        if custom_prompt:
            system_prompt += f"\n\nADDITIONAL USER INSTRUCTIONS:\n{custom_prompt}"
        
        # Prepare input message
        if structured_input:
            user_message = f"""Parse this English listening exam document with structured context.

IMPORTANT: Output MUST be pure English text. Convert all numbers to English words (1 → "one", 2 → "two", etc.)

RAW TEXT:
{text_content}

STRUCTURED CONTEXT:
{json.dumps(structured_input, indent=2)}

Parse into audio tasks with proper voice assignments and numbering. Remember: Use English words for all numbers."""
        else:
            user_message = f"""Parse this English listening exam document:

IMPORTANT: Output MUST be pure English text. Convert all numbers to English words (1 → "one", 2 → "two", etc.)

{text_content}

Remember: Use English words for all numbers in the "content" field."""
            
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
                max_tokens=8192
            )
            
            result = json.loads(response.choices[0].message.content)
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
