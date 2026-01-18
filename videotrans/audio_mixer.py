"""Audio mixing utilities using pydub."""

import logging
from pathlib import Path
from typing import List, Dict, Tuple
from pydub import AudioSegment

logger = logging.getLogger(__name__)


class AudioMixer:
    """Mix new voiceover with background audio using pydub."""
    
    def __init__(self, temp_dir: Path):
        """Initialize audio mixer.
        
        Args:
            temp_dir: Directory for temporary files
        """
        self.temp_dir = temp_dir
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    async def generate_voiceover_segments(
        self,
        segments: List[Dict],
        tts_engine,
        lang: str
    ) -> List[Tuple[Dict, Path]]:
        """Generate TTS audio for each segment.
        
        Args:
            segments: List of segments with 'text', 'start', 'end'
            tts_engine: TTS engine instance
            lang: Language code
            
        Returns:
            List of tuples (segment, audio_path)
        """
        logger.info(f"Generating voiceover for {len(segments)} segments")
        
        results = []
        
        for i, segment in enumerate(segments):
            if not segment['text'].strip():
                continue
            
            output_path = self.temp_dir / f"segment_{i:04d}.mp3"
            try:
                await tts_engine.synthesize(segment['text'], lang, output_path)
                results.append((segment, output_path))
            except Exception as e:
                logger.warning(f"Failed to synthesize segment {i}: {e}")
                continue
        
        logger.info(f"Generated {len(results)} voiceover segments")
        return results
    
    def mix_voiceover_with_background(
        self,
        segment_audio_pairs: List[Tuple[Dict, Path]],
        background_audio: Path,
        output_path: Path,
        total_duration: float
    ) -> None:
        """Mix voiceover segments with background audio using pydub.
        
        Args:
            segment_audio_pairs: List of (segment, audio_path) tuples
            background_audio: Path to background audio (no vocals)
            output_path: Output mixed audio file
            total_duration: Total duration of original audio
        """
        logger.info(f"Mixing {len(segment_audio_pairs)} voiceover segments with background")
        
        # Load background audio
        background = AudioSegment.from_file(str(background_audio))
        total_duration_ms = len(background)
        
        if not segment_audio_pairs:
            logger.warning("No voiceover segments, exporting background only")
            background.export(str(output_path), format="wav")
            return
        
        # Create silent voiceover track
        voiceover_track = AudioSegment.silent(duration=total_duration_ms)
        
        # Overlay each segment at correct position
        for idx, (segment, audio_path) in enumerate(segment_audio_pairs):
            try:
                seg_audio = AudioSegment.from_file(str(audio_path))
                start_ms = int(segment['start'] * 1000)  # Convert seconds to ms
                
                # Overlay onto voiceover track
                voiceover_track = voiceover_track.overlay(seg_audio, position=start_ms)
                
                if (idx + 1) % 100 == 0:
                    logger.info(f"Processed {idx+1}/{len(segment_audio_pairs)} segments")
                    
            except Exception as e:
                logger.warning(f"Failed to overlay segment {idx}: {e}")
                continue
        
        # Reduce background volume (about -8dB)
        background_quiet = background - 8
        
        # Mix voiceover with background
        final_mix = background_quiet.overlay(voiceover_track)
        
        # Export
        final_mix.export(str(output_path), format="wav")
        logger.info(f"Mixed audio saved to {output_path}")
