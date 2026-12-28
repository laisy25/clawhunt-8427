# -*- coding: utf-8 -*-
"""Verify a fresh copy can be started with `npm start` and no install step.

This deliberately copies only package.json, server.mjs and reference/ into a
temporary directory.  It does not copy input/, tests/ or node_modules, proving
that the reference portal's runtime is self-contained.

Writes evidence/clean-run.txt.
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import socket
import subprocess
import tempfile
import time
import urllib.request
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def wait_for(url: str, process: subprocess.Popen[str]) -> None:
    deadline = time.time() + 15
    while time.time() < deadline:
        if process.poll() is not None:
            output = process.stdout.read() if process.stdout else ""
            raise RuntimeError(f"npm start exited early: {output}")
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return
        except Exception:
            time.sleep(0.12)
    raise RuntimeError("npm start did not expose the portal in time")


def stop_tree(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
    else:
        os.killpg(os.getpgid(process.pid), signal.SIGTERM)
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()


def command_version(executable: str) -> str:
    result = subprocess.run([executable, "--version"], capture_output=True, text=True)
    return (result.stdout or result.stderr).strip().splitlines()[0]


def main() -> None:
    EVIDENCE.mkdir(exist_ok=True)
    npm = shutil.which("npm")
    node = shutil.which("node")
    if not npm or not node:
        raise SystemExit("node/npm not found on PATH")
    port = free_port()
    env = os.environ.copy()
    env["PORT"] = str(port)
    log = [
        "TIDELINE clean-run check",
        f"time: {datetime.now().isoformat(timespec='seconds')}",
        f"node: {command_version(node)}",
        f"npm: {command_version(npm)}",
        "copy: package.json, server.mjs, reference/ only (no input/, tests/, node_modules)",
        "install: none",
    ]
    with tempfile.TemporaryDirectory(prefix="tideline-clean-") as temporary:
        target = Path(temporary)
        shutil.copy2(ROOT / "package.json", target / "package.json")
        shutil.copy2(ROOT / "server.mjs", target / "server.mjs")
        shutil.copytree(ROOT / "reference", target / "reference")
        assert not (target / "node_modules").exists()
        process = subprocess.Popen(
            [npm, "start"],
            cwd=str(target),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
            start_new_session=os.name != "nt",
        )
        base = f"http://127.0.0.1:{port}/reference/"
        errors: list[str] = []
        requests: list[str] = []
        bad: list[dict] = []
        try:
            wait_for(base, process)
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                context = browser.new_context(viewport={"width": 1440, "height": 1000})
                page = context.new_page()
                page.on("console", lambda message: errors.append(f"{message.type}: {message.text}") if message.type == "error" else None)
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("request", lambda request: requests.append(request.url))
                page.on(
                    "response",
                    lambda response: bad.append({"status": response.status, "url": response.url})
                    if response.status >= 400
                    else None,
                )
                page.goto(base, wait_until="networkidle")
                external = [
                    url
                    for url in requests
                    if not url.startswith(base) and not url.startswith("data:") and not url.startswith("blob:")
                ]
                log.extend(
                    [
                        f"start: npm start (PORT={port})",
                        f"page: {base}",
                        f"title: {page.title()}",
                        f"cards: {page.locator('#story-grid .story-card').count()}",
                        f"default_kpi: {page.locator('#kpi-total').inner_text()}",
                        f"default_peak: {page.locator('#kpi-peak').inner_text()}",
                        f"console_errors: {len(errors)}",
                        f"external_requests: {len(external)}",
                        f"bad_responses: {len(bad)}",
                    ]
                )
                assert page.locator("#story-grid .story-card").count() == 24
                assert page.locator("#kpi-total").inner_text() == "61,563"
                assert errors == []
                assert external == []
                assert bad == []
                log.append("result: PASS")
                context.close()
                browser.close()
        finally:
            stop_tree(process)
        log.append("node_modules_present_in_copy: false")
    (EVIDENCE / "clean-run.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    main()
