"""Tests for the AI tooling itself: the quality gate must catch weak AI output.
Runs fully offline with the mock provider."""
from pathlib import Path

import pytest

from ai.testcase_generator import validate

STORY = Path(__file__).resolve().parent.parent / "stories" / "thermostat_story.md"


def _case(**kw):
    base = {"id": "TC-01", "title": "t", "type": "positive", "priority": "high",
            "covers": ["AC1"], "steps": ["s"], "expected": "e"}
    return {**base, **kw}


@pytest.mark.ai
def test_gate_flags_uncovered_acceptance_criteria():
    findings = validate([_case()], STORY.read_text())
    assert any("AC2 is not covered" in f for f in findings)


@pytest.mark.ai
def test_gate_requires_negative_case():
    story = "AC1: something"
    assert "No negative test case generated" in validate([_case()], story)


@pytest.mark.ai
def test_gate_passes_complete_set():
    story = "AC1: something"
    cases = [_case(), _case(id="TC-02", title="neg", type="negative")]
    assert validate(cases, story) == []


@pytest.mark.ai
def test_generator_end_to_end_with_mock(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    from ai.testcase_generator import generate
    cases, findings, report, skeleton = generate(STORY)
    assert findings == []
    assert len(cases) == 8
    assert report.exists() and skeleton.exists()
