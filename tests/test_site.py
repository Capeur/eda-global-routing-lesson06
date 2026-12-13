#!/usr/bin/env python3
"""Playwright (Chromium) end-to-end tests for the built GitHub Pages tree (docs/).

Covers (EN + FR + ZH):
  - shells and browser labs load with 0 console/page errors, translated UI, 0/8 free passes
    on load/Start/Reset in every language, real user actions pass challenges;
  - lesson player auto-loads part 1; checkpoints centered/non-clipping/spoiler-free/auto-resume;
  - v5.6 Questions toggle: OFF => no checkpoint pause, OFF mid-card => dismiss+resume, persisted;
  - v5.6 volume: mute => gain 0, slider 50 => log gain ~0.10 (< 0.25), slider 150 => GainNode > 2.0,
    volume/mute/questions persist across reload;
  - Light/Dark theme + language switcher across page/lesson/lab iframes.

Run: python3 tests/test_site.py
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

SHELLS = {"en": "/index.html", "fr": "/fr/index.html", "zh": "/zh/index.html"}
LABS = {"en": "/lab/index.html", "fr": "/fr/lab/index.html", "zh": "/zh/lab/index.html"}
H1 = {"en": "Maze routing on GCells", "fr": "Routage labyrinthe sur les GCells", "zh": "GCell 网格上的迷宫布线"}
START_BTN = {"en": "Start", "fr": "Commencer", "zh": "开始"}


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

    # ------------------------------------------------------------- shells (3 langs)
    def test_01_shells_load_lang_switcher_part1_autoload(self):
        for lang, url in SHELLS.items():
            errors = []
            pg = self.site.page(url, errors)
            pg.wait_for_timeout(2500)
            self.assertIn(H1[lang], pg.evaluate("document.querySelector('h1').textContent"))
            langs = pg.evaluate("[...document.querySelectorAll('.langs a')].map(a => a.getAttribute('data-l') + (a.classList.contains('on') ? '*' : ''))")
            self.assertEqual(langs, ["en" + ("*" if lang == "en" else ""), "fr" + ("*" if lang == "fr" else ""), "zh" + ("*" if lang == "zh" else "")])
            inner = pg.evaluate(
                "(() => { const f = document.getElementById('frame-lesson');"
                " return f.contentDocument ? f.contentDocument.querySelector('iframe')?.getAttribute('src') : null; })()")
            self.assertIsNotNone(inner)
            self.assertIn("part-1", inner, f"[{lang}] part-1 must auto-load in the player")
            lab_src = pg.evaluate("document.getElementById('frame-lab').getAttribute('src')")
            self.assertEqual(lab_src, "lab/index.html")
            self.assertEqual(errors, [], f"[{lang}] console/page errors: {errors}")
            pg.close()

    # ------------------------------------------------------------- theme across iframes
    def test_02_theme_sync_across_page_lesson_lab(self):
        errors = []
        pg = self.site.page("/index.html", errors)
        pg.wait_for_timeout(800)
        for theme in ("dark", "light"):
            pg.evaluate(f"localStorage.setItem('site-theme','{theme}')")
            pg.reload()
            pg.wait_for_timeout(2000)
            self.assertEqual(pg.evaluate("document.documentElement.getAttribute('data-theme')"), theme)
            lesson_theme = pg.evaluate(
                "(() => { const f = document.getElementById('frame-lesson');"
                " return f.contentDocument.documentElement.getAttribute('data-theme'); })()")
            self.assertEqual(lesson_theme, theme)
            part_theme = pg.evaluate(
                "(() => { const f = document.getElementById('frame-lesson');"
                " const fr = f.contentDocument.querySelector('iframe');"
                " return fr && fr.contentDocument ? fr.contentDocument.documentElement.getAttribute('data-theme') : null; })()")
            self.assertEqual(part_theme, theme)
            lab_theme = pg.evaluate(
                "(() => { const f = document.getElementById('frame-lab');"
                " return f.contentDocument.documentElement.getAttribute('data-theme'); })()")
            self.assertEqual(lab_theme, theme)
        pg.click("#theme-toggle")
        self.assertEqual(pg.evaluate("localStorage.getItem('site-theme')"), "dark")
        pg.click("#theme-toggle")
        self.assertEqual(pg.evaluate("localStorage.getItem('site-theme')"), "light")
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    # ------------------------------------------------------------- labs (3 langs)
    def test_03_labs_translated_and_antigaming(self):
        for lang, url in LABS.items():
            errors = []
            pg = self.site.page(url, errors)
            pg.wait_for_timeout(900)
            self.assertEqual(pg.evaluate("window.__lab.lang"), lang)
            self.assertEqual(pg.evaluate("document.querySelector('h1').textContent"), H1[lang])
            self.assertEqual(pg.evaluate("document.getElementById('chal-start').textContent"), START_BTN[lang])
            labels = pg.evaluate("window.__lab.getEdgeLabels()")
            self.assertEqual(len(labels), 10)
            ids = pg.evaluate("window.__lab.challenges")
            self.assertEqual(len(ids), 8)
            for cid in ids:  # 0/8 free passes on Start+Check
                pg.select_option("#chal-select", cid)
                pg.click("#chal-start")
                pg.click("#chal-check")
            st = pg.evaluate("window.__lab.getState()")
            self.assertEqual(st["cleared"], [], f"[{lang}] free passes: {st['cleared']}")
            pg.click("#reset-workspace"); pg.click("#chal-check")
            self.assertEqual(pg.evaluate("window.__lab.getState()")["cleared"], [], f"[{lang}] pass on Reset+Check")
            # real user action passes, in this language
            pg.select_option("#chal-select", "maze-runs")
            pg.click("#chal-start"); pg.click("#route-maze"); pg.click("#chal-check")
            self.assertIn("maze-runs", pg.evaluate("window.__lab.getState()")["cleared"], f"[{lang}] real action must pass")
            # failure hint is localized
            pg.select_option("#chal-select", "zero-maze")
            pg.click("#chal-start"); pg.click("#route-maze"); pg.click("#chal-check")
            missing = pg.eval_on_selector("#chal-missing", "el => el.textContent")
            self.assertTrue(missing.strip(), f"[{lang}] missing hint must render")
            if lang == "en": self.assertIn("need 0", missing)
            if lang == "fr": self.assertIn("0", missing)
            if lang == "zh": self.assertIn("0", missing)
            self.assertEqual(errors, [], f"[{lang}] console/page errors: {errors}")
            pg.close()

    def test_04_lab_wavefront_detour(self):
        errors = []
        pg = self.site.page("/lab/index.html", errors)
        pg.wait_for_timeout(900)
        pg.click("#route-maze")
        st = pg.evaluate("window.__lab.getState()")
        self.assertEqual(st["routes"], 6)
        self.assertEqual(st["overflow"]["total"], 2)
        for _ in range(14):
            pg.click("#wave-step")
        st = pg.evaluate("window.__lab.getState()")
        self.assertEqual(st["wave"]["trace"]["path"], ["1,0", "1,1", "2,1", "3,1", "3,0", "2,0"])
        self.assertGreater(len(st["wave"]["trace"]["skipped"]), 0)
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    # ------------------------------------------------------------- checkpoints (v5.3+)
    def test_05_checkpoint_centered_nonclipping_nospoiler_autoresume(self):
        errors = []
        pg = self.site.page("/lessons/part-2/index.html", errors)
        pg.wait_for_timeout(1200)
        pg.evaluate("(() => { const au = document.querySelector('audio'); au.muted = true; au.playbackRate = 8; au.play(); })()")
        asked = False
        deadline = time.time() + 90
        while time.time() < deadline:
            if "asking" in pg.evaluate("document.querySelector('.stage')?.className || ''"):
                asked = True
                break
            time.sleep(0.3)
        self.assertTrue(asked, "checkpoint did not auto-pause")
        opts = pg.evaluate("[...document.querySelectorAll('.qcard .qbtns button')].map(b => b.textContent.trim())")
        self.assertGreaterEqual(len(opts), 2)
        for o in opts:
            self.assertNotRegex(o, r"\*\*|!!|##", f"spoiler markup in option: {o!r}")
        box = pg.evaluate("""(() => { const r = document.querySelector('.stage .qcard').getBoundingClientRect();
          return { x: r.x, y: r.y, w: r.width, h: r.height, vw: innerWidth, vh: innerHeight }; })()""")
        self.assertGreaterEqual(box["x"], 0); self.assertGreaterEqual(box["y"], 0)
        self.assertLessEqual(box["x"] + box["w"], box["vw"] + 1)
        self.assertLessEqual(box["y"] + box["h"], box["vh"] + 1)
        cx = box["x"] + box["w"] / 2
        self.assertGreater(cx, box["vw"] * 0.25); self.assertLess(cx, box["vw"] * 0.75)
        pg.evaluate("[...document.querySelectorAll('.qcard .qbtns button')][0].click()")
        time.sleep(4.5)
        st = pg.evaluate("({ paused: document.querySelector('audio').paused, asking: document.querySelector('.stage').className.includes('asking') })")
        self.assertFalse(st["paused"], "no auto-resume after answer")
        self.assertFalse(st["asking"])
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    # ------------------------------------------------------------- v5.6 questions toggle
    def test_06_questions_toggle(self):
        errors = []
        pg = self.site.page("/lessons/part-2/index.html", errors)
        pg.wait_for_timeout(1000)
        # default ON, persisted ON
        self.assertTrue(pg.evaluate("window.__lessonQuestions.on"))
        self.assertEqual(pg.evaluate("document.querySelector('.qbtn').textContent"), "Questions")
        self.assertEqual(pg.evaluate("document.querySelector('.qbtn').getAttribute('aria-pressed')"), "true")
        # OFF: no checkpoint pause while playing through both checkpoint times
        pg.evaluate("window.__lessonQuestions.set(false)")
        self.assertEqual(pg.evaluate("localStorage.getItem('lesson-questions')"), "0")
        pg.evaluate("(() => { const au = document.querySelector('audio'); au.muted = true; au.playbackRate = 8; au.play(); })()")
        time.sleep(16)
        self.assertFalse(pg.evaluate("document.querySelector('.stage').className.includes('asking')"),
                         "toggle OFF must skip checkpoints")
        self.assertGreater(pg.evaluate("document.querySelector('audio').currentTime"), 20)
        # ON again: checkpoint pauses
        pg.evaluate("window.__lessonQuestions.set(true)")
        pg.evaluate("(() => { const au = document.querySelector('audio'); au.currentTime = 0; au.play(); })()")
        asked = False
        deadline = time.time() + 60
        while time.time() < deadline:
            if "asking" in pg.evaluate("document.querySelector('.stage')?.className || ''"):
                asked = True
                break
            time.sleep(0.3)
        self.assertTrue(asked, "toggle ON must pause at checkpoint")
        # toggle OFF while the card is open: dismiss + resume immediately
        pg.evaluate("window.__lessonQuestions.set(false)")
        time.sleep(1.2)
        st = pg.evaluate("({ asking: document.querySelector('.stage').className.includes('asking'), paused: document.querySelector('audio').paused })")
        self.assertFalse(st["asking"], "card must be dismissed when toggled OFF")
        self.assertFalse(st["paused"], "playback must resume when toggled OFF mid-card")
        # persistence across reload
        pg.reload(); pg.wait_for_timeout(1000)
        self.assertFalse(pg.evaluate("window.__lessonQuestions.on"))
        self.assertEqual(pg.evaluate("document.querySelector('.qbtn').getAttribute('aria-pressed')"), "false")
        pg.evaluate("localStorage.setItem('lesson-questions','1')")
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    # ------------------------------------------------------------- v5.6 volume
    def test_07_volume_slider_mute_boost_persistence(self):
        errors = []
        pg = self.site.page("/lessons/part-2/index.html", errors)
        pg.wait_for_timeout(1000)
        g = pg.evaluate("(() => { const V = window.__lessonAudio; return { g0: V.gainOf(0), g50: V.gainOf(50), g100: V.gainOf(100), g150: V.gainOf(150) }; })()")
        self.assertEqual(g["g0"], 0)
        self.assertAlmostEqual(g["g50"], 0.10, places=6)
        self.assertLess(g["g50"], 0.25)
        self.assertEqual(g["g100"], 1)
        self.assertGreater(g["g150"], 2.0)
        self.assertTrue(pg.evaluate("window.__lessonAudio.state.webaudio"), "Web Audio chain expected")
        # slider at 50 -> GainNode ~0.10
        pg.evaluate("(() => { const s = document.querySelector('.vol'); s.value = 50; s.dispatchEvent(new Event('input', { bubbles: true })); })()")
        self.assertAlmostEqual(pg.evaluate("window.__lessonAudio.gainNode.gain.value"), 0.10, places=5)
        self.assertEqual(pg.evaluate("localStorage.getItem('lesson-volume')"), "50")
        # mute -> gain 0, persisted; unmute restores 50
        pg.click(".vbtn")
        self.assertEqual(pg.evaluate("window.__lessonAudio.gainNode.gain.value"), 0)
        self.assertEqual(pg.evaluate("localStorage.getItem('lesson-muted')"), "1")
        pg.click(".vbtn")
        self.assertAlmostEqual(pg.evaluate("window.__lessonAudio.gainNode.gain.value"), 0.10, places=5)
        self.assertEqual(pg.evaluate("localStorage.getItem('lesson-muted')"), "0")
        # slider 150 -> boost > 2.0 on the GainNode
        pg.evaluate("(() => { const s = document.querySelector('.vol'); s.value = 150; s.dispatchEvent(new Event('input', { bubbles: true })); })()")
        self.assertGreater(pg.evaluate("window.__lessonAudio.gainNode.gain.value"), 2.0)
        # slider 0 -> total mute (gain 0), and dragging above 0 auto-unmutes
        pg.evaluate("(() => { const s = document.querySelector('.vol'); s.value = 0; s.dispatchEvent(new Event('input', { bubbles: true })); })()")
        self.assertEqual(pg.evaluate("window.__lessonAudio.gainNode.gain.value"), 0)
        pg.click(".vbtn")  # mute on
        pg.evaluate("(() => { const s = document.querySelector('.vol'); s.value = 80; s.dispatchEvent(new Event('input', { bubbles: true })); })()")
        self.assertEqual(pg.evaluate("localStorage.getItem('lesson-muted')"), "0", "slider > 0 must auto-unmute")
        self.assertGreater(pg.evaluate("window.__lessonAudio.gainNode.gain.value"), 0)
        # persistence across reload
        pg.evaluate("localStorage.setItem('lesson-volume','150'); localStorage.setItem('lesson-muted','0')")
        pg.reload(); pg.wait_for_timeout(1000)
        st = pg.evaluate("window.__lessonAudio.state")
        self.assertEqual(st["vol"], 150)
        self.assertGreater(pg.evaluate("window.__lessonAudio.gainNode.gain.value"), 2.0)
        self.assertEqual(errors, [], f"console/page errors: {errors}")
        pg.close()

    # ------------------------------------------------------------- fr/zh lesson pages
    def test_08_fr_zh_lesson_pages_load_and_localized(self):
        for lang, url in (("fr", "/fr/lessons/part-2/index.html"), ("zh", "/zh/lessons/part-2/index.html")):
            errors = []
            pg = self.site.page(url, errors)
            pg.wait_for_timeout(1500)
            qbtn = pg.evaluate("document.querySelector('.qbtn')?.textContent")
            self.assertEqual(qbtn, "Questions" if lang == "fr" else "提问")
            h1 = pg.evaluate("document.querySelector('h1').textContent")
            self.assertTrue(h1.strip())
            # controls present in every language
            self.assertIsNotNone(pg.evaluate("document.querySelector('.vol')"))
            self.assertIsNotNone(pg.evaluate("document.querySelector('.vbtn')"))
            # checkpoint pauses in fr/zh too
            pg.evaluate("(() => { const au = document.querySelector('audio'); au.muted = true; au.playbackRate = 8; au.play(); })()")
            asked = False
            deadline = time.time() + 90
            while time.time() < deadline:
                if "asking" in pg.evaluate("document.querySelector('.stage')?.className || ''"):
                    asked = True
                    break
                time.sleep(0.3)
            self.assertTrue(asked, f"[{lang}] checkpoint must pause")
            self.assertEqual(errors, [], f"[{lang}] console/page errors: {errors}")
            pg.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
