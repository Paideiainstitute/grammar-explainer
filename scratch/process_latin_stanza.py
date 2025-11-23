#!/usr/bin/env python3
"""
Script to lemmatize and parse Latin text using Stanza.
Outputs JSON and CSV with lemma, UPOS, head, deprel, and morphological features.
"""

import json
import csv
import stanza
import sys

def read_text_file(filepath):
    """Read the Latin text file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def clean_text(text):
    """Clean and prepare text for processing."""
    # Remove the decorative character
    text = text.replace('❦', '')
    # Remove multiple newlines
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    return ' '.join(lines)

def process_with_stanza(text):
    """Process Latin text with Stanza."""
    print("Initializing Stanza Latin pipeline...")
    print("(This may download the Latin model on first run)")

    # Initialize Stanza with Latin model
    nlp = stanza.Pipeline('la', processors='tokenize,mwt,pos,lemma,depparse', verbose=False)

    print("Processing text...")
    doc = nlp(text)

    return doc

def convert_morph_features(feats_str):
    """Convert Stanza morphological features string to dictionary."""
    if not feats_str or feats_str == '_':
        return {}

    morph_dict = {}
    features = feats_str.split('|')

    for feat in features:
        if '=' in feat:
            key, value = feat.split('=', 1)
            key_lower = key.lower()
            value_lower = value.lower()

            # Map to consistent naming
            if key_lower == 'case':
                morph_dict['case'] = value_lower[:3]  # nom, acc, gen, dat, abl
            elif key_lower == 'number':
                morph_dict['number'] = 'sg' if value_lower == 'sing' else 'pl' if value_lower == 'plur' else value_lower
            elif key_lower == 'gender':
                morph_dict['gender'] = 'masc' if value_lower == 'masc' else 'fem' if value_lower == 'fem' else 'neut' if value_lower == 'neut' else value_lower
            elif key_lower == 'tense':
                morph_dict['tense'] = 'pres' if value_lower == 'pres' else 'perf' if value_lower in ['perf', 'past'] else 'imperf' if value_lower == 'imp' else value_lower.lower()
            elif key_lower == 'mood':
                morph_dict['mood'] = 'ind' if value_lower == 'ind' else 'subj' if value_lower == 'sub' else 'imp' if value_lower == 'imp' else value_lower.lower()
            elif key_lower == 'voice':
                morph_dict['voice'] = 'act' if value_lower == 'act' else 'pass' if value_lower == 'pass' else value_lower.lower()
            elif key_lower == 'person':
                morph_dict['person'] = value_lower[0]  # 1, 2, 3
            elif key_lower == 'verbform':
                morph_dict['verbForm'] = 'inf' if value_lower == 'inf' else value_lower.lower()

    return morph_dict

def stanza_to_json(doc):
    """Convert Stanza document to JSON format matching the grammar explainer structure."""
    results = []

    for sent_idx, sentence in enumerate(doc.sentences, 1):
        tokens_data = []

        for word in sentence.words:
            token = {
                'id': word.id,
                'form': word.text,
                'lemma': word.lemma if word.lemma else word.text,
                'upos': word.upos if word.upos else 'X',
                'head': word.head,
                'deprel': word.deprel if word.deprel else 'dep',
                'morph': convert_morph_features(word.feats)
            }
            tokens_data.append(token)

        sentence_obj = {
            'sentence_id': sent_idx,
            'text': sentence.text,
            'tokens': tokens_data
        }
        results.append(sentence_obj)

    return results

def save_json(data, filepath):
    """Save results as JSON."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"JSON saved to {filepath}")

def convert_to_csv(json_data, filepath):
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
                'deprel': token['deprel']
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
    fieldnames = ['sentence_id', 'sentence_text', 'token_id', 'form', 'lemma', 'upos',
                  'head', 'deprel', 'case', 'number', 'gender', 'tense', 'mood',
                  'voice', 'person', 'verbForm']

    with open(filepath, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"CSV saved to {filepath}")

def main():
    # File paths
    input_file = "ch4.txt"
    json_output = "ch4_parsed.json"
    csv_output = "ch4_parsed.csv"

    print("=" * 60)
    print("Latin Text Processor using Stanza")
    print("=" * 60)

    # Read text file
    print(f"\nReading {input_file}...")
    text = read_text_file(input_file)

    # Clean text
    print("Cleaning text...")
    text = clean_text(text)
    print(f"Text length: {len(text)} characters")

    # Process with Stanza
    doc = process_with_stanza(text)
    print(f"Found {len(doc.sentences)} sentences")

    # Convert to JSON format
    print("\nConverting to JSON format...")
    results = stanza_to_json(doc)

    # Save outputs
    print("\nSaving results...")
    save_json(results, json_output)
    convert_to_csv(results, csv_output)

    print("\n" + "=" * 60)
    print(f"Complete! Processed {len(results)} sentences.")
    print(f"Total tokens: {sum(len(s['tokens']) for s in results)}")
    print(f"JSON output: {json_output}")
    print(f"CSV output: {csv_output}")
    print("=" * 60)

if __name__ == "__main__":
    main()
