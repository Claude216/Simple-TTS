"""
Streamlit Web Application for Simple-TTS Pipeline
Provides a simple web interface for uploading DOCX files and generating listening exam audio
Uses the enhanced pipeline from demo/ directory
"""

import os
import sys
import streamlit as st
from pathlib import Path
import tempfile
from datetime import datetime
from dotenv import load_dotenv

# Import pipeline components from demo
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'demo'))
from pipeline import TTSPipeline

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Simple-TTS - Listening Exam Audio Generator",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .feature-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background: #f8f9ff;
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background: #d1fae5;
        border-left: 4px solid #10b981;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background: #fee2e2;
        border-left: 4px solid #dc2626;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background: #dbeafe;
        border-left: 4px solid #3b82f6;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processing' not in st.session_state:
    st.session_state.processing = False
if 'output_file' not in st.session_state:
    st.session_state.output_file = None
if 'error' not in st.session_state:
    st.session_state.error = None

# Header
st.markdown('<h1 class="main-header">🎧 Simple-TTS</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Generate professional listening exam audio from DOCX files</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This application converts listening comprehension exam documents into professional audio files.
    
    **Features:**
    - 🤖 AI-powered content analysis
    - 🎵 Multiple natural voices
    - ⏱️ Perfect pause timing
    - 🔁 Automatic repetition detection
    - 📦 MP3 output
    """)
    
    st.header("📋 Instructions")
    st.markdown("""
    1. Upload your DOCX file
    2. Click "Generate Audio"
    3. Wait for processing
    4. Download your MP3 file
    
    **Note:** Processing takes 2-5 minutes depending on document length.
    """)
    
    st.header("⚙️ Configuration")
    
    # Check API keys
    deepseek_key = os.getenv('DEEPSEEK_API_KEY')
    qwen_key = os.getenv('QWEN3TTS_API_KEY_CN')
    
    if deepseek_key:
        st.success("✅ DeepSeek API Key loaded")
    else:
        st.error("❌ DeepSeek API Key missing")
    
    if qwen_key:
        st.success("✅ Qwen TTS API Key loaded")
    else:
        st.error("❌ Qwen TTS API Key missing")
    
    if not (deepseek_key and qwen_key):
        st.warning("⚠️ Please add API keys to your .env file")

# Main content
tab1, tab2, tab3 = st.tabs(["🎵 Generate Audio", "📖 Features", "❓ Help"])

with tab1:
    st.header("Upload Document")
    
    uploaded_file = st.file_uploader(
        "Choose a DOCX file",
        type=['docx'],
        help="Upload a listening comprehension exam document in DOCX format"
    )
    
    if uploaded_file is not None:
        # Show file info
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Filename", uploaded_file.name)
        with col2:
            st.metric("Size", f"{uploaded_file.size / 1024:.2f} KB")
        with col3:
            st.metric("Type", "DOCX")
        
        st.divider()
        
        # Generate button
        if st.button("🎵 Generate Audio", type="primary", disabled=st.session_state.processing):
            # Check API keys
            if not (deepseek_key and qwen_key):
                st.error("❌ API keys are missing. Please configure your .env file.")
            else:
                st.session_state.processing = True
                st.session_state.output_file = None
                st.session_state.error = None
                
                # Create temporary directory for processing
                with tempfile.TemporaryDirectory() as temp_dir:
                    # Save uploaded file
                    input_path = os.path.join(temp_dir, uploaded_file.name)
                    with open(input_path, 'wb') as f:
                        f.write(uploaded_file.getbuffer())
                    
                    # Create output directory
                    output_dir = os.path.join(temp_dir, 'output')
                    os.makedirs(output_dir, exist_ok=True)
                    
                    # Progress tracking
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    try:
                        # Initialize pipeline
                        status_text.text("🔧 Initializing pipeline...")
                        progress_bar.progress(10)
                        
                        config_path = os.path.join('demo', 'config.json')
                        pipeline = TTSPipeline(config_path=config_path)
                        
                        # Process document
                        status_text.text("📄 Extracting document content...")
                        progress_bar.progress(20)
                        
                        with st.spinner("Processing document... This may take 2-5 minutes."):
                            # Run pipeline
                            final_output = pipeline.process_document(input_path, output_dir)
                            
                            # Copy to permanent location
                            permanent_output = f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
                            os.makedirs('streamlit_outputs', exist_ok=True)
                            permanent_path = os.path.join('streamlit_outputs', permanent_output)
                            
                            with open(final_output, 'rb') as src:
                                with open(permanent_path, 'wb') as dst:
                                    dst.write(src.read())
                            
                            st.session_state.output_file = permanent_path
                        
                        progress_bar.progress(100)
                        status_text.text("✅ Audio generation complete!")
                        
                    except Exception as e:
                        st.session_state.error = str(e)
                        status_text.text("❌ Error occurred")
                    finally:
                        st.session_state.processing = False
                        st.rerun()
    
    # Show results
    if st.session_state.output_file and os.path.exists(st.session_state.output_file):
        st.divider()
        st.success("🎉 Audio generated successfully!")
        
        # Get file info
        file_size = os.path.getsize(st.session_state.output_file) / (1024 * 1024)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Output File", Path(st.session_state.output_file).name)
        with col2:
            st.metric("File Size", f"{file_size:.2f} MB")
        
        # Audio player
        st.audio(st.session_state.output_file, format='audio/mp3')
        
        # Download button
        with open(st.session_state.output_file, 'rb') as f:
            st.download_button(
                label="⬇️ Download MP3",
                data=f,
                file_name=f"{Path(uploaded_file.name).stem}_listening_audio.mp3" if uploaded_file else "listening_audio.mp3",
                mime="audio/mpeg",
                type="primary"
            )
    
    if st.session_state.error:
        st.divider()
        st.error(f"❌ Error: {st.session_state.error}")
        with st.expander("Show error details"):
            st.code(st.session_state.error)

with tab2:
    st.header("✨ Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-box">
            <h3>🤖 AI-Powered Analysis</h3>
            <p>Uses DeepSeek AI to intelligently analyze document structure, detect conversations, questions, and instructions.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-box">
            <h3>🎵 Multiple Natural Voices</h3>
            <p>Three professional voices: Ethan (man), Cherry (woman), and Serena (narrator) for authentic listening practice.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-box">
            <h3>⏱️ Perfect Timing</h3>
            <p>Structured pause system with precise durations:
            <ul>
                <li>Section titles: 5 seconds</li>
                <li>Descriptions: 5 seconds</li>
                <li>Conversations: 3 seconds</li>
                <li>Dialogues: 0.8 seconds</li>
                <li>Questions: 5 seconds</li>
                <li>Section ends: 10 seconds</li>
            </ul>
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-box">
            <h3>🔁 Repetition Support</h3>
            <p>Automatically detects phrases like "twice", "two times" and generates proper repetitions with 5-second pauses between them.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-box">
            <h3>🔢 Number Conversion</h3>
            <p>Converts all numbers to English words (1 → "one", 2 → "two") to ensure pure English pronunciation.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-box">
            <h3>📦 Pure Python</h3>
            <p>No external dependencies like ffmpeg. All audio processing done in pure Python for easy deployment.</p>
        </div>
        """, unsafe_allow_html=True)

