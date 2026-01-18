"""Speech recognition using OpenAI Whisper API."""

import logging
from pathlib import Path
from typing import List, Dict, Optional
from openai import OpenAI

logger = logging.getLogger(__name__)


class SpeechRecognizer:
    """Transcribe speech to text using Whisper."""
    
    def __init__(self, api_key: str, api_base: Optional[str] = None):
        """Initialize speech recognizer.
        
        Args:
            api_key: OpenAI API key
            api_base: Optional custom API base URL
        """
        self.client = OpenAI(api_key=api_key, base_url=api_base)
    
    def transcribe(self, audio_path: Path, language: Optional[str] = None) -> List[Dict]:
        """Transcribe audio to text with timestamps.
        
        Args:
            audio_path: Path to audio file
            language: Optional source language code (e.g., 'en', 'ja', 'zh')
            
        Returns:
            List of transcription segments with start, end, and text
        """
        logger.info(f"Transcribing audio: {audio_path}")
        
        try:
            with open(audio_path, 'rb') as audio_file:
                # Use Whisper API with timestamp support
                kwargs = {
                    "model": "whisper-1",
                    "file": audio_file,
                    "response_format": "verbose_json",
                    "timestamp_granularities": ["segment"]
                }
                
                if language:
                    kwargs["language"] = language
                
                response = self.client.audio.transcriptions.create(**kwargs)
            
            # Parse response segments
            segments = []
            if hasattr(response, 'segments') and response.segments:
                for segment in response.segments:
                    segments.append({
                        'start': segment['start'],
                        'end': segment['end'],
                        'text': segment['text'].strip()
                    })
            else:
                # Fallback: single segment with full text
                logger.warning("No segments in response, using full text")
                segments.append({
                    'start': 0.0,
                    'end': 0.0,  # Duration unknown
                    'text': response.text
                })
            
            logger.info(f"Transcribed {len(segments)} segments")
            return segments
        
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise RuntimeError(f"Failed to transcribe audio: {e}")
