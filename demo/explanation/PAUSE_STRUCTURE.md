# Pause Structure Documentation

## Overview
This document defines the precise pause durations and sequencing for the TTS audio generation pipeline. Proper pause structure ensures natural listening flow and clear section boundaries.

## Pause Duration Reference

| Segment Type | Duration | Purpose |
|--------------|----------|---------|
| `section_title` | **5.0s** | After section titles (Section A, Section B) |
| `section_description` | **5.0s** | After directions/instructions |
| `conversation_header` | **3.0s** | After "Conversation one", etc. |
| `dialogue` | **0.8s** | Between dialogue lines |
| `question` | **5.0s** | After questions (thinking time) |
| `question_description` | **5.0s** | After question group headers |
| `passage` | **1.5s** | After narrative text |
| `repetition_separator` | **5.0s** | Between repetitions of same content |
| `conversation_separator` | **5.0s** | Between different conversations |
| `end_of_section` | **10.0s** | At end of section (before next section) |

## Standard Section Structure

### Pattern
```
Section Title → 5s → Section Description → 5s → Content → ... → 10s → Next Section Title
```

### Example Flow
```
"Section A" 
  ↓ 5 seconds
"Listen to five conversations. You will hear each conversation twice."
  ↓ 5 seconds
"Conversation one."
  ↓ 3 seconds
"Hello, how are you?"
  ↓ 0.8 seconds
"I'm fine, thanks."
  ↓ 0.8 seconds
...
  ↓ 10 seconds (end_of_section)
"Section B"
  ↓ 5 seconds
"You will hear five questions..."
```

## Repetition with Proper Pauses

### Pattern for "Twice" Repetition
```
Content → 5s (repetition_separator) → Content (duplicate) → 5s (conversation_separator) → Next Content
```

### Example
```
"Conversation one."
  ↓ 3s
Dialogue lines (with 0.8s pauses)
  ↓ 5s (repetition_separator)
"Conversation one." (DUPLICATE)
  ↓ 3s
Dialogue lines (DUPLICATE, with 0.8s pauses)
  ↓ 5s (conversation_separator)
"Conversation two."
  ↓ 3s
...
```

## Section Boundaries

### Between Sections
Always use `end_of_section` with **10 seconds** pause:

```json
{
  "content": "",
  "role": "narrator",
  "pause": 10.0,
  "segment_type": "end_of_section",
  "section": "A"
}
```

This creates a clear break before the next section title begins.

### Within Sections
Use `conversation_separator` with **5 seconds** pause between different conversations:

```json
{
  "content": "",
  "role": "narrator",
  "pause": 5.0,
  "segment_type": "conversation_separator"
}
```

## Complete Example

### Document Structure
```
Section A
Listen to five conversations.

Conversation 1: (heard twice)
M: Hello
W: Hi

Conversation 2:
M: Good morning
W: Morning

Section B
Answer these questions:
Question 1: What did the man say?
```

### Task Sequence with Pauses
```json
{
  "tasks": [
    // Section A starts
    {"content": "Section A", "role": "narrator", "pause": 5.0, "segment_type": "section_title"},
    {"content": "Listen to five conversations.", "role": "narrator", "pause": 5.0, "segment_type": "section_description"},
    
    // Conversation 1 (first time)
    {"content": "Conversation one.", "role": "narrator", "pause": 3.0, "segment_type": "conversation_header"},
    {"content": "Hello", "role": "man", "pause": 0.8, "segment_type": "dialogue"},
    {"content": "Hi", "role": "woman", "pause": 0.8, "segment_type": "dialogue"},
    
    // Repetition separator
    {"content": "", "role": "narrator", "pause": 5.0, "segment_type": "repetition_separator"},
    
    // Conversation 1 (second time - DUPLICATE)
    {"content": "Conversation one.", "role": "narrator", "pause": 3.0, "segment_type": "conversation_header"},
    {"content": "Hello", "role": "man", "pause": 0.8, "segment_type": "dialogue"},
    {"content": "Hi", "role": "woman", "pause": 0.8, "segment_type": "dialogue"},
    
    // Separator before next conversation
    {"content": "", "role": "narrator", "pause": 5.0, "segment_type": "conversation_separator"},
    
    // Conversation 2
    {"content": "Conversation two.", "role": "narrator", "pause": 3.0, "segment_type": "conversation_header"},
    {"content": "Good morning", "role": "man", "pause": 0.8, "segment_type": "dialogue"},
    {"content": "Morning", "role": "woman", "pause": 0.8, "segment_type": "dialogue"},
    
    // End of Section A
    {"content": "", "role": "narrator", "pause": 10.0, "segment_type": "end_of_section"},
    
    // Section B starts
    {"content": "Section B", "role": "narrator", "pause": 5.0, "segment_type": "section_title"},
    {"content": "Answer these questions.", "role": "narrator", "pause": 5.0, "segment_type": "section_description"},
    
    // Question
    {"content": "Question one. What did the man say?", "role": "narrator", "pause": 5.0, "segment_type": "question"}
  ]
}
```

## Timing Breakdown

### Typical Section A (5 conversations, no repetition)
```
Section title: 5s
Description: 5s
5 conversations × (header 3s + avg 3 dialogues × 0.8s + separator 5s) = 5 × 11.4s = 57s
End of section: 10s
Total: ~77 seconds
```

### With Repetition (2x)
```
Section title: 5s
Description: 5s
5 conversations × 2 repetitions × (header 3s + avg 3 dialogues × 0.8s) = 10 × 6.4s = 64s
Repetition separators: 5 × 5s = 25s
Conversation separators: 4 × 5s = 20s
End of section: 10s
Total: ~129 seconds
```

## Implementation Notes

### AI Prescanner Responsibility
The AI prescanner must:
1. Detect section boundaries and create `section_title` + `section_description` tasks
2. Insert `conversation_separator` (5s) between different conversations
3. Insert `repetition_separator` (5s) between repetitions of the same conversation
4. Insert `end_of_section` (10s) at the end of each section
5. Use correct pause durations for each segment type

### Pipeline Responsibility
The pipeline simply:
1. Process tasks sequentially
2. Generate TTS for non-empty content
3. Generate silence for the specified pause duration after each task
4. No special logic needed - just follow the task array

## Edge Cases

### No Section Headers
If document doesn't have explicit "Section A" headers:
- Start directly with description/directions (5s pause)
- Or start with first conversation header (3s pause)

### Multiple Question Groups
```
"Questions one to five" → 5s pause
"Question one. [text]" → 5s pause
"Question two. [text]" → 5s pause
...
"Questions six to ten" → 5s pause
"Question six. [text]" → 5s pause
```

### Passages vs Conversations
- Conversations: Multiple short dialogue exchanges → 0.8s between lines
- Passages: Long monologue/narrative → 1.5s after completion

### No Directions
If section has no directions/description:
```
"Section A" → 5s → "Conversation one." → 3s → dialogues
```
The 5s pause after section title is still applied before the first content.

## Testing Checklist

- [ ] Section titles have 5s pause
- [ ] Section descriptions have 5s pause
- [ ] Conversation headers have 3s pause
- [ ] Dialogue lines have 0.8s pause
- [ ] Questions have 5s pause
- [ ] Repetition separators have 5s pause
- [ ] Conversation separators have 5s pause
- [ ] End of section has 10s pause
- [ ] No double pauses (separator should replace normal pause)
- [ ] All empty separator tasks have correct pause values
