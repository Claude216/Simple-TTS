#!/usr/bin/env python3
"""
Master Test Runner
Runs all component tests for the Simple-TTS pipeline

Expected Output:
    - Test results for each component
    - Overall pass/fail summary
    - Recommendations for failed tests

Usage:
    python run_all_tests.py [--component COMPONENT]
    
    --component: Run specific component test only
                 Options: extractor, audio, tts, prescanner, all (default)

Examples:
    python run_all_tests.py                    # Run all tests
    python run_all_tests.py --component audio  # Run audio tests only
"""

import sys
import os
import argparse

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_component_test(component_name):
    """
    Run test for a specific component
    
    Args:
        component_name: Name of component to test
        
    Returns:
        True if tests passed, False otherwise
    """
    test_modules = {
        'extractor': 'test_extractor',
        'audio': 'test_audio_processor',
        'tts': 'test_tts_generator',
        'prescanner': 'test_prescanner',
    }
    
    if component_name not in test_modules:
        print(f"Unknown component: {component_name}")
        return False
        
    module_name = test_modules[component_name]
    
    try:
        # Import and run the test module
        test_module = __import__(module_name)
        
        if hasattr(test_module, 'run_all_tests'):
            return test_module.run_all_tests()
        else:
            print(f"Error: {module_name} doesn't have run_all_tests function")
            return False
            
    except ImportError as e:
        print(f"Error importing {module_name}: {e}")
        return False
    except Exception as e:
        print(f"Error running {module_name}: {e}")
        return False


def main():
    """Main test runner"""
    parser = argparse.ArgumentParser(
        description='Run Simple-TTS component tests',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                       # Run all tests
  %(prog)s --component extractor # Test document extractor only
  %(prog)s --component audio     # Test audio processor only
  %(prog)s --component tts       # Test TTS generator only
  %(prog)s --component prescanner # Test prescanner only
        """
    )
    
    parser.add_argument(
        '--component',
        choices=['extractor', 'audio', 'tts', 'prescanner', 'all'],
        default='all',
        help='Component to test (default: all)'
    )
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("SIMPLE-TTS PIPELINE TEST SUITE")
    print("=" * 80)
    print()
    
    components_to_test = []
    
    if args.component == 'all':
        components_to_test = ['extractor', 'audio', 'tts', 'prescanner']
    else:
        components_to_test = [args.component]
        
    print(f"Testing components: {', '.join(components_to_test)}")
    print()
    
    results = {}
    
    for component in components_to_test:
        print(f"\n{'=' * 80}")
        print(f"TESTING: {component.upper()}")
        print(f"{'=' * 80}\n")
        
        success = run_component_test(component)
        results[component] = success
        
        print()
        
    # Overall summary
    print("\n" + "=" * 80)
    print("OVERALL TEST SUMMARY")
    print("=" * 80)
    
    for component, success in results.items():
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {component}")
        
    passed = sum(1 for s in results.values() if s)
    total = len(results)
    
    print(f"\nComponents: {passed}/{total} passed")
    
    if passed == total:
        print("\n✅ All tests passed!")
        print("=" * 80)
        return 0
    else:
        print("\n❌ Some tests failed")
        print("\nTroubleshooting:")
        
        if not results.get('extractor', True):
            print("  - Extractor: Check if listening_problem.docx exists")
            print("               Install: pip install docx2python")
            
        if not results.get('audio', True):
            print("  - Audio: Check audio file permissions")
            print("           For MP3: pip install lameenc")
            
        if not results.get('tts', True):
            print("  - TTS: Check DASHSCOPE_API_KEY in .env")
            print("         Verify API key is valid")
            
        if not results.get('prescanner', True):
            print("  - Prescanner: Check DEEPSEEK_API_KEY in .env")
            print("                Verify API key is valid")
            
        print("=" * 80)
        return 1


if __name__ == "__main__":
    sys.exit(main())
