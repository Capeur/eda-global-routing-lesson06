"""Canonical global-routing core for Lesson 06 (maze routing on GCells).

0-DELTA parity target with shared/global-routing-core.js. Semantics follow the
eda-learning reference `courses/learn_global_routing/common/{grutil,solvers}.py`
with two parity fixes applied on BOTH sides:

  * maze_route is a BFS that HARD-SKIPS edges with usage >= capacity and
    returns None when no feasible path exists (matches Lesson 06 quiz Q1);
  * multipin star center is the bbox center (min+max)//2 and the Z midpoint is
    (a+b)//2 (floor) -- identical tie-breaking in JS and Python.

Standard instance: tiny_gr.json (4x2 GCells over a 12x8 chip, edge capacity 2,
six nets, spread placement).
"""
from __future__ import annotations

import json
import math
from collections import deque
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

GCell = Tuple[int, int]
Edge = Tuple[GCell, GCell]

CHIP_W = 12
CHIP_H = 8
GCELL_NX = 4
GCELL_NY = 2
CELL_W = 3
CELL_H = 4
EDGE_CAPACITY = 2

CELLS = ["A", "B", "C", "D", "E", "F"]
NETS: List[List[str]] = [
    ["A", "B"],
    ["C", "D"],
    ["A", "C"],
    ["B", "D"],
    ["A", "B", "C", "D"],
    ["E", "F"],
]

# Spread placement (identical to common/tiny_gr.json in eda-learning).
PLACEMENT: Dict[str, Dict[str, float]] = {
    "A": {"x": 1, "y": 1},
    "B": {"x": 8, "y": 1},
    "C": {"x": 1, "y": 5},
    "D": {"x": 8, "y": 5},
    "E": {"x": 5, "y": 3},
    "F": {"x": 6, "y": 3},
}

# Center cluster — hot corridors for overflow demos.
CLUSTER_SEED: Dict[str, Dict[str, float]] = {
    "A": {"x": 4, "y": 2},
    "B": {"x": 5, "y": 2},
    "C": {"x": 4, "y": 3},
    "D": {"x": 5, "y": 3},
    "E": {"x": 4.5, "y": 2.5},
    "F": {"x": 5.5, "y": 2.5},
}


def load_tiny_gr(path: str | Path | None = None) -> dict:
    if path is None:
        path = Path(__file__).resolve().parent / "tiny_gr.json"
    return json.loads(Path(path).read_text(encoding="utf-8"))


def cell_gcell(x: float, y: float) -> GCell:
    i = max(0, min(GCELL_NX - 1, math.floor(x / CELL_W)))
    j = max(0, min(GCELL_NY - 1, math.floor(y / CELL_H)))
    return (i, j)


def gcell_key(g: GCell) -> str:
    return f"{g[0]},{g[1]}"


def edge_key(a: GCell, b: GCell) -> Edge:
    return tuple(sorted((a, b)))  # type: ignore[return-value]


def edge_key_str(a: GCell, b: GCell) -> str:
    ka, kb = gcell_key(a), gcell_key(b)
    return f"{ka}|{kb}" if ka < kb else f"{kb}|{ka}"


def all_edges() -> List[Edge]:
    edges: List[Edge] = []
    for j in range(GCELL_NY):
        for i in range(GCELL_NX - 1):
            edges.append(edge_key((i, j), (i + 1, j)))
    for i in range(GCELL_NX):
        for j in range(GCELL_NY - 1):
            edges.append(edge_key((i, j), (i, j + 1)))
    return edges


def all_edge_keys() -> List[str]:
    return [edge_key_str(a, b) for a, b in all_edges()]


def neighbors(g: GCell) -> List[GCell]:
    """Fixed expansion order: +i, -i, +j, -j (identical in JS for tie-breaks)."""
    i, j = g
    out: List[GCell] = []
    if i + 1 < GCELL_NX:
        out.append((i + 1, j))
    if i > 0:
        out.append((i - 1, j))
    if j + 1 < GCELL_NY:
        out.append((i, j + 1))
    if j > 0:
        out.append((i, j - 1))
    return out


