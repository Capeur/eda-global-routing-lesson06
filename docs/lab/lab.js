/**
 * Lesson 06 interactive lab — maze routing on a 4x2 GCell graph.
 * Powered by the canonical shared engine (0-DELTA with gr_core.py).
 *
 * Anti-gaming rules (enforced by construction):
 *  - setup/Start/Reset only reset state; they never route or step the wavefront;
 *  - check() is a PURE read-only verifier (no mutations, no api calls that mutate);
 *  - every challenge additionally requires `userActed`, which is set ONLY by
 *    real DOM user actions (button clicks, canvas clicks, wavefront controls),
 *    so 0/8 can pass on load, Start, or Reset.
 */
import {
  CELLS, NETS, PLACEMENT, EDGE_CAPACITY, CHIP_W, CHIP_H, GCELL_NX, GCELL_NY, CELL_W, CELL_H,
  GOLDENS, allEdges, edgeKey, parseEdgeKey, gcellKey, gcellFromKey, cellGcell, clonePositions,
  terminalsFromPositions, routeAllL, routeAllMaze, mazeRouteSoft, mazeRouteTrace,
  multipinStar, usageFromRoutes, edgeOverflow, totalHpwl, pathEdges,
} from "../shared/global-routing-core.js";

/* ---------------- theme (synced via localStorage["site-theme"]) ---------------- */
const root = document.documentElement;
function applyTheme(t) {
  root.setAttribute("data-theme", t === "dark" ? "dark" : "light");
  document.getElementById("theme-toggle").textContent = t === "dark" ? "☀️ Light" : "🌙 Dark";
}
applyTheme(localStorage.getItem("site-theme") || "light");
window.addEventListener("storage", (ev) => {
  if (ev.key === "site-theme") applyTheme(ev.newValue || "light");
});
document.getElementById("theme-toggle").addEventListener("click", () => {
  const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
  localStorage.setItem("site-theme", next);
  applyTheme(next);
});

/* ---------------- state ---------------- */
const CAP = EDGE_CAPACITY;
let positions = clonePositions(PLACEMENT);
let routes = [];
let routeMode = null;          // "lhv" | "lvh" | "maze" | "soft"
let routeLog = [];             // user-initiated route runs only
let userActed = false;         // set ONLY by DOM user actions
let selectedId = "A";
let wave = { netIndex: 5, trace: null, shown: 0, playing: false, timer: null };

const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");

function terminals() { return terminalsFromPositions(positions); }
function usage() { return usageFromRoutes(routes); }
function overflow() { return edgeOverflow(usage(), CAP); }

/* ---------------- routing actions (user-triggered) ---------------- */
function doRoute(mode) {
  const t = terminals();
  if (mode === "lhv") { routes = routeAllL(NETS, t, "HV"); routeMode = "lhv"; }
  else if (mode === "lvh") { routes = routeAllL(NETS, t, "VH"); routeMode = "lvh"; }
  else if (mode === "maze") { routes = routeAllMaze(NETS, t, CAP); routeMode = "maze"; }
  else if (mode === "soft") {
    // teaching contrast ONLY: sequential soft-penalty maze (crosses saturated edges)
    const u = {};
    routes = [];
    NETS.forEach((net, netIndex) => {
      const pins = net.filter((c) => t[c]).map((c) => t[c]);
      if (pins.length < 2) return;
      const paths = pins.length === 2
        ? [mazeRouteSoft(pins[0], pins[1], u, CAP)]
        : multipinStar(pins, "HV").paths; // multipin star is Lesson 07's topic; deposits usage here
      routes.push({ netIndex, net: [...net], paths });
      for (const p of paths) for (const ek of pathEdges(p)) u[ek] = (u[ek] || 0) + 1;
    });
    routeMode = "soft";
  }
  wave.trace = null; wave.shown = 0; stopWave();
  const ov = overflow();
  routeLog.push({ mode, total: ov.total, max: ov.max, count: ov.count, hpwl: totalHpwl(positions, NETS), routes: routes.length });
}

