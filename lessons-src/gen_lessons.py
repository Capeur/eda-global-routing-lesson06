#!/usr/bin/env python3
"""Generate lessons-src/part-{1,2,3}/{transcript.md,storyboard.json,README.md}.

Scene: lesson-animator "graph" — the 4x2 GCell graph as 8 nodes on a grid,
10 edges with weight 2 (= capacity 2, shown by the weights window and the
two copper wires). BFS wavefront = split track (visited nodes turn green),
flash windows (explored edges), pulse (skipped saturated edges), heavy (final
maze path). Bench click-to-toggle is re-labelled to "visited marks" via strings.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

NODES = ["00", "10", "20", "30", "01", "11", "21", "31"]
EDGES = [
    ["00", "10", 2], ["10", "20", 2], ["20", "30", 2],
    ["01", "11", 2], ["11", "21", 2], ["21", "31", 2],
    ["00", "01", 2], ["10", "11", 2], ["20", "21", 2], ["30", "31", 2],
]
POSES = {
    "base": {
        "00": [230, 375], "10": [385, 375], "20": [540, 375], "30": [695, 375],
        "01": [230, 215], "11": [385, 215], "21": [540, 215], "31": [695, 215],
    }
}
ALL = "00,10,20,30,01,11,21,31"

GRAPH_COMMON = {
    "scene": "graph",
    "graph": {"nodes": NODES, "edges": EDGES, "groups": 2, "cap": 4},
    "poses": POSES,
    "splits": {"all": ALL},
    "chip": {"x": 150, "y": 150, "w": 620, "h": 300},
    "cameras": {"grid": [462, 295, 680]},
    "initial": {"pose": "base", "split": ALL, "shape": "node", "wires": False, "dim": 1},
    "bench": {},
    "claims": [{"split": "all", "cut": 0}],
    "pausing": {"between": 0.55, "scene": 0.9, "question": 1.3, "tail": 2.0},
    # de-partition the stage chrome: the bench toggles "visited" marks
    "strings": {
        "en": {
            "graph": "GCell graph",
            "cell": "GCell {n}: click to toggle visited",
            "clickHint": "Click a GCell on the stage to mark it visited (or unmark it).",
            "noSplitNoDeal": "No marks yet. Click a GCell on the stage to toggle it.",
            "noSplit": "No marks yet. Click a GCell.",
            "backMsg": "Back in the lesson. Click a GCell to try again.",
            "yourSplit": "Your marks",
            "cut": "frontier edges",
            "sides": "visited | unvisited",
            "cutsize": "frontier",
            "perSide": "per colour",
            "legal": "all marked",
            "notLegal": "unmarked remain",
            "verdictYes": "all marked",
            "verdictNo": "marks missing",
            "toPlace": "unmarked: {list}",
            "paused": "Paused — try it, then press play",
            "turn": "Your turn",
        }
    },
}


def T(en, fr):
    return {"en": en, "fr": fr}


def write_part(n, slides, transcript, sb):
    d = ROOT / f"part-{n}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "transcript.md").write_text(transcript, encoding="utf-8")
    sb = dict(GRAPH_COMMON, **sb)
    sb["part"] = n
    sb["slides"] = slides
    (d / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False), encoding="utf-8")
    (d / "README.md").write_text(
        f"# Part {n}\n\n"
        f"- Transcript: `transcript.md` (slides {slides[0]}-{slides[1]}, EN voice; FR texts kept in the storyboard)\n"
        f"- Storyboard: `storyboard.json` (scene: graph = 4x2 GCell grid, 10 edges, capacity 2)\n"
        "- Build: `scripts/build_lessons.sh` (voice_build.py -> build_lesson.py -> check_lesson.py)\n",
        encoding="utf-8",
    )
    print(f"wrote {d}")


# ---------------------------------------------------------------- part 1
transcript1 = """# Lesson 06, part 1 — From patterns to maze

## Slide 1 — Patterns overflow
Welcome back from the pattern routing lessons. L-shape and Z-shape routes are fast, but they are blind to congestion. On this tiny chip, several nets can pile onto the same GCell edge. When that happens, the pattern router overflows the edge.

## Slide 2 — The GCell graph
Global routing works on a coarse grid of GCells. Our toy chip is twelve by eight units, cut into four by two GCells. Neighbouring GCells share an edge, and every edge has a capacity of two. Ten edges in total.

