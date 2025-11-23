#!/usr/bin/env python3
"""
Import CSV back into JSON, preserving the grammar_example field.
"""
import json
import csv

def import_from_csv(csv_file, json_file, output_file):
    # Load existing JSON structure
    with open(json_file, 'r', encoding='utf-8') as f:
        sentences = json.load(f)

    # Read CSV data (with BOM handling)
    csv_data = {}
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Skip empty rows
            if not row['sentence_id'] or not row['token_id']:
                continue

            sentence_id = int(row['sentence_id'])
            token_id = int(row['token_id'])

            if sentence_id not in csv_data:
                csv_data[sentence_id] = {}

            csv_data[sentence_id][token_id] = row

    # Update JSON with grammar_example from CSV
    for sentence in sentences:
        sentence_id = sentence['sentence_id']
        if sentence_id in csv_data:
            for token in sentence['tokens']:
                token_id = token['id']
                if token_id in csv_data[sentence_id]:
                    csv_row = csv_data[sentence_id][token_id]
                    # Add grammar_example field
                    grammar_example = csv_row.get('grammar_example', '').strip()
                    token['grammar_example'] = grammar_example if grammar_example else ''

    # Save updated JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(sentences, f, ensure_ascii=False, indent=2)

    # Count grammar examples
    example_count = sum(1 for s in sentences for t in s['tokens'] if t.get('grammar_example'))
    print(f"✓ Imported {example_count} grammar examples")
    print(f"✓ Saved to {output_file}")

if __name__ == "__main__":
    import_from_csv('ch4_parsed_final.csv', 'ch4_parsed_final.json', 'ch4_parsed_final.json')