/* ---------------- wavefront stepper ---------------- */
function waveUsage() {
  // usage BEFORE the selected net was routed (sequential prefix), so the stepper
  // replays the actual routing decision the maze made for that net
  return usageFromRoutes(routes.filter((r) => r.netIndex < wave.netIndex));
}
function recomputeWave() {
  const net = NETS[wave.netIndex];
  const t = terminals();
  const pins = net.filter((c) => t[c]).map((c) => t[c]);
  if (pins.length < 2) { wave.trace = null; return; }
  wave.trace = mazeRouteTrace(pins[0], pins[pins.length - 1], waveUsage(), CAP);
  wave.shown = Math.min(wave.shown, wave.trace.events.length);
}
function waveStep() {
  if (!wave.trace) recomputeWave();
  if (!wave.trace) return;
  if (wave.shown < wave.trace.events.length) wave.shown++;
  render();
}
function stopWave() {
  wave.playing = false;
  if (wave.timer) { clearInterval(wave.timer); wave.timer = null; }
  document.getElementById("wave-play").textContent = "Play";
}
function wavePlay() {
  if (wave.playing) { stopWave(); render(); return; }
  if (!wave.trace) recomputeWave();
  if (!wave.trace) return;
  wave.playing = true;
  document.getElementById("wave-play").textContent = "Pause";
  wave.timer = setInterval(() => {
    if (!wave.trace) { stopWave(); return; }
    if (wave.shown < wave.trace.events.length) { wave.shown++; }
    else { stopWave(); }
    render();
  }, 380);
}
function waveReset() { stopWave(); wave.trace = null; wave.shown = 0; render(); }

function waveStateText() {
  if (!wave.trace) return "wave: idle (route first, then Step/Play)";
  const ev = wave.trace.events.slice(0, wave.shown);
  const skips = ev.filter((e) => e.type === "skip").length;
  const goal = ev.some((e) => e.type === "goal");
  return `wave: net ${wave.netIndex} (${NETS[wave.netIndex].join("–")}) · events ${wave.shown}/${wave.trace.events.length} · skipped ${skips} · ${goal ? `path ${wave.trace.path.length} cells: ${wave.trace.path.join(" → ")}` : "searching…"}`;
}

/* ---------------- drawing ---------------- */
function heatColor(u, cap) {
  const t = Math.max(0, Math.min(1, u / Math.max(cap, 1)));
  const stops = [[226, 232, 240], [15, 107, 92], [180, 83, 9], [159, 18, 57]];
  const dark = root.getAttribute("data-theme") === "dark";
  const x = t * (stops.length - 1);
  const i = Math.min(stops.length - 2, Math.floor(x));
  const f = x - i;
  const a = stops[i], b = stops[i + 1];
  const r = Math.round(a[0] + (b[0] - a[0]) * f);
  const g = Math.round(a[1] + (b[1] - a[1]) * f);
  const bl = Math.round(a[2] + (b[2] - a[2]) * f);
  return dark
    ? `rgba(${r},${g},${bl},${0.35 + 0.55 * t})`
    : `rgba(${r},${g},${bl},${0.45 + 0.5 * t})`;
}

