"""
Test the repetition feature with a simple example
"""
import json
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from prescanner import Prescanner
from dotenv import load_dotenv

# Load environment
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

def test_repetition_detection():
    """Test that AI detects repetition and duplicates tasks"""
    
    # Sample text with repetition instruction
    test_text = """
    Listening Test - Section A
    
    Directions: You will hear the conversation twice. Listen carefully and answer the questions.
    
    Conversation 1
    
    M: Hello, can you help me find a book?
    W: Of course! What book are you looking for?
    M: I need "Python Programming" by John Smith.
    W: Let me check. Yes, we have it in stock.
    
    Questions:
    1. What is the man looking for?
    2. Who is the author of the book?
    """
    
    print("=" * 80)
    print("Testing Repetition Feature")
    print("=" * 80)
    print("\nInput Text:")
    print("-" * 80)
    print(test_text)
    print("-" * 80)
    
    # Initialize prescanner
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print("ERROR: DEEPSEEK_API_KEY not found")
        return
    
    prescanner = Prescanner(api_key)
    
    print("\nAnalyzing with AI prescanner...")
    print("(Looking for repetition instructions and task duplication)")
    
    # Analyze
    try:
        result = prescanner.analyze_document(test_text)
        
        tasks = result.get('tasks', [])
        summary = result.get('analysis_summary', {})
        
        print("\n" + "=" * 80)
        print("Analysis Results")
        print("=" * 80)
        print(f"Total tasks: {len(tasks)}")
        print(f"Summary: {json.dumps(summary, indent=2)}")
        
        # Check for repetition
        print("\n" + "=" * 80)
        print("Repetition Detection")
        print("=" * 80)
        
        conversation_tasks = [t for t in tasks if t.get('segment_type') in ['conversation_header', 'dialogue']]
        separator_tasks = [t for t in tasks if t.get('segment_type') == 'repetition_separator']
        question_tasks = [t for t in tasks if t.get('segment_type') == 'question']
        
        print(f"Conversation/dialogue tasks: {len(conversation_tasks)}")
        print(f"Separator tasks (5s pauses): {len(separator_tasks)}")
        print(f"Question tasks: {len(question_tasks)}")
        
        # Expected: conversation tasks should be duplicated
        # Should have: header + 4 dialogues = 5 tasks
        # Played twice = 10 tasks
        # Plus separators between and after
        
        print("\n" + "=" * 80)
        print("Task Sequence")
        print("=" * 80)
        
        for i, task in enumerate(tasks):
            segment_type = task.get('segment_type', 'unknown')
            role = task.get('role', 'unknown')
            content = task.get('content', '')[:60]
            pause = task.get('pause', 0)
            
            if segment_type == 'repetition_separator':
                print(f"{i+1:3d}. [{segment_type:20s}] *** 5-SECOND PAUSE ***")
            else:
                print(f"{i+1:3d}. [{segment_type:20s}] {role:8s}: {content}")
        
        # Validation
        print("\n" + "=" * 80)
        print("Validation")
        print("=" * 80)
        
        checks = []
        
        # Check 1: Should have separator tasks
        if separator_tasks:
            checks.append(f"✅ Found {len(separator_tasks)} separator task(s)")
        else:
            checks.append(f"❌ No separator tasks found (expected at least 1)")
        
        # Check 2: Separators should have 5-second pause
        separator_pauses_ok = all(t.get('pause') == 5.0 for t in separator_tasks)
        if separator_pauses_ok and separator_tasks:
            checks.append(f"✅ All separators have 5-second pause")
        elif separator_tasks:
            checks.append(f"❌ Some separators don't have 5-second pause")
        
        # Check 3: Should have roughly double the conversation tasks (due to duplication)
        # Expected: ~5 unique conversation/dialogue tasks, doubled = ~10
        if conversation_tasks and len(conversation_tasks) >= 8:
            checks.append(f"✅ Conversation appears to be duplicated ({len(conversation_tasks)} tasks)")
        else:
            checks.append(f"⚠️  Conversation duplication unclear ({len(conversation_tasks)} tasks)")
        
        # Check 4: Questions should exist
        if question_tasks:
            checks.append(f"✅ Found {len(question_tasks)} question task(s)")
        else:
            checks.append(f"❌ No question tasks found")
        
        for check in checks:
            print(check)
        
        # Save full output for inspection
        output_file = os.path.join(os.path.dirname(__file__), 'test_repetition_output.json')
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        print(f"\n📄 Full output saved to: {output_file}")
        
        print("\n" + "=" * 80)
        print("Test Complete")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    test_repetition_detection()