def _walk_h(path: List[GCell], i0: int, i1: int, j: int) -> None:
    if i0 == i1:
        return
    step = 1 if i1 > i0 else -1
    i = i0
    while i != i1:
        i += step
        path.append((i, j))


def _walk_v(path: List[GCell], i: int, j0: int, j1: int) -> None:
    if j0 == j1:
        return
    step = 1 if j1 > j0 else -1
    j = j0
    while j != j1:
        j += step
        path.append((i, j))


def l_route(a: GCell, b: GCell, prefer: str = "HV") -> List[GCell]:
    if a == b:
        return [a]
    ai, aj = a
    bi, bj = b
    path: List[GCell] = [a]
    if prefer.upper() == "HV":
        _walk_h(path, ai, bi, aj)
        _walk_v(path, bi, aj, bj)
    else:
        _walk_v(path, ai, aj, bj)
        _walk_h(path, ai, bi, bj)
    return path


def z_route(a: GCell, b: GCell, prefer: str = "HZ") -> List[GCell]:
    """Z-route via the midpoint column/row; midpoint is (a+b)//2 = floor (parity fix)."""
    ai, aj = a
    bi, bj = b
    if ai == bi or aj == bj:
        return l_route(a, b, "HV" if prefer.upper().startswith("H") else "VH")
    path: List[GCell] = [a]
    if prefer.upper() == "HZ":
        mid_i = (ai + bi) // 2  # floor — canonical tie-break
        _walk_h(path, ai, mid_i, aj)
        _walk_v(path, mid_i, aj, bj)
        _walk_h(path, mid_i, bi, bj)
    else:
        mid_j = (aj + bj) // 2
        _walk_v(path, ai, aj, mid_j)
        _walk_h(path, ai, bi, mid_j)
        _walk_v(path, bi, mid_j, bj)
    return path


def maze_route(
    a: GCell,
    b: GCell,
    usage: Mapping[Edge, int],
    cap: int = EDGE_CAPACITY,
) -> Optional[List[GCell]]:
    """Canonical BFS maze route: HARD-SKIP every edge with usage >= cap.

    Returns the shortest feasible path, or None when no feasible path exists.
    """
    if a == b:
        return [a]
    queue: deque = deque([(a, [a])])
    visited = {a}
    while queue:
        cur, path = queue.popleft()
        for nb in neighbors(cur):
            e = edge_key(cur, nb)
            if usage.get(e, 0) >= cap:
                continue  # congested edge: skipped, never traversed
            if nb == b:
                return path + [nb]
            if nb not in visited:
                visited.add(nb)
                queue.append((nb, path + [nb]))
    return None


def maze_route_trace(
    a: GCell,
    b: GCell,
    usage: Mapping[Edge, int],
    cap: int = EDGE_CAPACITY,
) -> Dict[str, Any]:
    """BFS with an event trace, for the lab's wavefront stepper.

    events: ordered list of {type: "visit"|"skip"|"goal", cell?, edge?}; path is the
    final feasible path (or None); skipped lists edges rejected because usage >= cap.
    """
    events: List[Dict[str, Any]] = []
    if a == b:
        return {"path": [gcell_key(a)], "events": [{"type": "goal", "cell": gcell_key(a)}], "skipped": [], "visited": [gcell_key(a)]}
    queue: deque = deque([(a, [a])])
    visited = {a}
    visited_order: List[GCell] = [a]  # insertion order, like the JS Set
    events.append({"type": "visit", "cell": gcell_key(a)})
    path: Optional[List[GCell]] = None
    while queue:
        cur, p = queue.popleft()
        for nb in neighbors(cur):
            e = edge_key(cur, nb)
            if usage.get(e, 0) >= cap:
                events.append({"type": "skip", "edge": edge_key_str(cur, nb), "from": gcell_key(cur), "to": gcell_key(nb)})
                continue
            if nb == b:
                path = p + [nb]
                events.append({"type": "goal", "cell": gcell_key(nb), "edge": edge_key_str(cur, nb)})
                queue.clear()
                break
            if nb not in visited:
                visited.add(nb)
                visited_order.append(nb)
                events.append({"type": "visit", "cell": gcell_key(nb), "edge": edge_key_str(cur, nb), "from": gcell_key(cur)})
                queue.append((nb, p + [nb]))
    skipped = sorted({ev["edge"] for ev in events if ev["type"] == "skip"})
    return {
        "path": [gcell_key(g) for g in path] if path else None,
        "events": events,
        "skipped": skipped,
        "visited": [gcell_key(g) for g in visited_order],
    }


