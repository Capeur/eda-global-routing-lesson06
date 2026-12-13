#!/usr/bin/env python3
"""Write FR + ZH transcripts for parts 1-3 and inject "zh" into every storyboard
text/anchor (en+fr already present). Per-slide sentence counts must equal the EN
counts (subtitle builds require it) — verified at the end via lessonlib.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / ".vibe/skills/lesson-animator/scripts"))
from lessonlib import slide_sentences  # noqa: E402

# ------------------------------------------------------------- transcripts
TRANSCRIPTS = {
    1: {
        "fr": """# Leçon 06, partie 1 — Des motifs au labyrinthe

## Slide 1 — Les motifs débordent
Bienvenue après les leçons de routage par motifs. Les routes en L et en Z sont rapides, mais elles sont aveugles à la congestion. Sur cette petite puce, plusieurs nets peuvent s'empiler sur la même arête de GCell. Quand cela arrive, le routeur par motif fait déborder l'arête.

## Slide 2 — Le graphe de GCells
Le routage global travaille sur une grille grossière de GCells. Notre puce jouet fait douze sur huit unités, découpée en quatre fois deux GCells. Les GCells voisines partagent une arête, et chaque arête a une capacité de deux. Dix arêtes au total.

## Slide 3 — Placement étalé
Six cellules sont sur le placement étalé. A et C sont dans la colonne de gauche, B et D à droite. E et F sont au milieu, et chaque borne tombe dans une seule GCell, dessinée ici comme un nœud du graphe.

## Slide 4 — Couloirs partagés
Router le net A vers B avec un motif en L suit la rangée du bas. Le net à quatre broches réutilise les mêmes couloirs plus tard. L'arête du bas au milieu porte alors un usage de trois pour une capacité de deux. C'est du débordement, montré en rouge.

## Slide 5 — Totaux en L
Le routage séquentiel L-HV des six nets laisse un débordement total de trois sur le placement étalé. L-VH en laisse un. Les motifs seuls ne réparent pas un couloir chaud, car ils ne regardent jamais l'usage en direct.

## Slide 6 — La question
Quand une route par motif heurte une arête saturée, que doit faire le routeur ? Retenez cette pensée. Le routeur labyrinthe a une réponse.
""",
        "zh": """# 第06课 第1部分 — 从拐角模式到迷宫

## Slide 1 — 模式会溢出
欢迎回到拐角布线课程。L 形和 Z 形路线很快，但它们对拥塞视而不见。在这块小芯片上，多条网可以堆到同一条 GCell 边上。一旦发生，模式布线就会让这条边溢出。

## Slide 2 — GCell 网格图
全局布线工作在粗粒度的 GCell 网格上。我们的玩具芯片是 12×8 单位，切成 4×2 个 GCell。相邻的 GCell 共享一条边，每条边容量为 2。一共 10 条边。

## Slide 3 — 展开布局
六个单元位于展开布局。A 和 C 在左列，B 和 D 在右侧。E 和 F 在中间，每个引脚落在唯一一个 GCell 中，这里画成图的一个节点。

## Slide 4 — 共享走廊
用 L 模式把网 A 布到 B 会沿底行直走。四引脚网稍后再次使用同样的走廊。中间底边的用量达到 3，而容量只有 2。这就是溢出，用红色标出。

## Slide 5 — L 的总计
六条网按顺序做 L-HV 布线，在展开布局上留下总溢出 3。L-VH 只留下 1。模式布线无法修复过热走廊，因为它们从不查看实时用量。

## Slide 6 — 问题
当模式路线遇到饱和边时，布线器应该怎么做？记住这个问题。迷宫布线会给出答案。
""",
    },
    2: {
        "fr": """# Leçon 06, partie 2 — Front d'onde BFS, saut dur

## Slide 1 — Le routage labyrinthe
Le routage labyrinthe explore directement le graphe de GCells. Il lance une recherche en largeur depuis la GCell de départ jusqu'à la GCell d'arrivée. La première fois que la recherche atteint le but, le chemin trouvé est un plus court chemin faisable.

## Slide 2 — La règle du saut dur
La règle qui compte est le saut. Avant de s'étendre sur une arête, le labyrinthe lit l'usage courant de cette arête. Si l'usage est supérieur ou égal à la capacité, l'arête est ignorée. Elle n'est jamais traversée, même une seule fois.

## Slide 3 — Le front d'onde
Regardez le front d'onde s'étendre depuis E en GCell 1,0 vers F en 2,0. L'arête directe est saturée, donc la recherche en largeur l'ignore et passe par le haut. Les nœuds verts sont visités ; les croix rouges sont les arêtes ignorées.

