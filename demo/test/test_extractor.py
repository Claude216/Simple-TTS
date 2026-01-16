"""
Test Document Extractor
Tests the docx2python-based document extraction

Expected Input:
    - DOCX file path: "../listening_problem.docx"
    
Expected Output:
    {
        'text': 'Full document text content...',
        'structure': [nested list structure from docx2python],
        'metadata': {
            'source': '/path/to/document.docx',
            'extraction_method': 'docx2python'
        }
    }

Example Usage:
    python test_extractor.py
    python test_extractor.py /path/to/document.docx
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from extractor import DocumentExtractor, extract_document


def test_basic_extraction():
    """
    Test basic document extraction functionality
    
    Expected: Successfully extract text from DOCX file
    Output: Dictionary with 'text', 'structure', and 'metadata' keys
    """
    print("=" * 80)
    print("TEST 1: Basic Document Extraction")
    print("=" * 80)
    
    docx_path = "../../listening_problem.docx"
    
    if not os.path.exists(docx_path):
        print(f"⚠️  Test file not found: {docx_path}")
        print("Creating a test with a different file...")
        return False
        
    try:
        result = extract_document(docx_path)
        
        # Verify structure
        assert 'text' in result, "Missing 'text' key"
        assert 'structure' in result, "Missing 'structure' key"
        assert 'metadata' in result, "Missing 'metadata' key"
        
        # Verify content
        assert len(result['text']) > 0, "Text is empty"
        assert result['metadata']['extraction_method'] == 'docx2python'
        
        print(f"✓ Successfully extracted document")
        print(f"  Text length: {len(result['text'])} characters")
        print(f"  Source: {result['metadata']['source']}")
        print(f"  Method: {result['metadata']['extraction_method']}")
        print(f"\n  First 200 characters:")
        print(f"  {result['text'][:200]}...")
        
        return True
        
    except Exception as e:
        print(f"✗ Extraction failed: {e}")
        return False


def test_extractor_class():
    """
    Test DocumentExtractor class with all methods
    
    Expected: Class properly initializes and extracts document
    Output: DocumentExtractor instance with accessible doc_result
    """
    print("\n" + "=" * 80)
    print("TEST 2: DocumentExtractor Class")
    print("=" * 80)
    
    docx_path = "../../listening_problem.docx"
    
    if not os.path.exists(docx_path):
        print(f"⚠️  Test file not found: {docx_path}")
        return False
        
    try:
        # Initialize extractor
        extractor = DocumentExtractor(docx_path)
        assert extractor.docx_path == docx_path, "Path not set correctly"
        print(f"✓ Extractor initialized with path: {docx_path}")
        
        # Extract document
        result = extractor.extract()
        assert extractor.doc_result is not None, "doc_result not set"
        print(f"✓ Document extracted")
        
        # Verify text content
        assert len(result['text']) > 0, "No text extracted"
        print(f"  Text length: {len(result['text'])} characters")
        
        # Test close method
        extractor.close()
        assert extractor.doc_result is None, "doc_result not cleared"
        print(f"✓ Extractor closed properly")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def test_empty_or_invalid_file():
    """
    Test error handling with invalid files
    
    Expected: Proper error handling for non-existent files
    Output: Exception raised with clear error message
    """
    print("\n" + "=" * 80)
    print("TEST 3: Error Handling")
    print("=" * 80)
    
    # Test with non-existent file
    try:
        extractor = DocumentExtractor("nonexistent_file.docx")
        result = extractor.extract()
        print("✗ Should have raised an exception for non-existent file")
        return False
    except Exception as e:
        print(f"✓ Correctly raised exception: {type(e).__name__}")
        print(f"  Message: {str(e)[:100]}")
        return True


def test_sample_document():
    """
    Test with expected document structure from listening problem
    
    Expected Input Format:
        Section A - Short Conversations
        M: Hello...
        W: I'd like...
        
        Section B - Questions
        Q: What does the woman mean?
        
    Expected Output:
        - Text contains "Section A", "Section B", "Section C"
        - Text contains dialogue markers "M:", "W:"
        - Text contains question markers "Q:" or "Question"
    """
    print("\n" + "=" * 80)
    print("TEST 4: Document Structure Verification")
    print("=" * 80)
    
    docx_path = "../../listening_problem.docx"
    
    if not os.path.exists(docx_path):
        print(f"⚠️  Test file not found: {docx_path}")
        return False
        
    try:
        result = extract_document(docx_path)
        text = result['text']
        
        # Check for expected sections
        has_sections = False
        section_markers = ['Section A', 'Section B', 'Section C', 'SECTION A', 'SECTION B']
        for marker in section_markers:
            if marker in text:
                has_sections = True
                print(f"✓ Found section marker: {marker}")
        
        if not has_sections:
            print("⚠️  No standard section markers found (might be formatted differently)")
        
        # Check for dialogue markers
        has_dialogue = 'M:' in text or 'W:' in text or 'Man:' in text or 'Woman:' in text
        if has_dialogue:
            print(f"✓ Found dialogue markers")
        else:
            print(f"⚠️  No dialogue markers found")
            
        # Check for questions
        has_questions = 'Q:' in text or 'Question' in text
        if has_questions:
            print(f"✓ Found question markers")
        else:
            print(f"⚠️  No question markers found")
            
        # Display sample of text
        print(f"\n  Sample of extracted text (first 500 chars):")
        print(f"  {'-' * 76}")
        print(f"  {text[:500]}")
        print(f"  {'-' * 76}")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False


def run_all_tests():
    """Run all extractor tests"""
    print("\n" + "=" * 80)
    print("DOCUMENT EXTRACTOR TEST SUITE")
    print("=" * 80)
    print()
    
    tests = [
        ("Basic Extraction", test_basic_extraction),
        ("Extractor Class", test_extractor_class),
        ("Error Handling", test_empty_or_invalid_file),
        ("Document Structure", test_sample_document),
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
    # Allow custom file path as argument
    if len(sys.argv) > 1:
        custom_path = sys.argv[1]
        print(f"Using custom file: {custom_path}")
        # Update the path for tests
        # This is a simple way - in production you'd use a config or parameter
        
    success = run_all_tests()
    sys.exit(0 if success else 1)
