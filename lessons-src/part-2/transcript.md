# Lesson 06, part 2 — BFS wavefront with a hard capacity-skip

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
