"""Shared fixtures: starts the app, provides Playwright browser/page/API clients,
and runs AI failure analysis when a UI test fails."""
import os
import socket
import sys
import threading
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ai.failure_analyzer import analyse  # noqa: E402
from app.server import API_TOKEN, create_app  # noqa: E402

ARTIFACTS = ROOT / "reports" / "artifacts"


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url():
    """Start the app on a free port unless BASE_URL points to a running instance."""
    if os.environ.get("BASE_URL"):
        yield os.environ["BASE_URL"].rstrip("/")
        return
    port = _free_port()
    server = make_server("127.0.0.1", port, create_app())
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{port}"
    server.shutdown()


@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance):
    headed = os.environ.get("HEADED") == "1"
    browser = playwright_instance.chromium.launch(headless=not headed, slow_mo=300 if headed else 0)
    yield browser
    browser.close()


@pytest.fixture
def page(browser, base_url, request):
    context = browser.new_context(base_url=base_url)
    context.tracing.start(screenshots=True, snapshots=True)
    page = context.new_page()
    page.console_errors = []
    page.on("console", lambda m: m.type == "error" and page.console_errors.append(m.text))
    request.node.pw_page = page
    yield page
    failed = getattr(request.node, "rep_call", None) and request.node.rep_call.failed
    if failed:
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=str(ARTIFACTS / f"{request.node.name}-trace.zip"))
    else:
        context.tracing.stop()
    context.close()


@pytest.fixture
def api(playwright_instance, base_url):
    ctx = playwright_instance.request.new_context(
        base_url=base_url, extra_http_headers={"Authorization": f"Bearer {API_TOKEN}"})
    yield ctx
    ctx.dispose()


@pytest.fixture
def anonymous_api(playwright_instance, base_url):
    ctx = playwright_instance.request.new_context(base_url=base_url)
    yield ctx
    ctx.dispose()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
    if rep.when != "call" or not rep.failed or os.environ.get("AI_TRIAGE", "1") != "1":
        return
    page = getattr(item, "pw_page", None)
    url, text, shot, console = "", "", "", []
    if page is not None and not page.is_closed():
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        shot = str(ARTIFACTS / f"{item.name}.png")
        try:
            page.screenshot(path=shot, full_page=True)
            url, text = page.url, page.inner_text("body")
        except Exception:
            pass
        console = getattr(page, "console_errors", [])
    analyse(item.nodeid, str(rep.longrepr), url=url, page_text=text, console_errors=console,
            screenshot=os.path.relpath(shot, ROOT) if shot else "")