## Slide 4 — Le détour
Le front d'onde atteint le but par 1,1, puis 2,1, puis 3,1, descend à 3,0, et revient à 2,0. Ce détour fait six GCells, mais chaque arête est faisable. Le labyrinthe préfère un chemin faisable plus long à un chemin plus court qui déborde.

## Slide 5 — Totaux séquentiels
Router les six nets séquentiellement avec le labyrinthe dépose l'usage au fur et à mesure. Sur le placement étalé, le résultat est un débordement total de deux, max un, sur deux arêtes. L-HV avait trois. Le labyrinthe n'est pas magique, mais il respecte la capacité.

## Slide 6 — Pause et prédiction
Vérification rapide. Si toutes les arêtes autour du but sont à capacité, que renvoie le routeur labyrinthe ? Un chemin au hasard, un chemin par une arête pleine, ou rien du tout ?
""",
        "zh": """# 第06课 第2部分 — BFS 波前与硬跳过

## Slide 1 — 迷宫布线
迷宫布线直接搜索 GCell 网格图。它从起点 GCell 到目标 GCell 运行广度优先搜索。搜索第一次到达目标时，找到的路径就是一条最短可行路径。

## Slide 2 — 硬跳过规则
关键的规则是跳过。在跨过某条边之前，迷宫会读取该边当前的用量。如果用量大于等于容量，这条边就被跳过。它绝不被穿过，哪怕一次。

## Slide 3 — 波前
看波前从 GCell 1,0 里的 E 扩展到 2,0 里的 F。直达边已经饱和，所以广度优先搜索跳过它，从上方绕行。绿色节点是已访问的；红色十字是被跳过的边。

## Slide 4 — 绕行
波前经过 1,1，再到 2,1，再到 3,1，向下到 3,0，最后回到 2,0 才到达目标。这条绕行路径有 6 个 GCell，但每条边都可行。迷宫宁愿走更长的可行路径，也不要更短的溢出路径。

## Slide 5 — 顺序总计
六条网按顺序用迷宫布线，用量随之累积。在展开布局上，结果是总溢出 2、最大 1，分布在 2 条边上。L-HV 是 3。迷宫不是魔法，但它尊重容量。

## Slide 6 — 暂停并预测
快速检查。如果目标周围所有边都满了，迷宫布线器会返回什么？一条随机路径、一条穿过满边的路径，还是什么都没有？
""",
    },
    3: {
        "fr": """# Leçon 06, partie 3 — Quand le labyrinthe échoue, et la suite

## Slide 1 — Quand le labyrinthe échoue
Parfois aucun chemin faisable n'existe. Si chaque arête vers le but est à capacité, la file se vide sans atteindre le but. Le labyrinthe renvoie alors None, c'est-à-dire aucun chemin. Un routeur pratique retombe sur un motif et enregistre le débordement.

## Slide 2 — Saut dur contre pénalité douce
Certains moteurs anciens utilisent une pénalité douce : une arête saturée coûte plus cher, mais elle peut quand même être traversée. C'est l'ancien comportement, gardé seulement comme contraste. Notre labyrinthe canonique fait un saut dur, et c'est ce que demande le quiz.

## Slide 3 — Quand utiliser le labyrinthe
Utilisez d'abord les motifs ; ils sont instantanés. Quand les couloirs saturent, lancez le labyrinthe pour les contourner. Le rip-up et reroute vient plus tard, dans sa propre leçon. Le labyrinthe appartient à l'étape globale.

## Slide 4 — Nets multi-broches
Jusqu'ici chaque net de démo avait deux broches. Les vrais nets en ont plusieurs. La prochaine leçon construit un arbre en étoile depuis la GCell centrale de la boîte englobante. C'est la leçon sept, et le routage labyrinthe à deux broches n'en a pas besoin.

## Slide 5 — Récapitulatif
Pour récapituler : le routage labyrinthe est une recherche en largeur sur le graphe de GCells avec une règle. Ignorez toute arête dont l'usage est au moins égal à la capacité. On trouve un plus court chemin faisable, ou None quand il n'en existe pas. Prochaine étape : les arbres multi-broches dans la leçon sept.
""",
        "zh": """# 第06课 第3部分 — 迷宫失效时，以及后续

## Slide 1 — 迷宫失效时
有时不存在可行路径。如果通向目标的每条边都满了，队列会排空却到不了目标。这时迷宫返回 None，也就是没有路径。实际布线器会回退到拐角模式，并记录下溢出。

