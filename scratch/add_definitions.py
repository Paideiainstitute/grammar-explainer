#!/usr/bin/env python3
"""
Script to add English definitions to parsed Latin JSON data.
Uses OpenAI API to get definitions for each unique lemma.
"""

import os
import json
from openai import OpenAI
from collections import defaultdict

# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def load_json(filepath):
    """Load the parsed JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, filepath):
    """Save updated JSON file."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved to {filepath}")

def extract_unique_lemmas(data):
    """Extract all unique lemmas with their POS tags."""
    lemma_info = {}

    for sentence in data:
        for token in sentence['tokens']:
            lemma = token['lemma']
            upos = token['upos']

            # Skip punctuation
            if upos == 'PUNCT':
                continue

            # Store lemma with its POS
            if lemma not in lemma_info:
                lemma_info[lemma] = {
                    'upos': upos,
                    'examples': []
                }

            # Keep track of example forms
            if token['form'] not in lemma_info[lemma]['examples']:
                lemma_info[lemma]['examples'].append(token['form'])

    return lemma_info

def get_definitions_batch(lemmas_dict):
    """Get definitions for a batch of lemmas from OpenAI."""

    # Prepare the lemma list for the prompt
    lemma_list = []
    for lemma, info in lemmas_dict.items():
        examples = ', '.join(info['examples'][:3])  # Show up to 3 examples
        lemma_list.append(f"- {lemma} ({info['upos'].lower()}) [forms: {examples}]")

    lemma_text = '\n'.join(lemma_list)

    prompt = f"""You are a Latin language expert. Provide concise English definitions for these Latin lemmas.

For each lemma, give:
1. A brief, clear English definition (1-3 words when possible)
2. Consider the part of speech shown in parentheses

Lemmas:
{lemma_text}

Output as JSON in this exact format:
{{
  "lemma1": "definition",
  "lemma2": "definition",
  ...
}}

Keep definitions concise and accurate. For verbs, use infinitive form (e.g., "to be", "to read").
For nouns, just the English word (e.g., "girl", "book").
For very common words like "sum" (to be), "et" (and), be especially clear.

Output ONLY the JSON, no additional text."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a Latin language expert providing accurate, concise translations."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        result = response.choices[0].message.content
        return json.loads(result)

    except Exception as e:
        print(f"Error getting definitions: {e}")
        return {}

def process_in_batches(lemma_info, batch_size=50):
    """Process lemmas in batches to avoid token limits."""
    lemmas = list(lemma_info.items())
    definitions = {}

    total_batches = (len(lemmas) + batch_size - 1) // batch_size

    for i in range(0, len(lemmas), batch_size):
        batch = dict(lemmas[i:i + batch_size])
        batch_num = i // batch_size + 1

        print(f"Processing batch {batch_num}/{total_batches} ({len(batch)} lemmas)...")

        batch_definitions = get_definitions_batch(batch)
        definitions.update(batch_definitions)

    return definitions

def add_definitions_to_data(data, definitions):
    """Add definitions to each token in the data."""
    added_count = 0
    missing_count = 0

    for sentence in data:
        for token in sentence['tokens']:
            lemma = token['lemma']

            if lemma in definitions:
                token['definition'] = definitions[lemma]
                added_count += 1
            else:
                # For punctuation or if missing, add empty definition
                token['definition'] = ""
                if token['upos'] != 'PUNCT':
                    missing_count += 1

    print(f"Added {added_count} definitions")
    if missing_count > 0:
        print(f"Warning: {missing_count} lemmas missing definitions")

    return data

def save_definitions_dict(definitions, filepath):
    """Save the definitions dictionary for reference."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(definitions, f, ensure_ascii=False, indent=2, sort_keys=True)
    print(f"Saved definitions dictionary to {filepath}")

def main():
    input_file = "ch4_parsed.json"
    output_file = "ch4_parsed_with_definitions.json"
    definitions_file = "latin_definitions.json"

    print("=" * 60)
    print("Adding Definitions to Latin Grammar Data")
    print("=" * 60)

    # Load existing data
    print(f"\nLoading {input_file}...")
    data = load_json(input_file)
    print(f"Loaded {len(data)} sentences")

    # Extract unique lemmas
    print("\nExtracting unique lemmas...")
    lemma_info = extract_unique_lemmas(data)
    print(f"Found {len(lemma_info)} unique lemmas")

    # Get definitions from OpenAI
    print("\nGetting definitions from OpenAI API...")
    definitions = process_in_batches(lemma_info, batch_size=50)
    print(f"Received {len(definitions)} definitions")

    # Save definitions dictionary
    save_definitions_dict(definitions, definitions_file)

    # Add definitions to data
    print("\nAdding definitions to token data...")
    data_with_definitions = add_definitions_to_data(data, definitions)

    # Save updated JSON
    print("\nSaving updated data...")
    save_json(data_with_definitions, output_file)

    print("\n" + "=" * 60)
    print("Complete!")
    print(f"Output file: {output_file}")
    print(f"Definitions dictionary: {definitions_file}")
    print("=" * 60)

if __name__ == "__main__":
    main()
