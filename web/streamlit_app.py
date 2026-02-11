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

# Add parent directory to path for demo imports
if getattr(sys, 'frozen', False):
    # Running as frozen executable - parent is already in sys.path from launcher
    parent_dir = sys._MEIPASS
else:
    # Running as script - add parent directory
    parent_dir = os.path.dirname(os.path.dirname(__file__))
    
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from demo.pipeline import TTSPipeline
from web.voice_config import VoiceMapping
from web.voice_preview import render_voice_preview_tab, get_current_voice_mapping

# Load environment variables (for local testing only - not used in production)
load_dotenv()

# Language translations
TRANSLATIONS = {
    'en': {
        'page_title': 'Simple-TTS - Listening Exam Audio Generator',
        'main_header': '🎧 Simple-TTS',
        'sub_header': 'Generate professional listening exam audio from DOCX files',
        'language': 'Language',
        'api_keys_header': '🔑 API Keys Required',
        'deepseek_label': 'DeepSeek API Key',
        'qwen_label': 'Qwen TTS API Key (DashScope)',
        'get_key': 'Get your key',
        'keys_provided': 'Both API keys provided',
        'keys_missing': 'Both API keys are required',
        'keys_prompt': 'Please provide both API keys above',
        'upload_header': '📤 Upload Document',
        'upload_help': 'Upload a DOCX file containing listening comprehension exam content',
        'generate_button': '🎵 Generate Audio',
        'provide_keys_error': 'Please provide both API keys in the sidebar before uploading.',
        'upload_file_error': 'Please upload a DOCX file first.',
        'success_header': '✅ Audio Generated Successfully!',
        'preview_audio': 'Preview Audio',
        'download_button': '⬇️ Download MP3',
        'file_info': 'File',
        'file_size': 'Size',
        'features_tab': '📖 Features',
        'help_tab': '❓ Help',
        'generate_tab': '🎵 Generate Audio',
        'initializing': 'Initializing pipeline...',
        'extracting': 'Extracting document content...',
        'processing': 'Processing document... This may take 2-5 minutes.',
        'completed': 'Processing completed!',
        'error_occurred': 'An error occurred'
    },
    'zh': {
        'page_title': 'Simple-TTS - 听力考试音频生成器',
        'main_header': '🎧 Simple-TTS',
        'sub_header': '从 DOCX 文件生成专业的听力考试音频',
        'language': '语言',
        'api_keys_header': '🔑 需要 API 密钥',
        'deepseek_label': 'DeepSeek API 密钥',
        'qwen_label': '通义千问 TTS API 密钥 (灵积)',
        'get_key': '获取密钥',
        'keys_provided': '已提供两个 API 密钥',
        'keys_missing': '需要提供两个 API 密钥',
        'keys_prompt': '请在上方提供两个 API 密钥',
        'upload_header': '📤 Upload Document',
        'upload_help': 'Upload a DOCX file containing listening comprehension exam content',
        'generate_button': '🎵 Generate Audio',
        'provide_keys_error': 'Please provide both API keys in the sidebar before uploading.',
        'upload_file_error': 'Please upload a DOCX file first.',
        'success_header': '✅ Audio Generated Successfully!',
        'preview_audio': 'Preview Audio',
        'download_button': '⬇️ Download MP3',
        'file_info': 'File',
        'file_size': 'Size',
        'features_tab': '📖 Features',
        'help_tab': '❓ Help',
        'generate_tab': '🎵 Generate Audio',
        'initializing': 'Initializing pipeline...',
        'extracting': 'Extracting document content...',
        'processing': 'Processing document... This may take 2-5 minutes.',
        'completed': 'Processing completed!',
        'error_occurred': 'An error occurred',
        'custom_prompt_header': '📝 Custom Instructions (Optional)',
        'custom_prompt_label': 'Additional instructions for AI processing',
        'custom_prompt_placeholder': 'Example: "Focus on clear pronunciation for non-native speakers" or "Add extra emphasis on numbers and dates"',
        'custom_prompt_help': 'Provide additional context or instructions to help the AI better understand and process your document for higher quality audio output.',
        'output_location': 'Saved to'
    },
    'zh': {
        'page_title': 'Simple-TTS - 听力考试音频生成器',
        'main_header': '🎧 Simple-TTS',
        'sub_header': '从 DOCX 文件生成专业的听力考试音频',
        'language': '语言',
        'api_keys_header': '🔑 需要 API 密钥',
        'deepseek_label': 'DeepSeek API 密钥',
        'qwen_label': '通义千问 TTS API 密钥 (灵积)',
        'get_key': '获取密钥',
        'keys_provided': '已提供两个 API 密钥',
        'keys_missing': '需要提供两个 API 密钥',
        'keys_prompt': '请在上方提供两个 API 密钥',
        'upload_header': '📤 上传文档',
        'upload_help': '上传包含听力理解考试内容的 DOCX 文件',
        'generate_button': '🎵 生成音频',
        'provide_keys_error': '请先在侧边栏提供两个 API 密钥。',
        'upload_file_error': '请先上传 DOCX 文件。',
        'success_header': '✅ 音频生成成功！',
        'preview_audio': '预览音频',
        'download_button': '⬇️ 下载 MP3',
        'file_info': '文件',
        'file_size': '大小',
        'features_tab': '📖 功能特性',
        'help_tab': '❓ 帮助',
        'generate_tab': '🎵 生成音频',
        'initializing': '正在初始化流程...',
        'extracting': '正在提取文档内容...',
        'processing': '正在处理文档... 这可能需要 2-5 分钟。',
        'completed': '处理完成！',
        'error_occurred': '发生错误',
        'custom_prompt_header': '📝 自定义说明（可选）',
        'custom_prompt_label': 'AI 处理的额外说明',
        'custom_prompt_placeholder': '例如："注重非母语者的清晰发音" 或 "特别强调数字和日期"',
        'custom_prompt_help': '提供额外的上下文或说明，帮助 AI 更好地理解和处理您的文档，以获得更高质量的音频输出。',
        'output_location': '保存位置'
    }
}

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
if 'language' not in st.session_state:
    st.session_state.language = 'en'