## Slide 2 — 硬跳过 vs 软惩罚
一些旧引擎使用软惩罚：饱和边代价更高，但仍然可以被穿过。那是旧版行为，只作为对比保留。我们的标准迷宫采用硬跳过，这也是测验所问的内容。

## Slide 3 — 何时使用迷宫
先用模式，它们是瞬间完成的。当走廊饱和时，运行迷宫来绕行。拆除重布线在后面的课中单独讲。迷宫属于全局布线阶段。

## Slide 4 — 多引脚网
到目前为止每个演示网都只有两个引脚。真实的网有很多引脚。下一课会从包围盒中心 GCell 出发构建星形树。那是第七课的内容，两引脚迷宫布线不需要它。

## Slide 5 — 小结
小结一下：迷宫布线就是在 GCell 网格图上做广度优先搜索，只有一条规则。跳过任何用量大于等于容量的边。它找到一条最短可行路径；如果不存在，就返回 None。下一步：第七课的多引脚树。
""",
    },
}

# ------------------------------------------------------------- zh string map (keyed by EN text)
ZH = {
    "!!3/2!! overflow on 1,0–2,0": "!!3/2!! 1,0–2,0 边溢出",
    "!!skipped!! 3/2 on 1,0–2,0": "!!已跳过!! 1,0–2,0 边为 3/2",
    "**None.** The queue empties; part 3 shows the fallback.": "**None。** 队列排空；第3部分展示回退方案。",
    "**Overflow** — usage beyond capacity.": "**溢出**——用量超过容量。",
    "**Skip it.** usage ≥ capacity means the edge is never expanded.": "**跳过它。** 用量 ≥ 容量意味着该边绝不会被扩展。",
    "**Skipped.** Watch the red cross appear on that edge.": "**已跳过。** 看那条边上出现红色十字。",
    "**True.** Cost 11, but crossable. Ours hard-skips.": "**正确。** 代价 11，但可穿过。我们的标准版本硬跳过。",
    "**usage ≥ capacity.** Exactly quiz Q1.": "**用量 ≥ 容量。** 正是测验第1题。",
    "4×2 GCells, ten edges, capacity two each": "4×2 个 GCell，10 条边，每条容量 2",
    "A path through a full edge": "穿过满边的路径",
    "A random path": "随机路径",
    "A saturated edge has usage above capacity. What does the maze router do with it?": "一条饱和边的用量超过容量。迷宫布线器会怎么处理它？",
    "A soft-penalty maze can still cross a saturated edge. True or false?": "软惩罚迷宫仍然可以穿过饱和边。对还是错？",
    "Balance": "平衡",
    "Balance is about split sizes, not edges.": "平衡说的是划分大小，不是边。",
    "Bridge from Lesson 05 (L/Z pattern routing).": "承接第05课（L/Z 模式布线）。",
    "Coincident pins need no edge at all.": "重合的引脚根本不需要边。",
    "Compare the two engines.": "比较两种引擎。",
    "Core scope of Lesson 06.": "第06课的核心内容。",
    "Cross it at a penalty": "以惩罚代价穿过",
    "Edge 1,0–2,0 carries usage 3 over capacity 2. This is called…": "边 1,0–2,0 的用量为 3，容量为 2。这叫做……",
    "Empty edges are the cheapest, never skipped.": "空边最便宜，绝不会被跳过。",
    "False — soft also skips": "错——软版本也会跳过",
    "GCell graph": "GCell 网格图",
    "Global routing · Lesson 06 · Part 1 of 3": "全局布线 · 第06课 · 第 1/3 部分",
    "Global routing · Lesson 06 · Part 2 of 3": "全局布线 · 第06课 · 第 2/3 部分",
    "Global routing · Lesson 06 · Part 3 of 3": "全局布线 · 第06课 · 第 3/3 部分",
    "Green": "绿色",
    "Handoff to Lesson 07 (multi-pin bbox-center star). Lessons 08-11 and detailed A*/via routing are not taught here.": "交接给第07课（多引脚包围盒中心星形树）。第08-11课和详细 A*/过孔布线不在此讲授。",
    "Hard skip": "硬跳过",
    "Hard skip vs soft penalty": "硬跳过 vs 软惩罚",
    "If every edge around the goal is at capacity, the maze router returns…": "如果目标周围所有边都满了，迷宫布线器返回……",
    "Ignore usage completely": "完全忽略用量",
    "L and Z patterns are **blind** to congestion": "L 和 Z 模式对拥塞**视而不见**",
    "L-HV total": "L-HV 总计",
    "L-VH total": "L-VH 总计",
    "L-route A–B along the bottom row": "网 A–B 的 L 路线沿底行",
    "Lesson 06 · Part 1 — From patterns to maze": "第06课 · 第1部分 — 从模式到迷宫",
    "Lesson 06 · Part 2 — BFS wavefront, hard skip": "第06课 · 第2部分 — BFS 波前与硬跳过",
    "Lesson 06 · Part 3 — Failure, contrast, handoff": "第06课 · 第3部分 — 失效、对比、交接",
    "Lesson 07: bbox-center **star** for multi-pin nets": "第07课：多引脚网的包围盒中心**星形树**",
    "Maze": "迷宫",
    "Maze = **BFS** on the GCell graph": "迷宫 = GCell 网格上的 **BFS**",
    "Maze = BFS + **hard capacity-skip**": "迷宫 = BFS + **容量硬跳过**",
    "Maze routing": "迷宫布线",
    "Maze routing: BFS on the GCell graph": "迷宫布线：GCell 网格上的 BFS",
    "Maze routing skips edges where…": "迷宫布线会跳过……的边",
    "Multi-pin nets — Lesson 07": "多引脚网——第07课",
    "No — full edges are hard-skipped.": "不——满边会被硬跳过。",
    "No — it is skipped": "不——它会被跳过",
    "No — maze never invents a path.": "不——迷宫从不凭空造路径。",
    "No — soft only penalises; canonical skips.": "不——软版本只惩罚；标准版本会跳过。",
    "No — the wavefront detours around it.": "不——波前会绕开它。",
    "No — usage is exactly what the maze reads.": "不——用量正是迷宫读取的信息。",
    "None": "None",
    "None means no feasible path. The handoff to Lesson 07 multi-pin trees is on the last slides.": "None 表示没有可行路径。交接给第07课多引脚树的内容在最后几页。",
    "None — no feasible path": "None——没有可行路径",
    "One rule decides.": "一条规则决定。",
    "Only the legacy soft-penalty engine does that.": "只有旧版软惩罚引擎会那样做。",
    "Overflow": "溢出",
    "Overflow totals": "溢出总计",
    "Patterns first — maze when corridors saturate": "先用模式——走廊饱和时用迷宫",
    "Patterns overflow": "模式会溢出",
    "Pause and predict": "暂停并预测",
    "Sequential totals": "顺序总计",
    "Shared corridors": "共享走廊",
    "Skip it entirely": "完全跳过它",
    "Spread placement": "展开布局",
    "Spread placement: six terminals": "展开布局：六个引脚",
    "That is the legacy soft-penalty engine — ours never crosses a full edge.": "那是旧版软惩罚引擎——我们的标准版本绝不穿过满边。",
    "The GCell graph": "GCell 网格图",
    "The detour": "绕行",
    "The detour: 6 GCells, **all feasible**": "绕行路径：6 个 GCell，**全部可行**",
    "The direct edge 1,0–2,0 is saturated (3/2). Will the BFS cross it?": "直达边 1,0–2,0 已饱和（3/2）。BFS 会穿过它吗？",
    "The graph moves in time with the voice. Pause whenever you like, and click GCells to mark them visited.": "图形随语音移动。随时可暂停，点击 GCell 可标记为已访问。",
    "The hard-skip rule": "硬跳过规则",
    "The metric name from the overflow lesson.": "来自溢出那一课的指标名称。",
    "The question": "问题",
    "The quiz question of this lesson.": "本课的测验题。",
    "The search stops": "搜索停止",
    "The wavefront": "波前",
    "The wavefront pours around the top": "波前从上方绕行",
    "Think about the queue emptying.": "想想队列被排空的样子。",
    "Think about the search rule you are about to see.": "想想你即将看到的搜索规则。",
    "True — that is the legacy contrast": "对——这就是旧版对比",
    "Underflow": "欠载",
    "Underflow would be spare capacity.": "欠载指的是空闲容量。",
    "Watch the wavefront detour around the saturated edge. Click GCells to mark them visited.": "看波前绕开饱和边。点击 GCell 可标记为已访问。",
    "Welcome": "欢迎",
    "When maze fails": "迷宫失效时",
    "When maze fails — and what is next": "迷宫失效时——以及后续",
    "When to use maze": "何时使用迷宫",
    "Wrap up": "小结",
    "Yes, at a high penalty": "会，以很高的惩罚",
    "blind": "视而不见",
    "breadth": "广度",
    "canonical": "标准",
    "capacity": "容量",
    "capacity ##2## per edge": "每条边容量 ##2##",
    "check": "检查",
    "corridors": "走廊",
    "detour": "绕行",
    "fallback: L-route + record the overflow": "回退：L 路线 + 记录溢出",
    "falls": "回退",
    "feasible": "可行",
    "global": "全局",
    "hard-skip (canonical)": "硬跳过（标准）",
    "legacy": "旧版",
    "magic": "魔法",
    "max 1": "最大 1",
    "max 1 · 2 edges": "最大 1 · 2 条边",
    "max 2 · 2 edges": "最大 2 · 2 条边",
    "maze": "迷宫",
    "maze total": "迷宫总计",
    "maze total (preview)": "迷宫总计（预览）",
    "never": "绝不",
    "never crosses": "绝不穿过",
    "part 2": "第2部分",
    "patterns": "模式",
    "recap": "小结",
    "red": "红色",
    "rule": "规则",
    "saturated": "饱和",
    "sequentially": "顺序",
    "seven": "第七课",
    "shortest": "最短",
    "skip": "跳过",
    "soft": "软",
    "soft-penalty (legacy)": "软惩罚（旧版）",
    "spread": "展开",
    "star": "星形",
    "still crosses full edges": "仍会穿过满边",
    "the pins coincide": "引脚重合",
    "three": "3",
    "usage": "用量",
    "usage is at or above capacity": "用量大于等于容量",
    "usage is zero": "用量为零",
    "usage ≥ cap ⇒ skip": "用量 ≥ 容量 ⇒ 跳过",
    "usage ≥ capacity ⇒ the edge is never crossed": "用量 ≥ 容量 ⇒ 该边绝不被穿过",
    "wavefront": "波前",
}

ZH_ANCHORS = {  # en anchor -> zh substring that occurs in that slide's ZH transcript
    "Welcome": "欢迎", "blind": "视而不见", "GCells": "GCell", "capacity": "容量",
    "spread": "展开", "corridors": "走廊", "usage": "用量", "red": "红色",
    "three": "3", "saturated": "饱和", "maze": "迷宫",
    "Maze": "迷宫", "breadth": "广度", "shortest": "最短", "skip": "跳过",
    "never": "绝不", "wavefront": "波前", "Green": "绿色", "detour": "绕行",
    "feasible": "可行", "sequentially": "顺序", "magic": "魔法", "check": "检查",
    "None": "None", "falls": "回退", "soft": "软", "legacy": "旧版",
    "canonical": "标准", "patterns": "模式", "global": "全局", "star": "星形",
    "seven": "第七课", "recap": "小结", "rule": "规则",
}


def add_zh(obj, part):
    if isinstance(obj, dict):
        if "slide" in obj and isinstance(obj.get("en"), str) and "fr" in obj:
            a = ZH_ANCHORS.get(obj["en"])
            if a is None:
                raise SystemExit(f"part {part}: no ZH anchor for {obj['en']!r}")
            obj["zh"] = a
        elif isinstance(obj.get("en"), str) and isinstance(obj.get("fr"), str):
            if "zh" not in obj:
                zh = ZH.get(obj["en"])
                if zh is None:
                    raise SystemExit(f"part {part}: no ZH translation for {obj['en']!r}")
                obj["zh"] = zh
        for v in obj.values():
            add_zh(v, part)
    elif isinstance(obj, list):
        for v in obj:
            add_zh(v, part)


def main() -> None:
    for n in (1, 2, 3):
        d = ROOT / f"part-{n}"
        for lang in ("fr", "zh"):
            (d / f"transcript-{lang}.md").write_text(TRANSCRIPTS[n][lang], encoding="utf-8")
        sb_path = d / "storyboard.json"
        sb = json.loads(sb_path.read_text(encoding="utf-8"))
        add_zh(sb, n)
        sb_path.write_text(json.dumps(sb, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"part-{n}: transcripts fr/zh written, zh injected into storyboard")

    # verify per-slide sentence counts match EN (required by --subs builds)
    ok = True
    for n in (1, 2, 3):
        d = ROOT / f"part-{n}"
        last = 6 if n < 3 else 5
        counts = {}
        for lang in ("en", "fr", "zh"):
            tr = d / f"transcript-{lang}.md" if lang != "en" else d / "transcript.md"
            sents = slide_sentences(tr, 1, last, None)
            per = {}
            for s in sents:
                per[s["slide"]] = per.get(s["slide"], 0) + 1
            counts[lang] = per
        for slide in range(1, last + 1):
            c = {lang: counts[lang].get(slide, 0) for lang in counts}
            if len(set(c.values())) != 1:
                ok = False
                print(f"part-{n} slide {slide}: sentence counts differ: {c}")
    print("sentence counts per slide match across en/fr/zh:", ok)
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
