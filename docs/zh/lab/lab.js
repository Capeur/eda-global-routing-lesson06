/**
 * Lesson 06 interactive lab — maze routing on a 4x2 GCell graph (EN/FR/ZH).
 * Powered by the canonical shared engine (0-DELTA with gr_core.py) — untouched.
 *
 * Anti-gaming rules (enforced by construction, in every language):
 *  - setup/Start/Reset only reset state; they never route or step the wavefront;
 *  - check() is a PURE read-only verifier returning {ok, missing: [[key, params]]};
 *  - every challenge additionally requires `userActed`, set ONLY by real DOM user
 *    actions, so 0/8 can pass on load, Start, or Reset.
 */
import {
  CELLS, NETS, PLACEMENT, EDGE_CAPACITY, CHIP_W, CHIP_H, GCELL_NX, GCELL_NY, CELL_W, CELL_H,
  GOLDENS, allEdges, parseEdgeKey, gcellFromKey, cellGcell, clonePositions,
  terminalsFromPositions, routeAllL, routeAllMaze, mazeRouteSoft, mazeRouteTrace,
  multipinStar, usageFromRoutes, edgeOverflow, totalHpwl, pathEdges,
} from "../shared/global-routing-core.js";

/* ================= i18n ================= */
const LANG = document.documentElement.dataset.lang || "en";
const STRINGS = {
  en: {
    title: "Lesson 06 lab — Maze routing on GCells",
    eyebrow: "Global routing · Lesson 06 · module02-05-maze-gcell-route",
    h1: "Maze routing on GCells",
    lede: "4×2 GCell graph, edge capacity 2, six nets. Route with L patterns or with the canonical hard-skip BFS maze, and watch the wavefront detour around saturated edges.",
    challenges: "Challenges", pickOne: "Pick one", start: "Start", check: "Check", hintBtn: "Hint",
    statusIdle: "Idle", statusArmed: "Challenge armed — act, then Check", statusPass: "PASS", statusFail: "Not yet — see what is missing below", statusNeedStart: "Start a challenge first",
    progress: (n, t) => `${n} / ${t} cleared`,
    workspace: "Workspace", reset: "Reset workspace",
    workspaceHint: "Click a cell button (or a cell on the canvas) to select it, then click empty canvas or use the arrows to move it. Moving clears the routes — route again.",
    routers: "Routers", routeLhv: "Route L-HV", routeLvh: "Route L-VH", routeMaze: "Route maze (BFS hard-skip)",
    softToggle: "Legacy soft-penalty maze (teaching contrast — crosses saturated edges)",
    waveTitle: "BFS wavefront stepper", waveNet: "Net", waveStep: "Step", wavePlay: "Play", waveReset: "Reset wave", wavePause: "Pause",
    waveHint: "Replays the BFS for the chosen net under the usage left by the earlier nets (sequential order). Red ✕ = edge skipped (usage ≥ cap). Amber = final feasible path.",
    waveIdle: "wave: idle (route first, then Step/Play)",
    waveState: (net, label, shown, total, skips, path) => `wave: net ${net} (${label}) · events ${shown}/${total} · skipped ${skips} · ${path ? `path ${path.length} cells: ${path.join(" → ")}` : "searching…"}`,
    metrics: "Metrics",
    mSelected: (id, i, j) => `selected: ${id} @ GCell (${i},${j})`,
    mRoutes: (n, mode) => `routes: ${n ? `${n} nets (${mode || "?"})` : "(none — click a router)"}`,
    mOverflow: (t, m, c) => `overflow total: ${t} · max: ${m} · count: ${c}`,
    mCap: (cap, n) => `edge capacity: ${cap} · edges: ${n}`,
    mHpwl: (h) => `HPWL: ${h.toFixed(1)}`,
    mGoldens: (l, v, m) => `goldens (spread, cap 2): L-HV ${l} · L-VH ${v} · maze ${m}`,
    compareTitle: "L vs maze (your runs)", mazeCol: "maze",
    rowTotal: "total overflow", rowMax: "max overflow", rowCount: "overflowed edges",
    delta: (d) => `Δ maze−L-HV total: ${d.toFixed(2)} (negative = maze better)`,
    deltaNone: "Δ maze−L-HV total: – (run both routers)",
    legend: ["edge (heat = usage/cap)", "overflow (usage > cap, dashed)", "routed nets", "BFS visited", "skipped saturated edge ✕", "maze path"],
    footer: "Standalone Lesson 06 lab · canonical engine shared/global-routing-core.js (0-DELTA with shared/gr_core.py) · progress is not saved.",
    themeDark: "🌙 Dark", themeLight: "☀️ Light",
    netLabel: (i, cells) => `net ${i}: ${cells.join("–")}`,
    ch: {
      "l-overflow": { title: "L-HV shows overflow", level: "Intro",
        prompt: "On the spread starter, click Route L-HV. Total overflow must be > 0.",
        hint: "Click the Route L-HV button once. Nothing routes by itself.",
        missing: { noAct: "no user action yet — press a button or move a cell", noLhv: "no L-HV run recorded — click Route L-HV", notPos: (p) => `L-HV total was ${p.total}, need > 0` } },
      "maze-runs": { title: "Route maze — six nets", level: "Intro",
        prompt: "Click Route maze. All six nets must have routes.",
        hint: "Click Route maze (BFS hard-skip).",
        missing: { noAct: "no user action yet", noMaze: "no maze run recorded — click Route maze", count: (p) => `only ${p.n}/6 nets routed` } },
      "maze-not-worse": { title: "Maze ≤ L-HV total", level: "Practice",
        prompt: "Run Route L-HV, then Route maze. The maze total must be ≤ the L-HV total.",
        hint: "Run both routers; the compare table shows the two totals.",
        missing: { noAct: "no user action yet", needLhv: "run Route L-HV first", needMaze: "then run Route maze", worse: (p) => `maze ${p.m} > L-HV ${p.l}` } },
      "wave-skip": { title: "Wavefront skips a saturated edge", level: "Practice",
        prompt: "Route (maze), pick net 5 (E–F), then Step/Play the wavefront until a red ✕ skipped edge appears.",
        hint: "Route maze first so edges fill up; net 5 E–F detours. Step until a ✕ shows.",
        missing: { noAct: "no user action yet", noRoutes: "route first (Route maze) so usage exists", noStep: "press Step or Play on the wavefront", noSkip: "no skipped edge yet — step further (net 5 detours around (1,0)-(2,0))" } },
      "wave-path": { title: "Wavefront reaches the goal", level: "Practice",
        prompt: "Play the wavefront to the goal; the amber detour path must be highlighted.",
        hint: "Press Play and wait for the amber path.",
        missing: { noAct: "no user action yet", noStep: "press Step or Play on the wavefront", noGoal: "goal not reached yet — play to the end", trivial: "path found but trivial" } },
      "total-le1": { title: "Maze total ≤ 1", level: "Challenge",
        prompt: "Move cells, then Route maze, until total overflow ≤ 1.",
        hint: "Spread the cells out (e.g. move E or F away from the middle corridor) before routing.",
        missing: { noAct: "no user action yet", noRoutes: "no routes — click Route maze after moving cells", hi: (p) => `total overflow is ${p.t}, need ≤ 1` } },
      "max-le1": { title: "Maze max ≤ 1", level: "Challenge",
        prompt: "Move cells and route maze until max edge overflow ≤ 1.",
        hint: "Max overflow comes from one hot edge — move a cell off that corridor.",
        missing: { noAct: "no user action yet", noRoutes: "no routes — click Route maze", hi: (p) => `max overflow is ${p.m}, need ≤ 1` } },
      "zero-maze": { title: "Maze clears overflow", level: "Challenge",
        prompt: "Achieve total overflow 0 with maze routing.",
        hint: "On the spread starter maze leaves total 2; move cells (try E and F into different GCells) and re-route.",
        missing: { noAct: "no user action yet", noRoutes: "no routes — click Route maze", hi: (p) => `total overflow is ${p.t}, need 0` } },
    },
  },
  fr: {
    title: "Laboratoire de la leçon 06 — Routage labyrinthe sur les GCells",
    eyebrow: "Routage global · Leçon 06 · module02-05-maze-gcell-route",
    h1: "Routage labyrinthe sur les GCells",
    lede: "Graphe de 4×2 GCells, capacité 2 par arête, six nets. Routez avec des motifs en L ou avec le BFS canonique à saut dur, et regardez le front d'onde contourner les arêtes saturées.",
    challenges: "Défis", pickOne: "Choisissez-en un", start: "Commencer", check: "Vérifier", hintBtn: "Indice",
    statusIdle: "Inactif", statusArmed: "Défi armé — agissez, puis Vérifier", statusPass: "RÉUSSI", statusFail: "Pas encore — voyez ce qui manque ci-dessous", statusNeedStart: "Commencez un défi d'abord",
    progress: (n, t) => `${n} / ${t} réussis`,
    workspace: "Espace de travail", reset: "Réinitialiser",
    workspaceHint: "Cliquez sur un bouton de cellule (ou sur une cellule du canevas) pour la sélectionner, puis cliquez sur le canevas vide ou utilisez les flèches pour la déplacer. Un déplacement efface les routes — relancez le routage.",
    routers: "Routeurs", routeLhv: "Router en L-HV", routeLvh: "Router en L-VH", routeMaze: "Router labyrinthe (BFS à saut dur)",
    softToggle: "Labyrinthe à pénalité douce (contraste pédagogique — traverse les arêtes saturées)",
    waveTitle: "Pas-à-pas du front d'onde BFS", waveNet: "Net", waveStep: "Pas", wavePlay: "Lecture", waveReset: "Réinitialiser l'onde", wavePause: "Pause",
    waveHint: "Rejoue le BFS du net choisi avec l'usage laissé par les nets précédents (ordre séquentiel). ✕ rouge = arête ignorée (usage ≥ capacité). Ambre = chemin final faisable.",
    waveIdle: "onde : inactive (routez d'abord, puis Pas/Lecture)",
    waveState: (net, label, shown, total, skips, path) => `onde : net ${net} (${label}) · événements ${shown}/${total} · ignorées ${skips} · ${path ? `chemin de ${path.length} cellules : ${path.join(" → ")}` : "recherche…"}`,
    metrics: "Métriques",
    mSelected: (id, i, j) => `sélection : ${id} @ GCell (${i},${j})`,
    mRoutes: (n, mode) => `routes : ${n ? `${n} nets (${mode || "?"})` : "(aucune — cliquez sur un routeur)"}`,
    mOverflow: (t, m, c) => `débordement total : ${t} · max : ${m} · nombre : ${c}`,
    mCap: (cap, n) => `capacité des arêtes : ${cap} · arêtes : ${n}`,
    mHpwl: (h) => `HPWL : ${h.toFixed(1)}`,
    mGoldens: (l, v, m) => `références (étalé, cap 2) : L-HV ${l} · L-VH ${v} · labyrinthe ${m}`,
    compareTitle: "L vs labyrinthe (vos essais)", mazeCol: "labyrinthe",
    rowTotal: "débordement total", rowMax: "débordement max", rowCount: "arêtes débordées",
    delta: (d) => `Δ labyrinthe−L-HV total : ${d.toFixed(2)} (négatif = le labyrinthe est meilleur)`,
    deltaNone: "Δ labyrinthe−L-HV total : – (lancez les deux routeurs)",
    legend: ["arête (couleur = usage/cap)", "débordement (usage > cap, pointillé)", "nets routés", "BFS visitées", "arête saturée ignorée ✕", "chemin du labyrinthe"],
    footer: "Lab de la leçon 06 autonome · moteur canonique shared/global-routing-core.js (0 DELTA avec shared/gr_core.py) · progression non sauvegardée.",
    themeDark: "🌙 Sombre", themeLight: "☀️ Clair",
    netLabel: (i, cells) => `net ${i} : ${cells.join("–")}`,
    ch: {
      "l-overflow": { title: "L-HV montre du débordement", level: "Intro",
        prompt: "Sur le placement étalé, cliquez sur Router en L-HV. Le débordement total doit être > 0.",
        hint: "Cliquez une fois sur Router en L-HV. Rien ne se route tout seul.",
        missing: { noAct: "aucune action utilisateur — cliquez sur un bouton ou déplacez une cellule", noLhv: "aucun essai L-HV enregistré — cliquez sur Router en L-HV", notPos: (p) => `le total L-HV était ${p.total}, il faut > 0` } },
      "maze-runs": { title: "Labyrinthe — six nets", level: "Intro",
        prompt: "Cliquez sur Router labyrinthe. Les six nets doivent avoir une route.",
        hint: "Cliquez sur Router labyrinthe (BFS à saut dur).",
        missing: { noAct: "aucune action utilisateur", noMaze: "aucun essai labyrinthe enregistré — cliquez sur Router labyrinthe", count: (p) => `seulement ${p.n}/6 nets routés` } },
      "maze-not-worse": { title: "Labyrinthe ≤ total L-HV", level: "Pratique",
        prompt: "Lancez Router en L-HV, puis Router labyrinthe. Le total du labyrinthe doit être ≤ celui de L-HV.",
        hint: "Lancez les deux routeurs ; le tableau compare les deux totaux.",
        missing: { noAct: "aucune action utilisateur", needLhv: "lancez d'abord Router en L-HV", needMaze: "puis Router labyrinthe", worse: (p) => `labyrinthe ${p.m} > L-HV ${p.l}` } },
      "wave-skip": { title: "Le front d'onde ignore une arête saturée", level: "Pratique",
        prompt: "Routez (labyrinthe), choisissez le net 5 (E–F), puis avancez le front d'onde (Pas/Lecture) jusqu'à voir une ✕ rouge.",
        hint: "Routez d'abord pour remplir les arêtes ; le net 5 E–F fait un détour. Avancez jusqu'à la ✕.",
        missing: { noAct: "aucune action utilisateur", noRoutes: "routez d'abord (Router labyrinthe) pour avoir de l'usage", noStep: "cliquez sur Pas ou Lecture sur le front d'onde", noSkip: "pas encore d'arête ignorée — avancez encore (le net 5 contourne (1,0)-(2,0))" } },
      "wave-path": { title: "Le front d'onde atteint le but", level: "Pratique",
        prompt: "Lisez le front d'onde jusqu'au but ; le chemin de détour ambre doit s'afficher.",
        hint: "Cliquez sur Lecture et attendez le chemin ambre.",
        missing: { noAct: "aucune action utilisateur", noStep: "cliquez sur Pas ou Lecture sur le front d'onde", noGoal: "but pas encore atteint — lisez jusqu'au bout", trivial: "chemin trouvé mais trivial" } },
      "total-le1": { title: "Total labyrinthe ≤ 1", level: "Défi",
        prompt: "Déplacez des cellules, puis routez en labyrinthe jusqu'à un débordement total ≤ 1.",
        hint: "Écartez les cellules (ex. éloignez E ou F du couloir central) avant de router.",
        missing: { noAct: "aucune action utilisateur", noRoutes: "aucune route — cliquez sur Router labyrinthe après avoir déplacé des cellules", hi: (p) => `le débordement total est ${p.t}, il faut ≤ 1` } },
      "max-le1": { title: "Max labyrinthe ≤ 1", level: "Défi",
        prompt: "Déplacez des cellules et routez en labyrinthe jusqu'à un débordement max ≤ 1.",
        hint: "Le max vient d'une seule arête chaude — sortez une cellule de ce couloir.",
        missing: { noAct: "aucune action utilisateur", noRoutes: "aucune route — cliquez sur Router labyrinthe", hi: (p) => `le débordement max est ${p.m}, il faut ≤ 1` } },
      "zero-maze": { title: "Le labyrinthe annule le débordement", level: "Défi",
        prompt: "Atteignez un débordement total de 0 avec le routage labyrinthe.",
        hint: "Sur le placement étalé, le labyrinthe laisse un total de 2 ; déplacez des cellules (E et F dans des GCells différentes) et re-routez.",
        missing: { noAct: "aucune action utilisateur", noRoutes: "aucune route — cliquez sur Router labyrinthe", hi: (p) => `le débordement total est ${p.t}, il faut 0` } },
    },
  },
  zh: {
    title: "第06课 实验 — GCell 网格上的迷宫布线",
    eyebrow: "全局布线 · 第06课 · module02-05-maze-gcell-route",
    h1: "GCell 网格上的迷宫布线",
    lede: "4×2 GCell 网格，每条边容量 2，六条网。可用 L 形拐角或标准硬跳过 BFS 迷宫布线，观察 BFS 波前绕开饱和边。",
    challenges: "挑战", pickOne: "选择一个", start: "开始", check: "检查", hintBtn: "提示",
    statusIdle: "空闲", statusArmed: "挑战已激活——操作后点击检查", statusPass: "通过", statusFail: "还未通过——见下方缺失项", statusNeedStart: "请先开始一个挑战",
    progress: (n, t) => `已通过 ${n} / ${t}`,
    workspace: "工作区", reset: "重置工作区",
    workspaceHint: "点击单元按钮（或画布上的单元）选中它，再点击空白画布或用方向键移动。移动会清空布线——请重新布线。",
    routers: "布线器", routeLhv: "L-HV 布线", routeLvh: "L-VH 布线", routeMaze: "迷宫布线（BFS 硬跳过）",
    softToggle: "旧版软惩罚迷宫（仅作对比教学——会穿过饱和边）",
    waveTitle: "BFS 波前步进器", waveNet: "网", waveStep: "单步", wavePlay: "播放", waveReset: "重置波前", wavePause: "暂停",
    waveHint: "按顺序用之前各网留下的用量重放所选网的 BFS。红色 ✕ = 跳过的边（用量 ≥ 容量）。琥珀色 = 最终可行路径。",
    waveIdle: "波前：空闲（先布线，再单步/播放）",
    waveState: (net, label, shown, total, skips, path) => `波前：网 ${net}（${label}）・事件 ${shown}/${total} ・跳过 ${skips} ・${path ? `路径 ${path.length} 格：${path.join(" → ")}` : "搜索中…"}`,
    metrics: "指标",
    mSelected: (id, i, j) => `选中：${id} @ GCell (${i},${j})`,
    mRoutes: (n, mode) => `布线：${n ? `${n} 条网（${mode || "?"}）` : "（无——点击一个布线器）"}`,
    mOverflow: (t, m, c) => `溢出 total: ${t} · max: ${m} · 数量: ${c}`,
    mCap: (cap, n) => `边容量: ${cap} · 边数: ${n}`,
    mHpwl: (h) => `HPWL: ${h.toFixed(1)}`,
    mGoldens: (l, v, m) => `标准值（展开布局, cap 2）：L-HV ${l} · L-VH ${v} · 迷宫 ${m}`,
    compareTitle: "L vs 迷宫（你的运行结果）", mazeCol: "迷宫",
    rowTotal: "总溢出", rowMax: "最大溢出", rowCount: "溢出边数",
    delta: (d) => `Δ 迷宫−L-HV 总计: ${d.toFixed(2)}（负数 = 迷宫更好）`,
    deltaNone: "Δ 迷宫−L-HV 总计: –（请两种都运行）",
    legend: ["边（颜色 = 用量/容量）", "溢出（用量 > 容量，虚线）", "已布线的网", "BFS 已访问", "跳过的饱和边 ✕", "迷宫路径"],
    footer: "第06课独立实验 · 标准引擎 shared/global-routing-core.js（与 shared/gr_core.py 0 差异）· 进度不保存。",
    themeDark: "🌙 深色", themeLight: "☀️ 浅色",
    netLabel: (i, cells) => `网 ${i}：${cells.join("–")}`,
    ch: {
      "l-overflow": { title: "L-HV 出现溢出", level: "入门",
        prompt: "在展开布局上点击 L-HV 布线。总溢出必须 > 0。",
        hint: "点击一次 L-HV 布线按钮。不会自动布线。",
        missing: { noAct: "还没有用户操作——点击按钮或移动单元", noLhv: "没有记录到 L-HV 运行——点击 L-HV 布线", notPos: (p) => `L-HV 总计为 ${p.total}，需要 > 0` } },
      "maze-runs": { title: "迷宫布线——六条网", level: "入门",
        prompt: "点击迷宫布线。六条网都必须有路径。",
        hint: "点击迷宫布线（BFS 硬跳过）。",
        missing: { noAct: "还没有用户操作", noMaze: "没有记录到迷宫运行——点击迷宫布线", count: (p) => `只有 ${p.n}/6 条网完成布线` } },
      "maze-not-worse": { title: "迷宫 ≤ L-HV 总计", level: "练习",
        prompt: "先运行 L-HV，再运行迷宫。迷宫总计必须 ≤ L-HV 总计。",
        hint: "两种都运行；对比表会显示两个总计。",
        missing: { noAct: "还没有用户操作", needLhv: "先运行 L-HV", needMaze: "再运行迷宫", worse: (p) => `迷宫 ${p.m} > L-HV ${p.l}` } },
      "wave-skip": { title: "波前跳过饱和边", level: "练习",
        prompt: "先布线（迷宫），选网 5（E–F），然后单步/播放波前，直到出现红色 ✕ 跳过边。",
        hint: "先布线让边变满；网 5 E–F 会绕行。单步直到出现 ✕。",
        missing: { noAct: "还没有用户操作", noRoutes: "先布线（迷宫布线）以产生用量", noStep: "在波前上点击单步或播放", noSkip: "还没有跳过的边——继续步进（网 5 会绕开 (1,0)-(2,0)）" } },
      "wave-path": { title: "波前到达目标", level: "练习",
        prompt: "播放波前直到目标；琥珀色绕行路径必须高亮。",
        hint: "点击播放，等待琥珀色路径。",
        missing: { noAct: "还没有用户操作", noStep: "在波前上点击单步或播放", noGoal: "还未到达目标——播放到结束", trivial: "找到路径但太短" } },
      "total-le1": { title: "迷宫总计 ≤ 1", level: "挑战",
        prompt: "移动单元后迷宫布线，直到总溢出 ≤ 1。",
        hint: "布线前把单元散开（例如把 E 或 F 移出中间走廊）。",
        missing: { noAct: "还没有用户操作", noRoutes: "还没有布线——移动单元后点击迷宫布线", hi: (p) => `总溢出为 ${p.t}，需要 ≤ 1` } },
      "max-le1": { title: "迷宫最大 ≤ 1", level: "挑战",
        prompt: "移动单元并迷宫布线，直到最大边溢出 ≤ 1。",
        hint: "最大值来自一条过热边——把某个单元移出该走廊。",
        missing: { noAct: "还没有用户操作", noRoutes: "还没有布线——点击迷宫布线", hi: (p) => `最大溢出为 ${p.m}，需要 ≤ 1` } },
      "zero-maze": { title: "迷宫消除溢出", level: "挑战",
        prompt: "用迷宫布线达到总溢出 0。",
        hint: "展开布局上迷宫剩余总计 2；移动单元（让 E、F 落在不同 GCell）后重布。",
        missing: { noAct: "还没有用户操作", noRoutes: "还没有布线——点击迷宫布线", hi: (p) => `总溢出为 ${p.t}，需要 0` } },
    },
  },
};
const S = STRINGS[LANG] || STRINGS.en;
function t(key, ...args) {
  let v = key.split(".").reduce((o, k) => (o || {})[k], S);
  if (v == null) v = key.split(".").reduce((o, k) => (o || {})[k], STRINGS.en);
  return typeof v === "function" ? v(...args) : v;
}
function applyI18n() {
  document.documentElement.lang = LANG;
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = String(t(el.dataset.i18n)); });
  document.title = t("title");
}

