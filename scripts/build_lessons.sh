#!/usr/bin/env bash
# Build the animated EN lesson: Edge TTS voice (word-exact timings) -> lesson page -> check.
# Usage: scripts/build_lessons.sh [part ...]   (default: 1 2 3)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL="$HOME/.vibe/skills/lesson-animator"
VOICE="en-US-AndrewMultilingualNeural"
RATE="-4%"
PARTS=("$@")
[ ${#PARTS[@]} -eq 0 ] && PARTS=(1 2 3)
SLIDES=( "" "1-6" "1-6" "1-5" )

for N in "${PARTS[@]}"; do
  SRC="$ROOT/lessons-src/part-$N"
  BLD="$ROOT/lessons-src/build/part-$N"
  OUT="$ROOT/docs/lessons/part-$N"
  mkdir -p "$BLD" "$OUT"
  echo "=== part $N: voice (edge-tts $VOICE @ $RATE)"
  python3 "$SKILL/scripts/voice_build.py" \
    --transcript "$SRC/transcript.md" --slides "${SLIDES[$N]}" --lang en \
    --voice "$VOICE" --rate="$RATE" --storyboard "$SRC/storyboard.json" \
    --workdir "$ROOT/lessons-src/.cache/voice" \
    --out-audio "$BLD/lesson-en.m4a" --out-timing "$BLD/timing-en.json"
  echo "=== part $N: build page"
  python3 "$SKILL/scripts/build_lesson.py" \
    --storyboard "$SRC/storyboard.json" --timing "$BLD/timing-en.json" --audio "$BLD/lesson-en.m4a" \
    --lang en --out "$OUT" --storage-key "gr06-lesson-speed"
  cp "$BLD/lesson-en.m4a" "$OUT/lesson-en.m4a" 2>/dev/null || true
  echo "=== part $N: check"
  python3 "$SKILL/scripts/check_lesson.py" "$OUT/index.html" --sheets "$ROOT/lessons-src/build/check-part-$N"
done

echo "=== player"
python3 "$SKILL/scripts/build_player.py" --lessons "$ROOT/docs/lessons" --lang en \
  --heading "Maze routing on GCells — Lesson 06" \
  --eyebrow "Global routing · Lesson 06 · animated lessons" \
  --back ../index.html --back-label "Lesson 06 home" \
  --next-url ../lab/index.html --next-label "Open the browser lab" \
  --storage-key gr06-lessons
echo "all parts built"
