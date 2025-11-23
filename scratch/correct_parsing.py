#!/usr/bin/env python3
"""
Script to review and correct Stanza's Latin parsing using GPT-4.
Fixes common errors in POS tags, morphology, and dependency relations.
"""

import os
import json
import time
from datetime import datetime
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def log(message):
    """Print message with timestamp."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")
    import sys
    sys.stdout.flush()  # Force output to display immediately

def load_json(filepath):
    """Load the parsed JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, filepath):
    """Save corrected JSON file."""
    log(f"Saving to {filepath}...")
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    log(f"✓ Saved {len(data)} sentences to {filepath}")

def correct_sentence_with_gpt(sentence_data, sentence_num, total_sentences):
    """Send a sentence to GPT-4 for parsing correction."""

    sentence_text = sentence_data['text']
    tokens = sentence_data['tokens']

    # Show progress
    log(f"📝 [{sentence_num}/{total_sentences}] Processing: {sentence_text[:70]}...")

    # Format tokens for the prompt
    token_list = []
    for tok in tokens:
        morph_str = ", ".join([f"{k}: {v}" for k, v in tok.get('morph', {}).items()])
        token_list.append(
            f"  {tok['id']}. {tok['form']} | lemma: {tok['lemma']}, upos: {tok['upos']}, "
            f"head: {tok['head']}, deprel: {tok['deprel']}, morph: [{morph_str}]"
        )

    tokens_text = "\n".join(token_list)

    prompt = f"""You are a Latin language expert. Review and correct this automatically parsed Latin sentence.

SENTENCE: "{sentence_text}"

CURRENT PARSING:
{tokens_text}

INSTRUCTIONS:
1. Check each token for errors in:
   - UPOS (part of speech): Common errors include ADJ tagged as NOUN, proper handling of multus/multi as adjective
   - Morphology (case, number, gender, tense, mood, voice, person): Ensure plurality matches (e.g., "multi" is plural, not singular)
   - Head and deprel (dependency relations): Adjectives should use "amod" not "nsubj", ensure proper tree structure
   - Lemma: Correct dictionary form

2. Common patterns to fix:
   - "multus/multi/multae/multa" should be ADJ with deprel "amod" (adjectival modifier), not NOUN with "nsubj"
   - "paucus/pauci" should be ADJ with deprel "amod"
   - Adjective-noun agreement must match in case, number, gender
   - Verbs like "sum/est/sunt" are typically copulas (cop) unless they're the main verb
   - Proper nouns (place names, person names) should be PROPN

3. Return the CORRECTED parsing in the EXACT same JSON structure:

{{
  "sentence_id": {sentence_data['sentence_id']},
  "text": "{sentence_text}",
  "tokens": [
    {{
      "id": 1,
      "form": "word",
      "lemma": "lemma",
      "upos": "UPOS",
      "head": 0,
      "deprel": "relation",
      "morph": {{"key": "value"}},
      "definition": "definition"
    }}
  ]
}}

IMPORTANT:
- Keep ALL fields including "definition"
- Output ONLY valid JSON, no explanations or additional text
- Maintain the same token IDs and forms
- Only fix errors, don't change correct parsing"""

    try:
        log(f"   → Sending to GPT-4...")
        start_time = time.time()

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a Latin language expert who corrects grammatical parsing errors. You output only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        elapsed = time.time() - start_time
        log(f"   ✓ Received response in {elapsed:.1f}s")

        result = response.choices[0].message.content
        corrected = json.loads(result)
        log(f"   ✓ Parsed and corrected {len(corrected.get('tokens', []))} tokens")
        return corrected

    except Exception as e:
        log(f"   ✗ ERROR: {e}")
        log(f"   → Keeping original parsing")
        return sentence_data  # Return original if error

def main():
    input_file = "ch4_parsed_with_definitions.json"
    output_file = "ch4_parsed_corrected.json"
    checkpoint_file = "ch4_parsed_checkpoint.json"

    print("\n" + "=" * 70)
    print("         CORRECTING LATIN PARSING WITH GPT-4")
    print("=" * 70 + "\n")

    # Load data
    log(f"Loading {input_file}...")
    data = load_json(input_file)
    log(f"✓ Loaded {len(data)} sentences")

    # Correct each sentence
    log(f"\nStarting correction process...")
    log(f"This will process {len(data)} sentences (estimated time: ~{len(data) * 2 // 60} minutes)\n")

    corrected_data = []
    start_time = time.time()

    for i, sentence in enumerate(data, 1):
        corrected_sentence = correct_sentence_with_gpt(sentence, i, len(data))
        corrected_data.append(corrected_sentence)

        # Save checkpoint every 10 sentences
        if i % 10 == 0:
            log(f"\n💾 Checkpoint: Saving progress ({i}/{len(data)} completed)...")
            save_json(corrected_data, checkpoint_file)

            # Calculate time estimate
            elapsed = time.time() - start_time
            avg_time = elapsed / i
            remaining = (len(data) - i) * avg_time
            log(f"⏱️  Estimated time remaining: {int(remaining // 60)}m {int(remaining % 60)}s\n")

    # Save final corrected data
    log(f"\n" + "=" * 70)
    save_json(corrected_data, output_file)

    total_time = time.time() - start_time
    log(f"\n✅ COMPLETE!")
    log(f"   Processed: {len(corrected_data)} sentences")
    log(f"   Total time: {int(total_time // 60)}m {int(total_time % 60)}s")
    log(f"   Output file: {output_file}")
    log(f"\n" + "=" * 70 + "\n")

if __name__ == "__main__":
    main()
