#!/usr/bin/env python3
"""
Fix the title sentence by merging sentence 1 and the first part of sentence 2.
"""

import json

def load_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, filepath):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def fix_title_sentence(data):
    """
    Merge sentence 1 ('Capitulum Quārtum:') with the first 3 tokens of sentence 2
    ('Urbēs et Oppida') to form the complete title.
    """

    sent1 = data[0]
    sent2 = data[1]

    # First 3 tokens of sent2 are: "Urbēs et Oppida"
    title_tokens_from_sent2 = sent2['tokens'][:3]
    remaining_tokens = sent2['tokens'][3:]

    # Add these tokens to sentence 1
    for token in title_tokens_from_sent2:
        # Renumber token IDs to continue from sent1
        token['id'] = len(sent1['tokens']) + 1
        sent1['tokens'].append(token)

    # Update sentence 1 text
    sent1['text'] = "Capitulum Quārtum: Urbēs et Oppida"

    # Create new sentence 2 from remaining tokens
    new_sent2 = {
        'sentence_id': 2,
        'text': ' '.join([t['form'] for t in remaining_tokens]),
        'tokens': remaining_tokens
    }

    # Renumber tokens in new sent2 starting from 1
    for i, token in enumerate(new_sent2['tokens']):
        old_id = token['id']
        new_id = i + 1
        token['id'] = new_id

        # Update head references
        if token['head'] > 0:
            # Head was pointing to token 4, 5, 6... now should point to 1, 2, 3...
            token['head'] = token['head'] - 3

    # Replace sentences
    data[0] = sent1
    data[1] = new_sent2

    return data

def main():
    input_file = "ch4_parsed_final.json"
    output_file = "ch4_parsed_final.json"

    print("Loading JSON...")
    data = load_json(input_file)

    print(f"Before fix:")
    print(f"  Sentence 1: {data[0]['text']}")
    print(f"  Sentence 2: {data[1]['text']}")

    data = fix_title_sentence(data)

    print(f"\nAfter fix:")
    print(f"  Sentence 1: {data[0]['text']}")
    print(f"  Sentence 2: {data[1]['text']}")

    print(f"\nSaving to {output_file}...")
    save_json(data, output_file)

    print("✓ Done!")

if __name__ == "__main__":
    main()
