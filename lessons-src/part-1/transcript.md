# Lesson 06, part 1 — From patterns to maze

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
