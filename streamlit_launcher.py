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
import threading
import requests

def find_free_port():
    """Find a free port to run Streamlit on"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        s.listen(1)
        port = s.getsockname()[1]
    return port

def wait_for_server(url, timeout=30):
    """Wait for the server to be ready"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=1)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(0.5)
    return False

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
    
    # Path to the Streamlit app
    streamlit_script = application_path / 'web' / 'streamlit_app.py'
    
    if not streamlit_script.exists():
        print(f"ERROR: Could not find {streamlit_script}")
        input("Press Enter to exit...")
        sys.exit(1)
    
    print(f"Loading app from: {streamlit_script}")
    
    # Start Streamlit in a subprocess
    try:
        # Build the command - use sys.executable to ensure we use the bundled Python
        cmd = [
            sys.executable,
            '-m', 'streamlit', 'run',
            str(streamlit_script),
            '--server.headless=true',
            f'--server.port={port}',
            '--server.address=localhost',
            '--browser.gatherUsageStats=false',
            '--server.runOnSave=false',  # Prevent auto-restart
            '--server.fileWatcherType=none'  # Disable file watching
        ]
        
        print("Starting Streamlit server...")
        print("Command:", ' '.join(cmd))
        
        # Use CREATE_NO_WINDOW flag on Windows to hide the console window
        if sys.platform == 'win32':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                startupinfo=startupinfo
            )
        else:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
        
        # Wait for server to be ready
        url = f'http://localhost:{port}'
        print("Waiting for server to initialize...")
        
        if wait_for_server(url, timeout=30):
            print(f"\n✓ Server is ready!")
            print(f"Opening browser at: {url}")
            print("\n" + "=" * 60)
            print("Application is running!")
            print("=" * 60)
            print("\nTo stop the application:")
            print("1. Close this window")
            print("2. Or press Ctrl+C")
            print("\n" + "=" * 60 + "\n")
            
            # Open browser only once
            webbrowser.open(url)
        else:
            print("\n✗ Server failed to start within 30 seconds")
            stdout, stderr = process.communicate(timeout=2)
            print("STDOUT:", stdout)
            print("STDERR:", stderr)
            input("\nPress Enter to exit...")
            sys.exit(1)
        
        # Keep the process running
        print("Server is running... (console output hidden for cleaner experience)")
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\n\nShutting down...")
            process.terminate()
            process.wait(timeout=5)
            print("Application closed.")
            
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        if 'process' in locals():
            process.terminate()
            process.wait(timeout=5)
        print("Application closed.")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
        sys.exit(1)

if __name__ == '__main__':
    main()
