import streamlit as st
import dashscope
from dashscope.audio.tts_v2 import SpeechSynthesizer, AudioFormat
from docx import Document
import io, wave, re, lameenc, os
from prescanner import analyze_document_automatically, get_document_hash

# --- 音色配置 ---
VOICE_CONFIG = {
    "man": "gary",          # 标准男声
    "woman": "cherry",      # 标准女声
    "narrator": "betty",    # 叙述者/提问音，通常用清脆的女声
    # Additional voices for multi-way conversations
    "ryan": "ryan",         # Professional male
    "elias": "elias",       # Formal male
    "jada": "jada",         # Female
    "dylan": "dylan",       # Male
}

# --- 核心处理函数 ---

def generate_silence(duration_sec, params):
    """生成指定秒数的无声 WAV 数据"""
    num_samples = int(duration_sec * params.framerate)
    silence_data = b'\x00' * (num_samples * params.nchannels * params.sampwidth)
    return silence_data

def parse_docx_to_tasks_regex(file):
    """Regex-based parsing (original method - kept as fallback)"""
    doc = Document(file)
    tasks = []
    
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text: continue
        
        # 识别角色
        if re.match(r'man\s*:', text, re.I):
            tasks.append({"role": "man", "content": re.sub(r'man\s*:', '', text, flags=re.I).strip(), "pause": 0.8, "confidence": 1.0})
        elif re.match(r'woman\s*:', text, re.I):
            tasks.append({"role": "woman", "content": re.sub(r'woman\s*:', '', text, flags=re.I).strip(), "pause": 0.8, "confidence": 1.0})
        elif re.match(r'Q\s*:', text, re.I):
            tasks.append({"role": "narrator", "content": text, "pause": 5.0, "confidence": 1.0}) # 题目后留长空白
        elif "Section" in text or "Directions" in text or "Part" in text:
            tasks.append({"role": "narrator", "content": text, "pause": 1.5, "confidence": 1.0})
        else:
            # 默认内容（如 Section C 的短文）
            tasks.append({"role": "narrator", "content": text, "pause": 1.0, "confidence": 1.0})
            
    return tasks

def parse_document_intelligently(file, deepseek_api_key, enable_prescanner=True, confidence_threshold=0.7):
    """Intelligently parse document with or without prescanner"""
    
    # Extract text
    doc = Document(file)
    text_content = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
    
    # Use prescanner
    if enable_prescanner and deepseek_api_key:
        try:
            analysis = analyze_document_automatically(text_content, deepseek_api_key, confidence_threshold)
            return analysis.get('tasks', [])
        except Exception as e:
            st.error(f"Prescanner failed: {e}. Falling back to regex parsing.")
            return parse_docx_to_tasks_regex(file)
    
    # Fallback to regex-based parsing (original method)
    else:
        return parse_docx_to_tasks_regex(file)

def process_audio_exam(tasks, api_key):
    dashscope.api_key = api_key
    all_pcm_data = b''
    wav_params = None

    progress_bar = st.progress(0)
    
    for i, task in enumerate(tasks):
        voice = VOICE_CONFIG.get(task['role'], "betty")
        synthesizer = SpeechSynthesizer(model="qwen3-tts-flash", voice=voice, format=AudioFormat.WAV_48000HZ_MONO_16BIT)
        
        # API 调用
        audio_data = synthesizer.call(task['content'])
        
        if audio_data:
            with wave.open(io.BytesIO(audio_data), 'rb') as w:
                if wav_params is None:
                    wav_params = w.getparams()
                # 提取 PCM 数据
                pcm_content = w.readframes(w.getnframes())
                all_pcm_data += pcm_content
                # 插入静音
                all_pcm_data += generate_silence(task['pause'], wav_params)
        
        progress_bar.progress((i + 1) / len(tasks))

    # 封装为临时 WAV 以供编码器使用
    final_wav_buffer = io.BytesIO()
    with wave.open(final_wav_buffer, 'wb') as f:
        f.setparams(wav_params)
        f.writeframes(all_pcm_data)
    
    return final_wav_buffer.getvalue(), wav_params

# --- Streamlit 界面 ---
st.title("🎓 英语听力样板自动生成器")

api_key = st.sidebar.text_input("Aliyun API Key", type="password")
use_intl = st.sidebar.checkbox("Use International Endpoint (Recommended for non-CN)", value=True)

if use_intl:
    dashscope.base_http_api_url = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
else:
    # Reset to default if unchecked (though usually default is CN)
    dashscope.base_http_api_url = "https://dashscope.aliyuncs.com/api/v1"

# NEW: DeepSeek Prescanner Configuration
st.sidebar.divider()
st.sidebar.subheader("🤖 Prescanner Configuration")
deepseek_api_key = st.sidebar.text_input("DeepSeek API Key", type="password")
enable_prescanner = st.sidebar.checkbox("Enable AI Prescanner", value=True,
                                      help="Use DeepSeek to automatically parse documents without manual formatting")
confidence_threshold = st.sidebar.slider("Confidence Threshold", 0.5, 1.0, 0.7, 0.1,
                                         help="Minimum confidence level (0.5-1.0). Tasks below this will trigger a warning.")
uploaded_file = st.file_uploader("上传听力题目文档", type="docx")

if uploaded_file and api_key:
    tasks = parse_document_intelligently(uploaded_file, deepseek_api_key, enable_prescanner, confidence_threshold)
    st.write(f"检测到 {len(tasks)} 条语音记录")
    
    if st.button("开始制作 MP3 听力文件"):
        wav_data, params = process_audio_exam(tasks, api_key)
        
        # 压缩为 MP3
        encoder = lameenc.Encoder()
        encoder.set_bit_rate(128)
        encoder.set_in_sample_rate(params.framerate)
        encoder.set_channels(params.nchannels)
        mp3_data = encoder.encode(wav_data) + encoder.flush()
        
        st.audio(mp3_data, format="audio/mp3")
        st.download_button("下载最终听力 MP3", mp3_data, "English_Listening_Exam.mp3")