/* ---------------- theme (synced via localStorage["site-theme"]) ---------------- */
const root = document.documentElement;
function applyTheme(th) {
  root.setAttribute("data-theme", th === "dark" ? "dark" : "light");
  document.getElementById("theme-toggle").textContent = th === "dark" ? t("themeLight") : t("themeDark");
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
let routeMode = null;
let routeLog = [];
let userActed = false;
let selectedId = "A";
let wave = { netIndex: 5, trace: null, shown: 0, playing: false, timer: null };

const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");

const terminals = () => terminalsFromPositions(positions);
const usage = () => usageFromRoutes(routes);
const overflow = () => edgeOverflow(usage(), CAP);

/* ---------------- routing actions (user-triggered) ---------------- */
function doRoute(mode) {
  const tm = terminals();
  if (mode === "lhv") { routes = routeAllL(NETS, tm, "HV"); routeMode = "lhv"; }
  else if (mode === "lvh") { routes = routeAllL(NETS, tm, "VH"); routeMode = "lvh"; }
  else if (mode === "maze") { routes = routeAllMaze(NETS, tm, CAP); routeMode = "maze"; }
  else if (mode === "soft") {
    const u = {};
    routes = [];
    NETS.forEach((net, netIndex) => {
      const pins = net.filter((c) => tm[c]).map((c) => tm[c]);
      if (pins.length < 2) return;
      const paths = pins.length === 2
        ? [mazeRouteSoft(pins[0], pins[1], u, CAP)]
        : multipinStar(pins, "HV").paths;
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
  // usage BEFORE the selected net was routed (sequential prefix) — replays the
  // actual routing decision the maze made for that net
  return usageFromRoutes(routes.filter((r) => r.netIndex < wave.netIndex));
}
function recomputeWave() {
  const net = NETS[wave.netIndex];
  const tm = terminals();
  const pins = net.filter((c) => tm[c]).map((c) => tm[c]);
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
  document.getElementById("wave-play").textContent = t("wavePlay");
}
function wavePlay() {
  if (wave.playing) { stopWave(); render(); return; }
  if (!wave.trace) recomputeWave();
  if (!wave.trace) return;
  wave.playing = true;
  document.getElementById("wave-play").textContent = t("wavePause");
  wave.timer = setInterval(() => {
    if (!wave.trace) { stopWave(); return; }
    if (wave.shown < wave.trace.events.length) wave.shown++;
    else stopWave();
    render();
  }, 380);
}
function waveReset() { stopWave(); wave.trace = null; wave.shown = 0; render(); }

function waveStateText() {
  if (!wave.trace) return t("waveIdle");
  const ev = wave.trace.events.slice(0, wave.shown);
  const skips = ev.filter((e) => e.type === "skip").length;
  const goal = ev.some((e) => e.type === "goal");
  return t("waveState", wave.netIndex, NETS[wave.netIndex].join("–"), wave.shown, wave.trace.events.length, skips, goal ? wave.trace.path : null);
}

/* ---------------- drawing ---------------- */
function heatColor(u, cap) {
  const tt = Math.max(0, Math.min(1, u / Math.max(cap, 1)));
  const stops = [[226, 232, 240], [15, 107, 92], [180, 83, 9], [159, 18, 57]];
  const dark = root.getAttribute("data-theme") === "dark";
  const x = tt * (stops.length - 1);
  const i = Math.min(stops.length - 2, Math.floor(x));
  const f = x - i;
  const a = stops[i], b = stops[i + 1];
  const r = Math.round(a[0] + (b[0] - a[0]) * f);
  const g = Math.round(a[1] + (b[1] - a[1]) * f);
  const bl = Math.round(a[2] + (b[2] - a[2]) * f);
  return `rgba(${r},${g},${bl},${dark ? 0.35 + 0.55 * tt : 0.45 + 0.5 * tt})`;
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

  routes.forEach((r) => {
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

  const highlight = new Set([selectedId]);
  CELLS.forEach((id) => {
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
  document.getElementById("metrics").textContent = [
    t("mSelected", selectedId, gc.i, gc.j),
    t("mRoutes", routes.length, routeMode),
    t("mOverflow", ov.total, ov.max, ov.count),
    t("mCap", CAP, allEdges().length),
    t("mHpwl", totalHpwl(positions, NETS)),
    t("mGoldens", GOLDENS.spreadLhvTotalOv, GOLDENS.spreadLvhTotalOv, GOLDENS.mazeSpreadTotalOv),
  ].join("\n");

  const last = {};
  for (const e of routeLog) last[e.mode] = e;
  for (const mode of ["lhv", "lvh", "maze"]) {
    for (const k of ["total", "max", "count", "hpwl"]) {
      const el = document.querySelector(`[data-cmp="${mode}:${k}"]`);
      el.textContent = last[mode] ? String(last[mode][k]) : "–";
    }
  }
  document.getElementById("delta-line").textContent =
    last.lhv && last.maze ? t("delta", last.maze.total - last.lhv.total) : t("deltaNone");
  document.getElementById("wave-state").textContent = waveStateText();
}

function renderLegend() {
  document.getElementById("legend").innerHTML = t("legend")
    .map((txt, i) => `<span><span class="sw" style="background:${["var(--edge)", "var(--bad)", "var(--route)", "var(--visited)", "var(--skip)", "var(--path)"][i]}"></span>${txt}</span>`)
    .join("");
}

function render() { draw(); renderMetrics(); }

/* ---------------- challenges (pure checks; missing = [key, params]) ---------------- */
const CHALLENGES = [
  {
    id: "l-overflow",
    check() {
      const e = routeLog.filter((r) => r.mode === "lhv").pop();
      const missing = [];
      if (!userActed) missing.push(["noAct"]);
      if (!e) missing.push(["noLhv"]);
      else if (!(e.total > 0)) missing.push(["notPos", { total: e.total }]);
      return { ok: !missing.length, missing };
    },
  },
  {
    id: "maze-runs",
    check() {
      const e = routeLog.filter((r) => r.mode === "maze").pop();
      const missing = [];
      if (!userActed) missing.push(["noAct"]);
      if (!e) missing.push(["noMaze"]);
      else if (e.routes !== 6) missing.push(["count", { n: e.routes }]);
      return { ok: !missing.length, missing };
    },
  },
  {
    id: "maze-not-worse",
    check() {
      const l = routeLog.filter((r) => r.mode === "lhv").pop();
      const m = routeLog.filter((r) => r.mode === "maze").pop();
      const missing = [];
      if (!userActed) missing.push(["noAct"]);
      if (!l) missing.push(["needLhv"]);
      if (!m) missing.push(["needMaze"]);
      if (l && m && !(m.total <= l.total + 1e-9)) missing.push(["worse", { m: m.total, l: l.total }]);
      return { ok: !missing.length, missing };
    },
  },
  {
    id: "wave-skip",
    check() {
      const missing = [];
      if (!userActed) missing.push(["noAct"]);
      if (!routes.length) missing.push(["noRoutes"]);
      if (!wave.trace || wave.shown === 0) missing.push(["noStep"]);
      const skips = wave.trace ? wave.trace.events.slice(0, wave.shown).filter((e) => e.type === "skip").length : 0;
      if (routes.length && wave.trace && wave.shown > 0 && skips === 0) missing.push(["noSkip"]);
      return { ok: !missing.length, missing };
    },
  },
  {
    id: "wave-path",
    check() {
      const missing = [];
      if (!userActed) missing.push(["noAct"]);
      if (!wave.trace || wave.shown === 0) missing.push(["noStep"]);
      const goal = wave.trace && wave.trace.events.slice(0, wave.shown).some((e) => e.type === "goal");
      if (wave.trace && wave.shown > 0 && !goal) missing.push(["noGoal"]);
      if (goal && !(wave.trace.path && wave.trace.path.length > 1)) missing.push(["trivial"]);
      return { ok: !missing.length, missing };
    },
  },
  {
    id: "total-le1",
    check() {
      const ov = overflow();
      const missing = [];
      if (!userActed) missing.push(["noAct"]);
      if (!routes.length) missing.push(["noRoutes"]);
      else if (!(ov.total <= 1)) missing.push(["hi", { t: ov.total }]);
      return { ok: !missing.length, missing };
    },
  },
  {
    id: "max-le1",
    check() {
      const ov = overflow();
      const missing = [];
      if (!userActed) missing.push(["noAct"]);
      if (!routes.length) missing.push(["noRoutes"]);
      else if (!(ov.max <= 1)) missing.push(["hi", { m: ov.max }]);
      return { ok: !missing.length, missing };
    },
  },
  {
    id: "zero-maze",
    check() {
      const ov = overflow();
      const missing = [];
      if (!userActed) missing.push(["noAct"]);
      if (!routes.length) missing.push(["noRoutes"]);
      else if (ov.total !== 0) missing.push(["hi", { t: ov.total }]);
      return { ok: !missing.length, missing };
    },
  },
];

let armed = null;
const cleared = new Set();
const chalSelect = document.getElementById("chal-select");
CHALLENGES.forEach((c) => {
  const o = document.createElement("option");
  o.value = c.id;
  o.textContent = `[${t(`ch.${c.id}.level`)}] ${t(`ch.${c.id}.title`)}`;
  chalSelect.appendChild(o);
});

function chStr(id, key, ...args) {
  const per = (S.ch[id] || STRINGS.en.ch[id] || {});
  const v = per[key];
  const fb = (STRINGS.en.ch[id] || {})[key];
  const f = v !== undefined ? v : fb;
  return typeof f === "function" ? f(...args) : String(f);
}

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
  document.getElementById("chal-prompt").textContent = chStr(armed.id, "prompt");
  setStatus("idle", t("statusArmed"));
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
  if (!armed) { setStatus("idle", t("statusNeedStart")); return; }
  const res = armed.check(); // PURE: reads state only
  document.getElementById("chal-missing").innerHTML = res.missing
    .map(([k, p]) => `<li>${chMissing(armed.id, k, p)}</li>`)
    .join("");
  if (res.ok) {
    cleared.add(armed.id);
    setStatus("pass", `${t("statusPass")} — ${chStr(armed.id, "title")}`);
  } else {
    setStatus("fail", t("statusFail"));
  }
  document.getElementById("chal-progress").textContent = t("progress", cleared.size, CHALLENGES.length);
  chalSelect.querySelectorAll("option").forEach((o) => {
    const c = CHALLENGES.find((x) => x.id === o.value);
    o.textContent = `${cleared.has(o.value) ? "✓ " : ""}[${chStr(c.id, "level")}] ${chStr(c.id, "title")}`;
  });
}
function chMissing(id, key, params) {
  const per = (S.ch[id] || {}).missing || {};
  const f = per[key] !== undefined ? per[key] : (STRINGS.en.ch[id].missing || {})[key];
  return typeof f === "function" ? f(params || {}) : String(f);
}

document.getElementById("chal-start").addEventListener("click", () => armChallenge(chalSelect.value));
document.getElementById("chal-check").addEventListener("click", runCheck);
document.getElementById("chal-hint").addEventListener("click", () => {
  const el = document.getElementById("chal-hint-text");
  el.hidden = !el.hidden;
  el.textContent = armed ? `${t("hintBtn")}: ${chStr(armed.id, "hint")}` : "";
});
chalSelect.addEventListener("change", () => {
  if (armed && armed.id !== chalSelect.value) armChallenge(chalSelect.value);
  else document.getElementById("chal-prompt").textContent = armed ? chStr(armed.id, "prompt") : "";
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
  o.textContent = t("netLabel", i, n);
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
  lang: LANG,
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
applyI18n();
resetWorkspace();
armed = CHALLENGES[0];
document.getElementById("chal-prompt").textContent = t("statusIdle");
setStatus("idle", t("statusIdle"));
renderLegend();
render();
