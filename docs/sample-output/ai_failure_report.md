# AI failure analysis

Advisory triage of failed tests. A test engineer confirms every classification.

## tests/test_ui_login.py::test_demo_failure_for_ai_triage
*2026-11-29 20:24* · provider `mock`

- **Category:** test_bug (confidence: medium)
- **Summary:** An element was not found in time.
- **Likely root cause:** Locator does not match the current page, or the page changed.
- **Suggested next step:** Compare the locator with the page snapshot; prefer role- or test-id-based locators.
- **Screenshot:** `failed_test_screenshot.png`