## Slide 3 — Spread placement
Six cells sit on the spread placement. A and C are in the left column, B and D on the right, and E and F in the middle. Each terminal lands in exactly one GCell, drawn here as a node of the graph.

## Slide 4 — Shared corridors
Routing net A to B with an L pattern runs straight along the bottom row. The four-pin net uses the same corridors again later. The middle bottom edge then carries usage three over capacity two. That is overflow, shown in red.

## Slide 5 — L totals
Sequential L-HV routing of all six nets leaves total overflow three on the spread. L-VH leaves one. Patterns alone cannot fix a hot corridor, because they never look at live usage.

## Slide 6 — The question
So when a pattern route hits a saturated edge, what should the router do instead? Hold that thought. The maze router has an answer.
"""

sb1 = {
    "pageTitle": T("Lesson 06 · Part 1 — From patterns to maze", "Leçon 06 · Partie 1 — Des motifs au labyrinthe"),
    "eyebrow": T("Global routing · Lesson 06 · Part 1 of 3", "Routage global · Leçon 06 · Partie 1 sur 3"),
    "title": T("Patterns overflow", "Les motifs débordent"),
    "lede": T("The graph moves in time with the voice. Pause whenever you like, and click GCells to mark them visited.",
              "Le graphe bouge au rythme de la voix. Mettez en pause quand vous voulez, cliquez sur les GCells pour les marquer."),
    "note": T("Bridge from Lesson 05 (L/Z pattern routing).", "Pont depuis la leçon 05 (routage par motifs L/Z)."),
    "anchors": {
        "welcome": {"slide": 1, "en": "Welcome", "fr": "Bienvenue"},
        "blind": {"slide": 1, "en": "blind", "fr": "aveugles"},
        "gcells": {"slide": 2, "en": "GCells", "fr": "GCells"},
        "capacity": {"slide": 2, "en": "capacity", "fr": "capacité"},
        "spread": {"slide": 3, "en": "spread", "fr": "étalé"},
        "corridors": {"slide": 4, "en": "corridors", "fr": "couloirs"},
        "usage": {"slide": 4, "en": "usage", "fr": "usage"},
        "red": {"slide": 4, "en": "red", "fr": "rouge"},
        "three": {"slide": 5, "en": "three", "fr": "trois"},
        "saturated": {"slide": 6, "en": "saturated", "fr": "saturée"},
        "maze": {"slide": 6, "en": "maze", "fr": "labyrinthe"},
    },
    "pauses": [
        {"after": "@gcells", "sec": 1.0},
        {"after": "@corridors", "sec": 1.0},
        {"after": "@usage", "sec": 0.8},
    ],
    "timeline": [
        {"at": "@gcells", "wires": True},
        {"at": "@usage", "dim": 0.12},
    ],
    "show": [
        {"show": "labels", "from": "start", "to": "end", "stagger": 0.25},
        {"show": "chip", "from": "@gcells", "to": "end"},
        {"show": "weights", "from": "@gcells", "to": "end"},
        {"show": "heavy", "from": "@corridors", "to": "@usage+2.5", "edges": ["00-10", "10-20"]},
        {"show": "pulse", "from": "@usage", "to": "@three+1.5", "edges": ["10-20"]},
    ],
    "overlays": [
        {"from": "start+0.2", "to": "@gcells", "x": 4, "y": 6, "type": "headline",
         "text": T("L and Z patterns are **blind** to congestion", "Les motifs L et Z sont **aveugles** à la congestion")},
        {"from": "@gcells", "to": "@capacity+2.2", "x": 4, "y": 6, "type": "term",
         "text": T("GCell graph", "Graphe de GCells"),
         "sub": T("4×2 GCells, ten edges, capacity two each", "4×2 GCells, dix arêtes, capacité deux chacune")},
        {"from": "@capacity", "to": "@corridors", "x": 66, "y": 8, "type": "tag",
         "text": T("capacity ##2## per edge", "capacité ##2## par arête")},
        {"from": "@spread", "to": "@corridors", "x": 4, "y": 6, "type": "headline",
         "text": T("Spread placement: six terminals", "Placement étalé : six bornes")},
        {"from": "@corridors", "to": "@usage+1", "x": 4, "y": 16, "type": "tag",
         "text": T("L-route A–B along the bottom row", "Route L de A–B le long de la rangée basse")},
        {"from": "@usage", "to": "@red+1", "x": 40, "y": 76, "type": "tag",
         "text": T("!!3/2!! overflow on 1,0–2,0", "!!3/2!! débordement sur 1,0–2,0")},
        {"from": "@three+0.3", "to": "@saturated", "x": 4, "y": 28, "type": "compare", "rows": [
            {"tone": "bad", "label": T("L-HV total", "Total L-HV"), "value": "##3##", "note": T("max 2 · 2 edges", "max 2 · 2 arêtes")},
            {"tone": "good", "label": T("L-VH total", "Total L-VH"), "value": "##1##", "note": T("max 1", "max 1")},
            {"tone": "good", "label": T("maze total (preview)", "Total labyrinthe (aperçu)"), "value": "##2##", "note": T("part 2", "partie 2")},
        ]},
        {"from": "@usage", "to": "@red+0.6", "x": 32, "y": 20, "type": "question", "q": 0},
        {"from": "@saturated", "to": "end", "x": 32, "y": 20, "type": "question"},
    ],
    "questions": [
        {"at": "@usage", "text": T("Edge 1,0–2,0 carries usage 3 over capacity 2. This is called…", "L'arête 1,0–2,0 a un usage de 3 pour une capacité de 2. On appelle ça…"),
         "hint": T("The metric name from the overflow lesson.", "Le nom de la métrique de la leçon sur le débordement."),
         "options": [
             {"label": T("Overflow", "Débordement"), "correct": True, "reply": T("**Overflow** — usage beyond capacity.", "**Débordement** — usage au-delà de la capacité.")},
             {"label": T("Underflow", "Sous-remplissage"), "reply": T("Underflow would be spare capacity.", "Le sous-remplissage, ce serait de la capacité libre.")},
             {"label": T("Balance", "Équilibre"), "reply": T("Balance is about split sizes, not edges.", "L'équilibre concerne les tailles de coupe.")},
         ]},
    ],
    "question": {"at": "@saturated",
                 "text": T("A saturated edge has usage above capacity. What does the maze router do with it?", "Une arête saturée a un usage supérieur à la capacité. Que fait le routeur labyrinthe ?"),
                 "hint": T("Think about the search rule you are about to see.", "Pensez à la règle de recherche que vous allez voir."),
                 "options": [
                     {"label": T("Cross it at a penalty", "La traverser avec une pénalité"), "reply": T("That is the legacy soft-penalty engine — ours never crosses a full edge.", "C'est l'ancien moteur à pénalité douce — le nôtre ne traverse jamais une arête pleine.")},
                     {"label": T("Skip it entirely", "L'ignorer totalement"), "correct": True, "reply": T("**Skip it.** usage ≥ capacity means the edge is never expanded.", "**On l'ignore.** usage ≥ capacité : l'arête n'est jamais empruntée.")},
                     {"label": T("Ignore usage completely", "Ignorer l'usage"), "reply": T("No — usage is exactly what the maze reads.", "Non — l'usage est exactement ce que lit le labyrinthe.")},
                 ]},
    "chapters": [
        {"at": "start", "title": T("Patterns overflow", "Les motifs débordent")},
        {"at": "@gcells", "title": T("The GCell graph", "Le graphe de GCells")},
        {"at": "@spread", "title": T("Spread placement", "Placement étalé")},
        {"at": "@corridors", "title": T("Shared corridors", "Couloirs partagés")},
        {"at": "@three", "title": T("Overflow totals", "Totaux de débordement")},
        {"at": "@saturated", "title": T("The question", "La question")},
    ],
}
write_part(1, [1, 6], transcript1, sb1)

# ---------------------------------------------------------------- part 2
transcript2 = """# Lesson 06, part 2 — BFS wavefront with a hard capacity-skip