function draw() {
  const cssW = canvas.clientWidth || 640;
  const cssH = cssW * (400 / 640);
  const dpr = window.devicePixelRatio || 1;
  if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
    canvas.width = Math.round(cssW * dpr);
    canvas.height = Math.round(cssH * dpr);
    canvas.style.height = cssH + "px";
  }
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);
  const pad = 30 * dpr;
  const scale = Math.min((w - 2 * pad) / CHIP_W, (h - 2 * pad) / CHIP_H);
  const ox = (w - CHIP_W * scale) / 2;
  const oy = h - pad - (h - 2 * pad - CHIP_H * scale) / 2;
  const S = (x, y) => ({ sx: ox + x * scale, sy: oy - y * scale });
  const u = usage();
  const ov = edgeOverflow(u, CAP);

  // chip + gcell grid
  for (let i = 0; i < GCELL_NX; i++) {
    for (let j = 0; j < GCELL_NY; j++) {
      const p0 = S(i * CELL_W, (j + 1) * CELL_H);
      ctx.fillStyle = (i + j) % 2 === 0 ? "var(--gcell-a)" : "var(--gcell-b)";
      ctx.fillRect(p0.sx, p0.sy, CELL_W * scale, CELL_H * scale);
    }
  }
  const org = S(0, CHIP_H);
  ctx.strokeStyle = "var(--edge)";
  ctx.lineWidth = 2 * dpr;
  ctx.strokeRect(org.sx, org.sy, CHIP_W * scale, CHIP_H * scale);
  ctx.lineWidth = 1 * dpr;
  ctx.strokeStyle = "var(--border)";
  for (let i = 1; i < GCELL_NX; i++) {
    const a = S(i * CELL_W, 0), b = S(i * CELL_W, CHIP_H);
    ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
  }
  for (let j = 1; j < GCELL_NY; j++) {
    const a = S(0, j * CELL_H), b = S(CHIP_W, j * CELL_H);
    ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
  }

  // edges: heat line + red dashed overflow overlay + per-edge "u/cap" label
  const edgeLabels = [];
  for (const ek of allEdges()) {
    const [a, b] = parseEdgeKey(ek);
    const ca = S((a.i + 0.5) * CELL_W, (a.j + 0.5) * CELL_H);
    const cb = S((b.i + 0.5) * CELL_W, (b.j + 0.5) * CELL_H);
    const uu = u[ek] || 0;
    ctx.strokeStyle = heatColor(uu, CAP);
    ctx.lineWidth = (2 + Math.min(6, uu * 1.5)) * dpr;
    ctx.beginPath(); ctx.moveTo(ca.sx, ca.sy); ctx.lineTo(cb.sx, cb.sy); ctx.stroke();
    if (uu > CAP) {
      ctx.strokeStyle = "var(--bad)";
      ctx.lineWidth = 1.2 * dpr;
      ctx.setLineDash([4 * dpr, 3 * dpr]);
      ctx.beginPath(); ctx.moveTo(ca.sx, ca.sy); ctx.lineTo(cb.sx, cb.sy); ctx.stroke();
      ctx.setLineDash([]);
    }
    // usage/capacity label pill at the midpoint
    const mx = (ca.sx + cb.sx) / 2, my = (ca.sy + cb.sy) / 2;
    const label = `${uu}/${CAP}`;
    ctx.font = `${11 * dpr}px "IBM Plex Mono", ui-monospace, monospace`;
    const tw = ctx.measureText(label).width;
    ctx.fillStyle = uu > CAP ? "var(--bad)" : "var(--surface)";
    ctx.strokeStyle = uu > CAP ? "var(--bad)" : "var(--border)";
    ctx.lineWidth = dpr;
    const bw = tw + 8 * dpr, bh = 16 * dpr;
    ctx.beginPath();
    ctx.roundRect(mx - bw / 2, my - bh / 2, bw, bh, 4 * dpr);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = uu > CAP ? "var(--surface)" : "var(--ink)";
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(label, mx, my + 0.5 * dpr);
    edgeLabels.push({ edge: ek, label, usage: uu, cap: CAP, overflow: Math.max(0, uu - CAP) });
  }
  draw._edgeLabels = edgeLabels;

  // routes
  routes.forEach((r, idx) => {
    ctx.strokeStyle = "var(--route)";
    ctx.lineWidth = 3 * dpr;
    for (const path of r.paths) {
      if (path.length < 2) continue;
      ctx.beginPath();
      const c0 = S((path[0].i + 0.5) * CELL_W, (path[0].j + 0.5) * CELL_H);
      ctx.moveTo(c0.sx, c0.sy);
      for (let k = 1; k < path.length; k++) {
        const c = S((path[k].i + 0.5) * CELL_W, (path[k].j + 0.5) * CELL_H);
        ctx.lineTo(c.sx, c.sy);
      }
      ctx.stroke();
    }
  });

  // wavefront overlay
  if (wave.trace && wave.shown > 0) {
    const ev = wave.trace.events.slice(0, wave.shown);
    for (const e of ev) {
      if (e.type === "visit" && e.cell) {
        const g = gcellFromKey(e.cell);
        const p = S((g.i + 0.5) * CELL_W, (g.j + 0.5) * CELL_H);
        ctx.fillStyle = "var(--visited)";
        ctx.beginPath(); ctx.arc(p.sx, p.sy, 16 * dpr, 0, Math.PI * 2); ctx.fill();
      }
      if (e.type === "skip" && e.edge) {
        const [a, b] = parseEdgeKey(e.edge);
        const ca = S((a.i + 0.5) * CELL_W, (a.j + 0.5) * CELL_H);
        const cb = S((b.i + 0.5) * CELL_W, (b.j + 0.5) * CELL_H);
        const mx = (ca.sx + cb.sx) / 2, my = (ca.sy + cb.sy) / 2;
        ctx.strokeStyle = "var(--skip)";
        ctx.lineWidth = 2.5 * dpr;
        const r = 7 * dpr;
        ctx.beginPath();
        ctx.moveTo(mx - r, my - r); ctx.lineTo(mx + r, my + r);
        ctx.moveTo(mx + r, my - r); ctx.lineTo(mx - r, my + r);
        ctx.stroke();
      }
    }
    if (ev.some((e) => e.type === "goal") && wave.trace.path) {
      ctx.strokeStyle = "var(--path)";
      ctx.lineWidth = 4.5 * dpr;
      ctx.beginPath();
      wave.trace.path.forEach((k, idx) => {
        const g = gcellFromKey(k);
        const p = S((g.i + 0.5) * CELL_W, (g.j + 0.5) * CELL_H);
        if (idx === 0) ctx.moveTo(p.sx, p.sy); else ctx.lineTo(p.sx, p.sy);
      });
      ctx.stroke();
    }
  }

  // cells
  const highlight = new Set([selectedId]);
  CELLS.forEach((id, idx) => {
    const p = positions[id];
    if (!p) return;
    const { sx, sy } = S(p.x, p.y);
    ctx.beginPath();
    ctx.arc(sx, sy, (highlight.has(id) ? 10 : 7) * dpr, 0, Math.PI * 2);
    ctx.fillStyle = highlight.has(id) ? "var(--accent)" : "var(--ink)";
    ctx.fill();
    ctx.fillStyle = "var(--surface)";
    ctx.font = `bold ${11 * dpr}px "Source Sans 3", system-ui, sans-serif`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(id, sx, sy + 0.5 * dpr);
  });

  // gcell coordinate captions
  ctx.fillStyle = "var(--muted)";
  ctx.font = `${10 * dpr}px "IBM Plex Mono", ui-monospace, monospace`;
  ctx.textAlign = "left"; ctx.textBaseline = "alphabetic";
  for (let i = 0; i < GCELL_NX; i++) {
    for (let j = 0; j < GCELL_NY; j++) {
      const p = S(i * CELL_W + 0.15, j * CELL_H + 0.35);
      ctx.fillText(`(${i},${j})`, p.sx, p.sy);
    }
  }
}

