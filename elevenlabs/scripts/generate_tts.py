#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Try to import elevenlabs
try:
    from elevenlabs.client import ElevenLabs
except ImportError:
    print("Error: elevenlabs package not installed. Install with: pip install elevenlabs python-dotenv")
    sys.exit(1)

VOICE_ID = "mBrSC05W3bF5MPTogCbG"
MODEL_ID = "eleven_multilingual_v2"
AUDIO_DIR = Path("/media/martincito/freedom/neoenanos/trufas/elevenlabs/processed/audio/2")
CHUNKS_DIR = Path("/media/martincito/freedom/neoenanos/trufas/elevenlabs/processed/trufas_split")
ENV_PATH = Path("/media/martincito/freedom/neoenanos/trufas/elevenlabs/.env.local")

def main():
    # Load environment variables
    load_dotenv(dotenv_path=ENV_PATH)
    
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        print("Error: ELEVENLABS_API_KEY environment variable not set")
        print(f"Create {ENV_PATH} with ELEVENLABS_API_KEY='your_key_here'")
        sys.exit(1)
    
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    
    client = ElevenLabs(api_key=api_key)
    
    # Get all chunks in order
    chunk_files = sorted(CHUNKS_DIR.glob("chunk_*.txt"))
    
    print(f"Found {len(chunk_files)} chunks to process")
    
    for i, chunk_file in enumerate(chunk_files):
        chunk_num = chunk_file.stem  # e.g., chunk_001
        output_file = AUDIO_DIR / f"{chunk_num}.mp3"
        
        if output_file.exists():
            print(f"Skipping {chunk_num} (already exists)")
            continue
        
        print(f"Processing {chunk_num} ({i+1}/{len(chunk_files)})...")
        
        try:
            with open(chunk_file, 'r', encoding='utf-8') as f:
                text = f.read()
            
            # Skip empty chunks
            if not text.strip():
                print(f"  Skipping empty chunk {chunk_num}")
                continue
            
            # Use request stitching for better continuity between chunks
            previous_text = None
            next_text = None
            if i > 0:
                prev_file = chunk_files[i-1]
                with open(prev_file, 'r', encoding='utf-8') as pf:
                    prev_text = pf.read()
                previous_text = prev_text[-200:] if len(prev_text) > 200 else prev_text
            
            if i < len(chunk_files) - 1:
                next_file = chunk_files[i+1]
                with open(next_file, 'r', encoding='utf-8') as nf:
                    next_text = nf.read()
                next_text = next_text[:200] if len(next_text) > 200 else next_text
            
            response = client.text_to_speech.convert(
                voice_id=VOICE_ID,
                text=text,
                model_id=MODEL_ID,
                output_format="mp3_44100_128",
                voice_settings={
                    "similarity_boost": 0.8,
                    "stability": 0.8,
                },
                language_code="es",
                previous_text=previous_text,
                next_text=next_text,
            )
            
            with open(output_file, 'wb') as f:
                f.write(b"".join(response))
            
            print(f"  ✓ Saved to {output_file}")
        except Exception as e:
            print(f"  ✗ Error processing {chunk_num}: {e}")
            continue

if __name__ == '__main__':
    main()