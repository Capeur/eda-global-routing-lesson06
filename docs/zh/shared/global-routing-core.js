/**
 * Canonical global-routing core for Lesson 06 (maze routing on GCells).
 * Pure ES module — no DOM — so Node and the browser run identical code.
 *
 * 0-DELTA parity with shared/gr_core.py:
 *   * mazeRoute = BFS that HARD-SKIPS edges with usage >= cap, returns null when
 *     no feasible path exists (Lesson 06 quiz Q1 semantics);
 *   * multipin star center = bbox center (min+max)>>1 per axis;
 *   * Z midpoint = floor((a+b)/2);
 *   * ripupReroute = one pass, worst net by net overflow (first max on ties).
 * mazeRouteSoft (legacy soft-penalty Dijkstra) is exported ONLY as a teaching
 * contrast toggle; the canonical default everywhere is the hard-skip BFS.
 */

export const CHIP_W = 12;
export const CHIP_H = 8;
export const GCELL_NX = 4;
export const GCELL_NY = 2;
export const CELL_W = 3;
export const CELL_H = 4;
export const EDGE_CAPACITY = 2;

export const CELLS = ["A", "B", "C", "D", "E", "F"];
export const NETS = [
  ["A", "B"],
  ["C", "D"],
  ["A", "C"],
  ["B", "D"],
  ["A", "B", "C", "D"],
  ["E", "F"],
];

export const PLACEMENT = {
  A: { x: 1, y: 1 },
  B: { x: 8, y: 1 },
  C: { x: 1, y: 5 },
  D: { x: 8, y: 5 },
  E: { x: 5, y: 3 },
  F: { x: 6, y: 3 },
};

export const CLUSTER_SEED = {
  A: { x: 4, y: 2 },
  B: { x: 5, y: 2 },
  C: { x: 4, y: 3 },
  D: { x: 5, y: 3 },
  E: { x: 4.5, y: 2.5 },
  F: { x: 5.5, y: 2.5 },
};

export function clonePositions(pos) {
  const out = {};
  for (const [id, p] of Object.entries(pos)) out[id] = { x: p.x, y: p.y };
  return out;
}

export function cellGcell(x, y) {
  const i = Math.max(0, Math.min(GCELL_NX - 1, Math.floor(x / CELL_W)));
  const j = Math.max(0, Math.min(GCELL_NY - 1, Math.floor(y / CELL_H)));
  return { i, j };
}

export function gcellKey(g) {
  return `${g.i},${g.j}`;
}

export function gcellFromKey(k) {
  const [i, j] = k.split(",").map(Number);
  return { i, j };
}

/** Canonical edge id: "i,j|i,j" with the lexicographically smaller key first. */
export function edgeKey(a, b) {
  const ka = gcellKey(a);
  const kb = gcellKey(b);
  return ka < kb ? `${ka}|${kb}` : `${kb}|${ka}`;
}

export function parseEdgeKey(ek) {
  const [a, b] = ek.split("|");
  return [gcellFromKey(a), gcellFromKey(b)];
}

export function allEdges() {
  const edges = [];
  for (let j = 0; j < GCELL_NY; j++) {
    for (let i = 0; i < GCELL_NX - 1; i++) edges.push(edgeKey({ i, j }, { i: i + 1, j }));
  }
  for (let i = 0; i < GCELL_NX; i++) {
    for (let j = 0; j < GCELL_NY - 1; j++) edges.push(edgeKey({ i, j }, { i, j: j + 1 }));
  }
  return edges;
}

/** Fixed expansion order: +i, -i, +j, -j (identical to Python for tie-breaks). */
export function neighbors(g) {
  const out = [];
  for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    const ni = g.i + di;
    const nj = g.j + dj;
    if (ni >= 0 && ni < GCELL_NX && nj >= 0 && nj < GCELL_NY) out.push({ i: ni, j: nj });
  }
  return out;
}

function sameG(a, b) {
  return a.i === b.i && a.j === b.j;
}

function walkH(path, i0, i1, j) {
  if (i0 === i1) return;
  const step = i1 > i0 ? 1 : -1;
  let i = i0;
  while (i !== i1) {
    i += step;
    path.push({ i, j });
  }
}

function walkV(path, i, j0, j1) {
  if (j0 === j1) return;
  const step = j1 > j0 ? 1 : -1;
  let j = j0;
  while (j !== j1) {
    j += step;
    path.push({ i, j });
  }
}

export function lRoute(a, b, prefer = "HV") {
  if (sameG(a, b)) return [{ ...a }];
  const path = [{ ...a }];
  if (prefer.toUpperCase() === "HV") {
    walkH(path, a.i, b.i, a.j);
    walkV(path, b.i, a.j, b.j);
  } else {
    walkV(path, a.i, a.j, b.j);
    walkH(path, a.i, b.i, b.j);
  }
  return path;
}

