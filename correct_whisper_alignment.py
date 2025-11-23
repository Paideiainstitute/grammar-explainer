#!/usr/bin/env python3
"""
Script to correct WhisperX alignment using GPT-4.
Fixes mishearings and adds proper macrons to Latin words.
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
    sys.stdout.flush()

def load_json(filepath):
    """Load JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def read_latin_text(filepath):
    """Read the actual Latin text."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def correct_alignment_with_gpt(whisper_words, latin_text):
    """Use GPT-4 to correct Whisper mishearings and add macrons."""

    log("Preparing data for GPT-4 correction...")
    log(f"Whisper transcribed {len(whisper_words)} words")
    log(f"Latin text length: {len(latin_text)} characters")

    prompt = f"""You are a Latin language expert. Correct Whisper's Latin transcription and add proper macrons.

WHISPER TRANSCRIBED (with timestamps):
{json.dumps(whisper_words, indent=2)}

ACTUAL LATIN TEXT (canonical):
{latin_text}

TASK:
1. Align Whisper's transcribed words with the actual Latin text
2. Correct any mishearings (e.g., "Molti" → "Multī", "Egipto" → "Aegyptō")
3. Add proper macrons to all Latin words (ā, ē, ī, ō, ū, ȳ)
4. Keep the timestamps from Whisper (adjust proportionally if splitting/merging words)
5. Handle cases where:
   - Whisper merged two words → split them and distribute timestamp
   - Whisper split one word → merge timestamps
   - Whisper missed a word → interpolate timestamp from surrounding words

OUTPUT FORMAT (JSON):
{{
  "aligned_words": [
    {{
      "latin_word": "actual Latin word with macrons",
      "start": 0.0,
      "end": 0.5,
      "whisper_heard": "what whisper transcribed"
    }},
    ...
  ]
}}

IMPORTANT:
- Use ONLY words from the actual Latin text
- Add macrons to ALL long vowels
- Keep timestamps accurate (split/merge as needed)
- Maintain word order from canonical text
- Output ONLY valid JSON, no explanations"""

    log("Sending to GPT-4 for correction and macron addition...")
    start_time = time.time()

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a Latin expert who corrects transcriptions and adds macrons. Output only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        elapsed = time.time() - start_time
        log(f"✓ GPT-4 correction complete in {elapsed:.1f}s")

        result = json.loads(response.choices[0].message.content)
        return result

    except Exception as e:
        log(f"✗ Error during correction: {e}")
        return None

def save_corrected_alignment(alignment_data, metadata, output_file):
    """Save the corrected aligned data to JSON."""

    output = {
        "metadata": {
            **metadata,
            "corrected": True,
            "macrons_added": True,
            "aligned_words_count": len(alignment_data.get('aligned_words', []))
        },
        "alignment": alignment_data
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    log(f"✓ Saved corrected alignment to {output_file}")

def main():
    whisper_output_file = "latin_audio_alignment_whisperx.json"
    latin_text_file = "ch4.txt"
    output_file = "latin_audio_alignment_corrected.json"

    print("\n" + "=" * 70)
    print("    CORRECTING WHISPER ALIGNMENT WITH GPT-4 + MACRONS")
    print("=" * 70 + "\n")

    # Step 1: Load Whisper output
    log("STEP 1: Loading WhisperX output...")
    whisper_data = load_json(whisper_output_file)
    whisper_words = whisper_data['alignment']['aligned_words']
    log(f"✓ Loaded {len(whisper_words)} words from WhisperX")

    # Step 2: Read Latin text
    log("\nSTEP 2: Reading canonical Latin text...")
    latin_text = read_latin_text(latin_text_file)
    log(f"✓ Read {len(latin_text)} characters from {latin_text_file}")

    # Step 3: Correct with GPT-4
    log("\nSTEP 3: Correcting with GPT-4 and adding macrons...")
    log("(This may take a minute...)")
    corrected_alignment = correct_alignment_with_gpt(whisper_words, latin_text)

    if corrected_alignment:
        # Save final corrected alignment
        log("\nSTEP 4: Saving corrected alignment...")
        save_corrected_alignment(
            corrected_alignment,
            whisper_data['metadata'],
            output_file
        )

        aligned_count = len(corrected_alignment.get('aligned_words', []))
        log(f"\n✅ SUCCESS!")
        log(f"   Corrected and aligned {aligned_count} words")
        log(f"   Added macrons to all Latin words")
        log(f"   Output file: {output_file}")
    else:
        log("\n✗ Correction failed")

    print("\n" + "=" * 70 + "\n")

if __name__ == "__main__":
    main()