/* ---------------- metrics / compare render ---------------- */
function renderMetrics() {
  const ov = overflow();
  const gc = cellGcell(positions[selectedId].x, positions[selectedId].y);
  const lines = [
    `selected: ${selectedId} @ GCell (${gc.i},${gc.j})`,
    `routes: ${routes.length ? routes.length + " nets (" + (routeMode || "?") + ")" : "(none — click a router)"}`,
    `overflow total: ${ov.total} · max: ${ov.max} · count: ${ov.count}`,
    `edge capacity: ${CAP} · edges: ${allEdges().length}`,
    `HPWL: ${totalHpwl(positions, NETS).toFixed(1)}`,
    `goldens (spread, cap 2): L-HV ${GOLDENS.spreadLhvTotalOv} · L-VH ${GOLDENS.spreadLvhTotalOv} · maze ${GOLDENS.mazeSpreadTotalOv}`,
  ];
  document.getElementById("metrics").textContent = lines.join("\n");

  const last = {};
  for (const e of routeLog) last[e.mode] = e;
  for (const mode of ["lhv", "lvh", "maze"]) {
    for (const k of ["total", "max", "count", "hpwl"]) {
      const el = document.querySelector(`[data-cmp="${mode}:${k}"]`);
      el.textContent = last[mode] ? String(last[mode][k]) : "–";
    }
  }
  document.getElementById("delta-line").textContent =
    last.lhv && last.maze
      ? `Δ maze−L-HV total: ${(last.maze.total - last.lhv.total).toFixed(2)} (negative = maze better)`
      : "Δ maze−L-HV total: – (run both routers)";
  document.getElementById("wave-state").textContent = waveStateText();
}

function renderLegend() {
  document.getElementById("legend").innerHTML = [
    ["var(--edge)", "edge (heat = usage/cap)"],
    ["var(--bad)", "overflow (usage > cap, dashed)"],
    ["var(--route)", "routed nets"],
    ["var(--visited)", "BFS visited"],
    ["var(--skip)", "skipped saturated edge ✕"],
    ["var(--path)", "maze path"],
  ].map(([c, t]) => `<span><span class="sw" style="background:${c}"></span>${t}</span>`).join("");
}

function render() { draw(); renderMetrics(); }

