"""Text-to-Speech engine implementations."""

import logging
import asyncio
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
import edge_tts
from openai import OpenAI

logger = logging.getLogger(__name__)


class TTSEngine(ABC):
    """Abstract base class for TTS engines."""
    
    @abstractmethod
    async def synthesize(self, text: str, lang: str, output_path: Path) -> None:
        """Synthesize speech from text.
        
        Args:
            text: Text to synthesize
            lang: Language code
            output_path: Path for output audio file
        """
        pass


class EdgeTTSEngine(TTSEngine):
    """Edge TTS implementation (free, requires internet)."""
    
    def __init__(self, voice_mapping: dict):
        """Initialize Edge TTS engine.
        
        Args:
            voice_mapping: Dictionary mapping language codes to voice names
        """
        self.voice_mapping = voice_mapping
    
    async def synthesize(self, text: str, lang: str, output_path: Path) -> None:
        """Synthesize speech using Edge TTS."""
        voice = self.voice_mapping.get(lang, self.voice_mapping.get('en'))
        logger.info(f"Synthesizing with Edge TTS: {voice}")
        
        try:
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(str(output_path))
            logger.info(f"Speech synthesized to {output_path}")
        except Exception as e:
            logger.error(f"Edge TTS failed: {e}")
            raise RuntimeError(f"Failed to synthesize speech: {e}")


class OpenAITTSEngine(TTSEngine):
    """OpenAI TTS implementation (paid, high quality)."""
    
    def __init__(self, api_key: str, voice_mapping: dict, api_base: Optional[str] = None):
        """Initialize OpenAI TTS engine.
        
        Args:
            api_key: OpenAI API key
            voice_mapping: Dictionary mapping language codes to voice names
            api_base: Optional custom API base URL
        """
        self.client = OpenAI(api_key=api_key, base_url=api_base)
        self.voice_mapping = voice_mapping
    
    async def synthesize(self, text: str, lang: str, output_path: Path) -> None:
        """Synthesize speech using OpenAI TTS."""
        voice = self.voice_mapping.get(lang, self.voice_mapping.get('en', 'alloy'))
        logger.info(f"Synthesizing with OpenAI TTS: {voice}")
        
        try:
            # Run synchronous API call in executor
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.audio.speech.create(
                    model="tts-1",
                    voice=voice,
                    input=text
                )
            )
            
            # Save to file
            response.stream_to_file(str(output_path))
            logger.info(f"Speech synthesized to {output_path}")
        except Exception as e:
            logger.error(f"OpenAI TTS failed: {e}")
            raise RuntimeError(f"Failed to synthesize speech: {e}")


class LocalTTSEngine(TTSEngine):
    """Placeholder for local TTS implementation."""
    
    def __init__(self, config: dict):
        """Initialize local TTS engine.
        
        Args:
            config: Configuration dictionary for local TTS
        """
        self.config = config
        logger.warning("Local TTS engine is not fully implemented")
    
    async def synthesize(self, text: str, lang: str, output_path: Path) -> None:
        """Synthesize speech using local TTS."""
        raise NotImplementedError(
            "Local TTS engine is not implemented. "
            "Please use 'edge' or 'openai' engine instead."
        )


class TTSFactory:
    """Factory for creating TTS engines."""
    
    @staticmethod
    def create_engine(
        engine_type: str,
        config_obj,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None
    ) -> TTSEngine:
        """Create a TTS engine.
        
        Args:
            engine_type: Type of engine ('edge', 'openai', 'local')
            config_obj: Configuration object
            api_key: Optional API key for OpenAI
            api_base: Optional API base URL
            
        Returns:
            TTSEngine instance
        """
        if engine_type == "edge":
            return EdgeTTSEngine(config_obj.EDGE_TTS_VOICES)
        
        elif engine_type == "openai":
            if not api_key:
                raise ValueError("OpenAI API key required for OpenAI TTS")
            return OpenAITTSEngine(api_key, config_obj.OPENAI_TTS_VOICES, api_base)
        
        elif engine_type == "local":
            return LocalTTSEngine({})
        
        else:
            raise ValueError(f"Unknown TTS engine type: {engine_type}")
