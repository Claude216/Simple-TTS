"""
Voice Configuration Module
Defines available Qwen3-TTS voices and role mappings
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import json
import os


@dataclass
class Voice:
    """Represents a Qwen3-TTS voice"""
    id: str
    name: str
    gender: str
    description: str
    category: str  # male, female, neutral
    tags: List[str]


# Available Qwen3-TTS Flash voices
# Based on Qwen3-TTS documentation and API
AVAILABLE_VOICES: Dict[str, Voice] = {
    # Female Voices
    "Cherry": Voice(
        id="Cherry",
        name="Cherry",
        gender="female",
        description="Sunny, positive, friendly, and natural young woman",
        category="female",
        tags=["friendly", "natural", "young"]
    ),
    "Serena": Voice(
        id="Serena",
        name="Serena",
        gender="female",
        description="Warm, gentle young female voice, professional narrator style",
        category="female",
        tags=["warm", "gentle", "professional", "narrator"]
    ),
    "Vivian": Voice(
        id="Vivian",
        name="Vivian",
        gender="female",
        description="Bright, slightly edgy young female voice",
        category="female",
        tags=["bright", "edgy", "young"]
    ),
    "Sohee": Voice(
        id="Sohee",
        name="Sohee",
        gender="female",
        description="Clear and articulate female voice",
        category="female",
        tags=["clear", "articulate"]
    ),
    "Jada": Voice(
        id="Jada",
        name="Jada",
        gender="female",
        description="Warm and expressive female voice",
        category="female",
        tags=["warm", "expressive"]
    ),
    
    # Male Voices
    "Ethan": Voice(
        id="Ethan",
        name="Ethan",
        gender="male",
        description="Standard male voice, clear and professional",
        category="male",
        tags=["standard", "professional", "clear"]
    ),
    "Dylan": Voice(
        id="Dylan",
        name="Dylan",
        gender="male",
        description="Young male voice, friendly and approachable",
        category="male",
        tags=["young", "friendly", "approachable"]
    ),
    "Ryan": Voice(
        id="Ryan",
        name="Ryan",
        gender="male",
        description="Professional male voice, authoritative tone",
        category="male",
        tags=["professional", "authoritative"]
    ),
    "Aiden": Voice(
        id="Aiden",
        name="Aiden",
        gender="male",
        description="Friendly male voice, conversational style",
        category="male",
        tags=["friendly", "conversational"]
    ),
    "Eric": Voice(
        id="Eric",
        name="Eric",
        gender="male",
        description="Calm and steady male voice",
        category="male",
        tags=["calm", "steady"]
    ),
    "Uncle_Fu": Voice(
        id="Uncle_Fu",
        name="Uncle Fu",
        gender="male",
        description="Seasoned male voice with a low, mellow timbre",
        category="male",
        tags=["mature", "low", "mellow"]
    ),
    
    # Additional Voices (for future expansion)
    "One_Anna": Voice(
        id="One_Anna",
        name="Anna",
        gender="female",
        description="Clear female voice, good for announcements",
        category="female",
        tags=["clear", "announcement"]
    ),
}


def get_voice_by_id(voice_id: str) -> Optional[Voice]:
    """Get voice by ID"""
    return AVAILABLE_VOICES.get(voice_id)


def get_voices_by_category(category: str) -> List[Voice]:
    """Get all voices in a category (male/female)"""
    return [v for v in AVAILABLE_VOICES.values() if v.category == category]


def get_all_voices() -> List[Voice]:
    """Get all available voices"""
    return list(AVAILABLE_VOICES.values())


class VoiceMapping:
    """Manages voice-to-role mappings"""
    
    DEFAULT_MAPPING = {
        "man": "Ethan",
        "woman": "Cherry",
        "narrator": "Serena"
    }
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path
        self.mapping = self.load_mapping()
    
    def load_mapping(self) -> Dict[str, str]:
        """Load voice mapping from file or use defaults"""
        if self.config_path and os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return self.DEFAULT_MAPPING.copy()
    
    def save_mapping(self):
        """Save voice mapping to file"""
        if self.config_path:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self.mapping, f, indent=2)
    
    def get_voice_for_role(self, role: str) -> str:
        """Get voice ID for a role (man/woman/narrator)"""
        return self.mapping.get(role, self.DEFAULT_MAPPING.get(role, "Serena"))
    
    def set_voice_for_role(self, role: str, voice_id: str):
        """Set voice for a role"""
        if role in self.DEFAULT_MAPPING and voice_id in AVAILABLE_VOICES:
            self.mapping[role] = voice_id
            self.save_mapping()
    
    def get_all_mappings(self) -> Dict[str, str]:
        """Get all role-to-voice mappings"""
        return self.mapping.copy()


# Sample text for voice preview
SAMPLE_TEXT = "Hi, how are you today? This is a sample of my voice."


def get_sample_text() -> str:
    """Get the sample text for voice preview"""
    return SAMPLE_TEXT
