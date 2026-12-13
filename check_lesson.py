#!/usr/bin/env python3
"""Repo wrapper around the lesson-animator checker: checks every built lesson page.

Usage: python3 check_lesson.py [--strict]
Exit code 1 on any error (or warning with --strict).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL = Path.home() / ".vibe/skills/lesson-animator"


def main() -> int:
    pages = sorted((ROOT / "docs/lessons").glob("part-*/index.html")) \
        + sorted((ROOT / "docs/fr/lessons").glob("part-*/index.html")) \
        + sorted((ROOT / "docs/zh/lessons").glob("part-*/index.html"))
    if not pages:
        print("no built lesson pages under docs/lessons/part-*/index.html")
        return 1
    cmd = [sys.executable, str(SKILL / "scripts/check_lesson.py"), *map(str, pages),
           "--sheets", str(ROOT / "lessons-src/build/check-all")]
    if "--strict" in sys.argv:
        cmd.append("--strict")
    print(" ".join(cmd))
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    raise SystemExit(main())
