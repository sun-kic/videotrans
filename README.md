# VideoTrans - Video Translation Dubbing Tool

Translate video voiceovers to another language while preserving original background music and sound effects.

**Supported formats**: MP4/MKV/AVI/MOV → MP4

[中文](README_zh.md) | [日本語](README_ja.md) | **English**

## Features

- 🎯 **Smart Vocal Separation** - Demucs-based vocal isolation
- 📝 **Multiple Subtitle Sources** - Embedded subtitles, external files, or speech recognition
- 🌍 **High-Quality Translation** - OpenAI GPT-5 API
- 🎤 **Flexible TTS** - Edge TTS (free) / OpenAI TTS
- 📦 **Batch Processing** - Process multiple videos at once

## Installation

### Prerequisites

- **Conda** (Anaconda or Miniconda)
- **FFmpeg** (version 5.0+ recommended)

### Setup

```bash
# 1. Install Miniconda (if not installed)
# Download: https://docs.conda.io/en/latest/miniconda.html

# 2. Navigate to project directory
cd videotrans

# 3. Create conda environment
conda env create -f environment.yml

# 4. Activate environment
conda activate videotrans

# 5. Fix PyTorch if needed
conda install pytorch torchaudio cpuonly -c pytorch

# 6. Configure API key
cp .env.example .env
# Edit .env and set OPENAI_API_KEY=your-api-key
```

## Configuration

Edit `.env` file:

```env
# Required: OpenAI API Key
OPENAI_API_KEY=your-openai-api-key-here

# Optional settings
DEFAULT_SOURCE_LANG=en
DEFAULT_TARGET_LANG=ja
DEFAULT_TTS_ENGINE=edge
```

## Usage

> **Important**: Activate conda environment first:
> ```bash
> conda activate videotrans
> ```

### Basic Translation

```bash
# Translate English video to Japanese
python -m videotrans.main translate video.mp4 -t ja

# Specify output path
python -m videotrans.main translate video.mp4 -t ja -o output.mp4

# Use external subtitle file
python -m videotrans.main translate video.mp4 -t ja --subtitle video.srt

# Use OpenAI TTS (higher quality)
python -m videotrans.main translate video.mp4 -t ja --tts-engine openai
```

### Batch Processing

```bash
python -m videotrans.main translate ./videos/ -t ja --output-dir ./output/
```

### Quick Mix Tool

If you already have voiceover files:

```bash
python quick_mix.py <background_audio> <voiceover_folder> <output_audio> [subtitle] [video] [final_output]
```

## Workflow

```
Input Video
  ↓
Extract Audio → Demucs (Separate vocals & background)
  ↓
Detect/Extract Subtitles:
  1. Embedded subtitles (priority)
  2. External subtitle files
  3. Speech recognition (Whisper)
  ↓
Translate (GPT-5)
  ↓
Text-to-Speech (Edge TTS / OpenAI TTS)
  ↓
Mix voiceover with background (pydub)
  ↓
Merge with video (FFmpeg) → Output MP4
```

## Language Codes

- `en` - English
- `ja` - Japanese
- `zh` - Chinese

## Project Structure

```
videotrans/
├── config.py              # Configuration
├── media_processor.py     # FFmpeg + Demucs
├── subtitle_extractor.py  # Subtitle extraction
├── speech_recognizer.py   # Whisper API
├── translator.py          # GPT-5 translation
├── tts_engine.py          # TTS engines
├── audio_mixer.py         # Audio mixing (pydub)
└── main.py                # CLI entry point
```

## Troubleshooting

### PyTorch DLL Error
```bash
pip uninstall -y torch torchaudio
conda install pytorch torchaudio cpuonly -c pytorch
```

### Edge TTS Network Error
Check internet connection or use OpenAI TTS:
```bash
python -m videotrans.main translate video.mp4 -t ja --tts-engine openai
```

## License

MIT License
