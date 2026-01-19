"""
Simple-TTS Desktop Launcher
Launches the Streamlit app and opens it in the default browser
"""

import os
import sys
import threading
import webbrowser
import time
from pathlib import Path
import socket

def find_free_port():
    """Find a free port to run Streamlit on"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        s.listen(1)
        port = s.getsockname()[1]
    return port

def open_browser_delayed(url, delay=3):
    """Open browser after a delay"""
    time.sleep(delay)
    webbrowser.open(url)

def main():
    # Get the directory of the executable
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        application_path = Path(sys._MEIPASS)
    else:
        # Running as script
        application_path = Path(__file__).parent

    # Add application path to sys.path so modules can be imported
    if str(application_path) not in sys.path:
        sys.path.insert(0, str(application_path))

    print("=" * 60)
    print("Simple-TTS - Listening Exam Audio Generator")
    print("Version: 1.0.8")
    print("=" * 60)
    print(f"Application path: {application_path}")
    
    # Find a free port
    port = find_free_port()
    print(f"Starting server on port {port}...")
    
    # Path to the Streamlit app
    streamlit_script = application_path / 'web' / 'streamlit_app.py'
    
    if not streamlit_script.exists():
        print(f"ERROR: Could not find {streamlit_script}")
        input("Press Enter to exit...")
        sys.exit(1)
    
    print(f"Loading app from: {streamlit_script}")
    
    try:
        # Set Streamlit configuration via command line args
        sys.argv = [
            "streamlit",
            "run",
            str(streamlit_script),
            "--server.headless=true",
            f"--server.port={port}",
            "--server.address=localhost",
            "--browser.gatherUsageStats=false",
            "--server.runOnSave=false",
            "--server.fileWatcherType=none",
            "--global.developmentMode=false"
        ]
        
        # Open browser in a separate thread after a delay
        url = f'http://localhost:{port}'
        browser_thread = threading.Thread(target=open_browser_delayed, args=(url, 5), daemon=True)
        browser_thread.start()
        
        print("\nStarting Streamlit server...")
        print("=" * 60)
        print("Please wait, the browser will open automatically...")
        print("=" * 60)
        print("\nTo stop the application:")
        print("1. Close this window")
        print("2. Or press Ctrl+C")
        print("\n" + "=" * 60 + "\n")
        
        # Import and run Streamlit
        from streamlit.web import cli as stcli
        sys.exit(stcli.main())
        
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        print("Application closed.")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
        sys.exit(1)

if __name__ == '__main__':
    main()