/* ---------------- challenges (pure checks) ---------------- */
const CHALLENGES = [
  {
    id: "l-overflow", title: "L-HV shows overflow", level: "Intro",
    prompt: "On the spread starter, click Route L-HV. Total overflow must be > 0.",
    hint: "Click the Route L-HV button once. Nothing routes by itself.",
    check() {
      const e = routeLog.filter((r) => r.mode === "lhv").pop();
      const missing = [];
      if (!userActed) missing.push("no user action yet — press a button or move a cell");
      if (!e) missing.push("no L-HV run recorded — click Route L-HV");
      else if (!(e.total > 0)) missing.push(`L-HV total was ${e.total}, need > 0`);
      return { ok: missing.length === 0, missing };
    },
  },
  {
    id: "maze-runs", title: "Route maze — six nets", level: "Intro",
    prompt: "Click Route maze. All six nets must have routes.",
    hint: "Click Route maze (BFS hard-skip).",
    check() {
      const e = routeLog.filter((r) => r.mode === "maze").pop();
      const missing = [];
      if (!userActed) missing.push("no user action yet");
      if (!e) missing.push("no maze run recorded — click Route maze");
      else if (e.routes !== 6) missing.push(`only ${e.routes}/6 nets routed`);
      return { ok: missing.length === 0, missing };
    },
  },
  {
    id: "maze-not-worse", title: "Maze ≤ L-HV total", level: "Practice",
    prompt: "Run Route L-HV, then Route maze. The maze total must be ≤ the L-HV total.",
    hint: "Run both routers; the compare table shows the two totals.",
    check() {
      const l = routeLog.filter((r) => r.mode === "lhv").pop();
      const m = routeLog.filter((r) => r.mode === "maze").pop();
      const missing = [];
      if (!userActed) missing.push("no user action yet");
      if (!l) missing.push("run Route L-HV first");
      if (!m) missing.push("then run Route maze");
      if (l && m && !(m.total <= l.total + 1e-9)) missing.push(`maze ${m.total} > L-HV ${l.total}`);
      return { ok: missing.length === 0, missing };
    },
  },
  {
    id: "wave-skip", title: "Wavefront skips a saturated edge", level: "Practice",
    prompt: "Route (maze), pick net 5 (E–F), then Step/Play the wavefront until a red ✕ skipped edge appears.",
    hint: "Route maze first so edges fill up; net 5 E–F detours. Step until a ✕ shows.",
    check() {
      const missing = [];
      if (!userActed) missing.push("no user action yet");
      if (!routes.length) missing.push("route first (Route maze) so usage exists");
      if (!wave.trace || wave.shown === 0) missing.push("press Step or Play on the wavefront");
      const skips = wave.trace ? wave.trace.events.slice(0, wave.shown).filter((e) => e.type === "skip").length : 0;
      if (routes.length && wave.trace && wave.shown > 0 && skips === 0) missing.push("no skipped edge yet — step further (net 5 detours around (1,0)-(2,0))");
      return { ok: missing.length === 0, missing };
    },
  },
  {
    id: "wave-path", title: "Wavefront reaches the goal", level: "Practice",
    prompt: "Play the wavefront to the goal; the amber detour path must be highlighted.",
    hint: "Press Play and wait for the amber path.",
    check() {
      const missing = [];
      if (!userActed) missing.push("no user action yet");
      if (!wave.trace || wave.shown === 0) missing.push("press Step or Play on the wavefront");
      const goal = wave.trace && wave.trace.events.slice(0, wave.shown).some((e) => e.type === "goal");
      if (wave.trace && wave.shown > 0 && !goal) missing.push("goal not reached yet — play to the end");
      if (goal && !(wave.trace.path && wave.trace.path.length > 1)) missing.push("path found but trivial");
      return { ok: missing.length === 0, missing };
    },
  },
  {
    id: "total-le1", title: "Maze total ≤ 1", level: "Challenge",
    prompt: "Move cells, then Route maze, until total overflow ≤ 1.",
    hint: "Spread the cells out (e.g. move E or F away from the middle corridor) before routing.",
    check() {
      const ov = overflow();
      const missing = [];
      if (!userActed) missing.push("no user action yet");
      if (!routes.length) missing.push("no routes — click Route maze after moving cells");
      else if (!(ov.total <= 1)) missing.push(`total overflow is ${ov.total}, need ≤ 1`);
      return { ok: missing.length === 0, missing };
    },
  },
  {
    id: "max-le1", title: "Maze max ≤ 1", level: "Challenge",
    prompt: "Move cells and route maze until max edge overflow ≤ 1.",
    hint: "Max overflow comes from one hot edge — move a cell off that corridor.",
    check() {
      const ov = overflow();
      const missing = [];
      if (!userActed) missing.push("no user action yet");
      if (!routes.length) missing.push("no routes — click Route maze");
      else if (!(ov.max <= 1)) missing.push(`max overflow is ${ov.max}, need ≤ 1`);
      return { ok: missing.length === 0, missing };
    },
  },
  {
    id: "zero-maze", title: "Maze clears overflow", level: "Challenge",
    prompt: "Achieve total overflow 0 with maze routing.",
    hint: "On the spread starter maze leaves total 2; move cells (try E and F into different GCells) and re-route.",
    check() {
      const ov = overflow();
      const missing = [];
      if (!userActed) missing.push("no user action yet");
      if (!routes.length) missing.push("no routes — click Route maze");
      else if (ov.total !== 0) missing.push(`total overflow is ${ov.total}, need 0`);
      return { ok: missing.length === 0, missing };
    },
  },
];

