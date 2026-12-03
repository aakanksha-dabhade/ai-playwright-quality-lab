import os

import pytest
from playwright.sync_api import expect

from tests.pages.devices_page import DevicesPage
from tests.pages.login_page import LoginPage

VALID = ("tester@demo.local", "Test#2026")


@pytest.mark.ui
@pytest.mark.smoke
def test_valid_login_opens_dashboard(page):
    LoginPage(page).open().login(*VALID)
    dashboard = DevicesPage(page)
    expect(dashboard.heading).to_be_visible()
    expect(dashboard.current_user).to_have_text(VALID[0])


@pytest.mark.ui
@pytest.mark.parametrize("email,password", [
    ("tester@demo.local", "wrong"),
    ("unknown@demo.local", "Test#2026"),
    ("TESTER@demo.local", "Test#2026"),  # e-mail is case-sensitive in this app
])
def test_invalid_login_shows_error(page, email, password):
    login = LoginPage(page).open()
    login.login(email, password)
    expect(login.error).to_have_text("Invalid email or password")
    expect(page).to_have_url("/login")


@pytest.mark.ui
def test_logout_ends_session(page):
    LoginPage(page).open().login(*VALID)
    DevicesPage(page).logout()
    page.goto("/devices")
    expect(page).to_have_url("/login")


@pytest.mark.ui
@pytest.mark.skipif(os.environ.get("DEMO_FAILURE") != "1", reason="Demo of AI failure triage; run with DEMO_FAILURE=1")
def test_demo_failure_for_ai_triage(page):
    """Intentionally wrong expectation, to show the AI failure analysis in reports/ai_failure_report.md."""
    LoginPage(page).open().login(*VALID)
    expect(page.get_by_role("heading", name="Energy report")).to_be_visible(timeout=2000)
