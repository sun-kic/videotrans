"""Subtitle extraction and parsing utilities."""

import subprocess
import logging
from pathlib import Path
from typing import Optional, List, Dict
import pysubs2
import json

logger = logging.getLogger(__name__)


class SubtitleExtractor:
    """Extract and parse subtitles from videos."""
    
    def __init__(self, temp_dir: Path):
        """Initialize subtitle extractor.
        
        Args:
            temp_dir: Directory for temporary files
        """
        self.temp_dir = temp_dir
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    def detect_embedded_subtitles(self, video_path: Path) -> List[Dict]:
        """Detect embedded subtitle streams in video.
        
        Args:
            video_path: Path to video file
            
        Returns:
            List of subtitle stream info dictionaries
        """
        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_streams",
            "-select_streams", "s",
            str(video_path)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            streams = data.get('streams', [])
            
            logger.info(f"Found {len(streams)} subtitle streams in {video_path}")
            return streams
        except subprocess.CalledProcessError as e:
            logger.warning(f"Failed to detect subtitles: {e}")
            return []
    
    def extract_embedded_subtitle(self, video_path: Path, stream_index: int = 0) -> Optional[Path]:
        """Extract embedded subtitle from video.
        
        Args:
            video_path: Path to video file
            stream_index: Index of subtitle stream to extract
            
        Returns:
            Path to extracted subtitle file (SRT) or None
        """
        subtitle_path = self.temp_dir / f"{video_path.stem}_subtitle.srt"
        
        cmd = [
            "ffmpeg",
            "-i", str(video_path),
            "-map", f"0:s:{stream_index}",
            "-f", "srt",
            "-y",
            str(subtitle_path)
        ]
        
        try:
            subprocess.run(cmd, capture_output=True, check=True)
            logger.info(f"Extracted subtitle to {subtitle_path}")
            return subtitle_path
        except subprocess.CalledProcessError as e:
            logger.warning(f"Failed to extract subtitle: {e.stderr.decode()}")
            return None
    
    def find_external_subtitle(self, video_path: Path) -> Optional[Path]:
        """Find external subtitle file with same name as video.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Path to subtitle file or None
        """
        base_name = video_path.stem
        parent_dir = video_path.parent
        
        # Check for common subtitle extensions
        for ext in ['.srt', '.ass', '.vtt']:
            subtitle_path = parent_dir / f"{base_name}{ext}"
            if subtitle_path.exists():
                logger.info(f"Found external subtitle: {subtitle_path}")
                return subtitle_path
        
        logger.info(f"No external subtitle found for {video_path}")
        return None
    
    def parse_subtitle(self, subtitle_path: Path) -> List[Dict]:
        """Parse subtitle file and extract text with timestamps.
        
        Args:
            subtitle_path: Path to subtitle file
            
        Returns:
            List of subtitle entries with start, end, and text
        """
        try:
            subs = pysubs2.load(str(subtitle_path))
            
            entries = []
            for line in subs:
                entries.append({
                    'start': line.start / 1000.0,  # Convert ms to seconds
                    'end': line.end / 1000.0,
                    'text': line.text.replace('\\N', ' ')  # Replace newlines
                })
            
            logger.info(f"Parsed {len(entries)} subtitle entries from {subtitle_path}")
            return entries
        except Exception as e:
            logger.error(f"Failed to parse subtitle: {e}")
            raise RuntimeError(f"Failed to parse subtitle file: {e}")
    
    def get_subtitles(self, video_path: Path, external_subtitle: Optional[Path] = None) -> Optional[List[Dict]]:
        """Get subtitles from video (priority: external > embedded).
        
        Args:
            video_path: Path to video file
            external_subtitle: Optional path to external subtitle file
            
        Returns:
            List of subtitle entries or None if no subtitles found
        """
        subtitle_path = None
        
        # Priority 1: External subtitle (if provided)
        if external_subtitle and external_subtitle.exists():
            logger.info("Using provided external subtitle")
            subtitle_path = external_subtitle
        
        # Priority 2: Find external subtitle file
        if not subtitle_path:
            subtitle_path = self.find_external_subtitle(video_path)
        
        # Priority 3: Extract embedded subtitle
        if not subtitle_path:
            streams = self.detect_embedded_subtitles(video_path)
            if streams:
                subtitle_path = self.extract_embedded_subtitle(video_path)
        
        if subtitle_path:
            return self.parse_subtitle(subtitle_path)
        
        logger.info("No subtitles found")
        return None