let armed = null;
const cleared = new Set();
const chalSelect = document.getElementById("chal-select");
CHALLENGES.forEach((c, i) => {
  const o = document.createElement("option");
  o.value = c.id;
  o.textContent = `[${c.level}] ${c.title}`;
  chalSelect.appendChild(o);
});

function resetWorkspace() {
  positions = clonePositions(PLACEMENT);
  routes = [];
  routeMode = null;
  routeLog = [];
  userActed = false;
  wave.trace = null; wave.shown = 0; stopWave();
  render();
}

function armChallenge(id) {
  armed = CHALLENGES.find((c) => c.id === id) || CHALLENGES[0];
  resetWorkspace(); // Start = pure reset: no routing, no wavefront, userActed=false
  document.getElementById("chal-check").disabled = false;
  document.getElementById("chal-hint").disabled = false;
  document.getElementById("chal-prompt").textContent = armed.prompt;
  setStatus("idle", "Challenge armed — act, then Check");
  document.getElementById("chal-missing").innerHTML = "";
  document.getElementById("chal-hint-text").hidden = true;
  render();
}

function setStatus(kind, text) {
  const el = document.getElementById("chal-status");
  el.className = "chal-status " + kind;
  el.textContent = text;
}

function runCheck() {
  if (!armed) { setStatus("idle", "Start a challenge first"); return; }
  const res = armed.check(); // PURE: reads state only
  const missEl = document.getElementById("chal-missing");
  missEl.innerHTML = res.missing.map((m) => `<li>${m}</li>`).join("");
  if (res.ok) {
    cleared.add(armed.id);
    setStatus("pass", `PASS — ${armed.title}`);
  } else {
    setStatus("fail", "Not yet — see what is missing below");
  }
  document.getElementById("chal-progress").textContent = `${cleared.size} / ${CHALLENGES.length} cleared`;
  chalSelect.querySelectorAll("option").forEach((o) => {
    o.textContent = `${cleared.has(o.value) ? "✓ " : ""}[${CHALLENGES.find((c) => c.id === o.value).level}] ${CHALLENGES.find((c) => c.id === o.value).title}`;
  });
}

document.getElementById("chal-start").addEventListener("click", () => armChallenge(chalSelect.value));
document.getElementById("chal-check").addEventListener("click", runCheck);
document.getElementById("chal-hint").addEventListener("click", () => {
  const el = document.getElementById("chal-hint-text");
  el.hidden = !el.hidden;
  el.textContent = armed ? `Hint: ${armed.hint}` : "";
});
chalSelect.addEventListener("change", () => {
  if (armed && armed.id !== chalSelect.value) armChallenge(chalSelect.value);
  else document.getElementById("chal-prompt").textContent = armed ? armed.prompt : "";
});

