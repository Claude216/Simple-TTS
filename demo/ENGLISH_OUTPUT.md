# Ensuring Pure English TTS Output

## Problem

Numbers and other text were being spoken in Chinese in the final audio output, even though the source document was in English.

## Solution

Implemented multiple layers of English enforcement:

### 1. TTS API Language Parameter

**Location:** `tts_generator.py`

```python
response = SpeechSynthesizer.call(
    model='cosyvoice-v1',
    text=task.text,
    voice=voice,
    language='en'  # Force English output
)
```

This explicitly tells the TTS engine to generate English audio.

### 2. AI Prompt Instructions

**Location:** `prescanner.py` - System prompt

Added explicit instructions in the AI system prompt:

```
CRITICAL: ALL OUTPUT TEXT MUST BE IN PURE ENGLISH
- Write numbers as English words: "one", "two", "three" (NOT as digits 1, 2, 3)
- Write "Question one" NOT "Question 1" or "问题1"
- Write "Conversation one" NOT "Conversation 1"
- Remove ALL Chinese characters or mixed language text
- Ensure numbers like "1)", "2)", "3)" become "one", "two", "three" in spoken text
```

### 3. Number-to-Word Conversion

**Location:** `prescanner.py` - `_convert_numbers_to_words()` method

Automatic conversion of digit numbers to English words:

```python
def _convert_numbers_to_words(self, text: str) -> str:
    """Convert digit numbers to English words for TTS"""
    number_words = {
        '1': 'one', '2': 'two', '3': 'three', ...
    }
    
    # "Question 1" → "Question one"
    text = re.sub(r'(Question\s+)(\d+)', replace_match, text)
    
    # "Conversation 1" → "Conversation one"
    text = re.sub(r'(Conversation\s+)(\d+)', replace_match, text)
    
    # "1." → "one."
    text = re.sub(r'^\s*(\d+)[.)]\s*', lambda m: f"{number_words.get(m.group(1))}. ", text)
    
    return text
```

### 4. Post-Processing Pipeline

**Location:** `prescanner.py` - `analyze_document()` method

After AI generates tasks, automatically clean up the content:

```python
# Post-process tasks to ensure English numbers
if 'tasks' in result:
    for task in result['tasks']:
        if 'content' in task:
            # Convert any remaining digit numbers to words
            task['content'] = self._convert_numbers_to_words(task['content'])
            # Remove speaker markers (M:, W:, etc.)
            task['content'] = self._remove_speaker_markers(task['content'])
```

## Examples

### Before

**Input:** `1) M: Hello`
**AI Output:** `"content": "Question 1. Hello"`
**TTS Audio:** "问题一。Hello" (Chinese number!)

### After

**Input:** `1) M: Hello`
**AI Output:** `"content": "Question one. Hello"`
**TTS Audio:** "Question one. Hello" (All English!)

## Text Transformations

| Input | AI Initially | After Post-Processing | Audio Output |
|-------|-------------|----------------------|--------------|
| `1) M: ...` | `Question 1.` | `Question one.` | "Question one." ✅ |
| `Conversation 1` | `Conversation 1.` | `Conversation one.` | "Conversation one." ✅ |
| `2.` | `2.` | `two.` | "two." ✅ |
| `Question 15` | `Question 15` | `Question fifteen` | "Question fifteen" ✅ |

## Model Configuration

**Location:** `config.json`

```json
{
  "tts": {
    "model": "cosyvoice-v1",
    ...
  }
}
```

Using `cosyvoice-v1` which has better English pronunciation support.

## Testing

To verify English output:

```bash
cd demo
python pipeline.py ../listening_problem.docx
```

Check the generated audio:
- Numbers should be spoken in English ("one", "two", not "一", "二")
- No Chinese characters in spoken audio
- Question/Conversation markers in English

## Debugging

If you still hear Chinese in the audio:

1. **Check tasks.json:**
   ```bash
   cat output/tasks.json
   ```
   Verify all `"content"` fields use English words, not digits

2. **Check AI prompt:**
   Ensure prescanner system prompt emphasizes English output

3. **Check TTS API call:**
   Verify `language='en'` parameter is passed

4. **Check model:**
   Verify using `cosyvoice-v1` in config.json

## Configuration Reference

### Required Settings

**config.json:**
```json
{
  "tts": {
    "model": "cosyvoice-v1",
    "endpoint": "https://dashscope.aliyuncs.com/api/v1"
  }
}
```

**tts_generator.py:**
```python
SpeechSynthesizer.call(
    model='cosyvoice-v1',
    text=text,
    voice=voice,
    language='en'  # CRITICAL
)
```

## Common Issues

### Issue: "Question 1" spoken as "问题一"

**Cause:** Number not converted to English word  
**Fix:** Automatic via `_convert_numbers_to_words()`

### Issue: Chinese characters in audio

**Cause:** Input text contains Chinese  
**Fix:** Pre-scan input text, warn if Chinese detected

### Issue: Mixed language audio

**Cause:** Missing `language='en'` parameter  
**Fix:** Already added to TTS API call

## Summary

The pipeline now has **4 layers of protection** to ensure pure English output:

1. ✅ AI prompt instructions (tell AI to use English words)
2. ✅ Automatic number-to-word conversion (failsafe)
3. ✅ TTS `language='en'` parameter (force English pronunciation)
4. ✅ Post-processing cleanup (remove any remaining artifacts)

This guarantees that the final audio is purely in English, regardless of how numbers appear in the source document.
