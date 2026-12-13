# WHAT_CHANGED — Lesson 06 (maze-gcell-route) standalone upgrade

Reference (read-only): `eda-learning/platform/assets/global-routing-core.js`,
`eda-learning/courses/learn_global_routing/common/{grutil,solvers}.py`,
`eda-learning/platform/tools/maze-gcell-route/maze-gcell-route.js`.

## 1. Canonical engine & 0-DELTA parity (`shared/`)

| # | Change | Why |
|---|--------|-----|
| 1.1 | `mazeRoute`/`maze_route` are now **BFS with hard capacity-skip** (`usage >= cap` ⇒ skip; `null`/`None` if infeasible). The old browser engine used a Dijkstra **soft penalty** (`1+10·(u−cap+1)`) that still crossed saturated edges — contradicting Lesson 06's own quiz Q1 ("skips edges where usage ≥ capacity") and the Python reference. | JS-vs-lesson-content bug (the legalization-core.js-style parity bug of this lab). |
| 1.2 | The soft-penalty Dijkstra is kept **only** as `mazeRouteSoft` / `maze_route_soft`, exposed as an explicit teaching-contrast toggle in the lab; canonical default everywhere is hard-skip BFS. | Contrast without lying. |
| 1.3 | Multipin star center unified to **bbox center `(min+max)//2`** (Python semantics; Lesson 07's outline teaches exactly this). Old JS used `Math.round(mean)` → (1,1) vs (1,0). | Tie-break parity; changes L-HV golden 2→3. |
| 1.4 | Z-route midpoint unified to **floor `(a+b)/2`** (old JS `Math.round` = half-up). | Tie-break parity (affects Lesson 05's Z lab too). |
| 1.5 | Rip-up unified to the Python single-pass **worst-net** semantics (first max on ties, maze reroute with L-VH fallback). | JS-vs-Python DELTA removed. |
| 1.6 | BFS neighbor order fixed to `+i, −i, +j, −j` in both languages; `maze_route_trace` returns the same ordered event list in both. | Identical wavefront animation in lab and tests. |
| 1.7 | GOLDENS recomputed on `tiny_gr.json` (spread, cap 2, 6 nets) **at module load** in both languages: L-HV total **3** / max 2 (was 2/1 under the old mean-center star), L-VH 1, maze total **2** / max 1 / count 2, detour E–F `1,0→1,1→2,1→3,1→3,0→2,0`, infeasible ⇒ `None`, HPWL 34, edge count 10, star center (1,0), Z mid floor. | Old GOLDENS were JS-only and stale ("often 0" comment). |
| 1.8 | `tests/test_core_parity.py` runs `node tests/dump_core.mjs` and asserts **0 DELTA** on maze paths, edge usages, overflow total/max/count, L-HV/L-VH, sequential maze, the saturated-edge detour, the infeasible `None` case, rip-up usage, Z floor midpoint, bbox star center, and all goldens. | Executable proof. |

## 2. Interactive browser lab (`lab-src/` → `docs/lab/`)

| # | Change |
|---|--------|
| 2.1 | **Per-edge usage/capacity labels** (`3/2`) drawn on every GCell edge, plus heat colour and the red dashed overflow overlay. |
| 2.2 | **Animated BFS wavefront stepper** (Step / Play / Reset, per-net): visited GCells tinted, skipped saturated edges marked with a red ✕, final feasible path highlighted in amber (`highlightPath`). |
| 2.3 | **L-vs-maze side-by-side readout**: total/max/overflowed-edge count, HPWL, and Δ maze−L-HV, from the learner's own runs. |
| 2.4 | **Anti-gaming fixed**: no routing/stepping inside `setup` or `check` (the old `maze-gcell-route.js` auto-passed 5/8 challenges on Start+Check because setup routed for you, and `check` mutated state). Now `check()` is a **pure read-only verifier** returning `{ok, missing[]}`; every challenge also requires `userActed`, set only by real DOM actions. **0/8 can pass on load, Start, or Reset** (asserted in `tests/test_site.py`). |
| 2.5 | Per-challenge **failure hints** listing exactly what is still missing. |
| 2.6 | Light/dark theme synced via `localStorage["site-theme"]` (storage event) with the site shell and lesson player. |

## 3. Animated EN lesson (`lessons-src/` → `docs/lessons/`, lesson-animator graph scene)

- 3 parts, real Edge TTS voice `en-US-AndrewMultilingualNeural --rate=-4%` with **word-exact timings**.
- Scene: native **graph** scene on the 4×2 GCell grid (8 nodes, 10 edges, capacity 2 shown as weights + 2 wires); no placement/SA widgets; the bench click-to-toggle is re-labelled to "visited marks" via `strings` overrides.
- Part 1: bridge from Lesson 05 (L/Z overflow congested edges). Part 2: core scope (BFS wavefront + hard skip, sequential maze under live usage, L-vs-maze comparison, wavefront detour 1,0→…→2,0). Part 3: infeasible ⇒ `None` + fallback, hard-skip vs legacy soft-penalty contrast, when to maze, handoff to Lesson 07 (bbox-center star) — Lessons 07–11 internals and detailed A*/via routing are **not** taught.
- **Pause & Predict checkpoints** (mid-part `questions` + final `question`), pre-reveal, auto-resume on answer (engine v5.3/5.4); part 1 auto-loads in the all-parts player; player follows `site-theme`.
- `python3 check_lesson.py` → **0 errors, 0 warnings** on all built part pages.

## 4. Site shell & tests

- `docs/index.html`: lesson player + lab iframes + theme toggle synced across all three via `localStorage["site-theme"]`.
- `tests/test_site.py` (Playwright/Chromium): 0 console/page errors, part-1 auto-load, checkpoint centering/non-clipping/no-spoiler-markup/auto-resume, theme sync into both iframes, 10 edge labels, wavefront skip + exact detour path, 0/8 challenges pass on load/Start/Reset, real actions pass challenges, failure hints shown.

---

## 5. Engine v5.6 (`~/.vibe/skills/lesson-animator/`) + full EN/FR/ZH localization

### Engine v5.6 (build_lesson.py VERSION 5.6, engine + css + I18N en/fr/zh)
- **Questions toggle** in the lesson control bar ("Questions" / "Questions" / "提问", default ON),
  persisted in `localStorage["lesson-questions"]`, synced across parts via `storage` events.
  OFF skips all `questions[]`/final-question checkpoint pauses (nothing is marked asked, so they
  re-arm if switched back on); toggling OFF while a card is open dismisses it and resumes
  playback immediately. Test hook: `window.__lessonQuestions`.
- **Logarithmic volume slider (0–150) + mute + louder boost** via Web Audio
  (`MediaElementAudioSourceNode → GainNode → DynamicsCompressorNode` safety limiter):
  0/muted ⇒ gain 0; 1..100 ⇒ −40..0 dB linear (50 ⇒ −20 dB ⇒ gain 0.10); 100..150 ⇒ 0..+8 dB
  boost (150 ⇒ ≈2.51×). Persisted in `localStorage["lesson-volume"]` / `["lesson-muted"]`;
  mute restores the last non-zero volume; dragging the slider above 0 auto-unmutes;
  AudioContext created lazily and resumed on user gesture; graceful fallback to
  `audio.volume` clamped 0..1 when Web Audio is unavailable. Test hook: `window.__lessonAudio`.

### Trilingual repo
- Site shells `docs/index.html` (EN), `docs/fr/`, `docs/zh/` with an **EN | FR | 中文** switcher
  and Light/Dark toggle; theme syncs via `localStorage["site-theme"]` into the lesson player,
  the nested part page and the lab iframe.
- Lab fully localized (all headings, buttons, wavefront stepper, L-vs-maze readout, soft-penalty
  toggle, all 8 challenges + failure hints) via a `STRINGS` table in `lab-src/lab.js`;
  `scripts/sync_docs.sh` emits `docs/{,fr/,zh/}lab/` with `data-lang`. Engine untouched;
  0/8 free-pass invariant verified in all 3 languages.
- Lessons: FR transcripts + ZH transcripts (CJK anchors), storyboards now carry `en`+`fr`+`zh`
  on every text/anchor/option (`lessons-src/gen_i18n_lessons.py`, per-slide sentence counts
  verified equal across languages for the subtitle builds). Voices: EN
  `en-US-AndrewMultilingualNeural`, FR `fr-FR-HenriNeural`, ZH `zh-CN-YunxiNeural`, all
  `--rate=-4%` word-exact, resumable per-sentence caches in `lessons-src/build/voice/{fr,zh}/`.
  9 pages built (3 parts × 3 langs), each with subtitles of the other two languages, plus 3
  players with voice/language switcher (`scripts/build_lessons.sh`).
- `check_lesson.py` now checks all 9 pages: **0 errors, 0 warnings**.
- `tests/test_site.py` extended to 8 tests: 3 shells (switcher + part-1 autoload + 0 errors),
  theme across iframes, 3 localized labs (0/8 free passes, real-action passes, localized hints),
  wavefront detour, checkpoint centering/no-spoilers/auto-resume, questions toggle
  (OFF skips, OFF-mid-card dismisses+resumes, persisted), volume (mute=0, 50⇒0.10<0.25,
  150⇒GainNode>2.0, persistence), FR/ZH lesson pages — **8/8 OK**.