if 'custom_prompt' not in st.session_state:
    st.session_state.custom_prompt = ""
if 'voice_mapping' not in st.session_state:
    # Initialize voice mapping
    config_path = os.path.join(os.path.dirname(__file__), 'voice_mapping.json')
    st.session_state.voice_mapping = VoiceMapping(config_path)

# Get current language translations
t = TRANSLATIONS.get(st.session_state.language, TRANSLATIONS['en'])

# Header
st.markdown(f'<h1 class="main-header">{t["main_header"]}</h1>', unsafe_allow_html=True)
st.markdown(f'<p class="sub-header">{t["sub_header"]}</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    # Language selector at the top
    st.markdown("---")
    language_options = {
        'en': '🇺🇸 English',
        'zh': '🇨🇳 中文'
    }
    selected_lang = st.selectbox(
        t['language'],
        options=['en', 'zh'],
        format_func=lambda x: language_options[x],
        index=['en', 'zh'].index(st.session_state.language),
        key='lang_selector'
    )
    if selected_lang != st.session_state.language:
        st.session_state.language = selected_lang
        st.rerun()
    
    st.markdown("---")
    st.header("ℹ️ About")
    
    about_text = {
        'en': """
    This application converts listening comprehension exam documents into professional audio files.
    
    **Features:**
    - 🤖 AI-powered content analysis
    - 🎵 Multiple natural voices
    - ⏱️ Perfect pause timing
    - 🔁 Automatic repetition detection
    - 📦 MP3 output
    """,
        'zh': """
    此应用程序将听力理解考试文档转换为专业音频文件。
    
    **功能特性：**
    - 🤖 AI 智能内容分析
    - 🎵 多种自然语音
    - ⏱️ 完美的停顿时机
    - 🔁 自动检测重复
    - 📦 MP3 输出
    """
    }
    st.markdown(about_text[st.session_state.language])
    
    st.header("📋 " + ("Instructions" if st.session_state.language == 'en' else "使用说明"))
    
    instructions_text = {
        'en': """
    1. Enter your API keys below
    2. Upload your DOCX file
    3. Click "Generate Audio"
    4. Wait for processing (2-5 minutes)
    5. Download your MP3 file
    """,
        'zh': """
    1. 在下方输入您的 API 密钥
    2. 上传您的 DOCX 文件
    3. 点击"生成音频"
    4. 等待处理（2-5 分钟）
    5. 下载您的 MP3 文件
    """
    }
    st.markdown(instructions_text[st.session_state.language])
    
    st.header("⚙️ " + t['api_keys_header'])
    
    api_info = {
        'en': "You need to provide your own API keys to use this service.",
        'zh': "您需要提供自己的 API 密钥才能使用此服务。"
    }
    st.markdown(api_info[st.session_state.language])
    
    # DeepSeek API Key input
    deepseek_link = "[" + t['get_key'] + "](https://platform.deepseek.com/api_keys)"
    st.markdown(f"**{t['deepseek_label']}** ({deepseek_link})")
    deepseek_key = st.text_input(
        t['deepseek_label'],
        type="password",
        placeholder="sk-...",
        help=("Enter your DeepSeek API key for AI document analysis" if st.session_state.language == 'en' 
              else "输入您的 DeepSeek API 密钥用于 AI 文档分析"),
        label_visibility="collapsed"
    )
    
    # Qwen TTS API Key input
    qwen_link = "[" + t['get_key'] + "](https://help.aliyun.com/zh/dashscope/developer-reference/activate-dashscope-and-create-an-api-key)"
    st.markdown(f"**{t['qwen_label']}** ({qwen_link})")
    qwen_key = st.text_input(
        t['qwen_label'],
        type="password",
        placeholder="sk-...",
        help=("Enter your Qwen TTS API key (Alibaba Cloud DashScope)" if st.session_state.language == 'en'
              else "输入您的通义千问 TTS API 密钥（阿里云灵积）"),
        label_visibility="collapsed"
    )
    
    # Store keys in session state
    st.session_state.deepseek_key = deepseek_key
    st.session_state.qwen_key = qwen_key
    
    # Validation status
    if deepseek_key and qwen_key:
        st.success("✅ " + t['keys_provided'])
    elif deepseek_key or qwen_key:
        st.warning("⚠️ " + t['keys_missing'])
    else:
        st.info("ℹ️ " + t['keys_prompt'])

# Main content
tab1, tab2, tab3, tab4 = st.tabs([t['generate_tab'], '🎙️ Voice Preview', t['features_tab'], t['help_tab']])

with tab1:
    st.header(t['upload_header'])
    
    uploaded_file = st.file_uploader(
        t['upload_header'],
        type=['docx'],
        help=t['upload_help'],
        label_visibility="collapsed"
    )
    
    # Custom prompt input
    st.divider()
    with st.expander(t.get('custom_prompt_header', '📝 Custom Instructions (Optional)'), expanded=False):
        st.markdown(f"**{t.get('custom_prompt_label', 'Additional instructions for AI processing')}**")
        st.caption(t.get('custom_prompt_help', 'Provide additional context or instructions'))
        
        custom_prompt = st.text_area(
            t.get('custom_prompt_label', 'Additional instructions'),
            placeholder=t.get('custom_prompt_placeholder', 'Enter custom instructions...'),
            height=100,
            help=t.get('custom_prompt_help', 'Custom instructions for AI'),
            label_visibility="collapsed"
        )
        
        # Store in session state
        if custom_prompt:
            st.session_state.custom_prompt = custom_prompt
    
    if uploaded_file is not None:
        # Show file info
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(t['file_info'], uploaded_file.name)
        with col2:
            st.metric(t['file_size'], f"{uploaded_file.size / 1024:.2f} KB")
        with col3:
            st.metric(("Type" if st.session_state.language == 'en' else "类型"), "DOCX")
        
        st.divider()
        
        # Generate button
        if st.button(t['generate_button'], type="primary", disabled=st.session_state.processing):
            # Check API keys
            if not (deepseek_key and qwen_key):
                st.error("❌ " + t['provide_keys_error'])
            else:
                st.session_state.processing = True
                st.session_state.output_file = None
                st.session_state.error = None
                
                # Create temporary directory for processing
                temp_dir = tempfile.mkdtemp()
                try:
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
                        # Initialize pipeline with user-provided API keys
                        status_text.text("🔧 " + t['initializing'])
                        progress_bar.progress(10)
                        
                        # Get config path - use absolute path for frozen executable
                        if getattr(sys, 'frozen', False):
                            config_path = os.path.join(sys._MEIPASS, 'demo', 'config.json')
                        else:
                            config_path = os.path.join('demo', 'config.json')
                            
                        # Get current voice mapping
                        voice_mapping = st.session_state.voice_mapping.get_all_mappings()
                        
                        pipeline = TTSPipeline(
                            config_path=config_path,
                            deepseek_api_key=deepseek_key,
                            dashscope_api_key=qwen_key,
                            voice_mapping=voice_mapping
                        )
                        
                        # Process document
                        status_text.text("📄 " + t['extracting'])
                        progress_bar.progress(20)
                        
                        with st.spinner(t['processing']):
                            # Run pipeline with custom prompt if provided
                            final_output = pipeline.process_document(
                                input_path, 
                                output_dir,
                                custom_prompt=st.session_state.get('custom_prompt', None)
                            )
                            
                            # Copy to permanent location in user's Documents folder
                            # Use a user-writable location to avoid permission issues
                            if sys.platform == 'win32':
                                # Windows: Use Documents folder
                                import winreg
                                try:
                                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                                        r'Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders')
                                    documents_folder = winreg.QueryValueEx(key, 'Personal')[0]
                                    winreg.CloseKey(key)
                                except:
                                    # Fallback to home directory
                                    documents_folder = os.path.expanduser('~')
                                output_base = os.path.join(documents_folder, 'SimpleTTS_Outputs')
                            else:
                                # macOS/Linux: Use home directory
                                output_base = os.path.expanduser('~/SimpleTTS_Outputs')
                            
                            os.makedirs(output_base, exist_ok=True)
                            
                            permanent_output = f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
                            permanent_path = os.path.join(output_base, permanent_output)
                            
                            with open(final_output, 'rb') as src:
                                with open(permanent_path, 'wb') as dst:
                                    dst.write(src.read())
                            
                            st.session_state.output_file = permanent_path
                        
                        progress_bar.progress(100)
                        status_text.text("✅ " + t['completed'])
                        
                    except Exception as e:
                        st.session_state.error = str(e)
                        status_text.text("❌ " + t['error_occurred'])
                    finally:
                        st.session_state.processing = False
                        
                finally:
                    # Cleanup temp directory - use try/except for Windows file locking issues
                    try:
                        import shutil
                        shutil.rmtree(temp_dir, ignore_errors=True)
                    except:
                        pass  # Ignore cleanup errors on Windows
                    
                st.rerun()
    
    # Show results
    if st.session_state.output_file and os.path.exists(st.session_state.output_file):
        st.divider()
        st.success("🎉 " + t['success_header'])
        
        # Show output folder location
        output_folder = os.path.dirname(st.session_state.output_file)
        st.info(f"📁 {t.get('output_location', 'Output location')}: `{output_folder}`")
        
        # Get file info
        file_size = os.path.getsize(st.session_state.output_file) / (1024 * 1024)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric(("Output File" if st.session_state.language == 'en' else "输出文件"), 
                     Path(st.session_state.output_file).name)
        with col2:
            st.metric(t['file_size'], f"{file_size:.2f} MB")
        
        # Audio player
        st.subheader(t['preview_audio'])
        st.audio(st.session_state.output_file, format='audio/mp3')
        
        # Download button
        with open(st.session_state.output_file, 'rb') as f:
            st.download_button(
                label=t['download_button'],
                data=f,
                file_name=f"{Path(uploaded_file.name).stem}_listening_audio.mp3" if uploaded_file else "listening_audio.mp3",
                mime="audio/mpeg",
                type="primary"
            )
    
    if st.session_state.error:
        st.divider()
        st.error(f"❌ {t['error_occurred']}: {st.session_state.error}")
        error_details_label = "Show error details" if st.session_state.language == 'en' else "显示错误详情"
        with st.expander(error_details_label):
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

with tab4:
    # Voice Preview Tab - API key will be loaded from .env automatically
    render_voice_preview_tab(st.session_state.voice_mapping)

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>Simple-TTS v2.0 | Powered by DeepSeek AI + Qwen TTS</p>
    <p>For issues or questions, check the Help tab above.</p>
</div>
""", unsafe_allow_html=True)
