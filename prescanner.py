import json
import hashlib
import random
import time
from openai import OpenAI
import streamlit as st

def get_deepseek_client(api_key):
    """Initialize DeepSeek API client"""
    return OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

def get_document_hash(content):
    """Generate hash for document caching"""
    return hashlib.md5(content.encode()).hexdigest()

def get_cached_analysis(cache_file, doc_hash):
    """Retrieve cached analysis if available (7-day expiry)"""
    try:
        with open(cache_file, 'r') as f:
            cache = json.load(f)
            
        if doc_hash in cache:
            cached_entry = cache[doc_hash]
            timestamp = cached_entry.get('timestamp', 0)
            
            # 7 days = 604800 seconds
            if time.time() - timestamp < 604800:
                return cached_entry
            else:
                # Remove expired entry
                del cache[doc_hash]
                with open(cache_file, 'w') as f:
                    json.dump(cache, f)
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        pass
    
    return None

def save_analysis_cache(cache_file, doc_hash, analysis):
    """Save analysis to cache"""
    try:
        cache = {}
        try:
            with open(cache_file, 'r') as f:
                cache = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        
        # Clean up expired entries
        current_time = time.time()
        expired_keys = [k for k, v in cache.items() 
                       if current_time - v.get('timestamp', 0) >= 604800]
        for key in expired_keys:
            del cache[key]
        
        cache[doc_hash] = {
            'analysis': analysis,
            'timestamp': current_time
        }
        
        with open(cache_file, 'w') as f:
            json.dump(cache, f)
    except Exception as e:
        st.warning(f"Could not save cache: {e}")

def chunk_document(text, max_chars=8000):
    """Split long documents into manageable chunks"""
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

def parse_document(client, text_content):
    """Parse document using DeepSeek API with JSON mode"""
    
    system_prompt = """You are an expert at analyzing English listening exam documents. 
Parse the document into audio tasks with voice assignments.

ROLES:
- narrator: Section headers, directions, questions, passages
- man: First speaker in dialogues (standard male voice)
- woman: Second speaker in dialogues (standard female voice)
- ryan, elias, jada, dylan: Additional voices for multi-way conversations (choose contextually)

RULES:
1. Detect document structure (sections A/B/C, directions)
2. Identify dialogue segments (conversations between speakers)
3. Assign alternating speakers in dialogues (man, woman, man, woman...)
4. Mark questions with narrator voice, add 5.0 second pause
5. Mark section headers/directions with narrator, add 1.5 second pause
6. Mark passages with narrator, add 1.0 second pause
7. For multi-way conversations (>2 speakers), use distinct voices (ryan, elias, jada, dylan) based on context
8. Dialogue lines get 0.8 second pause
9. Output valid JSON format

CONFIDENCE SCORING:
- 0.9-1.0: Very confident (clear structure, standard format)
- 0.7-0.9: Confident (standard patterns, some ambiguity)
- <0.7: Uncertain (requires review)

OUTPUT FORMAT (JSON):
{
  "tasks": [
    {
      "content": "text content",
      "role": "man|woman|narrator|ryan|elias|jada|dylan",
      "pause": 0.8|1.0|1.5|5.0,
      "confidence": 0.0-1.0,
      "segment_type": "header|dialogue|question|directions|passage"
    }
  ],
  "analysis_summary": {
    "total_tasks": int,
    "dialogue_count": int,
    "question_count": int,
    "speaker_count": int
  }
}"""

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Parse this English listening exam document:\n\n{text_content}"}
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=8192
        )
        
        result = json.loads(response.choices[0].message.content)
        return result
    except Exception as e:
        st.error(f"DeepSeek API error: {e}")
        raise

def verify_sample_assignments(client, text_content, initial_result, sample_indices):
    """Verify a sample of task assignments for consistency"""
    verification_results = {}
    
    for idx in sample_indices:
        original_task = initial_result['tasks'][idx]
        
        system_prompt = """You are verifying voice assignments in an English listening exam.
Given a task and the surrounding context, verify if the voice assignment is correct.
Output only a JSON with confidence score from 0.0 to 1.0.
{
  "confidence": 0.0-1.0
}"""
        
        context_text = f"""Context: This is from an English listening exam.
Original task:
Content: "{original_task['content']}"
Assigned role: {original_task['role']}
Segment type: {original_task['segment_type']}

Is this assignment correct? Respond with confidence score in JSON format."""

        try:
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": context_text}
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=100
            )
            
            result = json.loads(response.choices[0].message.content)
            verification_results[idx] = result.get('confidence', original_task['confidence'])
        except Exception:
            verification_results[idx] = original_task['confidence']
    
    return verification_results

def analyze_document_with_verification(client, text_content, api_key):
    """Two-step analysis: initial parse + self-consistency check"""
    
    max_retries = 3
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            # Step 1: Initial parsing
            initial_result = parse_document(client, text_content)
            
            # Step 2: Self-consistency check (re-analyze 10% of tasks)
            if len(initial_result.get('tasks', [])) > 10:
                sample_size = max(2, len(initial_result['tasks']) // 10)
                sample_indices = random.sample(range(len(initial_result['tasks'])), sample_size)
                verification = verify_sample_assignments(client, text_content, initial_result, sample_indices)
                
                # Adjust confidence scores based on verification
                for idx, verification_confidence in verification.items():
                    if idx < len(initial_result['tasks']):
                        initial_result['tasks'][idx]['confidence'] = (
                            initial_result['tasks'][idx]['confidence'] + verification_confidence
                        ) / 2
            
            return initial_result
            
        except Exception as e:
            if attempt < max_retries - 1:
                st.warning(f"Retry {attempt + 1}/{max_retries} after error: {e}")
                time.sleep(retry_delay * (2 ** attempt))
            else:
                st.error(f"Failed to analyze document after {max_retries} attempts: {e}")
                raise

def analyze_document_automatically(text_content, deepseek_api_key, confidence_threshold=0.7):
    """Main function to analyze document with caching and confidence filtering"""
    
    doc_hash = get_document_hash(text_content)
    cache_file = "analysis_cache.json"
    
    # Check cache first
    cached = get_cached_analysis(cache_file, doc_hash)
    if cached:
        st.info("✅ Using cached analysis")
        return cached['analysis']
    
    # Create client and analyze
    client = get_deepseek_client(deepseek_api_key)
    
    with st.spinner("🤖 AI analyzing document structure..."):
        analysis = analyze_document_with_verification(client, text_content, deepseek_api_key)
    
    # Filter tasks by confidence
    tasks = analysis.get('tasks', [])
    low_confidence = [t for t in tasks if t.get('confidence', 0) < confidence_threshold]
    
    if low_confidence:
        st.warning(f"⚠️ {len(low_confidence)} tasks have low confidence (<{confidence_threshold*100:.0f}%). "
                   "Review recommended.")
    
    # Display analysis summary
    summary = analysis.get('analysis_summary', {})
    st.success(f"✅ Analysis complete: {summary.get('total_tasks', len(tasks))} tasks, "
               f"{summary.get('dialogue_count', 0)} dialogues, "
               f"{summary.get('question_count', 0)} questions, "
               f"{summary.get('speaker_count', 0)} unique speakers")
    
    # Save to cache
    save_analysis_cache(cache_file, doc_hash, analysis)
    
    return analysis
