#!/usr/bin/env python3
"""
Add sample glosses to the JSON data.
"""

import json

def load_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, filepath):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_sample_glosses(data):
    """Add sample glosses to demonstrate the feature."""

    # Sample glosses for first few sentences
    glosses = [
        # Sentence 2: "Urbēs et Oppida Rōma est urbs."
        {
            'sentence_id': 2,
            'token_form': 'Urbēs',
            'gloss': 'Cities - Large settlements with many buildings and inhabitants.'
        },
        {
            'sentence_id': 2,
            'token_form': 'Oppida',
            'gloss': 'Towns - Smaller settlements, not as large as cities.'
        },
        # Sentence 5: "Ītalia nōn urbs, sed terra est."
        {
            'sentence_id': 5,
            'token_form': 'terra',
            'gloss': 'Land/country - A geographical region or nation.'
        },
        # Sentence 7: "Quid est terra continēns?"
        {
            'sentence_id': 7,
            'token_form': 'continēns',
            'gloss': 'Continent - A large continuous mass of land (from contineo, "to hold together").'
        },
        # Sentence 10: "Multī hominēs in urbe Rōmā sunt."
        {
            'sentence_id': 10,
            'token_form': 'Multī',
            'gloss': 'Many - Used here as an adjective modifying "people" (hominēs).'
        },
        {
            'sentence_id': 10,
            'token_form': 'hominēs',
            'gloss': 'People/humans - The nominative plural form of homo.'
        },
        # Sentence 26: "Estne Rōma oppidum?"
        {
            'sentence_id': 26,
            'token_form': 'oppidum',
            'gloss': 'Small town - Distinguished from urbs (city) by having fewer inhabitants.'
        },
        # Sentence 30: "Paucī hominēs in oppidō habitant."
        {
            'sentence_id': 30,
            'token_form': 'Paucī',
            'gloss': 'Few - The opposite of multī, indicating a small number.'
        },
        {
            'sentence_id': 30,
            'token_form': 'habitant',
            'gloss': 'Live/dwell - From habito, meaning to inhabit or reside in a place.'
        }
    ]

    # Add glosses to tokens
    for sentence in data:
        for token in sentence['tokens']:
            # Find matching gloss
            matching_gloss = None
            for g in glosses:
                if g['sentence_id'] == sentence['sentence_id'] and g['token_form'] == token['form']:
                    matching_gloss = g['gloss']
                    break

            # Add gloss field (empty if no gloss)
            token['gloss'] = matching_gloss if matching_gloss else ''

    return data

def main():
    input_file = "ch4_parsed_corrected.json"
    output_file = "ch4_parsed_with_glosses.json"

    print("Adding sample glosses...")
    data = load_json(input_file)
    data_with_glosses = add_sample_glosses(data)
    save_json(data_with_glosses, output_file)
    print(f"✓ Saved to {output_file}")

if __name__ == "__main__":
    main()
