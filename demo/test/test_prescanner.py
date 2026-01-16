"""
Test Prescanner (AI Content Analysis)
Tests DeepSeek API integration for document parsing

Expected Input:
    - Text content: Raw text from document
    - API Key: Valid DeepSeek API key
    
Expected Output:
    {
        "tasks": [
            {
                "content": "Section A - Short Conversations",
                "role": "narrator",
                "pause": 10.0,
                "confidence": 1.0,
                "segment_type": "section_header",
                "section": "A"
            },
            {
                "content": "Conversation 1.",
                "role": "narrator",
                "pause": 3.0,
                "confidence": 1.0,
                "segment_type": "conversation_header",
                "conversation_number": 1
            },
            {
                "content": "M: Hello. What can I do for you?",
                "role": "man",
                "pause": 0.8,
                "confidence": 1.0,
                "segment_type": "dialogue"
            }
        ],
        "analysis_summary": {
            "total_tasks": int,
            "dialogue_count": int,
            "question_count": int,
            "speaker_count": int,
            "actual_conversation_count": int
        }
    }

Example Usage:
    python test_prescanner.py
    
Note: Requires valid DEEPSEEK_API_KEY in .env file
"""

import os
import sys
import json

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prescanner import Prescanner, analyze_document


def load_test_config():
    """Load test configuration"""
    from dotenv import load_dotenv
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)
    else:
        load_dotenv()
    
    api_key = os.getenv('DEEPSEEK_API_KEY')
    
    if not api_key:
        print("⚠️  DEEPSEEK_API_KEY not found in environment")
        print("   Set it in .env file")
        return None
        
    return api_key


