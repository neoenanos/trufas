#!/usr/bin/env python3
import re
import sys

def clean_markdown(text):
    # Store original text - we must not change words
    result = text
    
    # Remove LaTeX commands and page styling at beginning
    result = re.sub(r'^\\thispagestyle\{[^}]+\}\s*\n?', '', result, flags=re.MULTILINE)
    result = re.sub(r'^\\pagebreak\s*\n?', '', result, flags=re.MULTILINE)
    result = re.sub(r'^\\newpage\s*\n?', '', result, flags=re.MULTILINE)
    
    # Remove image references
    result = re.sub(r'!\[\]\([^)]+\)\s*\n?', '', result)
    
    # Remove Pandoc div opening and closing markers
    # ::: indent-4, ::: center, ::: align-right, ::: {.indent .right-indent}, ::: indent, ::: verse, etc.
    result = re.sub(r'^:::.*?\n', '', result, flags=re.MULTILINE)
    result = re.sub(r'^:::\s*\n', '', result, flags=re.MULTILINE)
    
    # Remove blockquote markers but keep the text content
    # Handle > > (nested) and > 
    result = re.sub(r'^> >\s*', '', result, flags=re.MULTILINE)
    result = re.sub(r'^>\s*', '', result, flags=re.MULTILINE)
    
    # Remove LaTeX line breaks and formatting
    result = re.sub(r'\\$', '', result, flags=re.MULTILINE)  # Trailing backslash line breaks
    result = re.sub(r'\\\\', ' ', result)  # Double backslash
    result = re.sub(r'\\newline', ' ', result)
    result = re.sub(r'\\dotfill', '', result)
    result = re.sub(r'\\makebox\[[^\]]+\]\{[^}]+\}', '', result)
    result = re.sub(r'\\hspace\{[^}]+\}', '', result)
    result = re.sub(r'\\begin\{[^}]+\}', '', result)
    result = re.sub(r'\\end\{[^}]+\}', '', result)
    result = re.sub(r'\\upshape', '', result)
    result = re.sub(r'\\itshape', '', result)
    
    # Remove LaTeX brackets that are just formatting
    result = re.sub(r'\\\[', '', result)
    result = re.sub(r'\\\]', '', result)
    
    # Remove emphasis markers but keep text
    # _text_ becomes text
    result = re.sub(r'_(.+?)_', r'\1', result)
    result = re.sub(r'\*(.+?)\*', r'\1', result)  # Also asterisks if used
    
    # Remove footnote references like [^1]
    result = re.sub(r'\[\^\d+\]', '', result)
    
    # Remove footnote definitions
    result = re.sub(r'^\[\^\d+\]:.*$', '', result, flags=re.MULTILINE)
    
    # Clean up multiple blank lines
    result = re.sub(r'\n\s*\n\s*\n+', '\n\n', result)
    
    # Clean up leading/trailing whitespace
    result = result.strip()
    
    return result

if __name__ == '__main__':
    with open('chapters/trufas.md', 'r', encoding='utf-8') as f:
        content = f.read()
    cleaned = clean_markdown(content)
    print(cleaned)
