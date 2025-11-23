#!/usr/bin/env python3
"""
Convert corrected JSON data to CSV format.
"""

import json
import csv

def load_json(filepath):
    """Load JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def convert_to_csv(json_data, csv_filepath):
    """Convert JSON data to CSV format."""
    rows = []

    for sentence in json_data:
        sentence_id = sentence['sentence_id']
        sentence_text = sentence['text']

        for token in sentence['tokens']:
            row = {
                'sentence_id': sentence_id,
                'sentence_text': sentence_text,
                'token_id': token['id'],
                'form': token['form'],
                'lemma': token['lemma'],
                'upos': token['upos'],
                'head': token['head'],
                'deprel': token['deprel'],
                'definition': token.get('definition', '')
            }

            # Add morphological features as separate columns
            morph = token.get('morph', {})
            row['case'] = morph.get('case', '')
            row['number'] = morph.get('number', '')
            row['gender'] = morph.get('gender', '')
            row['tense'] = morph.get('tense', '')
            row['mood'] = morph.get('mood', '')
            row['voice'] = morph.get('voice', '')
            row['person'] = morph.get('person', '')
            row['verbForm'] = morph.get('verbForm', '')

            rows.append(row)

    # Write CSV
    fieldnames = [
        'sentence_id', 'sentence_text', 'token_id', 'form', 'lemma', 'upos',
        'head', 'deprel', 'definition', 'case', 'number', 'gender', 'tense',
        'mood', 'voice', 'person', 'verbForm'
    ]

    with open(csv_filepath, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"✓ Saved {len(rows)} tokens to {csv_filepath}")

def main():
    input_file = "ch4_parsed_corrected.json"
    output_file = "ch4_parsed_corrected.csv"

    print("Converting corrected JSON to CSV...")
    data = load_json(input_file)
    print(f"Loaded {len(data)} sentences")

    convert_to_csv(data, output_file)
    print("Done!")

if __name__ == "__main__":
    main()
