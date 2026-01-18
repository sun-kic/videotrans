"""Media processing utilities for video and audio extraction."""

import subprocess
import logging
from pathlib import Path
from typing import Tuple
import ffmpeg

logger = logging.getLogger(__name__)


class MediaProcessor:
    """Handle video/audio extraction and merging."""
    
    def __init__(self, temp_dir: Path):
        """Initialize media processor.
        
        Args:
            temp_dir: Directory for temporary files
        """
        self.temp_dir = temp_dir
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    def extract_audio(self, video_path: Path) -> Path:
        """Extract audio from video file.
        
        Args:
            video_path: Path to input video file
            
        Returns:
            Path to extracted audio file (WAV format)
        """
        audio_path = self.temp_dir / f"{video_path.stem}_audio.wav"
        
        logger.info(f"Extracting audio from {video_path}")
        
        try:
            (
                ffmpeg
                .input(str(video_path))
                .output(str(audio_path), acodec='pcm_s16le', ac=2, ar='44100')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            logger.info(f"Audio extracted to {audio_path}")
            return audio_path
        except ffmpeg.Error as e:
            logger.error(f"FFmpeg error: {e.stderr.decode()}")
            raise RuntimeError(f"Failed to extract audio: {e.stderr.decode()}")
    
    def separate_vocals(self, audio_path: Path) -> Tuple[Path, Path]:
        """Separate vocals from background music using Demucs.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Tuple of (vocals_path, background_path)
        """
        logger.info(f"Separating vocals from {audio_path}")
        
        output_dir = self.temp_dir / "demucs_output"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Run Demucs separation
        cmd = [
            "demucs",
            "--two-stems", "vocals",
            "-o", str(output_dir),
            str(audio_path)
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as e:
            logger.error(f"Demucs error: {e.stderr}")
            raise RuntimeError(f"Failed to separate vocals: {e.stderr}")
        
        # Demucs output structure: output_dir/htdemucs/filename/vocals.wav
        base_name = audio_path.stem
        vocals_path = output_dir / "htdemucs" / base_name / "vocals.wav"
        no_vocals_path = output_dir / "htdemucs" / base_name / "no_vocals.wav"
        
        if not vocals_path.exists():
            raise RuntimeError(f"Demucs output not found at {vocals_path}")
        
        logger.info(f"Vocals separated: {vocals_path}, {no_vocals_path}")
        return vocals_path, no_vocals_path
    
    def merge_audio_video(self, video_path: Path, audio_path: Path, output_path: Path) -> None:
        """Merge new audio with original video.
        
        Args:
            video_path: Path to original video
            audio_path: Path to new audio track
            output_path: Path for output video
        """
        logger.info(f"Merging audio into video: {output_path}")
        
        try:
            video = ffmpeg.input(str(video_path))
            audio = ffmpeg.input(str(audio_path))
            
            (
                ffmpeg
                .output(
                    video.video,
                    audio.audio,
                    str(output_path),
                    vcodec='copy',
                    acodec='aac',
                    audio_bitrate='192k'
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            logger.info(f"Video created successfully: {output_path}")
        except ffmpeg.Error as e:
            logger.error(f"FFmpeg merge error: {e.stderr.decode()}")
            raise RuntimeError(f"Failed to merge audio and video: {e.stderr.decode()}")
    
    def get_video_info(self, video_path: Path) -> dict:
        """Get video metadata.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video information
        """
        try:
            probe = ffmpeg.probe(str(video_path))
            video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            audio_info = next((s for s in probe['streams'] if s['codec_type'] == 'audio'), None)
            
            return {
                'duration': float(probe['format']['duration']),
                'video_codec': video_info['codec_name'],
                'audio_codec': audio_info['codec_name'] if audio_info else None,
                'width': video_info['width'],
                'height': video_info['height'],
            }
        except Exception as e:
            logger.error(f"Failed to get video info: {e}")
            raise RuntimeError(f"Failed to get video information: {e}")
