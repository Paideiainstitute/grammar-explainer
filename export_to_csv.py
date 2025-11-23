#!/usr/bin/env python3
"""
Export ch4_parsed_final.json to CSV format.
"""
import json
import csv

def export_to_csv(json_file, csv_file):
    # Load JSON data
    with open(json_file, 'r', encoding='utf-8') as f:
        sentences = json.load(f)

    # Open CSV for writing with UTF-8 BOM for Excel compatibility
    with open(csv_file, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)

        # Write header
        writer.writerow([
            'sentence_id',
            'paragraph_id',
            'sentence_text',
            'token_id',
            'form',
            'lemma',
            'upos',
            'head',
            'deprel',
            'case',
            'gender',
            'number',
            'person',
            'tense',
            'mood',
            'voice',
            'verbForm',
            'definition',
            'gloss',
            'audio_start',
            'audio_end'
        ])

        # Write data
        for sentence in sentences:
            sentence_id = sentence.get('sentence_id', '')
            paragraph_id = sentence.get('paragraph_id', '')
            sentence_text = sentence.get('text', '')

            for token in sentence.get('tokens', []):
                morph = token.get('morph', {})

                writer.writerow([
                    sentence_id,
                    paragraph_id,
                    sentence_text,
                    token.get('id', ''),
                    token.get('form', ''),
                    token.get('lemma', ''),
                    token.get('upos', ''),
                    token.get('head', ''),
                    token.get('deprel', ''),
                    morph.get('case', ''),
                    morph.get('gender', ''),
                    morph.get('number', ''),
                    morph.get('person', ''),
                    morph.get('tense', ''),
                    morph.get('mood', ''),
                    morph.get('voice', ''),
                    morph.get('verbForm', ''),
                    token.get('definition', ''),
                    token.get('gloss', ''),
                    token.get('audio_start', ''),
                    token.get('audio_end', '')
                ])

    print(f"✓ Exported {sum(len(s['tokens']) for s in sentences)} tokens to {csv_file}")

if __name__ == "__main__":
    export_to_csv('ch4_parsed_final.json', 'ch4_parsed_final.csv')