def maze_route_soft(
    a: GCell,
    b: GCell,
    usage: Mapping[Edge, int],
    cap: int = EDGE_CAPACITY,
) -> List[GCell]:
    """LEGACY soft-penalty maze (the old browser engine): Dijkstra with
    cost 1 + 10*(u-cap+1) on saturated edges. Kept ONLY as a teaching contrast;
    the canonical maze_route hard-skips. Falls back to L-HV if unreachable."""
    import heapq

    if a == b:
        return [a]
    dist = {a: 0}
    prev: Dict[GCell, GCell] = {}
    pq = [(0, a)]
    while pq:
        d, cur = heapq.heappop(pq)
        if d > dist.get(cur, math.inf):
            continue
        if cur == b:
            break
        for nb in neighbors(cur):
            u = usage.get(edge_key(cur, nb), 0)
            w = 1 + 10 * (u - cap + 1) if u >= cap else 1
            nd = d + w
            if nd < dist.get(nb, math.inf):
                dist[nb] = nd
                prev[nb] = cur
                heapq.heappush(pq, (nd, nb))
    if b not in dist:
        return l_route(a, b, "HV")
    path = [b]
    while path[-1] != a:
        path.append(prev[path[-1]])
    path.reverse()
    return path


def bbox_center(pins: Sequence[GCell]) -> GCell:
    """Canonical multipin star center: (min+max)//2 per axis (parity fix)."""
    is_ = [p[0] for p in pins]
    js_ = [p[1] for p in pins]
    return (min(is_) + max(is_)) // 2, (min(js_) + max(js_)) // 2


def multipin_star(pins: Sequence[GCell], prefer: str = "HV") -> Dict[str, Any]:
    if not pins:
        return {"center": None, "paths": []}
    center = bbox_center(pins)
    return {"center": center, "paths": [l_route(center, p, prefer) for p in pins]}


def path_to_edges(path: Sequence[GCell]) -> List[Edge]:
    return [edge_key(path[k], path[k + 1]) for k in range(len(path) - 1)]


def path_to_edge_keys(path: Sequence[GCell]) -> List[str]:
    return [edge_key_str(path[k], path[k + 1]) for k in range(len(path) - 1)]


def terminals_from_positions(positions: Mapping[str, Mapping[str, float]]) -> Dict[str, GCell]:
    return {cid: cell_gcell(float(p["x"]), float(p["y"])) for cid, p in positions.items()}


def add_route_usage(usage: Dict[Edge, int], paths: Sequence[Sequence[GCell]]) -> Dict[Edge, int]:
    for path in paths:
        for e in path_to_edges(path):
            usage[e] = usage.get(e, 0) + 1
    return usage


def usage_from_routes(routes: Sequence[Mapping[str, Any]]) -> Dict[Edge, int]:
    usage: Dict[Edge, int] = {}
    for r in routes:
        add_route_usage(usage, r["paths"])
    return usage


def subtract_route_usage(usage: Dict[Edge, int], paths: Sequence[Sequence[GCell]]) -> None:
    for path in paths:
        for e in path_to_edges(path):
            if e in usage:
                usage[e] -= 1
                if usage[e] <= 0:
                    usage.pop(e, None)


def route_all_l(nets: Sequence[Sequence[str]], terminals: Mapping[str, GCell], prefer: str = "HV") -> List[Dict[str, Any]]:
    routes: List[Dict[str, Any]] = []
    for net_index, net in enumerate(nets):
        pins = [terminals[c] for c in net if c in terminals]
        if len(pins) < 2:
            continue
        if len(pins) == 2:
            routes.append({"netIndex": net_index, "net": list(net), "paths": [l_route(pins[0], pins[1], prefer)]})
        else:
            star = multipin_star(pins, "HV" if "vh" not in prefer.lower() else "VH")
            routes.append({"netIndex": net_index, "net": list(net), "center": star["center"], "paths": star["paths"]})
    return routes


