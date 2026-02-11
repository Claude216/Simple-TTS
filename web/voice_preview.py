"""
Voice Preview Component for Streamlit
Handles voice sample generation and preview UI
"""

import os
import sys
import streamlit as st
from typing import Dict, Optional
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path
parent_dir = os.path.dirname(os.path.dirname(__file__))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from web.voice_config import (
    AVAILABLE_VOICES, Voice, get_all_voices, 
    get_voices_by_category, get_sample_text, VoiceMapping
)

# Load environment variables from .env file
load_dotenv()

def get_api_key_from_env() -> Optional[str]:
    """Get Qwen TTS API key from environment variables"""
    # Try multiple environment variable names
    api_key = (
        os.getenv('QWEN3TTS_API_KEY_CN') or 
        os.getenv('QWEN3TTS_API_KEY_US') or 
        os.getenv('DASHSCOPE_API_KEY')
    )
    return api_key


class VoicePreviewManager:
    """Manages voice sample generation and caching"""
    
    def __init__(self, samples_dir: str = None):
        if samples_dir is None:
            # Store samples in web/voice_samples/
            self.samples_dir = os.path.join(os.path.dirname(__file__), 'voice_samples')
        else:
            self.samples_dir = samples_dir
        
        os.makedirs(self.samples_dir, exist_ok=True)
    
    def get_sample_path(self, voice_id: str) -> str:
        """Get path where sample audio should be stored"""
        return os.path.join(self.samples_dir, f"{voice_id}_sample.mp3")
    
    def sample_exists(self, voice_id: str) -> bool:
        """Check if sample audio already exists"""
        return os.path.exists(self.get_sample_path(voice_id))
    
    def generate_sample(self, voice_id: str, api_key: str) -> Optional[str]:
        """
        Generate sample audio for a voice using Qwen TTS API
        
        Args:
            voice_id: Voice ID to generate sample for
            api_key: Qwen TTS API key
            
        Returns:
            Path to generated sample file, or None if failed
        """
        try:
            import dashscope
            import requests
            
            dashscope.api_key = api_key
            dashscope.base_http_api_url = 'https://dashscope.aliyuncs.com/api/v1'
            
            sample_text = get_sample_text()
            
            response = dashscope.MultiModalConversation.call(
                model="qwen3-tts-flash",
                api_key=api_key,
                text=sample_text,
                voice=voice_id,
                language_type="English",
                stream=False
            )
            
            if hasattr(response, 'status_code') and response.status_code == 200:
                if response.output and hasattr(response.output, 'audio') and response.output.audio:
                    audio_url = response.output.audio.url
                    
                    # Download audio
                    audio_response = requests.get(audio_url, timeout=30)
                    if audio_response.status_code == 200:
                        sample_path = self.get_sample_path(voice_id)
                        with open(sample_path, 'wb') as f:
                            f.write(audio_response.content)
                        return sample_path
            
            return None
            
        except Exception as e:
            st.error(f"Error generating sample for {voice_id}: {str(e)}")
            return None
    
    def get_or_generate_sample(self, voice_id: str, api_key: str) -> Optional[str]:
        """Get existing sample or generate new one"""
        if self.sample_exists(voice_id):
            return self.get_sample_path(voice_id)
        
        with st.spinner(f"Generating sample for {voice_id}..."):
            return self.generate_sample(voice_id, api_key)


