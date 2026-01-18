"""Configuration management for VideoTrans."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration."""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    
    # Language settings
    DEFAULT_SOURCE_LANG = os.getenv("DEFAULT_SOURCE_LANG", "en")
    DEFAULT_TARGET_LANG = os.getenv("DEFAULT_TARGET_LANG", "ja")
    
    # TTS settings
    DEFAULT_TTS_ENGINE = os.getenv("DEFAULT_TTS_ENGINE", "edge")
    
    # Edge TTS voice mapping
    EDGE_TTS_VOICES = {
        "ja": os.getenv("EDGE_TTS_VOICE_JA", "ja-JP-NanamiNeural"),
        "zh": os.getenv("EDGE_TTS_VOICE_ZH", "zh-CN-XiaoxiaoNeural"),
        "en": os.getenv("EDGE_TTS_VOICE_EN", "en-US-AriaNeural"),
    }
    
    # OpenAI TTS voice mapping
    OPENAI_TTS_VOICES = {
        "ja": os.getenv("OPENAI_TTS_VOICE", "shimmer"),
        "zh": os.getenv("OPENAI_TTS_VOICE", "nova"),
        "en": os.getenv("OPENAI_TTS_VOICE", "alloy"),
    }
    
    # Directories
    OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "./output"))
    TEMP_DIR = Path(os.getenv("TEMP_DIR", "./temp"))
    
    # Supported video formats
    SUPPORTED_VIDEO_FORMATS = {".mp4", ".mkv", ".avi", ".mov"}
    SUPPORTED_SUBTITLE_FORMATS = {".srt", ".ass", ".vtt"}
    
    @classmethod
    def validate(cls):
        """Validate configuration."""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required. Please set it in .env file.")
        
        # Create directories if they don't exist
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.TEMP_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_tts_voice(cls, engine: str, lang: str) -> str:
        """Get TTS voice for given engine and language."""
        if engine == "edge":
            return cls.EDGE_TTS_VOICES.get(lang, cls.EDGE_TTS_VOICES["en"])
        elif engine == "openai":
            return cls.OPENAI_TTS_VOICES.get(lang, cls.OPENAI_TTS_VOICES["en"])
        else:
            # Local TTS - return generic identifier
            return f"local-{lang}"
