#!/bin/bash
# Build script for Simple-TTS Desktop Application
# Creates a standalone Windows executable using PyInstaller

echo "=========================================="
echo "Simple-TTS Desktop Application Builder"
echo "=========================================="
echo ""

# Check if pyinstaller is installed
if ! command -v pyinstaller &> /dev/null; then
    echo "ERROR: PyInstaller is not installed"
    echo "Please install it with: pip install pyinstaller"
    exit 1
fi

echo "✓ PyInstaller found"
echo ""

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist
echo "✓ Cleaned"
echo ""

# Build the application
echo "Building SimpleTTS.exe..."
echo "This may take several minutes..."
echo ""

pyinstaller simple_tts.spec --clean --noconfirm

# Check if build was successful
if [ -f "dist/SimpleTTS.exe" ] || [ -f "dist/SimpleTTS" ]; then
    echo ""
    echo "=========================================="
    echo "✓ BUILD SUCCESSFUL!"
    echo "=========================================="
    echo ""
    echo "Executable location:"
    if [ -f "dist/SimpleTTS.exe" ]; then
        echo "  → dist/SimpleTTS.exe"
        ls -lh dist/SimpleTTS.exe
    else
        echo "  → dist/SimpleTTS"
        ls -lh dist/SimpleTTS
    fi
    echo ""
    echo "You can now:"
    echo "  1. Double-click dist/SimpleTTS.exe to run"
    echo "  2. Copy it to any Windows machine"
    echo "  3. Share it with users (no Python needed!)"
    echo ""
    echo "=========================================="
else
    echo ""
    echo "=========================================="
    echo "✗ BUILD FAILED"
    echo "=========================================="
    echo ""
    echo "Please check the errors above."
    echo ""
    exit 1
fi