def route_all_maze(nets: Sequence[Sequence[str]], terminals: Mapping[str, GCell], cap: int = EDGE_CAPACITY) -> List[Dict[str, Any]]:
    """Sequential maze routing in net order. 2-pin nets: BFS hard-skip maze
    (fallback L-HV when infeasible). Multi-pin nets: bbox-center star with L legs
    (the star itself is Lesson 07's topic; here it just deposits usage)."""
    usage: Dict[Edge, int] = {}
    routes: List[Dict[str, Any]] = []
    for net_index, net in enumerate(nets):
        pins = [terminals[c] for c in net if c in terminals]
        if len(pins) < 2:
            continue
        if len(pins) == 2:
            path = maze_route(pins[0], pins[1], usage, cap)
            if path is None:
                path = l_route(pins[0], pins[1], "HV")
            paths = [path]
        else:
            star = multipin_star(pins, "HV")
            paths = star["paths"]
            routes.append({"netIndex": net_index, "net": list(net), "center": star["center"], "paths": paths})
            add_route_usage(usage, paths)
            continue
        routes.append({"netIndex": net_index, "net": list(net), "paths": paths})
        add_route_usage(usage, paths)
    return routes


def edge_overflow(usage: Mapping[Edge, int], cap: int = EDGE_CAPACITY) -> Dict[str, Any]:
    total = 0
    mx = 0
    count = 0
    per_edge: Dict[str, int] = {}
    for e in all_edges():
        ov = max(0, usage.get(e, 0) - cap)
        per_edge[edge_key_str(*e)] = ov
        total += ov
        if ov > mx:
            mx = ov
        if ov > 0:
            count += 1
    return {"total": total, "max": mx, "count": count, "perEdge": per_edge}


def _net_overflow(edges: Sequence[Edge], usage: Mapping[Edge, int], cap: int) -> int:
    return sum(max(0, usage.get(e, 0) - cap) for e in edges)


def ripup_reroute(
    routes: Sequence[Mapping[str, Any]],
    usage: Dict[Edge, int],
    cap: int,
    nets: Sequence[Sequence[str]],
    terminals: Mapping[str, GCell],
) -> Dict[Edge, int]:
    """One rip-up pass (canonical, matches solvers.py): rip the single worst net
    by net overflow, reroute it with maze (2-pin, L-VH fallback) or VH star."""
    if not routes:
        return dict(usage)
    u = dict(usage)
    edges_by_index = {r["netIndex"]: [e for p in r["paths"] for e in path_to_edges(p)] for r in routes}
    worst_idx = None
    worst_ov = -1
    for r in routes:  # ascending order; strict > keeps the FIRST maximum, like Python max()
        ov = _net_overflow(edges_by_index[r["netIndex"]], u, cap)
        if ov > worst_ov:
            worst_ov = ov
            worst_idx = r["netIndex"]
    if worst_idx is None:
        return u
    for e in edges_by_index[worst_idx]:
        u[e] = u.get(e, 0) - 1
        if u.get(e, 0) <= 0:
            u.pop(e, None)
    net = nets[worst_idx]
    pins = [terminals[c] for c in net if c in terminals]
    if len(pins) < 2:
        return u
    if len(pins) == 2:
        path = maze_route(pins[0], pins[1], u, cap)
        new_edges = path_to_edges(path) if path else path_to_edges(l_route(pins[0], pins[1], "VH"))
    else:
        star = multipin_star(pins, "VH")
        new_edges = [e for p in star["paths"] for e in path_to_edges(p)]
    for e in new_edges:
        u[e] = u.get(e, 0) + 1
    return u