/* ---------------- workspace controls ---------------- */
const cellBtns = document.getElementById("cell-buttons");
for (const id of CELLS) {
  const b = document.createElement("button");
  b.type = "button";
  b.className = "btn cell-btn" + (id === selectedId ? " selected" : "");
  b.textContent = id;
  b.addEventListener("click", () => { userActed = true; selectedId = id; syncCellBtns(); render(); });
  cellBtns.appendChild(b);
}
function syncCellBtns() {
  cellBtns.querySelectorAll(".cell-btn").forEach((b) => b.classList.toggle("selected", b.textContent === selectedId));
}
document.querySelectorAll("[data-nudge]").forEach((b) => {
  b.addEventListener("click", () => {
    userActed = true;
    const [dx, dy] = b.dataset.nudge.split(",").map(Number);
    const p = positions[selectedId];
    positions = { ...positions, [selectedId]: {
      x: Math.max(0, Math.min(CHIP_W - 0.5, p.x + dx)),
      y: Math.max(0, Math.min(CHIP_H - 0.5, p.y + dy)),
    } };
    routes = []; routeMode = null; wave.trace = null; wave.shown = 0; stopWave();
    render();
  });
});
document.getElementById("reset-workspace").addEventListener("click", () => { userActed = true; resetWorkspace(); });

function onUserRoute(mode) {
  userActed = true;
  doRoute(mode);
  render();
}
document.getElementById("route-lhv").addEventListener("click", () => onUserRoute("lhv"));
document.getElementById("route-lvh").addEventListener("click", () => onUserRoute("lvh"));
document.getElementById("route-maze").addEventListener("click", () => onUserRoute("maze"));
document.getElementById("soft-toggle").addEventListener("change", (ev) => {
  if (ev.target.checked) onUserRoute("soft");
});

/* wavefront controls */
const waveNet = document.getElementById("wave-net");
NETS.forEach((n, i) => {
  const o = document.createElement("option");
  o.value = String(i);
  o.textContent = `net ${i}: ${n.join("–")}`;
  waveNet.appendChild(o);
});
waveNet.value = String(wave.netIndex);
waveNet.addEventListener("change", () => { userActed = true; wave.netIndex = Number(waveNet.value); wave.trace = null; wave.shown = 0; stopWave(); render(); });
document.getElementById("wave-step").addEventListener("click", () => { userActed = true; waveStep(); });
document.getElementById("wave-play").addEventListener("click", () => { userActed = true; wavePlay(); });
document.getElementById("wave-reset").addEventListener("click", () => { userActed = true; waveReset(); });

/* canvas: click cell to select, click empty to move */
canvas.addEventListener("click", (ev) => {
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  const mx = (ev.clientX - rect.left) * dpr;
  const my = (ev.clientY - rect.top) * dpr;
  const pad = 30 * dpr;
  const w = canvas.width, h = canvas.height;
  const scale = Math.min((w - 2 * pad) / CHIP_W, (h - 2 * pad) / CHIP_H);
  const ox = (w - CHIP_W * scale) / 2;
  const oy = h - pad - (h - 2 * pad - CHIP_H * scale) / 2;
  const wx = (mx - ox) / scale;
  const wy = (oy - my) / scale;
  let best = null, bestD = 12 / Math.max(scale / dpr, 1e-9);
  for (const id of CELLS) {
    const p = positions[id];
    const d = Math.hypot(p.x - wx, p.y - wy);
    if (d <= bestD) { bestD = d; best = id; }
  }
  userActed = true;
  if (best) { selectedId = best; syncCellBtns(); }
  else {
    positions = { ...positions, [selectedId]: {
      x: Math.max(0, Math.min(CHIP_W - 0.5, wx)),
      y: Math.max(0, Math.min(CHIP_H - 0.5, wy)),
    } };
    routes = []; routeMode = null; wave.trace = null; wave.shown = 0; stopWave();
  }
  render();
});

/* ---------------- test hooks ---------------- */
window.__lab = {
  getEdgeLabels: () => draw._edgeLabels || [],
  getState: () => ({
    userActed, routes: routes.length, routeMode,
    overflow: overflow(), hpwl: totalHpwl(positions, NETS),
    wave: { netIndex: wave.netIndex, shown: wave.shown, trace: wave.trace ? { path: wave.trace.path, skipped: wave.trace.skipped, nEvents: wave.trace.events.length } : null },
    cleared: [...cleared], armed: armed ? armed.id : null,
  }),
  challenges: CHALLENGES.map((c) => c.id),
};

/* ---------------- boot ---------------- */
resetWorkspace();
armed = CHALLENGES[0];
document.getElementById("chal-prompt").textContent = "Pick a challenge and click Start. Nothing passes by itself.";
setStatus("idle", "Idle");
renderLegend();
render();