## Slide 1 — Maze routing
Maze routing searches the GCell graph directly. It runs a breadth-first search from the start GCell to the goal GCell. The first time the search reaches the goal, the path found is a shortest feasible path.

## Slide 2 — The hard-skip rule
The rule that matters is the skip. Before expanding across an edge, maze reads the current usage of that edge. If usage is greater than or equal to capacity, the edge is skipped. It is never crossed, not even once.

## Slide 3 — The wavefront
Watch the wavefront expand from E in GCell 1,0 toward F in 2,0. The direct edge is saturated, so breadth-first search skips it and pours around the top. Green nodes are visited; red crosses are skipped edges.

## Slide 4 — The detour
The wavefront reaches the goal through 1,1, then 2,1, then 3,1, down to 3,0, and back to 2,0. That detour is six GCells long, but every edge on it is feasible. Maze prefers a longer feasible path over a shorter overflowing one.

## Slide 5 — Sequential totals
Routing all six nets sequentially with maze deposits usage as it goes. On the spread placement the result is total overflow two, max one, over two edges. L-HV had three. Maze is not magic, but it respects capacity.

## Slide 6 — Pause and predict
Quick check. If every edge around the goal is at capacity, what does the maze router return? A random path, a path through a full edge, or nothing at all?
"""

sb2 = {
    "pageTitle": T("Lesson 06 · Part 2 — BFS wavefront, hard skip", "Leçon 06 · Partie 2 — Front d'onde BFS, saut dur"),
    "eyebrow": T("Global routing · Lesson 06 · Part 2 of 3", "Routage global · Leçon 06 · Partie 2 sur 3"),
    "title": T("Maze routing: BFS on the GCell graph", "Le labyrinthe : BFS sur le graphe de GCells"),
    "lede": T("Watch the wavefront detour around the saturated edge. Click GCells to mark them visited.",
              "Regardez le front d'onde contourner l'arête saturée. Cliquez sur les GCells pour les marquer."),
    "note": T("Core scope of Lesson 06.", "Cœur de la leçon 06."),
    "anchors": {
        "maze": {"slide": 1, "en": "Maze", "fr": "Labyrinthe"},
        "bfs": {"slide": 1, "en": "breadth", "fr": "largeur"},
        "shortest": {"slide": 1, "en": "shortest", "fr": "plus court"},
        "skip": {"slide": 2, "en": "skip", "fr": "saut"},
        "usage2": {"slide": 2, "en": "usage", "fr": "usage"},
        "cap2": {"slide": 2, "en": "capacity", "fr": "capacité"},
        "never": {"slide": 2, "en": "never", "fr": "jamais"},
        "wavefront": {"slide": 3, "en": "wavefront", "fr": "front"},
        "saturated2": {"slide": 3, "en": "saturated", "fr": "saturée"},
        "green": {"slide": 3, "en": "Green", "fr": "Verts"},
        "detour": {"slide": 4, "en": "detour", "fr": "détour"},
        "feasible": {"slide": 4, "en": "feasible", "fr": "faisable"},
        "sequential": {"slide": 5, "en": "sequentially", "fr": "séquentiellement"},
        "magic": {"slide": 5, "en": "magic", "fr": "magique"},
        "check": {"slide": 6, "en": "check", "fr": "vérif"},
    },
    "pauses": [
        {"after": "@bfs", "sec": 0.8},
        {"after": "@skip", "sec": 0.9},
        {"after": "@wavefront", "sec": 1.4},
        {"after": "@detour", "sec": 1.2},
    ],
    "timeline": [
        {"at": "@bfs", "wires": True},
        {"at": "@wavefront", "split": "00,20,30|10,11,01"},
        {"at": "@wavefront+0.1", "dim": 0.12},
        {"at": "@saturated2+0.6", "dim": 1},
        {"at": "@green", "split": "00,20|10,11,01,21,30,31"},
        {"at": "@detour", "split": "00,20|10,11,01,21,30,31"},  # comma in every group: lone multi-char names parse as chars
        {"at": "@sequential", "dim": 0.12},
    ],
    "show": [
        {"show": "labels", "from": "start", "to": "end", "stagger": 0.25},
        {"show": "chip", "from": "start", "to": "end"},
        {"show": "weights", "from": "@bfs", "to": "end"},
        {"show": "flash", "from": "@wavefront", "to": "@green", "edges": ["10-11", "11-01"]},
        {"show": "flash", "from": "@green", "to": "@detour+1", "edges": ["11-21"]},
        {"show": "flash", "from": "@detour", "to": "@sequential", "edges": ["21-31", "31-30", "30-20"]},
        {"show": "pulse", "from": "@wavefront", "to": "@detour+2", "edges": ["10-20", "10-00", "01-00", "21-20"]},
        {"show": "heavy", "from": "@detour+0.8", "to": "end", "edges": ["10-11", "11-21", "21-31", "31-30", "30-20"]},
    ],
    "overlays": [
        {"from": "start+0.2", "to": "@skip", "x": 4, "y": 6, "type": "headline",
         "text": T("Maze = **BFS** on the GCell graph", "Labyrinthe = **BFS** sur le graphe de GCells")},
        {"from": "@skip", "to": "@usage2+2.4", "x": 4, "y": 6, "type": "term",
         "text": T("Hard skip", "Saut dur"),
         "sub": T("usage ≥ capacity ⇒ the edge is never crossed", "usage ≥ capacité ⇒ l'arête n'est jamais empruntée")},
        {"from": "@wavefront", "to": "@green+0.6", "x": 4, "y": 6, "type": "headline",
         "text": T("The wavefront pours around the top", "Le front d'onde passe par le haut")},
        {"from": "@saturated2", "to": "@green+1", "x": 40, "y": 76, "type": "tag",
         "text": T("!!skipped!! 3/2 on 1,0–2,0", "!!ignorée!! 3/2 sur 1,0–2,0")},
        {"from": "@detour", "to": "@sequential", "x": 4, "y": 6, "type": "headline",
         "text": T("The detour: 6 GCells, **all feasible**", "Le détour : 6 GCells, **toutes faisables**")},
        {"from": "@sequential+0.3", "to": "@check", "x": 4, "y": 28, "type": "compare", "rows": [
            {"tone": "bad", "label": T("L-HV total", "Total L-HV"), "value": "##3##", "note": T("max 2 · 2 edges", "max 2 · 2 arêtes")},
            {"tone": "good", "label": T("maze total", "Total labyrinthe"), "value": "##2##", "note": T("max 1 · 2 edges", "max 1 · 2 arêtes")},
        ]},
        {"from": "@wavefront", "to": "@saturated2+0.6", "x": 32, "y": 20, "type": "question", "q": 0},
        {"from": "@check", "to": "end", "x": 32, "y": 20, "type": "question"},
    ],
    "questions": [
        {"at": "@wavefront+0.1",
         "text": T("The direct edge 1,0–2,0 is saturated (3/2). Will the BFS cross it?", "L'arête directe 1,0–2,0 est saturée (3/2). Le BFS va-t-il la traverser ?"),
         "hint": T("One rule decides.", "Une seule règle décide."),
         "options": [
             {"label": T("Yes, at a high penalty", "Oui, avec une forte pénalité"), "reply": T("Only the legacy soft-penalty engine does that.", "Seul l'ancien moteur à pénalité douce fait ça.")},
             {"label": T("No — it is skipped", "Non — elle est ignorée"), "correct": True, "reply": T("**Skipped.** Watch the red cross appear on that edge.", "**Ignorée.** Regardez la croix rouge sur cette arête.")},
             {"label": T("The search stops", "La recherche s'arrête"), "reply": T("No — the wavefront detours around it.", "Non — le front d'onde la contourne.")},
         ]},
    ],
    "question": {"at": "@check",
                 "text": T("If every edge around the goal is at capacity, the maze router returns…", "Si toutes les arêtes autour du but sont à capacité, le labyrinthe renvoie…"),
                 "hint": T("Think about the queue emptying.", "Pensez à la file qui se vide."),
                 "options": [
                     {"label": T("A random path", "Un chemin au hasard"), "reply": T("No — maze never invents a path.", "Non — le labyrinthe n'invente jamais de chemin.")},
                     {"label": T("A path through a full edge", "Un chemin par une arête pleine"), "reply": T("No — full edges are hard-skipped.", "Non — les arêtes pleines sont ignorées.")},
                     {"label": T("None — no feasible path", "None — aucun chemin faisable"), "correct": True, "reply": T("**None.** The queue empties; part 3 shows the fallback.", "**None.** La file se vide ; la partie 3 montre le repli.")},
                 ]},
    "chapters": [
        {"at": "start", "title": T("Maze routing", "Le labyrinthe")},
        {"at": "@skip", "title": T("The hard-skip rule", "La règle du saut dur")},
        {"at": "@wavefront", "title": T("The wavefront", "Le front d'onde")},
        {"at": "@detour", "title": T("The detour", "Le détour")},
        {"at": "@sequential", "title": T("Sequential totals", "Totaux séquentiels")},
        {"at": "@check", "title": T("Pause and predict", "Pause et prédiction")},
    ],
}
write_part(2, [1, 6], transcript2, sb2)

# ---------------------------------------------------------------- part 3
transcript3 = """# Lesson 06, part 3 — When maze fails, and what comes next

