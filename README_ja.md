# VideoTrans - 動画翻訳吹き替えツール

動画の音声を別の言語に翻訳し、元のBGMと効果音を保持したまま吹き替えを行います。

**対応形式**: MP4/MKV/AVI/MOV → MP4

[English](README.md) | [中文](README_zh.md) | **日本語**

## 特徴

- 🎯 **スマートボーカル分離** - Demucsによるボーカル分離
- 📝 **複数の字幕ソース** - 埋込字幕、外部字幕ファイル、音声認識対応
- 🌍 **高品質翻訳** - OpenAI GPT-5 API
- 🎤 **柔軟なTTS** - Edge TTS（無料）/ OpenAI TTS
- 📦 **バッチ処理** - 複数動画の一括処理

## インストール

### 前提条件

- **Conda** (Anaconda または Miniconda)
- **FFmpeg** (バージョン5.0以上推奨)

### セットアップ

```bash
# 1. Minicondaをインストール（未インストールの場合）
# ダウンロード: https://docs.conda.io/en/latest/miniconda.html

# 2. プロジェクトディレクトリに移動
cd videotrans

# 3. Conda環境を作成
conda env create -f environment.yml

# 4. 環境をアクティベート
conda activate videotrans

# 5. PyTorchに問題がある場合は再インストール
conda install pytorch torchaudio cpuonly -c pytorch

# 6. APIキーを設定
cp .env.example .env
# .envを編集してOPENAI_API_KEY=あなたのキーを設定
```

## 設定

`.env` ファイルを編集:

```env
# 必須: OpenAI APIキー
OPENAI_API_KEY=your-openai-api-key-here

# オプション設定
DEFAULT_SOURCE_LANG=en
DEFAULT_TARGET_LANG=ja
DEFAULT_TTS_ENGINE=edge
```

## 使用方法

> **重要**: 使用前にConda環境をアクティベートしてください:
> ```bash
> conda activate videotrans
> ```

### 基本的な翻訳

```bash
# 英語動画を日本語に翻訳
python -m videotrans.main translate video.mp4 -t ja

# 出力パスを指定
python -m videotrans.main translate video.mp4 -t ja -o output.mp4

# 外部字幕ファイルを使用
python -m videotrans.main translate video.mp4 -t ja --subtitle video.srt

# OpenAI TTS を使用（高品質）
python -m videotrans.main translate video.mp4 -t ja --tts-engine openai
```

### バッチ処理

```bash
python -m videotrans.main translate ./videos/ -t ja --output-dir ./output/
```

### クイックミックスツール

既に吹き替え音声がある場合:

```bash
python quick_mix.py <背景音声> <吹き替えフォルダ> <出力音声> [字幕] [動画] [最終出力]
```

## ワークフロー

```
入力動画
  ↓
音声抽出 → Demucs（ボーカルと背景音を分離）
  ↓
字幕検出/抽出:
  1. 埋込字幕（優先）
  2. 外部字幕ファイル
  3. 音声認識（Whisper）
  ↓
翻訳（GPT-5）
  ↓
音声合成（Edge TTS / OpenAI TTS）
  ↓
吹き替えと背景音をミックス（pydub）
  ↓
動画と合成（FFmpeg）→ MP4出力
```

## 言語コード

- `en` - 英語
- `ja` - 日本語
- `zh` - 中国語

## プロジェクト構造

```
videotrans/
├── config.py              # 設定管理
├── media_processor.py     # FFmpeg + Demucs処理
├── subtitle_extractor.py  # 字幕抽出
├── speech_recognizer.py   # Whisper音声認識
├── translator.py          # GPT-5翻訳
├── tts_engine.py          # TTSエンジン
├── audio_mixer.py         # 音声ミキシング（pydub）
└── main.py                # CLIエントリーポイント
```

## トラブルシューティング

### PyTorch DLLエラー
```bash
pip uninstall -y torch torchaudio
conda install pytorch torchaudio cpuonly -c pytorch
```

### Edge TTS ネットワークエラー
ネットワーク接続を確認するか、OpenAI TTSを使用:
```bash
python -m videotrans.main translate video.mp4 -t ja --tts-engine openai
```

## ライセンス

MIT License
