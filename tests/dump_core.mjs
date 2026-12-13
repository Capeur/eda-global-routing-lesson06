// Dumps the canonical engine's observable outputs as JSON for the parity test.
// Run: node tests/dump_core.mjs > /tmp/core-js.json
import {
  NETS, PLACEMENT, CLUSTER_SEED, EDGE_CAPACITY,
  allEdges, edgeKey, terminalsFromPositions, routeAllL, routeAllMaze,
  usageFromRoutes, edgeOverflow, mazeRoute, mazeRouteTrace, mazeRouteSoft,
  lRoute, zRoute, multipinStar, ripupReroute, totalHpwl, computeGoldens,
} from "../shared/global-routing-core.js";

const term = terminalsFromPositions(PLACEMENT);
const cap = EDGE_CAPACITY;
const lhv = routeAllL(NETS, term, "HV");
const lvh = routeAllL(NETS, term, "VH");
const mz = routeAllMaze(NETS, term, cap);
const usageMz = usageFromRoutes(mz);
const usageLhv = usageFromRoutes(lhv);

// rip-up parity probe: from the L-HV routes, one rip-up pass
const ripUsage = ripupReroute(lhv, { ...usageLhv }, cap, term, NETS);

// detour probe: net5 E(1,0)->F(2,0) under the sequential usage left by nets 0..4
const prefixUsage = usageFromRoutes(routeAllMaze(NETS.slice(0, 5), term, cap));
const detour = mazeRoute({ i: 1, j: 0 }, { i: 2, j: 0 }, prefixUsage, cap);
const detourTrace = mazeRouteTrace({ i: 1, j: 0 }, { i: 2, j: 0 }, prefixUsage, cap);
// infeasible probe: all edges full
const full = {};
for (const ek of allEdges()) full[ek] = cap;
const infeasible = mazeRoute({ i: 0, j: 0 }, { i: 3, j: 1 }, full, cap);
// soft-contrast probe: every edge into (2,0) at cap — canonical is None,
// legacy soft-penalty still crosses one of them
const softUsage = {
  [edgeKey({ i: 1, j: 0 }, { i: 2, j: 0 })]: cap,
  [edgeKey({ i: 2, j: 1 }, { i: 2, j: 0 })]: cap,
  [edgeKey({ i: 3, j: 0 }, { i: 2, j: 0 })]: cap,
};
const softInfeasible = mazeRoute({ i: 1, j: 0 }, { i: 2, j: 0 }, softUsage, cap);
const soft = mazeRouteSoft({ i: 1, j: 0 }, { i: 2, j: 0 }, softUsage, cap);

const keyed = (u) => Object.fromEntries(Object.entries(u).sort(([a], [b]) => (a < b ? -1 : 1)));
const pathsOf = (routes) => routes.map((r) => ({ netIndex: r.netIndex, net: r.net, paths: r.paths.map((p) => p.map((g) => `${g.i},${g.j}`)) }));

console.log(JSON.stringify({
  goldens: computeGoldens(),
  edgeCount: allEdges().length,
  terminals: Object.fromEntries(Object.entries(term).map(([k, g]) => [k, [g.i, g.j]])),
  lhv: { routes: pathsOf(lhv), overflow: { total: edgeOverflow(usageLhv, cap).total, max: edgeOverflow(usageLhv, cap).max, count: edgeOverflow(usageLhv, cap).count }, usage: keyed(usageLhv) },
  lvh: { routes: pathsOf(lvh), overflow: { total: edgeOverflow(usageFromRoutes(lvh), cap).total, max: edgeOverflow(usageFromRoutes(lvh), cap).max, count: edgeOverflow(usageFromRoutes(lvh), cap).count }, usage: keyed(usageFromRoutes(lvh)) },
  maze: { routes: pathsOf(mz), overflow: { total: edgeOverflow(usageMz, cap).total, max: edgeOverflow(usageMz, cap).max, count: edgeOverflow(usageMz, cap).count }, usage: keyed(usageMz) },
  ripupUsage: keyed(ripUsage),
  ripupOverflow: (() => { const o = edgeOverflow(ripUsage, cap); return { total: o.total, max: o.max, count: o.count }; })(),
  detour: detour ? detour.map((g) => `${g.i},${g.j}`) : null,
  detourTrace,
  infeasible: infeasible === null ? null : infeasible.map((g) => `${g.i},${g.j}`),
  softInfeasible: softInfeasible === null ? null : softInfeasible.map((g) => `${g.i},${g.j}`),
  softContrast: soft.map((g) => `${g.i},${g.j}`),
  zFloor: zRoute({ i: 0, j: 0 }, { i: 3, j: 1 }, "HZ").map((g) => `${g.i},${g.j}`),
  lHV: lRoute({ i: 0, j: 0 }, { i: 2, j: 1 }, "HV").map((g) => `${g.i},${g.j}`),
  starCenterNet4: (() => { const c = multipinStar([term.A, term.B, term.C, term.D]).center; return [c.i, c.j]; })(),
  hpwl: totalHpwl(PLACEMENT, NETS),
  clusterLhvOv: (() => { const t = terminalsFromPositions(CLUSTER_SEED); const o = edgeOverflow(usageFromRoutes(routeAllL(NETS, t, "HV")), cap); return { total: o.total, max: o.max, count: o.count }; })(),
}, null, 1));
