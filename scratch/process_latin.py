#!/usr/bin/env python3
"""
Script to lemmatize and parse Latin text using ChatGPT API.
Outputs JSON and CSV with lemma, UPOS, head, deprel, and morphological features.
"""

import os
import json
import csv
import re
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def read_text_file(filepath):
    """Read the Latin text file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def split_into_sentences(text):
    """Split text into sentences, preserving line structure for dialogue."""
    lines = text.strip().split('\n')
    sentences = []

    for line in lines:
        line = line.strip()
        if not line or line == '❦':
            continue

        # Split by sentence-ending punctuation
        parts = re.split(r'([.!?])\s+', line)

        current_sentence = ""
        for i, part in enumerate(parts):
            if part in '.!?':
                current_sentence += part
                if current_sentence.strip():
                    sentences.append(current_sentence.strip())
                current_sentence = ""
            else:
                current_sentence += part

        # Add any remaining text
        if current_sentence.strip():
            sentences.append(current_sentence.strip())

    return sentences

def parse_sentence_with_gpt(sentence, sentence_num):
    """Send sentence to ChatGPT for parsing."""

    prompt = f"""You are a Latin language expert. Parse this Latin sentence and provide detailed grammatical analysis for each word.

Sentence: "{sentence}"

For each word/token in the sentence, provide:
1. id: sequential number starting from 1
2. form: the word as it appears (including punctuation)
3. lemma: dictionary form
4. upos: Universal POS tag (NOUN, VERB, ADJ, ADV, PRON, DET, ADP, CONJ, SCONJ, PART, NUM, INTJ, PUNCT, X)
5. head: id of the syntactic parent (0 for root)
6. deprel: dependency relation (root, nsubj, obj, obl, advmod, amod, det, case, mark, cc, conj, cop, nmod, acl, advcl, csubj, xcomp, iobj, vocative, discourse, etc.)
7. morph: morphological features as a dictionary with relevant keys:
   - For nouns/adjectives: case, number, gender
   - For verbs: tense, mood, voice, person, number, verbForm
   - For other parts of speech: relevant features

Output ONLY valid JSON in this exact format:
{{
  "sentence_id": {sentence_num},
  "text": "{sentence}",
  "tokens": [
    {{
      "id": 1,
      "form": "word",
      "lemma": "lemma",
      "upos": "NOUN",
      "head": 2,
      "deprel": "nsubj",
      "morph": {{"case": "nom", "number": "sg", "gender": "fem"}}
    }}
  ]
}}

Important:
- Use Universal Dependencies conventions
- Be accurate with case, number, gender, tense, mood, voice
- The root verb should have head=0 and deprel="root"
- Include ALL words including punctuation
- Output ONLY the JSON, no additional text"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a Latin language expert who provides accurate grammatical analysis in JSON format."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)

    except Exception as e:
        print(f"Error processing sentence {sentence_num}: {e}")
        return None

def process_all_sentences(sentences):
    """Process all sentences and return combined results."""
    all_results = []

    for i, sentence in enumerate(sentences, 1):
        print(f"Processing sentence {i}/{len(sentences)}: {sentence[:50]}...")

        result = parse_sentence_with_gpt(sentence, i)
        if result:
            all_results.append(result)

    return all_results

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

    # Read and process text
    print("Reading text file...")
    text = read_text_file(input_file)

    print("Splitting into sentences...")
    sentences = split_into_sentences(text)
    print(f"Found {len(sentences)} sentences")

    # Process with GPT
    print("\nProcessing sentences with ChatGPT API...")
    results = process_all_sentences(sentences)

    # Save outputs
    print("\nSaving results...")
    save_json(results, json_output)
    convert_to_csv(results, csv_output)

    print(f"\nComplete! Processed {len(results)} sentences.")
    print(f"JSON output: {json_output}")
    print(f"CSV output: {csv_output}")

if __name__ == "__main__":
    main()
