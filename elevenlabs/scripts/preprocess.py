#!/usr/bin/env python3
import re
import sys
from pathlib import Path

def clean_plain(text):
    """Clean text after pandoc conversion to plain text."""
    # Remove footnotes at the end like [1] budismo.
    text = re.sub(r'\n\[\d+\].*$', '', text, flags=re.DOTALL)
    # Remove empty brackets
    text = re.sub(r'\[\]', '', text)
    # Remove asterisk separator lines (U+2217, U+002A)
    text = re.sub(r'(?m)^[ \t]*[*\u2217]+[ \t]*$\n?', '', text)
    # Clean up extra blank lines
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    return text.strip()

def smart_split(text, max_chars=10000, overlap=0):
    """
    Split text into chunks of ~max_chars, splitting at punctuation
    for natural breaks.

    overlap must stay 0: generate_tts.py stitches chunks via
    previous_text/next_text, and any shared text would be spoken twice.
    """
    chunks = []
    i = 0
    chunk_num = 0
    while i < len(text):
        chunk_num += 1
        end = i + max_chars
        if end >= len(text):
            chunk = text[i:]
            chunks.append((chunk_num, chunk))
            break
        # Look backwards for punctuation (.!?)
        found = False
        for j in range(end, max(i + max_chars - 1000, i), -1):
            if text[j] in '.!?':
                k = j + 1
                if k < len(text) and (text[k] in ' \n'):
                    chunk = text[i:k + 1].strip()
                    chunks.append((chunk_num, chunk))
                    i = k + 1 - overlap
                    if i < 0:
                        i = 0
                    found = True
                    break
        if not found:
            chunk = text[i:end].strip()
            chunks.append((chunk_num, chunk))
            i = end - overlap
    return chunks

def main():
    # Try to read from pandoc plain output if exists, otherwise from chapters
    base_dir = Path(__file__).resolve().parent.parent.parent
    plain_path = base_dir / "processed" / "trufas_plain.txt"  # might be temp
    chapters_path = base_dir / "chapters" / "trufas.md"
    
    # For this script, read from the clean file we already created or regenerate
    clean_output = base_dir / "elevenlabs" / "processed" / "trufas_clean.txt"
    chunks_dir = base_dir / "elevenlabs" / "processed" / "trufas_split"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    
    # If clean file doesn't exist, create it from temp or from source via pandoc
    if not clean_output.exists():
        # Try to use the temp clean file we made
        temp_clean = Path("/tmp/trufas_clean.txt")
        if temp_clean.exists():
            text = temp_clean.read_text(encoding='utf-8')
        else:
            print("Clean file not found. Run pandoc conversion first.", file=sys.stderr)
            sys.exit(1)
    else:
        text = clean_output.read_text(encoding='utf-8')
    
    # If text needs cleaning (in case), clean it
    text = clean_plain(text)
    clean_output.write_text(text, encoding='utf-8')
    
    # Split into chunks
    chunks = smart_split(text, max_chars=10000, overlap=0)
    # Drop stale chunks from a previous split so they don't get synthesized
    for stale in chunks_dir.glob("chunk_*.txt"):
        stale.unlink()
    for num, chunk in chunks:
        chunk_file = chunks_dir / f"chunk_{num:03d}.txt"
        chunk_file.write_text(chunk, encoding='utf-8')
    
    print(f"Processed: {len(chunks)} chunks written to {chunks_dir}")

if __name__ == '__main__':
    main()
