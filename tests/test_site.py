#!/usr/bin/env python3
"""Playwright (Chromium) end-to-end tests for the built GitHub Pages tree (docs/).

Verifies: 0 console/page errors; lesson player auto-loads part 1; pause-and-predict
checkpoints are centered, non-clipping, spoiler-free and auto-resume; theme syncs via
localStorage["site-theme"] across page + lesson + lab iframes; the lab renders per-edge
usage/cap labels and the BFS wavefront stepper; 0/8 challenges pass on load/Start/Reset;
real user actions pass challenges.

Run: python3 tests/test_site.py   (serves docs/ on a local port itself)
"""
from __future__ import annotations

import subprocess
import time
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 8932
BASE = f"http://127.0.0.1:{PORT}"


class Site:
    def __init__(self):
        self.server = subprocess.Popen(
            ["python3", "-m", "http.server", str(PORT), "--directory", str(ROOT / "docs"), "--bind", "127.0.0.1"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        time.sleep(1.2)
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch()

    def close(self):
        self.browser.close()
        self.pw.stop()
        self.server.terminate()

    def page(self, url, errors):
        pg = self.browser.new_page()
        pg.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.goto(BASE + url)
        return pg


class TestSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = Site()

    @classmethod
    def tearDownClass(cls):
        cls.site.close()

    # ------------------------------------------------------------- index shell
    def test_01_index_loads_no_errors_and_frames(self):
        errors = []
        pg = self.site.page("/index.html", errors)
        pg.wait_for_timeout(1500)
        self.assertIn("Maze routing on GCells", pg.title() + pg.content())
        self.assertIsNotNone(pg.query_selector("#frame-lesson"))
        self.assertIsNotNone(pg.query_selector("#frame-lab"))
        # part-1 auto-load inside the player iframe
        pg.wait_for_timeout(2500)
        frame = pg.frame_locator("#frame-lesson")
        src = pg.evaluate("document.getElementById('frame-lesson').contentWindow.location.href")
        self.assertIn("lessons/", src)
        inner = pg.evaluate(
            "(() => { const f = document.getElementById('frame-lesson');"
            " return f.contentDocument ? f.contentDocument.querySelector('iframe')?.getAttribute('src') : null; })()")
        self.assertIsNotNone(inner)
        self.assertIn("part-1", inner, f"part-1 must auto-load in the player, got {inner}")
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    # ------------------------------------------------------------- theme sync
    def test_02_theme_sync_across_page_lesson_lab(self):
        errors = []
        pg = self.site.page("/index.html", errors)
        pg.wait_for_timeout(800)
        for theme in ("dark", "light"):
            pg.evaluate(f"localStorage.setItem('site-theme','{theme}')")
            pg.reload()
            pg.wait_for_timeout(1800)
            self.assertEqual(pg.evaluate("localStorage.getItem('site-theme')"), theme)
            self.assertEqual(pg.evaluate("document.documentElement.getAttribute('data-theme')"), theme)
            lesson_theme = pg.evaluate(
                "(() => { const f = document.getElementById('frame-lesson');"
                " return f.contentDocument.documentElement.getAttribute('data-theme'); })()")
            self.assertEqual(lesson_theme, theme, f"lesson player iframe must follow site-theme={theme}")
            # the part page nested inside the player also follows
            part_theme = pg.evaluate(
                "(() => { const f = document.getElementById('frame-lesson');"
                " const fr = f.contentDocument.querySelector('iframe');"
                " return fr && fr.contentDocument ? fr.contentDocument.documentElement.getAttribute('data-theme') : null; })()")
            self.assertEqual(part_theme, theme, f"nested lesson part iframe must follow site-theme={theme}")
            lab_theme = pg.evaluate(
                "(() => { const f = document.getElementById('frame-lab');"
                " return f.contentDocument.documentElement.getAttribute('data-theme'); })()")
            self.assertEqual(lab_theme, theme, f"lab iframe must follow site-theme={theme}")
        # toggle button flips and persists (loop ended on "light")
        pg.click("#theme-toggle")
        self.assertEqual(pg.evaluate("localStorage.getItem('site-theme')"), "dark")
        pg.click("#theme-toggle")
        self.assertEqual(pg.evaluate("localStorage.getItem('site-theme')"), "light")
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    # ------------------------------------------------------------- checkpoints
    def test_03_checkpoints_centered_nonclipping_nospoiler_autoresume(self):
        errors = []
        pg = self.site.page("/lessons/part-2/index.html", errors)
        pg.wait_for_timeout(1200)
        # find the first checkpoint time from the page's own config
        qtimes = pg.evaluate(
            "(() => { const cfg = window.__lessonCfg || null; return cfg ? cfg : null; })()")
        # drive the audio to the first question time via the page's audio element
        info = pg.evaluate("""(() => {
          const au = document.querySelector('audio');
          const stage = document.querySelector('.stage');
          // read question times from the embedded storyboard config if exposed
          const m = document.documentElement.innerHTML.match(/"questions"\\s*:\\s*\\[([^\\]]*)\\]/);
          return { hasAudio: !!au, duration: au ? au.duration : null };
        })()""")
        self.assertTrue(info["hasAudio"], "lesson page must have an audio element")
        # jump to just before the first checkpoint (part-2 mid question at the wavefront anchor)
        qt = pg.evaluate("""(() => {
          const cfg = JSON.parse(document.getElementById('lesson-data')?.textContent || '{}');
          return null;
        })()""")
        # robust: use the page API — seek audio to each question time reported by the engine
        qtimes = pg.evaluate("""(() => {
          // the engine exposes the storyboard through the built config script tag
          const s = document.querySelector('script#sb, script[type="application/json"]');
          return window.LESSON_QUESTION_TIMES || null;
        })()""")
        # fallback: parse from page source is overkill; use engine pause detection:
        # play and wait until stage gets class 'asking'
        pg.evaluate("(() => { const au = document.querySelector('audio'); au.muted = true; au.playbackRate = 4; au.play(); })()")
        deadline = time.time() + 90
        asked = False
        while time.time() < deadline:
            st = pg.evaluate("document.querySelector('.stage')?.className || ''")
            if "asking" in st:
                asked = True
                break
            time.sleep(0.3)
        self.assertTrue(asked, "stage never entered 'asking' (checkpoint did not auto-pause)")
        # card centered, non-clipping, no spoiler markup in option labels
        card = pg.evaluate("""(() => {
          const card = document.querySelector('.stage .qcard, .stage .question, .stage [class*="qcard"]') ||
                       document.querySelector('.stage .overlay.asking, .stage .ov.asking');
          const stage = document.querySelector('.stage').getBoundingClientRect();
          const els = [...document.querySelectorAll('.stage *')].filter(e => e.classList && [...e.classList].some(c => /q|ask|card|overlay/i.test(c)));
          return { stage: { x: stage.x, y: stage.y, w: stage.width, h: stage.height }, n: els.length,
                   html: document.querySelector('.stage').innerHTML.slice(0, 4000) };
        })()""")
        opts = pg.evaluate("""(() => [...document.querySelectorAll('.stage button, .qbtns .btn')]
          .map(b => b.textContent.trim()).filter(t => t && t.length < 80))()""")
        self.assertGreaterEqual(len(opts), 2, f"checkpoint must show options, got {opts}")
        for o in opts:
            self.assertNotRegex(o, r"\*\*|!!|##", f"spoiler markup in option label: {o!r}")
        # card geometry: inside the viewport, roughly centered horizontally
        box = pg.evaluate("""(() => {
          const card = document.querySelector('.stage .qcard');
          if (!card) return null;
          const r = card.getBoundingClientRect();
          return { x: r.x, y: r.y, w: r.width, h: r.height, vw: innerWidth, vh: innerHeight };
        })()""")
        self.assertIsNotNone(box, "question card element not found")
        self.assertGreaterEqual(box["x"], 0, "card clipped left")
        self.assertGreaterEqual(box["y"], 0, "card clipped top")
        self.assertLessEqual(box["x"] + box["w"], box["vw"] + 1, "card clipped right")
        self.assertLessEqual(box["y"] + box["h"], box["vh"] + 1, "card clipped bottom")
        cx = box["x"] + box["w"] / 2
        self.assertGreater(cx, box["vw"] * 0.25, "card not centered (left)")
        self.assertLess(cx, box["vw"] * 0.75, "card not centered (right)")
        # answer the first option -> auto-resume within ~4 s
        before = pg.evaluate("document.querySelector('audio').paused")
        pg.evaluate("(() => { const b = [...document.querySelectorAll('.stage button, .qbtns .btn')].find(x => x.offsetWidth > 0); b.click(); })()")
        time.sleep(4.5)
        after = pg.evaluate("""(() => ({ paused: document.querySelector('audio').paused,
          asking: document.querySelector('.stage').className }))()""")
        self.assertFalse(after["paused"], "audio did not auto-resume after answering")
        self.assertNotIn("asking", after["asking"], "stage still 'asking' after answer")
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    # ------------------------------------------------------------- lab
    def test_04_lab_edge_labels_and_wavefront(self):
        errors = []
        pg = self.site.page("/lab/index.html", errors)
        pg.wait_for_timeout(900)
        labels = pg.evaluate("window.__lab.getEdgeLabels()")
        self.assertEqual(len(labels), 10, f"expected 10 per-edge labels, got {len(labels)}")
        self.assertTrue(all("/" in l["label"] and l["cap"] == 2 for l in labels), "labels must be u/cap")
        self.assertEqual(pg.evaluate("window.__lab.getState().routes"), 0)
        # route maze, then step the wavefront on net 5 until skips + path appear
        pg.click("#route-maze")
        pg.wait_for_timeout(200)
        st = pg.evaluate("window.__lab.getState()")
        self.assertEqual(st["routes"], 6)
        self.assertEqual(st["overflow"]["total"], 2, "canonical maze total on spread must be 2")
        labels = pg.evaluate("window.__lab.getEdgeLabels()")
        hot = [l for l in labels if l["overflow"] > 0]
        self.assertEqual(len(hot), 2, f"expected 2 overflowed edges, got {hot}")
        for _ in range(14):
            pg.click("#wave-step")
        st = pg.evaluate("window.__lab.getState()")
        self.assertIsNotNone(st["wave"]["trace"], "wavefront trace missing")
        self.assertGreater(len(st["wave"]["trace"]["skipped"]), 0, "no skipped saturated edge shown")
        self.assertIsNotNone(st["wave"]["trace"]["path"], "no final path")
        self.assertEqual(st["wave"]["trace"]["path"], ["1,0", "1,1", "2,1", "3,1", "3,0", "2,0"])
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    def test_05_challenges_antigaming_and_real_actions(self):
        errors = []
        pg = self.site.page("/lab/index.html", errors)
        pg.wait_for_timeout(900)
        ids = pg.evaluate("window.__lab.challenges")
        self.assertEqual(len(ids), 8)
        # 0/8 may pass on load / Start / Reset + Check
        for cid in ids:
            pg.select_option("#chal-select", cid)
            pg.click("#chal-start")
            pg.click("#chal-check")
        st = pg.evaluate("window.__lab.getState()")
        self.assertEqual(st["cleared"], [], f"challenges passed without user action: {st['cleared']}")
        pg.click("#reset-workspace")
        pg.click("#chal-check")
        st = pg.evaluate("window.__lab.getState()")
        self.assertEqual(st["cleared"], [], "challenges passed on Reset+Check")
        # real user actions pass challenges
        pg.select_option("#chal-select", "maze-runs")
        pg.click("#chal-start")
        pg.click("#route-maze")
        pg.click("#chal-check")
        st = pg.evaluate("window.__lab.getState()")
        self.assertIn("maze-runs", st["cleared"])
        pg.select_option("#chal-select", "l-overflow")
        pg.click("#chal-start")
        pg.click("#route-lhv")
        pg.click("#chal-check")
        st = pg.evaluate("window.__lab.getState()")
        self.assertIn("l-overflow", st["cleared"])
        self.assertGreater(st["overflow"]["total"], 0)
        # wavefront challenge passes with real stepping
        pg.select_option("#chal-select", "wave-skip")
        pg.click("#chal-start")
        pg.click("#route-maze")
        for _ in range(14):
            pg.click("#wave-step")
        pg.click("#chal-check")
        st = pg.evaluate("window.__lab.getState()")
        self.assertIn("wave-skip", st["cleared"])
        # failure shows missing reasons (hint feedback)
        pg.select_option("#chal-select", "zero-maze")
        pg.click("#chal-start")
        pg.click("#route-maze")
        pg.click("#chal-check")
        st = pg.evaluate("window.__lab.getState()")
        self.assertNotIn("zero-maze", st["cleared"])
        missing = pg.eval_on_selector("#chal-missing", "el => el.textContent")
        self.assertIn("need 0", missing)
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
