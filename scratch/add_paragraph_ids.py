#!/usr/bin/env python3
"""
Add paragraph IDs to the JSON by matching sentences to lines in ch4.txt.
Each non-empty line in ch4.txt is a paragraph.
"""

import json
import re

def load_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, filepath):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_text_paragraphs(filepath):
    """Load text file and return list of paragraphs (non-empty lines)."""
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    paragraphs = []
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if line and line != '❦':  # Skip empty lines and decorative symbols
            paragraphs.append({
                'line_number': i,
                'paragraph_id': len(paragraphs) + 1,
                'text': line
            })

    return paragraphs

def normalize_text(text):
    """Normalize text for comparison by removing extra spaces and punctuation."""
    # Remove punctuation and extra spaces
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip().lower()

def find_paragraph_for_sentence(sentence_text, paragraphs):
    """Find which paragraph contains this sentence."""
    sentence_normalized = normalize_text(sentence_text)

    for para in paragraphs:
        para_normalized = normalize_text(para['text'])
        if sentence_normalized in para_normalized:
            return para['paragraph_id']

    return None

def add_paragraph_ids(data, paragraphs):
    """Add paragraph_id to each sentence."""

    current_paragraph = 1

    for sentence in data:
        # Try to find which paragraph this sentence belongs to
        para_id = find_paragraph_for_sentence(sentence['text'], paragraphs)

        if para_id is not None:
            current_paragraph = para_id

        sentence['paragraph_id'] = current_paragraph

    return data

def main():
    text_file = "ch4.txt"
    json_file = "ch4_parsed_final.json"
    output_file = "ch4_parsed_final.json"

    print("Loading text file...")
    paragraphs = load_text_paragraphs(text_file)
    print(f"Found {len(paragraphs)} paragraphs")

    print("\nLoading JSON...")
    data = load_json(json_file)
    print(f"Found {len(data)} sentences")

    print("\nAdding paragraph IDs...")
    data = add_paragraph_ids(data, paragraphs)

    # Show first few assignments
    print("\nFirst 10 sentences:")
    for i, sent in enumerate(data[:10], 1):
        print(f"  {i}. [Para {sent['paragraph_id']}] {sent['text'][:60]}...")

    print(f"\nSaving to {output_file}...")
    save_json(data, output_file)

    print("✓ Done!")

if __name__ == "__main__":
    main()
