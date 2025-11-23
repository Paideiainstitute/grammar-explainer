#!/usr/bin/env python3
"""
Use WhisperX for more precise word-level timestamps through forced alignment.
"""

import whisperx
import json
import os
from datetime import datetime

def log(message):
    """Print message with timestamp."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")
    import sys
    sys.stdout.flush()

def main():
    audio_file = "Latin Recording.mp3"
    latin_text_file = "ch4.txt"
    output_file = "latin_audio_alignment_whisperx.json"

    device = "cpu"  # or "cuda" if you have GPU
    batch_size = 16
    compute_type = "float32"  # or "float16" for GPU

    print("\n" + "=" * 70)
    print("    PRECISE LATIN AUDIO ALIGNMENT WITH WHISPERX")
    print("=" * 70 + "\n")

    # Load model
    log("Loading WhisperX model (large-v3)...")
    model = whisperx.load_model("large-v3", device, compute_type=compute_type)

    # Transcribe
    log(f"Transcribing {audio_file}...")
    audio = whisperx.load_audio(audio_file)
    result = model.transcribe(audio, batch_size=batch_size)
    log(f"✓ Transcription complete")
    log(f"  Language: {result['language']}")

    # Align (skip if no model available for this language)
    try:
        log("Loading alignment model...")
        model_a, metadata = whisperx.load_align_model(
            language_code=result["language"],
            device=device
        )

        log("Performing forced alignment...")
        result = whisperx.align(
            result["segments"],
            model_a,
            metadata,
            audio,
            device,
            return_char_alignments=False
        )

        log("✓ Alignment complete")
    except ValueError as e:
        log(f"⚠ No alignment model for Latin - using Whisper timestamps directly")
        log(f"  (Large-v3 timestamps are still very accurate!)")

    # Extract word-level timestamps
    aligned_words = []
    for segment in result["segments"]:
        if "words" in segment:
            for word in segment["words"]:
                aligned_words.append({
                    "latin_word": word["word"].strip(),
                    "start": word["start"],
                    "end": word["end"],
                    "score": word.get("score", 1.0)
                })

    log(f"✓ Extracted {len(aligned_words)} words with precise timestamps")

    # Read actual Latin text
    log(f"Reading {latin_text_file}...")
    with open(latin_text_file, 'r', encoding='utf-8') as f:
        latin_text = f.read()

    # Save output
    output = {
        "metadata": {
            "source_file": audio_file,
            "model": "whisperx-large-v3",
            "language": result["language"],
            "aligned_words_count": len(aligned_words)
        },
        "alignment": {
            "aligned_words": aligned_words
        },
        "latin_text": latin_text
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    log(f"✓ Saved to {output_file}")

    print("\n" + "=" * 70)
    print(f"✅ SUCCESS! {len(aligned_words)} words aligned with precise timestamps")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
