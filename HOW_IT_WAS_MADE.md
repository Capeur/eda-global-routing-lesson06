# HOW_IT_WAS_MADE — eda-global-routing-lesson06

This repo predates the auto-lab HOW_IT_WAS_MADE.md standard; the section below is the
addendum for the lesson-animator v5.9.1 engine fix rolled out on 2026-12-21.

## 6. Post-publication engine fix — lesson-animator v5.9.1 (2026-12-21, late)

**Bug**: "the last Pause & Predict question skips to the end / jumps to the next video".

**Root cause** (reproduced with Playwright before fixing — on eda-pattern_matching-module-lab3,
eda-detailed-routing-lesson03 and eda-congestion-module-lab6, non-final Part 1, wrong and right
branches; the same regression gate fails pre-patch on every affected engine generation): the
all-parts player armed its next-part countdown on the engine's `answered` postMessage — sent at the
instant an answer is validated — and the `play` handler deliberately kept that countdown
(`if (armedBy !== "answered") cancel()`). With auto-resume (v5.4+) and adaptive reaction clips (v5.7+)
the main audio stays paused through the reaction, so the fixed 7 s countdown fired `load(cur+1)`
mid-reaction / mid-tail, cutting the remaining video and skipping to the next part. Secondary defect:
the engine's `play()` restarted the part from 0 whenever `au.ended || currentTime >= DUR - 0.05`, so an
automatic resume landing at/after EOF replayed the whole part instead of finishing.

**Repro evidence (pre-fix)**: on a non-final part, validating the last question armed the player's
7 s next-part countdown at the validation instant; the jump fired mid-reaction / mid-tail while the
main audio was still paused (measured on the sister repo eda-detailed-routing-lesson03: jump at
dt=7.2 s with the main audio still paused at 93.78 s of 117.97 s — 24 s of tail cut off).

**Fix applied** (zero TTS — no `.m4a`, timing or storyboard file touched; patched with
`tools/patch_last_question.py`, count-verified and idempotent):
- player `index.html`: `answered` is informational only — the next-part countdown arms **only** on the
  lesson's genuine `ended`; any `play` (including an explicit replay) cancels a pending countdown.
- engine `lesson-engine.js` (auto-resume engines): `play(fromTimer)` — automatic resumes (answer 2.5 s
  timer, reaction-end + 0.6 s beat, 9 s safety) pass `fromTimer=true` and never restart the part or
  skip past EOF (`au.ended && fromTimer` → dismiss the card only); only explicit user replays
  (transport Play / Space / Continue / chapter) restart from 0.
- freeze-flow engines (v5.1/v5.2, manual resume): player-only fix with the same unified guard —
  `answered` never arms (a mid-card timer must never navigate), `play` cancels; the genuine `ended`
  still arms the designed auto-advance and the manual prev/next part buttons remain.

**Files changed in this repo**: docs/{,fr,zh}/lessons/lesson-engine.js + index.html (6 files) (engine flow: auto (v5.6)). Zero TTS: all audio,
timings and storyboards are byte-identical (`git diff --stat` shows only the engine/player files).

**Verification evidence**:
- `global-routing 'en'`: **PASS**
- `global-routing 'fr/'`: **PASS**
- `global-routing 'zh/'`: **PASS**

Gate script: `~/.vibe/skills/auto-lab/scripts/test_last_question.py` (serves the site with HTTP Range
support — plain `http.server` lacks Range, Chromium then reports `seekable=[0,0]` and no seek lands).

**Skill feedback loop (Step 7)**: the fix and the regression gate were folded back into
`~/.vibe/skills/` — lesson-animator v5.9.1 (`engine/player.html`, `engine/lesson-engine.js`,
`scripts/build_lesson.py` VERSION, `SKILL.md`, `CHANGELOG.md`) commit `acf32e79db2e8d88f99ab22e4e63369bb2557393`; auto-lab mandatory
Gate 5 rule + `scripts/test_last_question.py` commit `a5e57d265c1ebfcfd3499cc97e445115284da40d`.