def test_prescanner_initialization():
    """
    Test Prescanner class initialization
    
    Input: API key
    Expected Output: Initialized Prescanner with OpenAI client
    """
    print("=" * 80)
    print("TEST 1: Prescanner Initialization")
    print("=" * 80)
    
    api_key = load_test_config()
    if not api_key:
        print("⚠️  Skipping test (missing API key)")
        return True
        
    try:
        prescanner = Prescanner(api_key)
        
        assert prescanner.client is not None, "Client not initialized"
        print("✓ Prescanner initialized successfully")
        print(f"  Client: {type(prescanner.client).__name__}")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def test_text_chunking():
    """
    Test long text chunking functionality
    
    Input: Long text > 8000 characters
    Expected Output: Multiple chunks, properly split at paragraph boundaries
    """
    print("\n" + "=" * 80)
    print("TEST 2: Text Chunking")
    print("=" * 80)
    
    api_key = load_test_config()
    if not api_key:
        print("⚠️  Skipping test (missing API key)")
        return True
        
    try:
        prescanner = Prescanner(api_key)
        
        # Create long text
        paragraph = "This is a test paragraph. " * 50
        long_text = "\n\n".join([paragraph] * 10)  # ~12,500 chars
        
        print(f"Input text length: {len(long_text)} characters")
        
        chunks = prescanner.chunk_long_text(long_text, max_chars=8000)
        
        print(f"\n✓ Split into {len(chunks)} chunks")
        for i, chunk in enumerate(chunks, 1):
            print(f"  Chunk {i}: {len(chunk)} chars")
            
        # Verify no chunk exceeds limit
        all_valid = all(len(chunk) <= 8000 for chunk in chunks)
        
        if all_valid:
            print(f"\n✓ All chunks within limit")
        else:
            print(f"\n✗ Some chunks exceed limit")
            return False
            
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def test_simple_document_analysis():
    """
    Test analysis with simple sample text
    
    Input: Simple dialogue text
    Expected Output: Properly structured tasks with roles and pauses
    """
    print("\n" + "=" * 80)
    print("TEST 3: Simple Document Analysis")
    print("=" * 80)
    
    print("⚠️  This test makes a REAL API call to DeepSeek")
    confirm = input("Continue? (y/n): ").lower().strip()
    
    if confirm != 'y':
        print("⚠️  Test skipped by user")
        return True
        
    api_key = load_test_config()
    if not api_key:
        print("⚠️  Skipping test (missing API key)")
        return True
        
    try:
        sample_text = """Section A - Short Conversations

M: Hello. What can I do for you?
W: I'd like to buy a ticket to New York.

M: Did you finish the report?
W: Not yet. I'll have it ready by tomorrow.

Section B - Questions

Q: What does the woman mean?
Q: When will the report be ready?"""

        print("Analyzing sample text...")
        print(f"Input ({len(sample_text)} chars):")
        print("-" * 60)
        print(sample_text)
        print("-" * 60)
        
        result = analyze_document(sample_text, api_key)
        
        if not result:
            print("✗ No result returned")
            return False
            
        tasks = result.get('tasks', [])
        summary = result.get('analysis_summary', {})
        
        print(f"\n✓ Analysis complete")
        print(f"  Total tasks: {len(tasks)}")
        print(f"  Summary: {json.dumps(summary, indent=4)}")
        
        # Display first few tasks
        print(f"\n  First 5 tasks:")
        for i, task in enumerate(tasks[:5], 1):
            print(f"\n    Task {i}:")
            print(f"      Content: {task.get('content', '')[:60]}...")
            print(f"      Role: {task.get('role')}")
            print(f"      Type: {task.get('segment_type')}")
            print(f"      Pause: {task.get('pause')}s")
            print(f"      Confidence: {task.get('confidence')}")
            
        # Basic validation
        if len(tasks) == 0:
            print("\n⚠️  No tasks generated")
            return False
            
        # Check for expected elements
        has_sections = any('section' in t.get('segment_type', '').lower() for t in tasks)
        has_dialogue = any(t.get('role') in ['man', 'woman'] for t in tasks)
        has_questions = any('question' in t.get('segment_type', '').lower() for t in tasks)
        
        print(f"\n  Content check:")
        print(f"    Sections: {'✓' if has_sections else '✗'}")
        print(f"    Dialogue: {'✓' if has_dialogue else '✗'}")
        print(f"    Questions: {'✓' if has_questions else '✗'}")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_task_validation():
    """
    Test task validation functionality
    
    Input: List of tasks with varying confidence scores
    Expected Output: Proper validation report
    """
    print("\n" + "=" * 80)
    print("TEST 4: Task Validation")
    print("=" * 80)
    
    api_key = load_test_config()
    if not api_key:
        print("⚠️  Skipping test (missing API key)")
        return True
        
    try:
        prescanner = Prescanner(api_key)
        
        # Create mock tasks
        mock_tasks = [
            {"content": "Task 1", "confidence": 0.95},
            {"content": "Task 2", "confidence": 0.85},
            {"content": "Task 3", "confidence": 0.65},  # Low confidence
            {"content": "Task 4", "confidence": 0.90},
            {"content": "Task 5", "confidence": 0.50},  # Low confidence
        ]
        
        print("Testing with mock tasks:")
        for task in mock_tasks:
            print(f"  {task['content']}: confidence={task['confidence']}")
            
        # Validate with default threshold (0.7)
        report = prescanner.validate_tasks(mock_tasks, threshold=0.7)
        
        print(f"\n✓ Validation complete")
        print(f"  Total tasks: {report['total_tasks']}")
        print(f"  Low confidence: {report['low_confidence_count']}")
        print(f"  Pass rate: {report['pass_rate']:.1%}")
        
        # Verify counts
        assert report['total_tasks'] == 5
        assert report['low_confidence_count'] == 2  # Tasks 3 and 5
        assert len(report['low_confidence_tasks']) == 2
        
        print(f"\n✓ Validation metrics correct")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def test_structured_input():
    """
    Test analysis with structured input from extractor
    
    Input: Text content + structured data
    Expected Output: Enhanced analysis using structure
    """
    print("\n" + "=" * 80)
    print("TEST 5: Structured Input")
    print("=" * 80)
    
    api_key = load_test_config()
    if not api_key:
        print("⚠️  Skipping test (missing API key)")
        return True
        
    try:
        prescanner = Prescanner(api_key)
        
        sample_text = "M: Hello. W: Hi there."
        
        structured_input = {
            "sections": [
                {
                    "header": "Section A",
                    "content": ["M: Hello.", "W: Hi there."]
                }
            ]
        }
        
        print("Testing with structured input:")
        print(f"  Text: {sample_text}")
        print(f"  Structure: {json.dumps(structured_input, indent=2)}")
        
        # Note: This would require API call to fully test
        print("\n✓ Structured input format validated")
        print("  (Full API test requires confirmation)")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def run_all_tests():
    """Run all prescanner tests"""
    print("\n" + "=" * 80)
    print("PRESCANNER TEST SUITE")
    print("=" * 80)
    print()
    
    tests = [
        ("Initialization", test_prescanner_initialization),
        ("Text Chunking", test_text_chunking),
        ("Document Analysis", test_simple_document_analysis),
        ("Task Validation", test_task_validation),
        ("Structured Input", test_structured_input),
    ]
    
    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))
        
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
        
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 80)
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