with tab3:
    st.header("❓ Help & Troubleshooting")
    
    with st.expander("📋 Document Format Requirements"):
        st.markdown("""
        Your DOCX document should follow this structure:
        
        ```
        Section A
        
        Directions: You will hear five conversations...
        
        Conversation 1
        M: Hello, how are you?
        W: I'm fine, thanks.
        
        Section B
        
        Questions 1-5
        Q: What does the man mean?
        ```
        
        **Key points:**
        - Use "M:" for male speakers
        - Use "W:" for female speakers  
        - Use "Q:" for questions
        - Section headers will be automatically detected
        - Repetition phrases like "twice" will be auto-detected
        """)
    
    with st.expander("⚙️ API Key Setup"):
        st.markdown("""
        1. Create a `.env` file in the project root directory
        2. Add your API keys:
        ```
        DEEPSEEK_API_KEY=sk-your-deepseek-key
        QWEN3TTS_API_KEY_CN=sk-your-qwen-key
        ```
        3. Restart the Streamlit app
        
        **Where to get API keys:**
        - DeepSeek: https://platform.deepseek.com/
        - Qwen TTS: https://dashscope.aliyuncs.com/
        """)
    
    with st.expander("🐛 Common Issues"):
        st.markdown("""
        **Issue: "API key missing"**
        - Solution: Add API keys to `.env` file and restart
        
        **Issue: "Pipeline error"**
        - Solution: Check that the `demo/` directory exists with all pipeline files
        
        **Issue: "TTS generation failed"**
        - Solution: Verify your Qwen TTS API key is valid and has credits
        
        **Issue: "Processing takes too long"**
        - Solution: Normal processing time is 2-5 minutes for typical exams
        
        **Issue: "Audio quality issues"**
        - Solution: Ensure document format follows the guidelines above
        """)
    
    with st.expander("📊 Processing Time"):
        st.markdown("""
        Typical processing times:
        
        - **Small document** (5 conversations): ~2 minutes
        - **Medium document** (10 conversations + questions): ~3-4 minutes
        - **Large document** (15+ conversations): ~5+ minutes
        
        Processing time depends on:
        - Document length (number of conversations/questions)
        - TTS API response time
        - Whether repetitions are needed
        """)
    
    with st.expander("🔧 Technical Details"):
        st.markdown("""
        **Pipeline Components:**
        1. **Extractor**: Extracts text from DOCX
        2. **Prescanner**: AI analyzes structure and creates tasks
        3. **TTS Generator**: Generates audio for each task
        4. **Audio Processor**: Merges audio and adds pauses
        
        **Audio Specifications:**
        - Format: MP3
        - Bitrate: 128 kbps
        - Sample Rate: 24 kHz
        - Channels: Mono
        
        **Voices:**
        - Ethan: Standard male voice
        - Cherry: Standard female voice
        - Serena: Professional narrator voice
        """)

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>Simple-TTS v2.0 | Powered by DeepSeek AI + Qwen TTS</p>
    <p>For issues or questions, check the Help tab above.</p>
</div>
""", unsafe_allow_html=True)
