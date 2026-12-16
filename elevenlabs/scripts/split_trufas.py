#!/usr/bin/env python3
import re
import os

def smart_split(text, max_chars=10000, overlap=200):
    """
    Split text into chunks of ~max_chars, splitting at punctuation
    for natural breaks. Add overlap if chunk > max_chars and context needed.
    """
    if len(text) <= max_chars:
        return [text]
    
    chunks = []
    # Split by paragraphs first as natural boundaries
    paragraphs = re.split(r'\n\n+', text)
    
    current_chunk = ""
    for para in paragraphs:
        # If adding this paragraph would exceed max_chars
        if len(current_chunk) + len(para) + 2 > max_chars and current_chunk:
            chunks.append(current_chunk.strip())
            # Start new chunk with overlap from end of previous
            # Take last overlap chars from previous chunk as context
            if overlap > 0:
                current_chunk = current_chunk[-overlap:] + "\n\n" + para
            else:
                current_chunk = para
        else:
            if current_chunk:
                current_chunk += "\n\n" + para
            else:
                current_chunk = para
    
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    # If any chunk is still too long (long paragraph with no breaks), split further by sentences
    final_chunks = []
    for chunk in chunks:
        if len(chunk) <= max_chars + overlap:  # Allow a bit extra
            final_chunks.append(chunk)
        else:
            # Split by sentence boundaries
            # Try periods, exclamations, question marks followed by space or end
            sentences = re.split(r'(?<=[.!?])\s+', chunk)
            current = ""
            for sent in sentences:
                if len(current) + len(sent) + 1 > max_chars and current:
                    final_chunks.append(current.strip())
                    if overlap > 0:
                        # Get overlap from previous
                        current = current[-overlap:] + " " + sent
                    else:
                        current = sent
                else:
                    current = current + " " + sent if current else sent
            if current:
                final_chunks.append(current.strip())
    
    return final_chunks

if __name__ == '__main__':
    with open('/tmp/trufas_clean.txt') as f:
        text = f.read()
    chunks = smart_split(text, max_chars=5000, overlap=300)
    print(f'Total chunks: {len(chunks)}')
    for i, c in enumerate(chunks[:3], 1):
        print(f'\n=== Chunk {i} ({len(c)} chars) ===')
        print(c[:100] + '...' if len(c) > 100 else c)
PY
 2>&1 | tail -80