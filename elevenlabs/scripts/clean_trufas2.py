#!/usr/bin/env python3
import re

def clean_plain(text):
    # Remove footnotes at the end like [1] budismo.
    text = re.sub(r'\n\[\d+\].*$', '', text, flags=re.DOTALL)
    # Remove empty brackets
    text = re.sub(r'\[\]', '', text)
    # Clean up extra blank lines
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    return text.strip()

with open('/tmp/trufas_plain.txt') as f:
    c = f.read()
c = clean_plain(c)
with open('/tmp/trufas_clean.txt', 'w') as f:
    f.write(c)
print(len(c))
print(c[:50])
print('---')
print(c[-50:])
PY
 2>&1 | tail -40