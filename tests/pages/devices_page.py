from playwright.sync_api import Page


class DevicesPage:
    """Page object for the device dashboard."""

    def __init__(self, page: Page):
        self.page = page
        self.heading = page.get_by_role("heading", name="My devices")
        self.current_user = page.get_by_test_id("current-user")
        self.rows = page.get_by_role("table", name="Devices").locator("tbody tr")

    def status(self, device_id):
        return self.page.get_by_test_id(f"status-{device_id}")

    def toggle(self, device_name):
        self.page.get_by_role("button", name=f"Toggle {device_name}").click()

    def logout(self):
        self.page.get_by_role("link", name="Log out").click()
