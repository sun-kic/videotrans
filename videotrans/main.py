"""VideoTrans - Main CLI application."""

import sys
import logging
import asyncio
from pathlib import Path
from typing import Optional
import click
from tqdm import tqdm

from .config import Config
from .media_processor import MediaProcessor
from .subtitle_extractor import SubtitleExtractor
from .speech_recognizer import SpeechRecognizer
from .translator import Translator
from .tts_engine import TTSFactory
from .audio_mixer import AudioMixer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def process_video(
    video_path: Path,
    output_path: Path,
    source_lang: str,
    target_lang: str,
    tts_engine_type: str,
    external_subtitle: Optional[Path] = None
):
    """Process a single video file.
    
    Args:
        video_path: Input video path
        output_path: Output video path
        source_lang: Source language code
        target_lang: Target language code
        tts_engine_type: TTS engine to use
        external_subtitle: Optional external subtitle file
    """
    logger.info(f"Processing video: {video_path}")
    
    # Validate configuration
    Config.validate()
    
    # Initialize components
    media_processor = MediaProcessor(Config.TEMP_DIR)
    subtitle_extractor = SubtitleExtractor(Config.TEMP_DIR)
    speech_recognizer = SpeechRecognizer(Config.OPENAI_API_KEY, Config.OPENAI_API_BASE)
    translator = Translator(Config.OPENAI_API_KEY, Config.OPENAI_API_BASE)
    audio_mixer = AudioMixer(Config.TEMP_DIR)
    
    # Create TTS engine
    tts_engine = TTSFactory.create_engine(
        tts_engine_type,
        Config,
        Config.OPENAI_API_KEY,
        Config.OPENAI_API_BASE
    )
    
    try:
        # Step 1: Extract audio from video
        logger.info("Step 1/6: Extracting audio from video")
        audio_path = media_processor.extract_audio(video_path)
        video_info = media_processor.get_video_info(video_path)
        
        # Step 2: Separate vocals from background
        logger.info("Step 2/6: Separating vocals from background")
        vocals_path, background_path = media_processor.separate_vocals(audio_path)
        
        # Step 3: Get text (subtitles or speech recognition)
        logger.info("Step 3/6: Getting text from video")
        segments = subtitle_extractor.get_subtitles(video_path, external_subtitle)
        
        if not segments:
            logger.info("No subtitles found, using speech recognition")
            segments = speech_recognizer.transcribe(vocals_path, source_lang)
        
        if not segments:
            raise RuntimeError("Failed to extract text from video")
        
        logger.info(f"Found {len(segments)} segments")
        
        # Step 4: Translate text
        logger.info("Step 4/6: Translating text")
        translated_segments = translator.translate_segments(segments, source_lang, target_lang)
        
        # Step 5: Generate new voiceover
        logger.info("Step 5/6: Generating voiceover")
        segment_audio_pairs = await audio_mixer.generate_voiceover_segments(
            translated_segments,
            tts_engine,
            target_lang
        )
        
        # Mix voiceover with background
        logger.info("Mixing voiceover with background audio")
        mixed_audio = Config.TEMP_DIR / "mixed_audio.wav"
        audio_mixer.mix_voiceover_with_background(
            segment_audio_pairs,
            background_path,
            mixed_audio,
            video_info['duration']
        )
        
        # Step 6: Merge audio with video
        logger.info("Step 6/6: Merging audio with video")
        media_processor.merge_audio_video(video_path, mixed_audio, output_path)
        
        logger.info(f"✓ Video processing complete: {output_path}")
        
    except Exception as e:
        logger.error(f"Failed to process video: {e}")
        raise


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """VideoTrans - Video Translation Dubbing Tool
    
    Translate video voiceovers while preserving background music and effects.
    """
    pass


@cli.command()
@click.argument('input_path', type=click.Path(exists=True, path_type=Path))
@click.option('--output', '-o', type=click.Path(path_type=Path), help='Output file or directory')
@click.option('--output-dir', type=click.Path(path_type=Path), help='Output directory (for batch processing)')
@click.option('--source-lang', '-s', default=None, help='Source language (en/ja/zh)')
@click.option('--target-lang', '-t', required=True, help='Target language (en/ja/zh)')
@click.option('--tts-engine', type=click.Choice(['edge', 'openai', 'local']), default='edge', help='TTS engine to use')
@click.option('--subtitle', type=click.Path(exists=True, path_type=Path), help='External subtitle file')
def translate(
    input_path: Path,
    output: Optional[Path],
    output_dir: Optional[Path],
    source_lang: Optional[str],
    target_lang: str,
    tts_engine: str,
    subtitle: Optional[Path]
):
    """Translate video(s) to another language.
    
    INPUT_PATH can be a video file or directory of videos.
    """
    # Use default source language if not specified
    if not source_lang:
        source_lang = Config.DEFAULT_SOURCE_LANG
    
    # Check if input is a file or directory
    if input_path.is_file():
        # Single file processing
        if not output:
            output = Config.OUTPUT_DIR / f"{input_path.stem}_{target_lang}{input_path.suffix}"
        
        # Ensure output has .mp4 extension
        output = output.with_suffix('.mp4')
        
        # Process the video
        asyncio.run(process_video(
            input_path,
            output,
            source_lang,
            target_lang,
            tts_engine,
            subtitle
        ))
    
    elif input_path.is_dir():
        # Batch processing
        if not output_dir:
            output_dir = Config.OUTPUT_DIR
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Find all video files
        video_files = []
        for ext in Config.SUPPORTED_VIDEO_FORMATS:
            video_files.extend(input_path.glob(f"*{ext}"))
        
        if not video_files:
            click.echo(f"No video files found in {input_path}", err=True)
            sys.exit(1)
        
        click.echo(f"Found {len(video_files)} video(s) to process")
        
        # Process each video
        with tqdm(total=len(video_files), desc="Processing videos") as pbar:
            for video_file in video_files:
                output_file = output_dir / f"{video_file.stem}_{target_lang}.mp4"
                
                try:
                    asyncio.run(process_video(
                        video_file,
                        output_file,
                        source_lang,
                        target_lang,
                        tts_engine,
                        None  # No external subtitle for batch processing
                    ))
                    pbar.update(1)
                except Exception as e:
                    logger.error(f"Failed to process {video_file}: {e}")
                    continue
        
        click.echo(f"✓ Batch processing complete. Output: {output_dir}")
    
    else:
        click.echo(f"Invalid input path: {input_path}", err=True)
        sys.exit(1)


def main():
    """Entry point for CLI."""
    cli()


if __name__ == '__main__':
    main()