def net_bbox(net: Sequence[str], positions: Mapping[str, Mapping[str, float]]) -> Dict[str, float]:
    xs = [float(positions[c]["x"]) for c in net if c in positions]
    ys = [float(positions[c]["y"]) for c in net if c in positions]
    if not xs:
        return {"x0": 0, "y0": 0, "x1": 0, "y1": 0}
    return {"x0": min(xs), "y0": min(ys), "x1": max(xs), "y1": max(ys)}


def hpwl(net: Sequence[str], positions: Mapping[str, Mapping[str, float]]) -> float:
    b = net_bbox(net, positions)
    return (b["x1"] - b["x0"]) + (b["y1"] - b["y0"])


def total_hpwl(positions: Mapping[str, Mapping[str, float]], nets: Sequence[Sequence[str]] = NETS) -> float:
    return sum(hpwl(n, positions) for n in nets)


def compute_goldens() -> Dict[str, Any]:
    """Canonical goldens on tiny_gr.json (spread placement, cap 2, six nets)."""
    data = load_tiny_gr()
    cap = int(data.get("edge_capacity", EDGE_CAPACITY))
    term = terminals_from_positions(data["placement"])
    lhv = route_all_l(data["nets"], term, "HV")
    lvh = route_all_l(data["nets"], term, "VH")
    mz = route_all_maze(data["nets"], term, cap)
    ov_lhv = edge_overflow(usage_from_routes(lhv), cap)
    ov_lvh = edge_overflow(usage_from_routes(lvh), cap)
    ov_mz = edge_overflow(usage_from_routes(mz), cap)
    cluster_term = terminals_from_positions(CLUSTER_SEED)
    ov_cl = edge_overflow(usage_from_routes(route_all_l(data["nets"], cluster_term, "HV")), cap)
    # saturated-edge detour: net5 E(1,0)->F(2,0) under the sequential usage left
    # by nets 0..4 (edges (1,0)-(2,0), (0,0)-(1,0) at usage 3, (2,1)-(2,0),
    # (0,0)-(0,1) at cap) — the hard-skip BFS must take the long way around:
    # (1,0)->(1,1)->(2,1)->(3,1)->(3,0)->(2,0)
    prefix_usage = usage_from_routes(route_all_maze(data["nets"][:5], term, cap))
    detour = maze_route((1, 0), (2, 0), prefix_usage, cap)
    # infeasible: every edge at capacity -> None
    full = {e: cap for e in all_edges()}
    infeasible = maze_route((0, 0), (3, 1), full, cap)
    return {
        "edgeCapacity": cap,
        "gcellNx": GCELL_NX,
        "gcellNy": GCELL_NY,
        "edgeCount": len(all_edges()),
        "terminals": {k: list(v) for k, v in term.items()},
        "spreadLhvTotalOv": ov_lhv["total"],
        "spreadLhvMaxOv": ov_lhv["max"],
        "spreadLvhTotalOv": ov_lvh["total"],
        "spreadLvhMaxOv": ov_lvh["max"],
        "mazeSpreadTotalOv": ov_mz["total"],
        "mazeSpreadMaxOv": ov_mz["max"],
        "mazeSpreadCountOv": ov_mz["count"],
        "clusterLhvTotalOv": ov_cl["total"],
        "spreadHpwl": total_hpwl(data["placement"], data["nets"]),
        "mazePaths": [[gcell_key(g) for g in p] for r in mz for p in r["paths"]],
        "lhvPaths": [[gcell_key(g) for g in p] for r in lhv for p in r["paths"]],
        "mazeUsage": {edge_key_str(*e): u for e, u in sorted(usage_from_routes(mz).items())},
        "lhvUsage": {edge_key_str(*e): u for e, u in sorted(usage_from_routes(lhv).items())},
        "detour_E_F_sequential": [gcell_key(g) for g in detour] if detour else None,
        "infeasibleReturnsNone": infeasible is None,
        "zMidFloor": [gcell_key(g) for g in z_route((0, 0), (3, 1), "HZ")],
        "starCenterNet4": list(multipin_star([term["A"], term["B"], term["C"], term["D"]])["center"]),
    }


if __name__ == "__main__":
    print(json.dumps(compute_goldens(), indent=1))
