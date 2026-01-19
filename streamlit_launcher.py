"""
Simple-TTS Desktop Launcher
Launches the Streamlit app and opens it in the default browser
"""

import os
import sys
import subprocess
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

def main():
    # Get the directory of the executable
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        application_path = Path(sys._MEIPASS)
    else:
        # Running as script
        application_path = Path(__file__).parent

    print("=" * 60)
    print("Simple-TTS - Listening Exam Audio Generator")
    print("=" * 60)
    print(f"Application path: {application_path}")
    
    # Find a free port
    port = find_free_port()
    print(f"Starting server on port {port}...")
    
    # Set environment variables for Streamlit
    os.environ['STREAMLIT_SERVER_HEADLESS'] = 'true'
    os.environ['STREAMLIT_SERVER_PORT'] = str(port)
    os.environ['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
    
    # Path to the Streamlit app
    streamlit_script = application_path / 'web' / 'streamlit_app.py'
    
    if not streamlit_script.exists():
        print(f"ERROR: Could not find {streamlit_script}")
        input("Press Enter to exit...")
        sys.exit(1)
    
    print(f"Loading app from: {streamlit_script}")
    
    # Start Streamlit in a subprocess
    try:
        # Build the command
        if getattr(sys, 'frozen', False):
            # When frozen, use the bundled Python interpreter
            cmd = [
                sys.executable,
                '-m', 'streamlit', 'run',
                str(streamlit_script),
                '--server.headless=true',
                f'--server.port={port}',
                '--browser.gatherUsageStats=false',
                '--server.address=localhost'
            ]
        else:
            # When running as script, use streamlit command
            cmd = [
                'streamlit', 'run',
                str(streamlit_script),
                '--server.headless=true',
                f'--server.port={port}',
                '--browser.gatherUsageStats=false',
                '--server.address=localhost'
            ]
        
        print("Starting Streamlit server...")
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        
        # Wait a bit for the server to start
        print("Waiting for server to initialize...")
        time.sleep(5)
        
        # Open browser
        url = f'http://localhost:{port}'
        print(f"\nOpening browser at: {url}")
        print("\n" + "=" * 60)
        print("Application is running!")
        print("=" * 60)
        print("\nTo stop the application:")
        print("1. Close this window")
        print("2. Or press Ctrl+C")
        print("\n" + "=" * 60 + "\n")
        
        webbrowser.open(url)
        
        # Keep the process running and show output
        while True:
            if process.poll() is not None:
                break
            time.sleep(1)
        
        # If process ended, show error
        stdout, stderr = process.communicate()
        if process.returncode != 0:
            print("\nERROR: Streamlit process ended unexpectedly")
            print("STDOUT:", stdout)
            print("STDERR:", stderr)
            input("\nPress Enter to exit...")
            
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        process.terminate()
        print("Application closed.")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
        sys.exit(1)

if __name__ == '__main__':
    main()
