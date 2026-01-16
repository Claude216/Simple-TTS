# Repetition Feature Documentation

## Overview
The TTS pipeline now supports automatic repetition of passages/conversations based on instructions in the source document (e.g., "You will hear the conversation twice").

## Implementation Approach

### AI-Driven Task Duplication
Instead of using a `repeat` field or looping logic in the pipeline, the AI prescanner physically duplicates tasks in the task array when repetition is needed.

**Example:** If the document says "You will hear the conversation twice", the AI will generate:
```json
{
  "tasks": [
    // First play
    {"content": "Conversation one.", "role": "narrator", ...},
    {"content": "Hello, how are you?", "role": "man", ...},
    {"content": "I'm fine, thanks.", "role": "woman", ...},
    
    // 5-second separator
    {"content": "", "role": "narrator", "pause": 5.0, "segment_type": "repetition_separator"},
    
    // Second play (duplicate)
    {"content": "Conversation one.", "role": "narrator", ...},
    {"content": "Hello, how are you?", "role": "man", ...},
    {"content": "I'm fine, thanks.", "role": "woman", ...},
    
    // 5-second separator before questions
    {"content": "", "role": "narrator", "pause": 5.0, "segment_type": "repetition_separator"},
    
    // Questions follow
    {"content": "Question one. What does the man mean?", "role": "narrator", ...}
  ]
}
```

## Key Components

### 1. Prescanner (AI Analysis)
**File:** `demo/prescanner.py`

**REPETITION DETECTION Section in System Prompt:**
- AI scans for phrases like "twice", "two times", "repeat", "again"
- When detected, AI physically duplicates the passage tasks in the output array
- Inserts 5-second separator tasks (`segment_type: "repetition_separator"`) between repetitions
- Separator tasks have empty content and 5-second pause

**Rules:**
1. Duplicate entire passage sequences (header + all dialogues)
2. Insert separator with 5s pause between repetitions
3. Insert separator with 5s pause after final repetition before questions
4. Questions are NEVER repeated

### 2. Pipeline (Sequential Processing)
**File:** `demo/pipeline.py`

**Simplified Logic:**
- Removed all `repeat_group` and `repeat_count` handling
- Pipeline now just processes tasks sequentially, one by one
- No grouping, no looping - just straight-through processing
- Each task generates audio + pause, then moves to next task

**Benefits:**
- Much simpler code (removed ~70 lines of complex grouping logic)
- AI has full control over task order and repetition
- 5-second pauses are handled like any other pause (via separator tasks)

### 3. Separator Tasks
**Purpose:** Create 5-second pauses between repetitions

**Structure:**
```json
{
  "content": "",
  "role": "narrator",
  "pause": 5.0,
  "segment_type": "repetition_separator",
  "confidence": 1.0
}
```

**Behavior:**
- Empty content means no TTS generation
- 5-second pause after (inserted automatically by pipeline)
- Acts as a clear boundary between repetitions

## Example Output Sequence

For document: "Section A - You will hear the conversation twice, then answer questions"

**Audio Timeline:**
```
[Section A title] → 5s pause
[Section description: "Listen to conversations..."] → 5s pause
[Conversation 1 header] → 3s pause
[Dialogue 1] → 0.8s pause
[Dialogue 2] → 0.8s pause
[Dialogue 3] → 0.8s pause
[5-SECOND REPETITION SEPARATOR]
[Conversation 1 header] → 3s pause
[Dialogue 1] → 0.8s pause
[Dialogue 2] → 0.8s pause
[Dialogue 3] → 0.8s pause
[5-SECOND CONVERSATION SEPARATOR]
[Conversation 2 header] → 3s pause
[Dialogue 1] → 0.8s pause
...
[10-SECOND END OF SECTION]
[Section B title] → 5s pause
[Section description: "Answer the questions..."] → 5s pause
[Question 1] → 5s pause
[Question 2] → 5s pause
[Question 3] → 5s pause
```

## Detection Patterns

The AI is instructed to detect these phrases:
- "twice" / "two times"
- "three times" / "thrice"
- "repeat"
- "again"
- "hear [X] times"
- "listen [X] times"

## Edge Cases

### Multiple Conversations with Different Repetitions
```
"Conversation 1 twice, Conversation 2 once, Conversation 3 twice"
```
The AI handles this by duplicating only the conversations that need repetition.

### Section-Level Repetitions
```
"Section A will be played twice"
```
The AI duplicates all conversations within Section A.

### No Repetition Instructions
If no repetition phrases are found, tasks are generated once (no duplication).

## Testing

### Test Script
Location: `demo/test/test_repetition.py` (to be created)

### Manual Testing
1. Create a DOCX with "You will hear the passage twice"
2. Run pipeline: `python pipeline.py test.docx`
3. Check `output/final.mp3` - passage should play twice with 5s gap
4. Verify logs show duplicate tasks being processed

### Validation
- Count tasks in AI output JSON
- Verify separator tasks appear between repetitions
- Listen to final audio for correct repetition and pauses

## Technical Notes

### Why This Approach?
**Previous approach:** Pipeline had complex grouping logic with `repeat_group` and `repeat_count` fields
**Problem:** Hard to maintain, inflexible, pipeline had to understand repetition semantics

**Current approach:** AI duplicates tasks, pipeline is dumb sequential processor
**Benefits:**
- Simpler pipeline code
- More flexible (AI can handle complex repetition patterns)
- Easier to debug (just look at task array)
- Pauses handled consistently

### Performance
- TTS calls: Each duplicate task generates TTS independently (no caching)
- This is intentional to ensure fresh audio generation
- For 2x repetition: doubles TTS calls but ensures quality

### Future Enhancements
- Could add caching layer to reuse TTS results for exact duplicates
- Could support variable pause lengths between repetitions
- Could add fade-in/fade-out effects on separator boundaries

## Configuration

No special configuration needed. The feature works automatically based on:
1. AI detection of repetition phrases in source document
2. AI generation of duplicate tasks with separators
3. Pipeline sequential processing

## Migration from Old Approach

**Old code (removed):**
- `_group_tasks_by_repeat()` method in pipeline.py
- `repeat_group` and `repeat_count` fields in task schema
- Complex grouping and looping logic (~70 lines)

**New code:**
- AI system prompt with REPETITION DETECTION rules
- Separator tasks in OUTPUT FORMAT example
- Simple sequential processing in `_generate_audio_files()`

**Migration:** No action needed. Old repeat fields are ignored if present.
