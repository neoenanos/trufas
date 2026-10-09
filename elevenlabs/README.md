# ElevenLabs TTS Processing

This directory contains scripts and processed files for generating text-to-speech audio using ElevenLabs API.

## Structure

- `scripts/preprocess.py` - Main preprocessing script to clean markup and split text into chunks
- `scripts/generate_tts.py` - Generate TTS audio from chunks using ElevenLabs API
- `scripts/clean_trufas*.py`, `split_trufas.py` - Individual preprocessing utilities (merged into preprocess.py)
- `processed/trufas_clean.txt` - Clean text without markup artifacts
- `processed/trufas_split/` - Text chunks split for TTS processing (5000 chars each, with overlap)
- `processed/audio/` - Generated MP3 files (will be created when running generate_tts.py)

## Usage

### 1. Preprocess the text
```bash
cd /media/martincito/freedom/neoenanos/trufas/elevenlabs/scripts
python3 preprocess.py
```

### 2. Generate TTS audio
```bash
export ELEVENLABS_API_KEY='your_api_key_here'
python3 generate_tts.py
```

The script will generate MP3 files in `processed/audio/` with request stitching for smooth transitions between chunks.
