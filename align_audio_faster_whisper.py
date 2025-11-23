#!/usr/bin/env python3
"""
Use faster-whisper (the backend for WhisperX) directly with large-v3 model.
This provides word-level timestamps without needing forced alignment.
"""
import json
from datetime import datetime
from faster_whisper import WhisperModel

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

    print("\n" + "=" * 70)
    print("    PRECISE LATIN AUDIO ALIGNMENT WITH FASTER-WHISPER LARGE-V3")
    print("=" * 70 + "\n")

    # Initialize model
    log("Loading faster-whisper large-v3 model...")
    model = WhisperModel("large-v3", device="cpu", compute_type="float32")

    # Transcribe with word-level timestamps
    log(f"Transcribing {audio_file} with word-level timestamps...")
    segments, info = model.transcribe(
        audio_file,
        language="la",
        word_timestamps=True,
        beam_size=5,
        vad_filter=True
    )

    log(f"✓ Transcription complete")
    log(f"  Language: {info.language} (probability: {info.language_probability:.2f})")
    log(f"  Duration: {info.duration:.1f}s")

    # Extract word-level timestamps
    aligned_words = []
    for segment in segments:
        if hasattr(segment, 'words') and segment.words:
            for word in segment.words:
                aligned_words.append({
                    "latin_word": word.word.strip(),
                    "start": round(word.start, 3),
                    "end": round(word.end, 3),
                    "probability": round(word.probability, 3)
                })
                log(f"  '{word.word.strip()}' @ {word.start:.3f}s - {word.end:.3f}s")

    log(f"\n✓ Extracted {len(aligned_words)} words with timestamps")

    # Read actual Latin text
    log(f"Reading {latin_text_file}...")
    with open(latin_text_file, 'r', encoding='utf-8') as f:
        latin_text = f.read()

    # Save output
    output = {
        "metadata": {
            "source_file": audio_file,
            "model": "faster-whisper-large-v3",
            "language": info.language,
            "language_probability": round(info.language_probability, 3),
            "duration": round(info.duration, 2),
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
    print(f"✅ SUCCESS! {len(aligned_words)} words aligned with timestamps")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
