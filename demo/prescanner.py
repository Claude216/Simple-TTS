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

try:
    from .structure_parser import split_sections
except ImportError:
    from structure_parser import split_sections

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

        Tries deterministic splitting first (explicit Section A/B/C or
        Text N markers); only falls back to an AI call when the document
        has no recognizable structure.

        Args:
            text_content: Full document text

        Returns:
            List of section dictionaries with metadata
        """
        sections = split_sections(text_content)
        if sections:
            logger.info(f"Deterministic splitting produced {len(sections)} sections (no AI call needed)")
            return self._enforce_section_size_limit(sections)

        logger.info("Falling back to AI-based section splitting")
        return self._ai_split_into_sections(text_content)

    def _enforce_section_size_limit(self, sections: List[Dict[str, str]], max_chars: int = 2500) -> List[Dict[str, str]]:
        """Split any oversized sections further so Phase 2 responses fit token limits"""
        final_sections = []
        for section in sections:
            if len(section['content']) > max_chars:
                logger.warning(f"Section '{section['metadata'].get('section_title', 'Unknown')}' is too large ({len(section['content'])} chars), splitting further")
                final_sections.extend(self._split_large_section(section))
            else:
                final_sections.append(section)
        return final_sections

    def _ai_split_into_sections(self, text_content: str) -> List[Dict[str, str]]:
        """
        AI fallback for Phase 1: ask DeepSeek for a splitting strategy when
        the document has no explicit structure markers

        Args:
            text_content: Full document text

        Returns:
            List of section dictionaries with metadata
        """
        system_prompt = """You are a document analyzer. Split the English listening exam document into logical, manageable sections for TTS processing.

SPLITTING STRATEGY (in order of preference):

1. **If explicit sections exist** (Section A/B/C, Part I/II/III):
   - Split by these MAIN section markers ONLY
   - DO NOT try to split within a section (e.g., if Section C has 2 passages, keep them together)
   - Each major section becomes one chunk
   - Example: Section A (all its content), Section B (all its content), Section C (all its content including all passages)

2. **If no sections BUT has clear conversation boundaries** (e.g., Text 1, Text 2, Text 3...):
   - **PRESERVE the original structure exactly as-is**
   - Each "Text N" conversation becomes its own individual section
   - DO NOT cluster or group conversations together
   - Keep the natural boundaries of Text 1, Text 2, Text 3, etc.
   - Example: Text 1 → Section 1, Text 2 → Section 2, Text 3 → Section 3, etc.

3. **If no explicit boundaries at all** (one long continuous text without markers):
   - ONLY THEN cluster by natural topic changes or content shifts
   - Split by paragraph boundaries or dialogue pattern changes
   - Aim for 800-1500 characters per section
   - Example: Long passage with multiple topics → split where topics change

4. **If mixed content** (conversations + questions + passages without clear separators):
   - Try to identify natural content type boundaries
   - Split between conversations and questions, or questions and passages

5. **If very short document** (<1000 chars):
   - Keep as single section

CRITICAL: For documents with explicit Section A/B/C markers, DO NOT subdivide sections further. Keep Section C as one unit even if it contains multiple passages - the system will handle internal splitting automatically.

SECTION METADATA to provide:
- section_id: Sequential number "1", "2", "3" or letter "A", "B", "C"
- section_title: Use original marker (e.g., "Section A", "Section B", "Text 1") NOT sub-descriptions
- start_marker: First 15-25 words of the section to identify where it starts
- content_type: "conversations" (dialogues with M:/W:), "questions" (Q: format), "passages" (long monologue), or "mixed"
- original_marker: The exact section marker from the document (e.g., "Section A", "Text 1")
- estimated_tokens: Rough estimate - "small" (<800 chars), "medium" (800-1500 chars), "large" (>1500 chars)

CRITICAL RULES:
- **Respect original document structure** - if conversations are labeled "Text 1", "Text 2", keep them separate
- **Do NOT subdivide major sections** - Section A/B/C should remain as single units
- Only cluster/group content when there are NO clear boundaries
- Each section should be self-contained and processable independently
- Don't split mid-conversation or mid-sentence
- Include proper context clues in start_marker for accurate text extraction

Output JSON format:
{
  "document_type": "sectioned" | "labeled_conversations" | "unlabeled_continuous" | "mixed",
  "has_explicit_boundaries": true | false,
  "splitting_strategy": "by_sections" | "by_individual_texts" | "by_content_clustering" | "single_section",
  "sections": [
    {
      "section_id": "A",
      "section_title": "Section A",
      "start_marker": "Section A Directions: In this section",
      "content_type": "conversations",
      "original_marker": "Section A",
      "estimated_tokens": "medium"
    }
  ]
}

EXAMPLE 1 - Has "Text N" labels (PRESERVE STRUCTURE):
Document has "Text 1" through "Text 10" → Create 10 individual sections
- Section 1: Text 1 (only this conversation)
- Section 2: Text 2 (only this conversation)
- ...
- Section 10: Text 10 (only this conversation)
DO NOT group them as "Text 1-3", "Text 4-6" - keep each separate!

