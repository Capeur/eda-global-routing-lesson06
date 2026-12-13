#!/usr/bin/env python3
"""0-DELTA parity test: shared/global-routing-core.js (Node) vs shared/gr_core.py.

Runs `node tests/dump_core.mjs`, computes the same quantities in Python, and
asserts every field matches exactly (0 DELTA): maze paths, edge usages, overflow
total/max/count, L-HV/L-VH, sequential maze, the saturated-edge detour
(1,0)->(1,1)->(2,1)->(3,1)->(3,0)->(2,0), the infeasible None case, Z floor
midpoint, bbox star center, rip-up usage, goldens.

Usage: python3 tests/test_core_parity.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))

import gr_core as py  # noqa: E402


def js_dump() -> dict:
    out = subprocess.run(
        ["node", str(ROOT / "tests" / "dump_core.mjs")],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def py_dump() -> dict:
    data = py.load_tiny_gr(ROOT / "shared" / "tiny_gr.json")
    cap = int(data.get("edge_capacity", py.EDGE_CAPACITY))
    term = py.terminals_from_positions(data["placement"])
    lhv = py.route_all_l(data["nets"], term, "HV")
    lvh = py.route_all_l(data["nets"], term, "VH")
    mz = py.route_all_maze(data["nets"], term, cap)
    usage_mz = py.usage_from_routes(mz)
    usage_lhv = py.usage_from_routes(lhv)
    rip_usage = py.ripup_reroute(lhv, dict(usage_lhv), cap, data["nets"], term)
    prefix_usage = py.usage_from_routes(py.route_all_maze(data["nets"][:5], term, cap))
    detour = py.maze_route((1, 0), (2, 0), prefix_usage, cap)
    detour_trace = py.maze_route_trace((1, 0), (2, 0), prefix_usage, cap)
    full = {e: cap for e in py.all_edges()}
    infeasible = py.maze_route((0, 0), (3, 1), full, cap)
    soft_usage = {
        py.edge_key((1, 0), (2, 0)): cap,
        py.edge_key((2, 1), (2, 0)): cap,
        py.edge_key((3, 0), (2, 0)): cap,
    }
    soft_infeasible = py.maze_route((1, 0), (2, 0), soft_usage, cap)
    soft = py.maze_route_soft((1, 0), (2, 0), soft_usage, cap)

    def keyed(u):
        return {py.edge_key_str(*e): v for e, v in sorted(u.items(), key=lambda kv: py.edge_key_str(*kv[0]))}

    def paths_of(routes):
        return [
            {"netIndex": r["netIndex"], "net": r["net"], "paths": [[py.gcell_key(g) for g in p] for p in r["paths"]]}
            for r in routes
        ]

    def ov(u):
        o = py.edge_overflow(u, cap)
        return {"total": o["total"], "max": o["max"], "count": o["count"]}

    ct = py.terminals_from_positions(py.CLUSTER_SEED)
    ov_cl = py.edge_overflow(py.usage_from_routes(py.route_all_l(data["nets"], ct, "HV")), cap)
    star_c = py.multipin_star([term["A"], term["B"], term["C"], term["D"]])["center"]
    return {
        "goldens": py.compute_goldens(),
        "edgeCount": len(py.all_edges()),
        "terminals": {k: list(v) for k, v in term.items()},
        "lhv": {"routes": paths_of(lhv), "overflow": ov(usage_lhv), "usage": keyed(usage_lhv)},
        "lvh": {"routes": paths_of(lvh), "overflow": ov(py.usage_from_routes(lvh)), "usage": keyed(py.usage_from_routes(lvh))},
        "maze": {"routes": paths_of(mz), "overflow": ov(usage_mz), "usage": keyed(usage_mz)},
        "ripupUsage": keyed(rip_usage),
        "ripupOverflow": ov(rip_usage),
        "detour": [py.gcell_key(g) for g in detour] if detour else None,
        "detourTrace": detour_trace,
        "infeasible": None if infeasible is None else [py.gcell_key(g) for g in infeasible],
        "softInfeasible": None if soft_infeasible is None else [py.gcell_key(g) for g in soft_infeasible],
        "softContrast": [py.gcell_key(g) for g in soft],
        "zFloor": [py.gcell_key(g) for g in py.z_route((0, 0), (3, 1), "HZ")],
        "lHV": [py.gcell_key(g) for g in py.l_route((0, 0), (2, 1), "HV")],
        "starCenterNet4": list(star_c),
        "hpwl": py.total_hpwl(data["placement"], data["nets"]),
        "clusterLhvOv": {"total": ov_cl["total"], "max": ov_cl["max"], "count": ov_cl["count"]},
    }


def diff(js: dict, pyv: dict, path: str = "") -> list[str]:
    """Collect every leaf where the two JSON trees differ."""
    out = []
    if type(js) is not type(pyv) and not (isinstance(js, (int, float)) and isinstance(pyv, (int, float))):
        out.append(f"{path}: type {type(js).__name__} != {type(pyv).__name__} ({js!r} vs {pyv!r})")
        return out
    if isinstance(js, dict):
        for k in sorted(set(js) | set(pyv)):
            if k not in js:
                out.append(f"{path}.{k}: missing in JS")
            elif k not in pyv:
                out.append(f"{path}.{k}: missing in Python")
            else:
                out.extend(diff(js[k], pyv[k], f"{path}.{k}"))
    elif isinstance(js, list):
        if len(js) != len(pyv):
            out.append(f"{path}: length {len(js)} != {len(pyv)} ({js!r} vs {pyv!r})")
        else:
            for i, (a, b) in enumerate(zip(js, pyv)):
                out.extend(diff(a, b, f"{path}[{i}]"))
    else:
        if isinstance(js, float) or isinstance(pyv, float):
            if abs(float(js) - float(pyv)) > 1e-12:
                out.append(f"{path}: {js!r} != {pyv!r}")
        elif js != pyv:
            out.append(f"{path}: {js!r} != {pyv!r}")
    return out


class TestCoreParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = js_dump()
        cls.py = py_dump()
        cls.deltas = diff(cls.js, cls.py)

    def test_zero_delta(self):
        self.assertEqual(self.deltas, [], "JS vs Python deltas:\n" + "\n".join(self.deltas[:40]))

    def test_canonical_maze_hard_skip(self):
        # quiz Q1 semantics: saturated edges are skipped, never traversed
        tr = self.py["detourTrace"]
        self.assertIn("1,0|2,0", tr["skipped"])
        self.assertEqual(self.py["detour"], ["1,0", "1,1", "2,1", "3,1", "3,0", "2,0"])
        self.assertTrue(self.js["goldens"]["infeasibleReturnsNone"])
        self.assertIsNone(self.py["infeasible"])

    def test_soft_contrast_differs_from_canonical(self):
        # every edge into the goal at cap: canonical BFS says None, the legacy
        # soft-penalty engine still crosses a saturated edge (teaching contrast)
        self.assertIsNone(self.py["softInfeasible"])
        self.assertEqual(self.py["softContrast"], ["1,0", "2,0"])

    def test_goldens_values(self):
        g = self.py["goldens"]
        self.assertEqual(g["edgeCount"], 10)
        self.assertEqual(g["edgeCapacity"], 2)
        self.assertEqual(g["starCenterNet4"], [1, 0])          # bbox center (parity fix)
        self.assertEqual(g["zMidFloor"][2], "1,1")              # floor midpoint (parity fix)
        self.assertEqual(g["spreadLhvTotalOv"], 3)             # bbox-center star changes this vs old JS golden 2
        self.assertEqual(g["spreadLvhTotalOv"], 1)
        self.assertEqual(g["mazeSpreadTotalOv"], 2)
        self.assertEqual(g["mazeSpreadMaxOv"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
