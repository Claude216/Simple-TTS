@echo off
REM Build script for Simple-TTS Desktop Application (Windows)
REM Creates a standalone Windows executable using PyInstaller

echo ==========================================
echo Simple-TTS Desktop Application Builder
echo ==========================================
echo.

REM Check if pyinstaller is installed
where pyinstaller >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: PyInstaller is not installed
    echo Please install it with: pip install pyinstaller
    pause
    exit /b 1
)

echo [OK] PyInstaller found
echo.

REM Clean previous builds
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo [OK] Cleaned
echo.

REM Build the application
echo Building SimpleTTS.exe...
echo This may take several minutes...
echo.

pyinstaller simple_tts.spec --clean --noconfirm

REM Check if build was successful
if exist dist\SimpleTTS.exe (
    echo.
    echo ==========================================
    echo [OK] BUILD SUCCESSFUL!
    echo ==========================================
    echo.
    echo Executable location:
    echo   --^> dist\SimpleTTS.exe
    dir dist\SimpleTTS.exe
    echo.
    echo You can now:
    echo   1. Double-click dist\SimpleTTS.exe to run
    echo   2. Copy it to any Windows machine
    echo   3. Share it with users (no Python needed!)
    echo.
    echo ==========================================
) else (
    echo.
    echo ==========================================
    echo [ERROR] BUILD FAILED
    echo ==========================================
    echo.
    echo Please check the errors above.
    echo.
)

pause
