"""
Test script to verify pipeline setup and dependencies
"""

import sys
import os

def test_imports():
    """Test that all required packages are installed"""
    print("Testing imports...")
    
    errors = []
    
    try:
        import docx2python
        print("  ✓ docx2python")
    except ImportError:
        errors.append("docx2python")
        print("  ✗ docx2python - pip install docx2python")
        
    try:
        from openai import OpenAI
        print("  ✓ openai")
    except ImportError:
        errors.append("openai")
        print("  ✗ openai - pip install openai")
        
    try:
        import requests
        print("  ✓ requests")
    except ImportError:
        errors.append("requests")
        print("  ✗ requests - pip install requests")
        
    try:
        from dotenv import load_dotenv
        print("  ✓ python-dotenv")
    except ImportError:
        errors.append("python-dotenv")
        print("  ✗ python-dotenv - pip install python-dotenv")
        
    try:
        import lameenc
        print("  ✓ lameenc (for MP3 encoding)")
    except ImportError:
        errors.append("lameenc")
        print("  ✗ lameenc - pip install lameenc (required for MP3 output)")
        
    return errors

def test_ffmpeg():
    """Test that ffmpeg is installed - NOT REQUIRED for this pipeline"""
    print("\nChecking ffmpeg (optional)...")
    
    import subprocess
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, 
                              text=True,
                              timeout=5)
        if result.returncode == 0:
            print("  ℹ️  ffmpeg is installed (not required)")
            return True
        else:
            print("  ℹ️  ffmpeg not required for this pipeline")
            return True
    except FileNotFoundError:
        print("  ℹ️  ffmpeg not found (not required - using pure Python audio processing)")
        return True
    except Exception as e:
        print(f"  ℹ️  ffmpeg check skipped (not required)")
        return True

def test_env_file():
    """Test that .env file exists and has required keys"""
    print("\nTesting .env file...")
    
    # Check for .env in current directory or parent directory
    env_path = '.env'
    parent_env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    
    if os.path.exists(parent_env_path):
        env_path = parent_env_path
        print(f"  ✓ Found .env in parent directory: {parent_env_path}")
    elif os.path.exists('.env'):
        print("  ✓ Found .env in current directory")
    else:
        print("  ✗ .env file not found in current or parent directory")
        print("    Copy .env.example to .env and add your API keys")
        return False
        
    from dotenv import load_dotenv
    load_dotenv(env_path)
    
    deepseek_key = os.getenv('DEEPSEEK_API_KEY')
    dashscope_key = os.getenv('DASHSCOPE_API_KEY') or os.getenv('QWEN3TTS_API_KEY_CN')
    
    has_deepseek = deepseek_key and deepseek_key != 'your_deepseek_api_key_here'
    has_dashscope = dashscope_key and dashscope_key != 'your_dashscope_api_key_here'
    
    if has_deepseek:
        print("  ✓ DEEPSEEK_API_KEY is set")
    else:
        print("  ✗ DEEPSEEK_API_KEY is missing or not set")
        
    if has_dashscope:
        print(f"  ✓ DASHSCOPE_API_KEY is set (or QWEN3TTS_API_KEY_CN)")
    else:
        print("  ✗ DASHSCOPE_API_KEY (or QWEN3TTS_API_KEY_CN) is missing or not set")
        
    return has_deepseek and has_dashscope

def test_config():
    """Test that config.json exists and is valid"""
    print("\nTesting config.json...")
    
    if not os.path.exists('config.json'):
        print("  ✗ config.json not found")
        return False
        
    try:
        import json
        with open('config.json', 'r') as f:
            config = json.load(f)
            
        required_keys = ['tts', 'processing', 'audio']
        missing = [k for k in required_keys if k not in config]
        
        if missing:
            print(f"  ✗ Missing config keys: {missing}")
            return False
        else:
            print("  ✓ config.json is valid")
            return True
            
    except json.JSONDecodeError as e:
        print(f"  ✗ Invalid JSON: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Simple-TTS Pipeline Setup Test")
    print("=" * 60)
    
    import_errors = test_imports()
    ffmpeg_ok = test_ffmpeg()
    env_ok = test_env_file()
    config_ok = test_config()
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    if import_errors:
        print(f"❌ Missing packages: {', '.join(import_errors)}")
        print(f"   Install with: pip install {' '.join(import_errors)}")
    else:
        print("✅ All required packages are installed")
        
    # ffmpeg is optional, always pass
    print("✅ No system dependencies required (pure Python)")
        
    if not env_ok:
        print("❌ .env file is not properly configured")
    else:
        print("✅ .env file is configured")
        
    if not config_ok:
        print("❌ config.json has issues")
    else:
        print("✅ config.json is valid")
        
    all_ok = not import_errors and env_ok and config_ok
    
    print("\n" + "=" * 60)
    if all_ok:
        print("✅ All tests passed! You're ready to run the pipeline.")
        print("\nUsage:")
        print("  python pipeline.py path/to/document.docx")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
    print("=" * 60)
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
