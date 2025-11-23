#!/usr/bin/env python3
"""
Merge audio timestamps into the main JSON data.
"""

import json

def load_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, filepath):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def normalize_word(word):
    """Normalize word for matching (remove punctuation, lowercase)."""
    import re
    return re.sub(r'[^\w]', '', word).lower()

def merge_timestamps(main_data, alignment_data):
    """Merge timestamps from alignment into main JSON."""

    aligned_words = alignment_data['alignment']['aligned_words']

    print(f"Merging {len(aligned_words)} timestamped words...")

    # Create a queue of aligned words
    timestamp_queue = list(aligned_words)
    queue_index = 0
    matched_count = 0

    # Iterate through sentences and tokens
    for sentence in main_data:
        for token in sentence['tokens']:
            # Skip punctuation
            if token['upos'] == 'PUNCT':
                token['audio_start'] = None
                token['audio_end'] = None
                continue

            # Try to match with next word in timestamp queue
            if queue_index < len(timestamp_queue):
                aligned = timestamp_queue[queue_index]

                # Normalize both for comparison
                token_normalized = normalize_word(token['form'])
                aligned_normalized = normalize_word(aligned['latin_word'])

                # Check if they match
                if token_normalized == aligned_normalized:
                    token['audio_start'] = aligned['start']
                    token['audio_end'] = aligned['end']
                    queue_index += 1
                    matched_count += 1
                else:
                    # No match - leave empty for now
                    token['audio_start'] = None
                    token['audio_end'] = None
            else:
                # Ran out of timestamps
                token['audio_start'] = None
                token['audio_end'] = None

    print(f"✓ Matched {matched_count} words with timestamps")
    print(f"  Remaining unmatched: {len(main_data) - matched_count} tokens")

    return main_data

def main():
    main_json = "ch4_parsed_final.json"
    alignment_json = "latin_audio_alignment_corrected.json"
    output_json = "ch4_parsed_final_updated.json"

    print("Loading data...")
    main_data = load_json(main_json)
    alignment_data = load_json(alignment_json)

    print(f"Main JSON: {len(main_data)} sentences")
    print(f"Alignment: {len(alignment_data['alignment']['aligned_words'])} timestamped words")

    merged = merge_timestamps(main_data, alignment_data)

    print(f"\nSaving to {output_json}...")
    save_json(merged, output_json)

    print("✓ Done!")

if __name__ == "__main__":
    main()