def render_voice_preview_tab(voice_mapping: VoiceMapping, api_key: str = None):
    """
    Render the voice preview tab in Streamlit
    
    Args:
        voice_mapping: VoiceMapping instance
        api_key: Qwen TTS API key for generating samples (optional, will load from .env if not provided)
    """
    st.header("🎙️ Voice Preview & Selection")
    
    # Get API key from parameter or environment
    if not api_key:
        api_key = get_api_key_from_env()
    
    # Initialize session state for voice samples
    if 'voice_samples' not in st.session_state:
        st.session_state.voice_samples = {}
    
    if 'generated_samples' not in st.session_state:
        st.session_state.generated_samples = set()
    
    # Current mapping display
    st.subheader("Current Voice Mapping")
    
    current_mapping = voice_mapping.get_all_mappings()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Man:**")
        man_voice = AVAILABLE_VOICES.get(current_mapping.get('man', 'Ethan'))
        if man_voice:
            st.info(f"{man_voice.name}\n\n_{man_voice.description}_")
    
    with col2:
        st.markdown("**Woman:**")
        woman_voice = AVAILABLE_VOICES.get(current_mapping.get('woman', 'Cherry'))
        if woman_voice:
            st.info(f"{woman_voice.name}\n\n_{woman_voice.description}_")
    
    with col3:
        st.markdown("**Narrator:**")
        narrator_voice = AVAILABLE_VOICES.get(current_mapping.get('narrator', 'Serena'))
        if narrator_voice:
            st.info(f"{narrator_voice.name}\n\n_{narrator_voice.description}_")
    
    st.divider()
    
    # Voice selection section
    st.subheader("Select Voices for Each Role")
    
    # Get available voices by category
    male_voices = get_voices_by_category("male")
    female_voices = get_voices_by_category("female")
    all_voices = get_all_voices()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Man Voice**")
        man_options = {v.id: f"{v.name} - {v.description[:40]}..." for v in male_voices}
        selected_man = st.selectbox(
            "Select male voice",
            options=list(man_options.keys()),
            format_func=lambda x: man_options[x],
            index=list(man_options.keys()).index(current_mapping.get('man', 'Ethan')),
            key="man_voice_select",
            label_visibility="collapsed"
        )
    
    with col2:
        st.markdown("**Woman Voice**")
        woman_options = {v.id: f"{v.name} - {v.description[:40]}..." for v in female_voices}
        selected_woman = st.selectbox(
            "Select female voice",
            options=list(woman_options.keys()),
            format_func=lambda x: woman_options[x],
            index=list(woman_options.keys()).index(current_mapping.get('woman', 'Cherry')),
            key="woman_voice_select",
            label_visibility="collapsed"
        )
    
    with col3:
        st.markdown("**Narrator Voice**")
        narrator_options = {v.id: f"{v.name} - {v.description[:40]}..." for v in all_voices}
        selected_narrator = st.selectbox(
            "Select narrator voice",
            options=list(narrator_options.keys()),
            format_func=lambda x: narrator_options[x],
            index=list(narrator_options.keys()).index(current_mapping.get('narrator', 'Serena')),
            key="narrator_voice_select",
            label_visibility="collapsed"
        )
    
    # Update mapping when changed
    if (selected_man != current_mapping.get('man') or 
        selected_woman != current_mapping.get('woman') or 
        selected_narrator != current_mapping.get('narrator')):
        
        voice_mapping.set_voice_for_role('man', selected_man)
        voice_mapping.set_voice_for_role('woman', selected_woman)
        voice_mapping.set_voice_for_role('narrator', selected_narrator)
        st.success("✅ Voice mapping updated!")
        st.rerun()
    
    st.divider()
    
    # Voice preview section
    st.subheader("Preview Available Voices")
    st.caption(f"Sample text: \"{get_sample_text()}\"")
    
    if not api_key:
        st.warning("⚠️ No API key found. Please either:\n\n1. Add QWEN3TTS_API_KEY_CN to your .env file, or\n2. Enter your API key in the sidebar\n\nto generate voice samples.")
        return
    else:
        # Show info that API key was loaded
        st.success("✅ API key loaded successfully! You can now generate voice samples.")
    
    # Create sample manager
    sample_manager = VoicePreviewManager()
    
    # Display voices in a grid
    voices = get_all_voices()
    
    # Create 3 columns for voice cards
    cols = st.columns(3)
    
    for idx, voice in enumerate(voices):
        col = cols[idx % 3]
        
        with col:
            with st.container():
                st.markdown(f"**{voice.name}**")
                st.caption(f"{voice.gender.capitalize()} | {voice.description}")
                
                # Check if sample exists
                sample_path = sample_manager.get_sample_path(voice.id)
                
                if sample_manager.sample_exists(voice.id):
                    # Play existing sample
                    st.audio(sample_path, format='audio/mp3')
                else:
                    # Generate button
                    if st.button(f"▶️ Generate Sample", key=f"gen_{voice.id}"):
                        with st.spinner("Generating..."):
                            generated_path = sample_manager.generate_sample(voice.id, api_key)
                            if generated_path:
                                st.session_state.generated_samples.add(voice.id)
                                st.rerun()
                            else:
                                st.error("Failed to generate")
                
                # Show tags
                tags_str = ", ".join(voice.tags[:3])
                st.caption(f"🏷️ {tags_str}")
                
                st.markdown("---")


def get_current_voice_mapping() -> Dict[str, str]:
    """Get current voice mapping from session state or defaults"""
    if 'voice_mapping' not in st.session_state:
        # Try to load from file
        config_path = os.path.join(os.path.dirname(__file__), 'voice_mapping.json')
        st.session_state.voice_mapping = VoiceMapping(config_path)
    
    return st.session_state.voice_mapping.get_all_mappings()
