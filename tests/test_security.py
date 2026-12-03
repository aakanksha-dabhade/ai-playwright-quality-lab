"""Basic security checks, in the spirit of secure-by-default requirements
(e.g. EU Cyber Resilience Act): authentication is enforced and secure HTTP
headers are set. These are smoke-level checks, not a penetration test."""
import pytest

SECURITY_HEADERS = {
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "content-security-policy": "default-src 'self'",
    "referrer-policy": "no-referrer",
}


@pytest.mark.security
@pytest.mark.parametrize("path", ["/api/devices", "/api/devices/1"])
def test_api_requires_token(anonymous_api, path):
    assert anonymous_api.get(path).status == 401


@pytest.mark.security
def test_api_rejects_wrong_token(playwright_instance, base_url):
    ctx = playwright_instance.request.new_context(
        base_url=base_url, extra_http_headers={"Authorization": "Bearer wrong"})
    try:
        assert ctx.patch("/api/devices/1", data={"on": True}).status == 401
    finally:
        ctx.dispose()


@pytest.mark.security
def test_dashboard_requires_login(page):
    page.goto("/devices")
    assert page.url.endswith("/login")


@pytest.mark.security
@pytest.mark.parametrize("path", ["/login", "/api/devices"])
def test_security_headers_present(anonymous_api, path):
    headers = anonymous_api.get(path).headers
    for name, value in SECURITY_HEADERS.items():
        assert headers.get(name) == value, f"{name} missing or wrong on {path}"


@pytest.mark.security
def test_login_error_does_not_reveal_which_field_was_wrong(page):
    """User enumeration check: same message for unknown user and wrong password."""
    messages = []
    for email, pw in [("tester@demo.local", "wrong"), ("nobody@demo.local", "wrong")]:
        page.goto("/login")
        page.get_by_label("Email").fill(email)
        page.get_by_label("Password").fill(pw)
        page.get_by_role("button", name="Sign in").click()
        messages.append(page.get_by_test_id("login-error").inner_text())
    assert messages[0] == messages[1]