/** Z-route; midpoint column/row is floor((a+b)/2) — canonical tie-break. */
export function zRoute(a, b, prefer = "HZ") {
  if (sameG(a, b)) return [{ ...a }];
  if (a.i === b.i || a.j === b.j) {
    return lRoute(a, b, prefer.toUpperCase().startsWith("H") ? "HV" : "VH");
  }
  const path = [{ ...a }];
  if (prefer.toUpperCase() === "HZ") {
    const midI = Math.floor((a.i + b.i) / 2);
    walkH(path, a.i, midI, a.j);
    walkV(path, midI, a.j, b.j);
    walkH(path, midI, b.i, b.j);
  } else {
    const midJ = Math.floor((a.j + b.j) / 2);
    walkV(path, a.i, a.j, midJ);
    walkH(path, a.i, b.i, midJ);
    walkV(path, b.i, midJ, b.j);
  }
  return path;
}

/**
 * Canonical maze route: BFS, HARD-SKIP edges with usage >= cap.
 * Returns the shortest feasible path, or null when infeasible.
 */
export function mazeRoute(a, b, usage = {}, cap = EDGE_CAPACITY) {
  if (sameG(a, b)) return [{ ...a }];
  const queue = [[a, [{ ...a }]]];
  const visited = new Set([gcellKey(a)]);
  while (queue.length) {
    const [cur, path] = queue.shift();
    for (const nb of neighbors(cur)) {
      const e = edgeKey(cur, nb);
      if ((usage[e] || 0) >= cap) continue; // congested edge: skipped, never traversed
      if (sameG(nb, b)) return path.concat([{ ...nb }]);
      const nk = gcellKey(nb);
      if (!visited.has(nk)) {
        visited.add(nk);
        queue.push([nb, path.concat([{ ...nb }])]);
      }
    }
  }
  return null;
}

/** BFS with an event trace — drives the lab's wavefront stepper. */
export function mazeRouteTrace(a, b, usage = {}, cap = EDGE_CAPACITY) {
  const events = [];
  if (sameG(a, b)) {
    return { path: [gcellKey(a)], events: [{ type: "goal", cell: gcellKey(a) }], skipped: [], visited: [gcellKey(a)] };
  }
  const queue = [[a, [{ ...a }]]];
  const visited = new Set([gcellKey(a)]);
  events.push({ type: "visit", cell: gcellKey(a) });
  let path = null;
  outer: while (queue.length) {
    const [cur, p] = queue.shift();
    for (const nb of neighbors(cur)) {
      const e = edgeKey(cur, nb);
      if ((usage[e] || 0) >= cap) {
        events.push({ type: "skip", edge: e, from: gcellKey(cur), to: gcellKey(nb) });
        continue;
      }
      if (sameG(nb, b)) {
        path = p.concat([{ ...nb }]);
        events.push({ type: "goal", cell: gcellKey(nb), edge: e });
        break outer;
      }
      const nk = gcellKey(nb);
      if (!visited.has(nk)) {
        visited.add(nk);
        events.push({ type: "visit", cell: nk, edge: e, from: gcellKey(cur) });
        queue.push([nb, p.concat([{ ...nb }])]);
      }
    }
  }
  const skipped = [...new Set(events.filter((e) => e.type === "skip").map((e) => e.edge))].sort();
  return {
    path: path ? path.map(gcellKey) : null,
    events,
    skipped,
    visited: [...visited],
  };
}

/**
 * LEGACY soft-penalty maze (old eda-learning browser engine): Dijkstra with
 * cost 1 + 10*(u-cap+1) on saturated edges — it still crosses them.
 * Teaching contrast ONLY; canonical mazeRoute hard-skips.
 */
export function mazeRouteSoft(a, b, usage = {}, cap = EDGE_CAPACITY) {
  if (sameG(a, b)) return [{ ...a }];
  const dist = new Map([[gcellKey(a), 0]]);
  const prev = new Map();
  const open = [{ k: gcellKey(a), d: 0 }];
  while (open.length) {
    open.sort((x, y) => x.d - y.d);
    const { k, d } = open.shift();
    if (d > (dist.get(k) ?? Infinity)) continue;
    if (k === gcellKey(b)) break;
    const cur = gcellFromKey(k);
    for (const nb of neighbors(cur)) {
      const nk = gcellKey(nb);
      const u = usage[edgeKey(cur, nb)] || 0;
      const w = u >= cap ? 1 + 10 * (u - cap + 1) : 1;
      const nd = d + w;
      if (dist.get(nk) == null || nd < dist.get(nk)) {
        dist.set(nk, nd);
        prev.set(nk, k);
        open.push({ k: nk, d: nd });
      }
    }
  }
  if (!dist.has(gcellKey(b))) return lRoute(a, b, "HV");
  const keys = [];
  for (let cur = gcellKey(b); cur; cur = prev.get(cur)) keys.push(cur);
  keys.reverse();
  return keys.map(gcellFromKey);
}

