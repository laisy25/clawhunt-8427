# -*- coding: utf-8 -*-
"""Capture the evidence screenshots and the three input design references.

Usage:
    python tests/capture_evidence.py

Starts the local Node server on a free port, opens Chromium, and writes only
screenshots already intended for the package.  No network/media assets.
"""
from __future__ import annotations

import os
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence" / "screenshots"
DESIGN = ROOT / "input" / "design"


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def wait_for(url: str, process: subprocess.Popen[str]) -> None:
    deadline = time.time() + 15
    while time.time() < deadline:
        if process.poll() is not None:
            output = process.stdout.read() if process.stdout else ""
            raise RuntimeError(f"server exited early: {output}")
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return
        except Exception:
            time.sleep(0.12)
    raise RuntimeError("server did not become ready")


def main() -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    DESIGN.mkdir(parents=True, exist_ok=True)
    port = free_port()
    env = os.environ.copy()
    env["PORT"] = str(port)
    process = subprocess.Popen(
        ["node", "server.mjs"],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    base = f"http://127.0.0.1:{port}/reference/"
    log = []
    try:
        wait_for(base, process)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)

            desktop = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = desktop.new_page()
            page.goto(base, wait_until="networkidle")
            page.screenshot(path=str(EVIDENCE / "home-1440.png"), full_page=True)
            page.screenshot(path=str(DESIGN / "reference-home-1440.png"), full_page=True)
            page.evaluate(
                "() => { const root = document.documentElement; const previous = root.style.scrollBehavior; root.style.scrollBehavior = 'auto'; const target = document.querySelector('#data-desk'); window.scrollTo(0, target.getBoundingClientRect().top + window.scrollY); root.style.scrollBehavior = previous; }"
            )
            page.wait_for_timeout(300)
            page.screenshot(path=str(EVIDENCE / "data-1440.png"))
            page.screenshot(path=str(DESIGN / "reference-data-1440.png"))

            article_page = desktop.new_page()
            article_page.goto(base + "#/article/A18", wait_until="networkidle")
            article_page.wait_for_selector(".article-title")
            article_page.wait_for_timeout(300)
            article_page.screenshot(path=str(EVIDENCE / "article-1440.png"))
            desktop.close()

            tablet = browser.new_context(viewport={"width": 768, "height": 1024})
            tpage = tablet.new_page()
            tpage.goto(base, wait_until="networkidle")
            tpage.screenshot(path=str(EVIDENCE / "home-768.png"), full_page=True)
            tablet.close()

            mobile = browser.new_context(viewport={"width": 390, "height": 844})
            mpage = mobile.new_page()
            mpage.goto(base, wait_until="networkidle")
            mpage.screenshot(path=str(EVIDENCE / "home-390.png"), full_page=True)
            mpage.goto(base + "#/article/A18", wait_until="networkidle")
            mpage.wait_for_selector(".article-title")
            mpage.wait_for_timeout(300)
            mpage.screenshot(path=str(EVIDENCE / "article-390.png"))
            mpage.screenshot(path=str(DESIGN / "reference-article-390.png"))
            mobile.close()

            browser.close()
        for path in [
            EVIDENCE / "home-1440.png",
            EVIDENCE / "data-1440.png",
            EVIDENCE / "article-1440.png",
            EVIDENCE / "home-768.png",
            EVIDENCE / "home-390.png",
            EVIDENCE / "article-390.png",
            DESIGN / "reference-home-1440.png",
            DESIGN / "reference-data-1440.png",
            DESIGN / "reference-article-390.png",
        ]:
            log.append(f"{path.relative_to(ROOT).as_posix()} {path.stat().st_size} bytes")
        print("\n".join(log))
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


if __name__ == "__main__":
    main()