EXAMPLE 2 - No boundaries (CLUSTER BY CONTENT):
One long continuous passage without any "Text N" markers → Split by topics
- Section 1: Introduction and background (500 chars)
- Section 2: Main discussion point one (800 chars)
- Section 3: Main discussion point two (700 chars)"""

        user_message = f"""Analyze this English listening exam document and create an optimal splitting strategy.

IMPORTANT: If the document has clear markers like "Text 1", "Text 2", "Text 3", preserve them as individual sections. Only cluster content when there are NO explicit boundaries.

DOCUMENT CONTENT:
{text_content}

Analyze the structure and provide the splitting strategy."""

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
            logger.info(f"Splitting strategy: {split_result.get('splitting_strategy', 'unknown')}")
            
            # Extract sections from the document based on markers
            sections = []
            full_text = text_content
            
            if 'sections' in split_result and len(split_result['sections']) > 0:
                for i, section_meta in enumerate(split_result['sections']):
                    start_marker = section_meta.get('start_marker', '')
                    original_marker = section_meta.get('original_marker', '')
                    
                    # Try multiple matching strategies
                    start_pos = -1
                    
                    # Strategy 1: Try exact original marker first (e.g., "Text 1")
                    if original_marker:
                        # Look for pattern like "Text 1" followed by newlines and content
                        import re
                        pattern = re.escape(original_marker) + r'\s*\n'
                        match = re.search(pattern, full_text, re.IGNORECASE)
                        if match:
                            start_pos = match.start()
                    
                    # Strategy 2: Try first 30 chars of start_marker
                    if start_pos == -1:
                        # Clean up the marker - remove extra spaces, normalize
                        clean_marker = ' '.join(start_marker.split()[:5])  # First 5 words
                        start_pos = full_text.lower().find(clean_marker.lower())
                    
                    # Strategy 3: Try just the key identifier (e.g., "Text 1" from "Text 1 W: What")
                    if start_pos == -1 and original_marker:
                        start_pos = full_text.lower().find(original_marker.lower())
                    
                    if start_pos == -1:
                        logger.warning(f"Could not find section: {section_meta.get('section_title', 'Unknown')}")
                        continue
                    
                    # Find end position (start of next section or end of document)
                    if i + 1 < len(split_result['sections']):
                        next_meta = split_result['sections'][i + 1]
                        next_marker = next_meta.get('original_marker', '') or next_meta.get('start_marker', '')
                        
                        # Try to find next marker
                        import re
                        if next_meta.get('original_marker'):
                            pattern = re.escape(next_meta['original_marker']) + r'\s*\n'
                            match = re.search(pattern, full_text[start_pos + 10:], re.IGNORECASE)
                            if match:
                                end_pos = start_pos + 10 + match.start()
                            else:
                                clean_next = ' '.join(next_marker.split()[:5])
                                end_pos = full_text.lower().find(clean_next.lower(), start_pos + 50)
                        else:
                            clean_next = ' '.join(next_marker.split()[:5])
                            end_pos = full_text.lower().find(clean_next.lower(), start_pos + 50)
                        
                        if end_pos == -1:
                            end_pos = len(full_text)
                    else:
                        end_pos = len(full_text)
                    
                    # Extract section content
                    section_content = full_text[start_pos:end_pos].strip()
                    
                    if section_content:
                        sections.append({
                            'metadata': section_meta,
                            'content': section_content
                        })
                        logger.info(f"  Section {section_meta.get('section_id')}: {section_meta.get('section_title')} ({len(section_content)} chars)")
            
            # Fallback: If no sections found or splitting failed, use intelligent chunking
            if not sections:
                logger.warning("Section splitting unclear, using intelligent chunking")
                sections = self._fallback_chunk_by_size(text_content)
            
            # Validate section sizes and further split if too large
            return self._enforce_section_size_limit(sections)

        except Exception as e:
            logger.warning(f"Section splitting failed: {e}, treating as single section")
            return [{
                'metadata': {'section_id': '1', 'content_type': 'mixed'},
                'content': text_content
            }]
    
    def _fallback_chunk_by_size(self, text_content: str, max_size: int = 2000) -> List[Dict[str, str]]:
        """
        Fallback: Split text into chunks by size when structure detection fails
        
        Args:
            text_content: Text to split
            max_size: Maximum characters per chunk
            
        Returns:
            List of section dictionaries
        """
        sections = []
        lines = text_content.split('\n')
        current_chunk = []
        current_size = 0
        chunk_id = 1
        
        for line in lines:
            line_size = len(line) + 1  # +1 for newline
            
            # Check if adding this line would exceed max_size
            if current_size + line_size > max_size and current_chunk:
                # Save current chunk
                sections.append({
                    'metadata': {
                        'section_id': str(chunk_id),
                        'section_title': f'Chunk {chunk_id}',
                        'content_type': 'mixed'
                    },
                    'content': '\n'.join(current_chunk)
                })
                current_chunk = [line]
                current_size = line_size
                chunk_id += 1
            else:
                current_chunk.append(line)
                current_size += line_size
        
        # Add last chunk
        if current_chunk:
            sections.append({
                'metadata': {
                    'section_id': str(chunk_id),
                    'section_title': f'Chunk {chunk_id}',
                    'content_type': 'mixed'
                },
                'content': '\n'.join(current_chunk)
            })
        
        return sections
    
    def _split_large_section(self, section: Dict[str, str]) -> List[Dict[str, str]]:
        """
        Split a large section into smaller sub-sections
        
        Args:
            section: Section to split
            
        Returns:
            List of sub-sections
        """
        content = section['content']
        metadata = section['metadata']
        
        import re
        
        # Strategy 1: Try to split by conversation markers (Text N)
        text_markers = list(re.finditer(r'Text\s+\d+', content, re.IGNORECASE))
        
        if len(text_markers) > 1:
            # Split by text markers
            sub_sections = []
            for i, match in enumerate(text_markers):
                start = match.start()
                end = text_markers[i + 1].start() if i + 1 < len(text_markers) else len(content)
                
                sub_content = content[start:end].strip()
                if sub_content:
                    sub_sections.append({
                        'metadata': {
                            'section_id': f"{metadata.get('section_id', '1')}.{i+1}",
                            'section_title': f"{metadata.get('section_title', 'Section')} - Part {i+1}",
                            'content_type': metadata.get('content_type', 'mixed')
                        },
                        'content': sub_content
                    })
            return sub_sections
        
        # Strategy 2: Try to split by passage boundaries (multiple question groups)
        # Look for patterns like multiple question blocks separated by passages
        question_groups = list(re.finditer(r'\d+\)\s+[A-Z]', content))  # "11) What", "16) Why", etc.
        
        if len(question_groups) > 4:  # Multiple distinct question groups
            # Find large gaps between question numbers (indicates new passage)
            passages = []
            current_passage_start = 0
            
            for i in range(len(question_groups) - 1):
                # Extract question numbers
                current_q = int(re.search(r'(\d+)\)', content[question_groups[i].start():]).group(1))
                next_q = int(re.search(r'(\d+)\)', content[question_groups[i+1].start():]).group(1))
                
                # Calculate distance between questions
                distance = question_groups[i+1].start() - question_groups[i].end()
                
                # New passage indicators:
                # 1. Question number is NOT sequential (e.g., Q15 → Q16 with Q16 being start of new set)
                # 2. Large distance between questions (>800 chars suggests new passage content)
                is_non_sequential = (next_q - current_q) != 1
                is_large_gap = distance > 800
                
                # Additional check: look for passage content markers
                search_area = content[question_groups[i].end():question_groups[i+1].start()]
                has_passage_content = len(search_area.strip()) > 300  # Significant content between questions
                
                if (is_non_sequential and has_passage_content) or is_large_gap:
                    # Find the start of the new passage (after current questions)
                    # Look for the beginning of substantial paragraph content
                    passage_end = question_groups[i+1].start()
                    
                    # Look back for a good split point (double newlines or clear paragraph start)
                    search_area = content[question_groups[i].end():passage_end]
                    
                    # Try to find where the new passage text actually starts
                    # Look for patterns like "What do you know about", capitalized sentences, etc.
                    paragraph_markers = [
                        search_area.find('\n\n'),
                        search_area.find('What '),
                        search_area.find('The '),
                        search_area.find('In ')
                    ]
                    paragraph_markers = [m for m in paragraph_markers if m > 50]  # Ignore very early matches
                    
                    if paragraph_markers:
                        split_point = min(paragraph_markers)
                        passage_end = question_groups[i].end() + split_point
                    
                    passages.append((current_passage_start, passage_end))
                    current_passage_start = passage_end
            
            # Add the last passage
            passages.append((current_passage_start, len(content)))
            
            if len(passages) > 1:
                sub_sections = []
                for i, (start, end) in enumerate(passages):
                    sub_content = content[start:end].strip()
                    if sub_content and len(sub_content) > 200:  # Minimum size for a meaningful passage
                        sub_sections.append({
                            'metadata': {
                                'section_id': f"{metadata.get('section_id', '1')}.{i+1}",
                                'section_title': f"{metadata.get('section_title', 'Section')} - Passage {i+1}",
                                'content_type': 'passages'
                            },
                            'content': sub_content
                        })
                        logger.info(f"  Passage {i+1}: {len(sub_content)} chars")
                
                if len(sub_sections) > 1:
                    logger.info(f"Split into {len(sub_sections)} passages based on question groups")
                    return sub_sections
        
        # Strategy 3: Fallback to simple size-based chunking
        logger.info("Using size-based chunking as fallback")
        return self._fallback_chunk_by_size(content, max_size=1500)
    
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
1. Detect sections (Section A/B/C, Part I/II) → create section_title + section_description tasks (However, try to follow the original text content, for example, if there are "text 1", "text 2", when in the audio, we still want to hear "text one" rather than (section 1 or section A))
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