/** Canonical multipin star center: bbox center (min+max)>>1 per axis. */
export function bboxCenter(pins) {
  const is = pins.map((p) => p.i);
  const js = pins.map((p) => p.j);
  return { i: (Math.min(...is) + Math.max(...is)) >> 1, j: (Math.min(...js) + Math.max(...js)) >> 1 };
}

export function multipinStar(pins, prefer = "HV") {
  if (!pins.length) return { center: null, paths: [] };
  const center = bboxCenter(pins);
  return { center, paths: pins.map((p) => lRoute(center, p, prefer)) };
}

export function pathEdges(path) {
  const edges = [];
  for (let k = 0; k < path.length - 1; k++) edges.push(edgeKey(path[k], path[k + 1]));
  return edges;
}

export function terminalsFromPositions(positions) {
  const t = {};
  for (const id of Object.keys(positions)) {
    if (positions[id]) t[id] = cellGcell(positions[id].x, positions[id].y);
  }
  return t;
}

export function addRouteUsage(usage, paths) {
  for (const path of paths) {
    for (const ek of pathEdges(path)) usage[ek] = (usage[ek] || 0) + 1;
  }
  return usage;
}

export function usageFromRoutes(routes) {
  const usage = {};
  for (const r of routes) addRouteUsage(usage, r.paths);
  return usage;
}

export function subtractRouteUsage(usage, paths) {
  for (const path of paths) {
    for (const ek of pathEdges(path)) {
      if (ek in usage) {
        usage[ek] -= 1;
        if (usage[ek] <= 0) delete usage[ek];
      }
    }
  }
}

export function routeAllL(nets, terminals, prefer = "HV") {
  const routes = [];
  nets.forEach((net, netIndex) => {
    const pins = net.filter((c) => terminals[c]).map((c) => terminals[c]);
    if (pins.length < 2) return;
    if (pins.length === 2) {
      routes.push({ netIndex, net: [...net], paths: [lRoute(pins[0], pins[1], prefer)] });
    } else {
      const star = multipinStar(pins, prefer.toLowerCase().includes("vh") ? "VH" : "HV");
      routes.push({ netIndex, net: [...net], center: star.center, paths: star.paths });
    }
  });
  return routes;
}

/** Sequential maze routing in net order (2-pin: hard-skip BFS, L-HV fallback). */
export function routeAllMaze(nets, terminals, cap = EDGE_CAPACITY) {
  const usage = {};
  const routes = [];
  nets.forEach((net, netIndex) => {
    const pins = net.filter((c) => terminals[c]).map((c) => terminals[c]);
    if (pins.length < 2) return;
    let paths;
    let center;
    if (pins.length === 2) {
      const path = mazeRoute(pins[0], pins[1], usage, cap);
      paths = [path || lRoute(pins[0], pins[1], "HV")];
    } else {
      const star = multipinStar(pins, "HV");
      center = star.center;
      paths = star.paths;
    }
    routes.push({ netIndex, net: [...net], center, paths });
    addRouteUsage(usage, paths);
  });
  return routes;
}

export function edgeOverflow(usage, cap = EDGE_CAPACITY) {
  let total = 0;
  let max = 0;
  let count = 0;
  const perEdge = {};
  for (const ek of allEdges()) {
    const ov = Math.max(0, (usage[ek] || 0) - cap);
    perEdge[ek] = ov;
    total += ov;
    if (ov > max) max = ov;
    if (ov > 0) count++;
  }
  return { total, max, count, perEdge };
}

function netOverflow(edges, usage, cap) {
  return edges.reduce((s, e) => s + Math.max(0, (usage[e] || 0) - cap), 0);
}

/** One rip-up pass: rip the single worst net (first max on ties), reroute with
 *  maze (2-pin, L-VH fallback) or a VH star. Mirrors gr_core.py exactly. */
