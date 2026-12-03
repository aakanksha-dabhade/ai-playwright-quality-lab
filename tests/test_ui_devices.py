import pytest
from playwright.sync_api import expect

from tests.pages.devices_page import DevicesPage
from tests.pages.login_page import LoginPage


@pytest.fixture
def dashboard(page):
    LoginPage(page).open().login("tester@demo.local", "Test#2026")
    return DevicesPage(page)


@pytest.mark.ui
@pytest.mark.smoke
def test_dashboard_lists_all_devices(dashboard):
    expect(dashboard.rows).to_have_count(3)


@pytest.mark.ui
def test_toggle_device_changes_status(dashboard):
    before = dashboard.status(1).inner_text()
    dashboard.toggle("Living Room Light")
    expected = "Off" if before == "On" else "On"
    expect(dashboard.status(1)).to_have_text(expected)


@pytest.mark.ui
@pytest.mark.e2e
def test_ui_change_is_visible_in_api(dashboard, api):
    """End-to-end: a change made in the UI must be reflected in the REST API."""
    dashboard.toggle("Kitchen Plug")
    ui_on = dashboard.status(2).inner_text() == "On"
    response = api.get("/api/devices/2")
    assert response.ok
    assert response.json()["on"] is ui_on
