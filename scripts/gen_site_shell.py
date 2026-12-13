#!/usr/bin/env python3
"""Generate the trilingual GitHub Pages shells: docs/index.html (en), docs/fr/, docs/zh/.

Each shell embeds the language's lesson player and browser lab in iframes, keeps the
Light/Dark toggle synced via localStorage["site-theme"], and offers an EN | FR | 中文
switcher that preserves the theme (it lives in the same localStorage key).
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SHELLS = {
    "en": {
        "dir": "", "lang": "en",
        "title": "Lesson 06 — Maze routing on GCells (standalone, EN/FR/ZH)",
        "eyebrow": "eda-global-routing-lesson06 · standalone upgrade of eda-learning module02-05-maze-gcell-route",
        "h1": "Lesson 06 — Maze routing on GCells",
        "lede": ("Animated narrated lesson (3 parts, EN voice) + strict interactive browser lab on the canonical "
                 "hard-skip BFS engine. The shared engine has 0-DELTA parity between JavaScript and Python "
                 "(shared/global-routing-core.js ↔ shared/gr_core.py — see tests/test_core_parity.py)."),
        "lessonH": "🎬 Animated lesson (voice-synced, pause & predict checkpoints, questions toggle, volume/boost)",
        "labH": "🧪 Interactive browser lab (maze routing)",
        "footer": ("Theme and language are synced across this page, the lesson player and the lab via "
                   "localStorage (site-theme). Sources: lessons-src/ → docs/lessons/, lab-src/ → docs/lab/. "
                   "See README.md and WHAT_CHANGED.md."),
        "switcherAria": "Language",
    },
    "fr": {
        "dir": "fr/", "lang": "fr",
        "title": "Leçon 06 — Routage labyrinthe sur les GCells (autonome, EN/FR/ZH)",
        "eyebrow": "eda-global-routing-lesson06 · version autonome du module eda-learning module02-05-maze-gcell-route",
        "h1": "Leçon 06 — Routage labyrinthe sur les GCells",
        "lede": ("Leçon animée narrée (3 parties, voix FR) + laboratoire navigateur strict sur le moteur BFS canonique "
                 "à saut dur. Le moteur partagé a 0 DELTA entre JavaScript et Python "
                 "(shared/global-routing-core.js ↔ shared/gr_core.py — voir tests/test_core_parity.py)."),
        "lessonH": "🎬 Leçon animée (synchronisée à la voix, pauses « devinez », bascule Questions, volume/boost)",
        "labH": "🧪 Laboratoire navigateur interactif (routage labyrinthe)",
        "footer": ("Le thème et la langue sont synchronisés entre cette page, le lecteur de leçon et le labo via "
                   "localStorage (site-theme). Sources : lessons-src/ → docs/fr/lessons/, lab-src/ → docs/fr/lab/. "
                   "Voir README.md et WHAT_CHANGED.md."),
        "switcherAria": "Langue",
    },
    "zh": {
        "dir": "zh/", "lang": "zh",
        "title": "第06课 — GCell 网格上的迷宫布线（独立版，EN/FR/中文）",
        "eyebrow": "eda-global-routing-lesson06 · eda-learning module02-05-maze-gcell-route 的独立升级版",
        "h1": "第06课 — GCell 网格上的迷宫布线",
        "lede": ("配音动画课（3 个部分，中文语音）+ 严格防作弊的交互式浏览器实验，基于标准硬跳过 BFS 引擎。"
               "共享引擎在 JavaScript 与 Python 之间 0 差异（shared/global-routing-core.js ↔ shared/gr_core.py，"
               "见 tests/test_core_parity.py）。"),
        "lessonH": "🎬 动画课（语音同步，暂停预测检查点、提问开关、音量/增强）",
        "labH": "🧪 交互式浏览器实验（迷宫布线）",
        "footer": ("主题与语言通过 localStorage（site-theme）在页面、课程播放器和实验 iframe 间同步。"
                   "源码：lessons-src/ → docs/zh/lessons/，lab-src/ → docs/zh/lab/。见 README.md 与 WHAT_CHANGED.md。"),
        "switcherAria": "语言",
    },
}

TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}" data-lang="{lang}" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <style>
    :root, html[data-theme="light"] {{
      color-scheme: light;
      --bg: #f6f8fb; --surface: #ffffff; --ink: #0f172a; --muted: #64748b;
      --border: #e2e8f0; --accent: #1d4ed8; --accent-ink: #ffffff;
    }}
    html[data-theme="dark"] {{
      color-scheme: dark;
      --bg: #0b1220; --surface: #111a2e; --ink: #e5eaf3; --muted: #94a3b8;
      --border: #24304d; --accent: #7aa2ff; --accent-ink: #0b1220;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink);
      font: 16px/1.55 "Source Sans 3", system-ui, -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    header.top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem;
      max-width: 1280px; margin: 0 auto; padding: 1.4rem 1.5rem 0.4rem; flex-wrap: wrap; }}
    .eyebrow {{ margin: 0; color: var(--muted); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.08em; }}
    h1 {{ margin: 0.1rem 0 0.3rem; font-size: 1.7rem; }}
    .lede {{ margin: 0; color: var(--muted); max-width: 75ch; }}
    .controls {{ display: flex; gap: 0.5rem; align-items: center; }}
    .btn {{ border: 1px solid var(--border); background: var(--surface); color: var(--ink);
      border-radius: 8px; padding: 0.4rem 0.8rem; font: inherit; cursor: pointer; text-decoration: none; display: inline-block; }}
    .btn.primary {{ background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }}
    .langs {{ display: inline-flex; border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }}
    .langs a {{ padding: 0.4rem 0.7rem; text-decoration: none; color: var(--muted); font-size: 0.9rem; }}
    .langs a.on {{ background: var(--ink); color: var(--bg); }}
    main {{ max-width: 1280px; margin: 0 auto; padding: 0.6rem 1.5rem 2rem; display: flex; flex-direction: column; gap: 1rem; }}
    section.panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }}
    section.panel > h2 {{ margin: 0; padding: 0.7rem 1rem; font-size: 1.05rem; border-bottom: 1px solid var(--border); }}
    iframe {{ width: 100%; border: 0; display: block; background: var(--bg); }}
    #frame-lesson {{ height: 800px; }}
    #frame-lab {{ height: 940px; }}
    footer {{ max-width: 1280px; margin: 0 auto; padding: 0 1.5rem 2rem; color: var(--muted); font-size: 0.85rem; }}
    footer code {{ background: var(--surface); border: 1px solid var(--border); border-radius: 4px; padding: 0 0.3em; }}
  </style>
</head>
<body>
  <header class="top">
    <div>
      <p class="eyebrow">{eyebrow}</p>
      <h1>{h1}</h1>
      <p class="lede">{lede}</p>
    </div>
    <div class="controls">
      <nav class="langs" aria-label="{switcherAria}">
        <a href="../index.html" data-l="en" class="{on_en}">EN</a>
        <a href="../fr/index.html" data-l="fr" class="{on_fr}">FR</a>
        <a href="../zh/index.html" data-l="zh" class="{on_zh}">中文</a>
      </nav>
      <button id="theme-toggle" class="btn" type="button" aria-label="Toggle light/dark theme">🌙</button>
    </div>
  </header>

  <main>
    <section class="panel" aria-label="Animated lesson">
      <h2>{lessonH}</h2>
      <iframe id="frame-lesson" src="lessons/index.html" title="Animated lesson player"></iframe>
    </section>
    <section class="panel" aria-label="Interactive browser lab">
      <h2>{labH}</h2>
      <iframe id="frame-lab" src="lab/index.html" title="Interactive maze routing lab"></iframe>
    </section>
  </main>

  <footer>{footer}</footer>

  <script>
    (function () {{
      var root = document.documentElement;
      var btn = document.getElementById("theme-toggle");
      function apply(t) {{
        root.setAttribute("data-theme", t === "dark" ? "dark" : "light");
        btn.textContent = t === "dark" ? "☀️" : "🌙";
      }}
      apply(localStorage.getItem("site-theme") || "light");
      btn.addEventListener("click", function () {{
        var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
        localStorage.setItem("site-theme", next);   // storage event syncs the iframes
        apply(next);
      }});
      window.addEventListener("storage", function (ev) {{
        if (ev.key === "site-theme") apply(ev.newValue || "light");
      }});
    }})();
  </script>
</body>
</html>
"""


def main() -> None:
    for lang, cfg in SHELLS.items():
        d = ROOT / "docs" / cfg["dir"]
        d.mkdir(parents=True, exist_ok=True)
        html = TEMPLATE.format(
            lang=lang, title=cfg["title"], eyebrow=cfg["eyebrow"], h1=cfg["h1"], lede=cfg["lede"],
            lessonH=cfg["lessonH"], labH=cfg["labH"], footer=cfg["footer"], switcherAria=cfg["switcherAria"],
            on_en="on" if lang == "en" else "", on_fr="on" if lang == "fr" else "", on_zh="on" if lang == "zh" else "",
        )
        (d / "index.html").write_text(html, encoding="utf-8")
        print(f"wrote docs/{cfg['dir']}index.html ({lang})")


if __name__ == "__main__":
    main()
