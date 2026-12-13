#!/usr/bin/env bash
# Build all 9 lesson pages (3 parts x en/fr/zh) with the lesson-animator engine (v5.6),
# each page carrying subtitles of the other two languages, then the 3 players.
# Voices must exist first: run the voice_build.py calls (see lessons-src/part-N/README.md
# and lessons-src/gen_i18n_lessons.py); per-sentence caches make reruns cheap.
#
# Usage: scripts/build_lessons.sh            # build all (skip existing pages unless FORCE=1)
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL="$HOME/.vibe/skills/lesson-animator"

SLIDES=( "" "1-6" "1-6" "1-5" )
TIMING=( "" "lessons-src/build/part-%d/timing-en.json" "lessons-src/build/voice/fr/part-%d/timing-fr.json" "lessons-src/build/voice/zh/part-%d/timing-zh.json" )
AUDIO=(  "" "lessons-src/build/part-%d/lesson-en.m4a"  "lessons-src/build/voice/fr/part-%d/lesson-fr.m4a"  "lessons-src/build/voice/zh/part-%d/lesson-zh.m4a" )
LANGS=(en fr zh)
OUTDIR=( "" "" "docs/fr/lessons" "docs/zh/lessons" )   # index 0 unused

for N in 1 2 3; do
  for li in 0 1 2; do
    LANG=${LANGS[$li]}
    OUT="$ROOT/docs/lessons/part-$N"; [ $li -eq 1 ] && OUT="$ROOT/docs/fr/lessons/part-$N"; [ $li -eq 2 ] && OUT="$ROOT/docs/zh/lessons/part-$N"
    mkdir -p "$OUT"
    TIM=$(printf "lessons-src/build/part-$N/timing-en.json"); [ $li -eq 1 ] && TIM="lessons-src/build/voice/fr/part-$N/timing-fr.json"; [ $li -eq 2 ] && TIM="lessons-src/build/voice/zh/part-$N/timing-zh.json"
    AUD=$(printf "lessons-src/build/part-$N/lesson-en.m4a"); [ $li -eq 1 ] && AUD="lessons-src/build/voice/fr/part-$N/lesson-fr.m4a"; [ $li -eq 2 ] && AUD="lessons-src/build/voice/zh/part-$N/lesson-zh.m4a"
    TIM="$ROOT/$TIM"; AUD="$ROOT/$AUD"
    SUBS=()
    for lj in 0 1 2; do
      [ $lj -eq $li ] && continue
      L2=${LANGS[$lj]}
      T2=$(printf "lessons-src/build/part-$N/timing-en.json"); [ $lj -eq 1 ] && T2="lessons-src/build/voice/fr/part-$N/timing-fr.json"; [ $lj -eq 2 ] && T2="lessons-src/build/voice/zh/part-$N/timing-zh.json"
      SUBS+=( "--subs" "$L2=$ROOT/$T2" )
    done
    echo "=== build part $N [$LANG] -> $OUT"
    python3 "$SKILL/scripts/build_lesson.py" \
      --storyboard "$ROOT/lessons-src/part-$N/storyboard.json" \
      --timing "$TIM" --audio "$AUD" --lang "$LANG" --out "$OUT" \
      --storage-key gr06-lesson-speed "${SUBS[@]}" || exit 1
  done
done

echo "=== players"
python3 "$SKILL/scripts/build_player.py" --lessons "$ROOT/docs/lessons" --lang en \
  --heading "Maze routing on GCells — Lesson 06" --eyebrow "Global routing · Lesson 06 · animated lessons" \
  --other fr=fr/lessons/index.html --other zh=zh/lessons/index.html \
  --back ../index.html --back-label "Lesson 06 home" \
  --next-url ../lab/index.html --next-label "Open the browser lab" --storage-key gr06-lessons || exit 1
python3 "$SKILL/scripts/build_player.py" --lessons "$ROOT/docs/fr/lessons" --lang fr \
  --heading "Routage labyrinthe sur les GCells — Leçon 06" --eyebrow "Routage global · Leçon 06 · leçons animées" \
  --other en=../lessons/index.html --other zh=../zh/lessons/index.html \
  --back ../index.html --back-label "Accueil de la leçon 06" \
  --next-url ../lab/index.html --next-label "Ouvrir le laboratoire" --storage-key gr06-lessons || exit 1
python3 "$SKILL/scripts/build_player.py" --lessons "$ROOT/docs/zh/lessons" --lang zh \
  --heading "GCell 网格上的迷宫布线 — 第06课" --eyebrow "全局布线 · 第06课 · 动画课" \
  --other en=../lessons/index.html --other fr=../fr/lessons/index.html \
  --back ../index.html --back-label "第06课首页" \
  --next-url ../lab/index.html --next-label "打开浏览器实验" --storage-key gr06-lessons || exit 1
echo "all 9 pages + 3 players built"
