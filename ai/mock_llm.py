"""Deterministic stand-in for an LLM.

It lets the whole pipeline (generation, validation, reporting) run in CI without
a model, and keeps tests of the AI tooling reproducible. Real runs use Ollama or
an OpenAI-compatible endpoint (see ai/llm.py).
"""
import json
import re


def _acceptance_criteria(text):
    return re.findall(r"(AC\d+)\s*[:\-]\s*(.+)", text)


def _testcases(user):
    cases, n = [], 1
    for ac_id, ac_text in _acceptance_criteria(user):
        ac_text = ac_text.strip()
        cases.append({
            "id": f"TC-{n:02d}", "title": f"Verify: {ac_text}", "type": "positive", "priority": "high",
            "covers": [ac_id], "steps": [f"Prepare preconditions for {ac_id}", f"Perform: {ac_text}"],
            "expected": ac_text,
        })
        n += 1
        cases.append({
            "id": f"TC-{n:02d}", "title": f"Negative: {ac_text} with invalid input", "type": "negative",
            "priority": "medium", "covers": [ac_id], "steps": [f"Perform {ac_id} with invalid or missing data"],
            "expected": "The system rejects the input with a clear error and no data is changed",
        })
        n += 1
    return {"test_cases": cases}


def _failure(user):
    text = user.lower()
    if "connection refused" in text or "err_connection" in text:
        return {"category": "environment", "summary": "The application under test was not reachable.",
                "likely_root_cause": "Server not started or wrong base URL.",
                "suggested_next_step": "Check that the app is running and BASE_URL is correct.", "confidence": "high"}
    if "timeout" in text and ("locator" in text or "waiting for" in text):
        return {"category": "test_bug", "summary": "An element was not found in time.",
                "likely_root_cause": "Locator does not match the current page, or the page changed.",
                "suggested_next_step": "Compare the locator with the page snapshot; prefer role- or test-id-based locators.",
                "confidence": "medium"}
    if "assert" in text:
        return {"category": "product_bug", "summary": "The application returned a different result than expected.",
                "likely_root_cause": "Behaviour differs from the acceptance criterion checked by this test.",
                "suggested_next_step": "Reproduce manually, then raise a defect with the evidence attached.",
                "confidence": "medium"}
    return {"category": "flaky", "summary": "Unclear failure.", "likely_root_cause": "Not enough evidence.",
            "suggested_next_step": "Re-run and collect a trace.", "confidence": "low"}


def mock_answer(system, user):
    if "test cases" in system.lower():
        return json.dumps(_testcases(user))
    return json.dumps(_failure(user))
