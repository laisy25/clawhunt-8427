# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for(url: str, process: subprocess.Popen[str], timeout: float = 15.0) -> None:
    deadline = time.time() + timeout
    last_error = None
    while time.time() < deadline:
        if process.poll() is not None:
            output = process.stdout.read() if process.stdout else ""
            raise RuntimeError(f"server exited early: {output}")
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return
        except Exception as error:  # noqa: BLE001 - startup probe
            last_error = error
            time.sleep(0.12)
    raise RuntimeError(f"server did not become ready: {last_error}")


@pytest.fixture(scope="session")
def server():
    port = _free_port()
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
    try:
        _wait_for(base, process)
        yield base
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


@pytest.fixture(scope="session")
def browser():
    manager = sync_playwright().start()
    browser = manager.chromium.launch(headless=True)
    yield browser
    browser.close()
    manager.stop()


def _new_page(browser, base: str, viewport: dict, **context_kwargs):
    context = browser.new_context(viewport=viewport, **context_kwargs)
    page = context.new_page()
    page._console_errors = []  # type: ignore[attr-defined]
    page._page_errors = []  # type: ignore[attr-defined]
    page._requests = []  # type: ignore[attr-defined]
    page._bad_responses = []  # type: ignore[attr-defined]

    page.on(
        "console",
        lambda msg: page._console_errors.append(f"{msg.type}: {msg.text}")
        if msg.type == "error"
        else None,
    )
    page.on("pageerror", lambda error: page._page_errors.append(str(error)))
    page.on("request", lambda request: page._requests.append(request.url))
    page.on(
        "response",
        lambda response: page._bad_responses.append({"status": response.status, "url": response.url})
        if response.status >= 400
        else None,
    )
    return context, page


def _check_clean(page, base: str):
    external = [
        url
        for url in page._requests
        if not url.startswith(base) and not url.startswith("data:") and not url.startswith("blob:")
    ]
    assert external == [], f"external requests: {external}"
    assert page._console_errors == [], f"console errors: {page._console_errors}"
    assert page._page_errors == [], f"page errors: {page._page_errors}"
    assert page._bad_responses == [], f"bad responses: {page._bad_responses}"


@pytest.fixture
def page(server, browser):
    context, page = _new_page(browser, server, {"width": 1440, "height": 1000})
    yield page
    _check_clean(page, server)
    context.close()


@pytest.fixture
def mobile(server, browser):
    context, page = _new_page(browser, server, {"width": 390, "height": 844})
    yield page
    _check_clean(page, server)
    context.close()
