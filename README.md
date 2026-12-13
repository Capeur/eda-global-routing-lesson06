# eda-global-routing-lesson06

Standalone upgrade of **Global Routing — Lesson 06** (`maze-gcell-route` / `module02-05-maze-gcell-route`)
from [eda-learning](../eda-learning) (read-only reference). GitHub Pages serves `docs/`.

**Topic:** maze routing on a 4×2 GCell graph — canonical BFS with a **hard capacity-skip**
(edges with `usage >= cap` are never crossed; `null`/`None` when no feasible path exists),
sequential maze routing under live usage, L-vs-maze overflow comparison, failure case, and a
clean handoff to Lesson 07 (multi-pin bbox-center star trees).

## Layout

```
shared/global-routing-core.js   canonical JS engine (pure ES module, no DOM)
shared/gr_core.py               canonical Python engine (0-DELTA parity target)
shared/tiny_gr.json             standard instance (4×2 GCells, cap 2, 6 nets, spread placement)
tests/test_core_parity.py       Node-vs-Python 0-DELTA test (maze paths, usages, overflow, goldens)
tests/dump_core.mjs             Node dump used by the parity test
tests/test_site.py              Playwright/Chromium end-to-end suite over docs/
lab-src/  -> docs/lab/           interactive browser lab (built copy; run scripts/sync_docs.sh)
lessons-src/ -> docs/lessons/   animated EN lesson, 3 parts (storyboards + transcripts + built pages)
check_lesson.py                 wrapper: runs lesson-animator's check_lesson.py on all built parts
scripts/sync_docs.sh            lab-src/ + shared/ -> docs/
scripts/build_lessons.sh        voice (edge-tts) -> build_lesson -> check_lesson -> player
WHAT_CHANGED.md                 every parity fix, anti-gaming fix, visual upgrade
```

## Run

Trilingual: EN at `docs/`, FR at `docs/fr/`, ZH at `docs/zh/` (language switcher in the header,
theme synced via `localStorage["site-theme"]`). Lesson engine is lesson-animator **v5.6**
(Questions toggle + logarithmic volume/boost slider — see WHAT_CHANGED.md).

```bash
# local preview of the Pages tree
python3 -m http.server 8080 --directory docs
# open http://127.0.0.1:8080/  (EN)   /fr/  (FR)   /zh/  (中文)

# verification
python3 tests/test_core_parity.py     # 0 DELTA JS vs Python
python3 check_lesson.py               # 0 errors, 0 warnings on all 9 lesson pages
python3 tests/test_site.py            # Playwright: 8 tests over the 3 languages
```

## Boundaries (respected)

- Lesson 05 (L/Z patterns) hands off via the part-1 bridge; this repo does not re-teach L/Z.
- Lesson 06 owns: GCell graph, hard-skip BFS maze, sequential maze, L-vs-maze comparison, `None` case.
- Lesson 07+ owns multi-pin bbox-center stars, overflow metrics, rip-up/reroute, net ordering,
  benchmarks — **not taught here** (only named in the handoff). A*/layered/via routing belongs to
  `learn_routing` (detailed routing), not here.