## Slide 1 — When maze fails
Sometimes no feasible path exists. If every edge into the goal is at capacity, the queue empties without reaching the goal. Maze then returns None, meaning no path. A practical router falls back to a pattern route and records the overflow.

## Slide 2 — Hard skip versus soft penalty
Some older engines use a soft penalty instead: a saturated edge costs more, but it can still be crossed. That is the legacy behaviour, kept only as a contrast. Our canonical maze hard-skips, and that is what the quiz asks.

## Slide 3 — When to use maze
Use patterns first; they are instant. When corridors saturate, run maze to detour around them. Rip-up and reroute comes later, in its own lesson. Maze belongs to the global stage.

## Slide 4 — Multi-pin nets
Every demo net so far had two pins. Real nets have many pins. The next lesson builds a star tree from the bounding-box center GCell. That is Lesson seven, and two-pin maze routing does not need it.

## Slide 5 — Wrap up
To recap: maze routing is breadth-first search on the GCell graph with one rule. Skip any edge whose usage is at or above capacity. It finds a shortest feasible path, or None when none exists. Next stop: multi-pin trees in Lesson seven.
"""

sb3 = {
    "pageTitle": T("Lesson 06 · Part 3 — Failure, contrast, handoff", "Leçon 06 · Partie 3 — Échec, contraste, relais"),
    "eyebrow": T("Global routing · Lesson 06 · Part 3 of 3", "Routage global · Leçon 06 · Partie 3 sur 3"),
    "title": T("When maze fails — and what is next", "Quand le labyrinthe échoue — et la suite"),
    "lede": T("None means no feasible path. The handoff to Lesson 07 multi-pin trees is on the last slides.",
              "None signifie aucun chemin faisable. Le relais vers les arbres multi-broches de la leçon 07 est dans les dernières diapos."),
    "note": T("Handoff to Lesson 07 (multi-pin bbox-center star). Lessons 08-11 and detailed A*/via routing are not taught here.",
              "Relais vers la leçon 07 (étoile au centre de la boîte englobante). Les leçons 08-11 et le routage détaillé A*/vias ne sont pas enseignés ici."),
    "anchors": {
        "none": {"slide": 1, "en": "None", "fr": "None"},
        "falls": {"slide": 1, "en": "falls", "fr": "retombe"},
        "soft": {"slide": 2, "en": "soft", "fr": "douce"},
        "legacy": {"slide": 2, "en": "legacy", "fr": "ancien"},
        "canonical": {"slide": 2, "en": "canonical", "fr": "canonique"},
        "patterns": {"slide": 3, "en": "patterns", "fr": "motifs"},
        "global3": {"slide": 3, "en": "global", "fr": "global"},
        "star": {"slide": 4, "en": "star", "fr": "étoile"},
        "seven": {"slide": 4, "en": "seven", "fr": "sept"},
        "recap": {"slide": 5, "en": "recap", "fr": "récap"},
        "rule": {"slide": 5, "en": "rule", "fr": "règle"},
    },
    "pauses": [
        {"after": "@none", "sec": 1.2},
        {"after": "@soft", "sec": 0.9},
        {"after": "@star", "sec": 0.9},
    ],
    "timeline": [
        {"at": "@none", "dim": 0.12},
    ],
    "show": [
        {"show": "labels", "from": "start", "to": "end", "stagger": 0.25},
        {"show": "chip", "from": "start", "to": "end"},
        {"show": "weights", "from": "start", "to": "end"},
        {"show": "pulse", "from": "@none", "to": "@soft", "edges": ["10-20", "20-21", "30-20"]},
    ],
    "overlays": [
        {"from": "start+0.2", "to": "@none", "x": 4, "y": 6, "type": "headline",
         "text": T("When maze fails", "Quand le labyrinthe échoue")},
        {"from": "@none", "to": "@soft", "x": 30, "y": 30, "type": "stamp", "text": T("None", "None")},
        {"from": "@falls", "to": "@soft+1", "x": 4, "y": 80, "type": "tag",
         "text": T("fallback: L-route + record the overflow", "repli : route L + on enregistre le débordement")},
        {"from": "@canonical+0.8", "to": "@patterns", "x": 4, "y": 28, "type": "compare", "rows": [
            {"tone": "good", "label": T("hard-skip (canonical)", "saut dur (canonique)"), "value": T("never crosses", "ne traverse jamais"), "note": T("usage ≥ cap ⇒ skip", "usage ≥ cap ⇒ ignorée")},
            {"tone": "bad", "label": T("soft-penalty (legacy)", "pénalité douce (ancien)"), "value": "cost ##11##", "note": T("still crosses full edges", "traverse quand même")},
        ]},
        {"from": "@patterns", "to": "@star", "x": 4, "y": 6, "type": "headline",
         "text": T("Patterns first — maze when corridors saturate", "Les motifs d'abord — le labyrinthe quand ça sature")},
        {"from": "@star", "to": "@recap", "x": 56, "y": 10, "type": "tag",
         "text": T("Lesson 07: bbox-center **star** for multi-pin nets", "Leçon 07 : **étoile** au centre de la boîte pour les nets multi-broches")},
        {"from": "@recap", "to": "end", "x": 4, "y": 6, "type": "headline",
         "text": T("Maze = BFS + **hard capacity-skip**", "Labyrinthe = BFS + **saut dur de capacité**")},
        {"from": "@soft", "to": "@canonical+1.0", "x": 32, "y": 20, "type": "question", "q": 0},
        {"from": "@rule", "to": "end", "x": 32, "y": 20, "type": "question"},
    ],
    "questions": [
        {"at": "@soft",
         "text": T("A soft-penalty maze can still cross a saturated edge. True or false?", "Un labyrinthe à pénalité douce peut quand même traverser une arête saturée. Vrai ou faux ?"),
         "hint": T("Compare the two engines.", "Comparez les deux moteurs."),
         "options": [
             {"label": T("True — that is the legacy contrast", "Vrai — c'est le contraste ancien"), "correct": True, "reply": T("**True.** Cost 11, but crossable. Ours hard-skips.", "**Vrai.** Coût 11, mais traversable. Le nôtre ignore.")},
             {"label": T("False — soft also skips", "Faux — la version douce ignore aussi"), "reply": T("No — soft only penalises; canonical skips.", "Non — la version douce pénalise seulement ; la version canonique ignore.")},
         ]},
    ],
    "question": {"at": "@rule",
                 "text": T("Maze routing skips edges where…", "Le labyrinthe ignore les arêtes où…"),
                 "hint": T("The quiz question of this lesson.", "La question du quiz de cette leçon."),
                 "options": [
                     {"label": T("usage is at or above capacity", "l'usage est ≥ à la capacité"), "correct": True, "reply": T("**usage ≥ capacity.** Exactly quiz Q1.", "**usage ≥ capacité.** Exactement la question 1 du quiz.")},
                     {"label": T("usage is zero", "l'usage est nul"), "reply": T("Empty edges are the cheapest, never skipped.", "Les arêtes vides sont les moins chères, jamais ignorées.")},
                     {"label": T("the pins coincide", "les broches coïncident"), "reply": T("Coincident pins need no edge at all.", "Des broches confondues n'ont besoin d'aucune arête.")},
                 ]},
    "chapters": [
        {"at": "start", "title": T("When maze fails", "Quand le labyrinthe échoue")},
        {"at": "@soft", "title": T("Hard skip vs soft penalty", "Saut dur vs pénalité douce")},
        {"at": "@patterns", "title": T("When to use maze", "Quand utiliser le labyrinthe")},
        {"at": "@star", "title": T("Multi-pin nets — Lesson 07", "Nets multi-broches — Leçon 07")},
        {"at": "@recap", "title": T("Wrap up", "Récapitulatif")},
    ],
}
write_part(3, [1, 5], transcript3, sb3)

print("done")
