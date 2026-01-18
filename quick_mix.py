"""Direct mix script - Uses FFmpeg concat demuxer for reliable mixing."""

import sys
from pathlib import Path
import subprocess
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def quick_mix(
    background_audio: Path,
    voiceover_folder: Path,
    output_path: Path,
    subtitle_file: Path = None,
    bg_volume: float = 0.4
):
    """Mix voiceover files with background using pydub for reliability."""
    
    from pydub import AudioSegment
    
    # Find all voiceover segments
    voiceover_files = sorted(voiceover_folder.glob("segment_*.mp3"))
    
    if not voiceover_files:
        logger.error(f"No voiceover files found in {voiceover_folder}")
        return False
    
    logger.info(f"Found {len(voiceover_files)} voiceover segments")
    
    # Load background audio
    logger.info("Loading background audio...")
    background = AudioSegment.from_file(str(background_audio))
    total_duration_ms = len(background)
    logger.info(f"Background duration: {total_duration_ms/1000:.2f}s")
    
    # Create silent voiceover track
    voiceover_track = AudioSegment.silent(duration=total_duration_ms)
    
    # Load subtitle timing
    timings = []
    if subtitle_file and subtitle_file.exists():
        import pysubs2
        subs = pysubs2.load(str(subtitle_file))
        for line in subs:
            if line.text.strip():
                timings.append(line.start)  # Already in milliseconds
    
    logger.info(f"Loaded {len(timings)} subtitle timings")
    
    # Overlay each segment at correct position
    for idx, vf in enumerate(voiceover_files):
        if idx >= len(timings):
            logger.warning(f"No timing for segment {idx}, skipping rest")
            break
        
        try:
            segment = AudioSegment.from_file(str(vf))
            start_ms = int(timings[idx])
            
            # Overlay onto voiceover track
            voiceover_track = voiceover_track.overlay(segment, position=start_ms)
            
            if (idx + 1) % 100 == 0:
                logger.info(f"Processed {idx+1}/{min(len(voiceover_files), len(timings))} segments")
                
        except Exception as e:
            logger.warning(f"Failed to process segment {idx}: {e}")
            continue
    
    logger.info("Mixing voiceover with background...")
    
    # Reduce background volume and mix
    background_quiet = background - (10 * (1 - bg_volume))  # Reduce by ~8dB for 0.4 volume
    
    # Overlay voiceover on background
    final_mix = background_quiet.overlay(voiceover_track)
    
    # Export
    logger.info(f"Exporting to {output_path}...")
    final_mix.export(str(output_path), format="wav")
    
    logger.info(f"Mixed audio saved to {output_path}")
    return True


def merge_with_video(video_path: Path, audio_path: Path, output_path: Path):
    """Merge mixed audio with original video."""
    logger.info("Merging audio with video...")
    
    cmd = [
        "ffmpeg",
        "-i", str(video_path),
        "-i", str(audio_path),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-y", str(output_path)
    ]
    
    subprocess.run(cmd, check=True)
    logger.info(f"Final video saved to {output_path}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python quick_mix.py <background_audio> <voiceover_folder> <output_audio> [subtitle_file] [video_path] [final_output]")
        sys.exit(1)
    
    background = Path(sys.argv[1])
    voiceover_dir = Path(sys.argv[2])
    output_audio = Path(sys.argv[3])
    subtitle = Path(sys.argv[4]) if len(sys.argv) > 4 else None
    
    success = quick_mix(background, voiceover_dir, output_audio, subtitle)
    
    if success and len(sys.argv) > 5:
        video = Path(sys.argv[5])
        final_output = Path(sys.argv[6]) if len(sys.argv) > 6 else Path("output.mp4")
        merge_with_video(video, output_audio, final_output)
