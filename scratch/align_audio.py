#!/usr/bin/env python3
"""
Script to align Latin audio recording with text using Whisper + GPT-4 correction.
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

def transcribe_with_whisper(audio_file):
    """Transcribe audio using Whisper API with word-level timestamps."""
    log(f"Sending audio to Whisper API...")
    log(f"Audio file: {audio_file}")

    with open(audio_file, "rb") as audio:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio,
            response_format="verbose_json",
            timestamp_granularities=["word"]
        )

    log(f"✓ Whisper transcription complete")
    log(f"  Detected language: {transcript.language}")
    log(f"  Duration: {transcript.duration:.1f}s")
    log(f"  Words transcribed: {len(transcript.words) if hasattr(transcript, 'words') else 'N/A'}")

    return transcript

def read_latin_text(filepath):
    """Read the actual Latin text."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def align_with_gpt(whisper_data, latin_text):
    """Use GPT-4 to align Whisper timestamps with actual Latin text."""

    log("Preparing data for GPT-4 alignment...")

    # Extract whisper words with timestamps
    whisper_words = []
    if hasattr(whisper_data, 'words'):
        for w in whisper_data.words:
            whisper_words.append({
                'word': w.word,
                'start': w.start,
                'end': w.end
            })

    whisper_text = whisper_data.text

    log(f"Whisper heard: {whisper_text[:100]}...")
    log(f"Actual Latin text length: {len(latin_text)} characters")

    prompt = f"""You are a Latin language expert. Align Whisper's misheard transcription with the actual Latin text.

WHISPER HEARD (with timestamps):
{json.dumps(whisper_words, indent=2)}

ACTUAL LATIN TEXT:
{latin_text}

TASK:
1. Whisper attempted to transcribe Latin but misheard many words
2. Match Whisper's timestamps to the actual Latin words
3. Preserve sentence structure and word order from the actual Latin text
4. Assign timestamps based on the temporal alignment with Whisper's output

OUTPUT FORMAT (JSON):
{{
  "aligned_words": [
    {{
      "latin_word": "actual Latin word",
      "start": 0.0,
      "end": 0.5,
      "whisper_heard": "what whisper thought it heard"
    }},
    ...
  ]
}}

IMPORTANT:
- Use the ACTUAL Latin words from the text
- Keep timestamps from Whisper (adjust proportionally if needed)
- Maintain word order from the actual Latin text
- Output ONLY valid JSON"""

    log("Sending to GPT-4 for alignment...")
    start_time = time.time()

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a Latin expert who aligns audio timestamps with text. Output only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        elapsed = time.time() - start_time
        log(f"✓ GPT-4 alignment complete in {elapsed:.1f}s")

        result = json.loads(response.choices[0].message.content)
        return result

    except Exception as e:
        log(f"✗ Error during alignment: {e}")
        return None

def save_alignment(alignment_data, whisper_data, output_file):
    """Save the aligned data to JSON."""

    output = {
        "metadata": {
            "source_file": "Latin Recording.m4a",
            "duration": whisper_data.duration if hasattr(whisper_data, 'duration') else None,
            "language": whisper_data.language if hasattr(whisper_data, 'language') else "la",
            "aligned_words_count": len(alignment_data.get('aligned_words', []))
        },
        "whisper_original_text": whisper_data.text,
        "alignment": alignment_data
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    log(f"✓ Saved alignment to {output_file}")

def main():
    audio_file = "Latin Recording.m4a"
    latin_text_file = "ch4.txt"
    output_file = "latin_audio_alignment.json"
    whisper_raw_file = "whisper_raw_output.json"

    print("\n" + "=" * 70)
    print("         LATIN AUDIO ALIGNMENT WITH WHISPER + GPT-4")
    print("=" * 70 + "\n")

    # Step 1: Transcribe with Whisper
    log("STEP 1: Transcribing audio with Whisper...")
    whisper_data = transcribe_with_whisper(audio_file)

    # Save raw Whisper output
    with open(whisper_raw_file, 'w', encoding='utf-8') as f:
        json.dump({
            "text": whisper_data.text,
            "language": whisper_data.language,
            "duration": whisper_data.duration,
            "words": [{"word": w.word, "start": w.start, "end": w.end} for w in whisper_data.words] if hasattr(whisper_data, 'words') else []
        }, f, ensure_ascii=False, indent=2)
    log(f"✓ Saved raw Whisper output to {whisper_raw_file}")

    # Step 2: Read Latin text
    log("\nSTEP 2: Reading actual Latin text...")
    latin_text = read_latin_text(latin_text_file)
    log(f"✓ Read {len(latin_text)} characters from {latin_text_file}")

    # Step 3: Align with GPT-4
    log("\nSTEP 3: Aligning with GPT-4...")
    alignment = align_with_gpt(whisper_data, latin_text)

    if alignment:
        # Save final alignment
        log("\nSTEP 4: Saving alignment data...")
        save_alignment(alignment, whisper_data, output_file)

        aligned_count = len(alignment.get('aligned_words', []))
        log(f"\n✅ SUCCESS!")
        log(f"   Aligned {aligned_count} words")
        log(f"   Output file: {output_file}")
    else:
        log("\n✗ Alignment failed")

    print("\n" + "=" * 70 + "\n")

if __name__ == "__main__":
    main()
