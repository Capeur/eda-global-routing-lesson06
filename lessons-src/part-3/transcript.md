# Lesson 06, part 3 — When maze fails, and what comes next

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