export function ripupReroute(routes, usage, cap, terminals, nets = NETS) {
  if (!routes.length) return { ...usage };
  const u = { ...usage };
  const edgesByIndex = {};
  for (const r of routes) edgesByIndex[r.netIndex] = r.paths.flatMap(pathEdges);
  let worstIdx = null;
  let worstOv = -1;
  for (const r of routes) { // ascending; strict > keeps the FIRST maximum
    const ov = netOverflow(edgesByIndex[r.netIndex], u, cap);
    if (ov > worstOv) {
      worstOv = ov;
      worstIdx = r.netIndex;
    }
  }
  for (const e of edgesByIndex[worstIdx]) {
    u[e] = (u[e] || 0) - 1;
    if (u[e] <= 0) delete u[e];
  }
  const net = nets[worstIdx];
  const pins = net.filter((c) => terminals[c]).map((c) => terminals[c]);
  if (pins.length < 2) return u;
  let newEdges;
  if (pins.length === 2) {
    const path = mazeRoute(pins[0], pins[1], u, cap);
    newEdges = path ? pathEdges(path) : pathEdges(lRoute(pins[0], pins[1], "VH"));
  } else {
    const star = multipinStar(pins, "VH");
    newEdges = star.paths.flatMap(pathEdges);
  }
  for (const e of newEdges) u[e] = (u[e] || 0) + 1;
  return u;
}

export function netBBox(net, positions) {
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (const id of net) {
    const p = positions[id];
    if (!p) continue;
    minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
    minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
  }
  if (!Number.isFinite(minX)) return { x0: 0, y0: 0, x1: 0, y1: 0 };
  return { x0: minX, y0: minY, x1: maxX, y1: maxY };
}

export function hpwl(net, positions) {
  const b = netBBox(net, positions);
  return (b.x1 - b.x0) + (b.y1 - b.y0);
}

export function totalHpwl(positions, nets = NETS) {
  return nets.reduce((s, n) => s + hpwl(n, positions), 0);
}

/** Canonical goldens on tiny_gr.json (spread placement, cap 2, six nets).
 *  Computed at module load so JS and Python can never drift apart. */
export function computeGoldens() {
  const cap = EDGE_CAPACITY;
  const term = terminalsFromPositions(PLACEMENT);
  const lhv = routeAllL(NETS, term, "HV");
  const lvh = routeAllL(NETS, term, "VH");
  const mz = routeAllMaze(NETS, term, cap);
  const ovLhv = edgeOverflow(usageFromRoutes(lhv), cap);
  const ovLvh = edgeOverflow(usageFromRoutes(lvh), cap);
  const ovMz = edgeOverflow(usageFromRoutes(mz), cap);
  const clusterTerm = terminalsFromPositions(CLUSTER_SEED);
  const ovCl = edgeOverflow(usageFromRoutes(routeAllL(NETS, clusterTerm, "HV")), cap);
  // saturated-edge detour: net5 E(1,0)->F(2,0) under the sequential usage left by
  // nets 0..4 — hard-skip BFS takes (1,0)->(1,1)->(2,1)->(3,1)->(3,0)->(2,0)
  const prefixUsage = usageFromRoutes(routeAllMaze(NETS.slice(0, 5), term, cap));
  const detour = mazeRoute({ i: 1, j: 0 }, { i: 2, j: 0 }, prefixUsage, cap);
  const full = {};
  for (const ek of allEdges()) full[ek] = cap;
  const infeasible = mazeRoute({ i: 0, j: 0 }, { i: 3, j: 1 }, full, cap);
  const usageKeyed = (u) => Object.fromEntries(Object.entries(u).sort(([a], [b]) => (a < b ? -1 : 1)));
  return {
    edgeCapacity: cap,
    gcellNx: GCELL_NX,
    gcellNy: GCELL_NY,
    edgeCount: allEdges().length,
    terminals: Object.fromEntries(Object.entries(term).map(([k, g]) => [k, [g.i, g.j]])),
    spreadLhvTotalOv: ovLhv.total,
    spreadLhvMaxOv: ovLhv.max,
    spreadLvhTotalOv: ovLvh.total,
    spreadLvhMaxOv: ovLvh.max,
    mazeSpreadTotalOv: ovMz.total,
    mazeSpreadMaxOv: ovMz.max,
    mazeSpreadCountOv: ovMz.count,
    clusterLhvTotalOv: ovCl.total,
    spreadHpwl: totalHpwl(PLACEMENT, NETS),
    mazePaths: mz.flatMap((r) => r.paths.map((p) => p.map(gcellKey))),
    lhvPaths: lhv.flatMap((r) => r.paths.map((p) => p.map(gcellKey))),
    mazeUsage: usageKeyed(usageFromRoutes(mz)),
    lhvUsage: usageKeyed(usageFromRoutes(lhv)),
    detour_E_F_sequential: detour ? detour.map(gcellKey) : null,
    infeasibleReturnsNone: infeasible === null,
    zMidFloor: zRoute({ i: 0, j: 0 }, { i: 3, j: 1 }, "HZ").map(gcellKey),
    starCenterNet4: (() => { const c = multipinStar([term.A, term.B, term.C, term.D]).center; return [c.i, c.j]; })(),
  };
}

export const GOLDENS = computeGoldens();
