# VideoTrans - 视频翻译配音工具

将视频中的语音翻译成另一种语言并重新配音，同时保留原始背景音乐和音效。

**支持格式**: MP4/MKV/AVI/MOV → MP4

[English](README.md) | [日本語](README_ja.md) | **中文**

## 功能特点

- 🎯 **智能人声分离** - 使用 Demucs 分离人声和背景音
- 📝 **多种字幕来源** - 支持内置字幕、外部字幕文件和语音识别
- 🌍 **高质量翻译** - 使用 OpenAI GPT-5 API
- 🎤 **灵活 TTS** - 支持 Edge TTS(免费)、OpenAI TTS
- 📦 **批量处理** - 一次处理多个视频文件

## 安装

### 前置要求

- **Conda** (Anaconda 或 Miniconda)
- **FFmpeg** (建议版本 5.0+)

### 安装步骤

```bash
# 1. 安装 Miniconda (如果还没有)
# 下载: https://docs.conda.io/en/latest/miniconda.html

# 2. 进入项目目录
cd videotrans

# 3. 创建 Conda 环境
conda env create -f environment.yml

# 4. 激活环境
conda activate videotrans

# 5. 如果 PyTorch 有问题，重新安装
conda install pytorch torchaudio cpuonly -c pytorch

# 6. 配置 API Key
cp .env.example .env
# 编辑 .env 文件，设置 OPENAI_API_KEY=你的密钥
```

## 配置

编辑 `.env` 文件：

```env
# 必需：OpenAI API Key
OPENAI_API_KEY=your-openai-api-key-here

# 可选：默认设置
DEFAULT_SOURCE_LANG=en
DEFAULT_TARGET_LANG=ja
DEFAULT_TTS_ENGINE=edge
```

## 使用方法

> **重要**: 使用前请先激活 Conda 环境：
> ```bash
> conda activate videotrans
> ```

### 基本翻译

```bash
# 英语视频翻译成日语
python -m videotrans.main translate video.mp4 -t ja

# 指定输出路径
python -m videotrans.main translate video.mp4 -t ja -o output.mp4

# 使用外部字幕文件
python -m videotrans.main translate video.mp4 -t ja --subtitle video.srt

# 使用 OpenAI TTS (更高质量)
python -m videotrans.main translate video.mp4 -t ja --tts-engine openai
```

### 批量处理

```bash
python -m videotrans.main translate ./videos/ -t ja --output-dir ./output/
```

### 快速混音工具

如果已经有配音文件，可以直接进行混音：

```bash
python quick_mix.py <背景音频> <配音文件夹> <输出音频> [字幕文件] [视频文件] [最终输出]
```

## 工作流程

```
输入视频
  ↓
提取音频 → Demucs 分离人声与背景音
  ↓
检测/提取字幕:
  1. 内置字幕 (优先)
  2. 外部字幕文件
  3. 语音识别 (Whisper)
  ↓
翻译文本 (GPT-5)
  ↓
语音合成 (Edge TTS / OpenAI TTS)
  ↓
混合配音与背景音 (pydub)
  ↓
合成最终视频 (FFmpeg) → MP4 输出
```

## 语言代码

- `en` - 英语
- `ja` - 日语
- `zh` - 中文

## 项目结构

```
videotrans/
├── config.py              # 配置管理
├── media_processor.py     # FFmpeg + Demucs 处理
├── subtitle_extractor.py  # 字幕提取
├── speech_recognizer.py   # Whisper 语音识别
├── translator.py          # GPT-5 翻译
├── tts_engine.py          # TTS 引擎
├── audio_mixer.py         # 音频混合 (pydub)
└── main.py                # CLI 入口
```

## 故障排除

### PyTorch DLL 错误
```bash
pip uninstall -y torch torchaudio
conda install pytorch torchaudio cpuonly -c pytorch
```

### Edge TTS 网络错误
检查网络连接，或改用 OpenAI TTS：
```bash
python -m videotrans.main translate video.mp4 -t ja --tts-engine openai
```

## 许可证

MIT License
