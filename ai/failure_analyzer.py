"""AI-assisted failure triage for Playwright tests.

When a test fails, conftest.py collects the evidence (error, URL, page text,
console errors, screenshot path) and calls analyse(). The LLM classifies the
failure and suggests a next step; the result is appended to
reports/ai_failure_report.md. The analysis is advice for the engineer, never
an automatic verdict: the test still fails and a human decides.
"""
from datetime import datetime
from pathlib import Path

from ai import llm
from ai.prompts import FAILURE_SYSTEM

REPORT = Path(__file__).resolve().parent.parent / "reports" / "ai_failure_report.md"


def analyse(test_id, error, url="", page_text="", console_errors=None, screenshot=""):
    evidence = (
        f"Test: {test_id}\nURL: {url}\nError:\n{error[:2000]}\n\n"
        f"Console errors: {console_errors or []}\n\nVisible page text (trimmed):\n{page_text[:1500]}"
    )
    try:
        result = llm.complete_json(FAILURE_SYSTEM, evidence)
    except llm.LLMError as exc:
        result = {"category": "unknown", "summary": "AI analysis not available.", "likely_root_cause": str(exc),
                  "suggested_next_step": "Analyse manually.", "confidence": "low"}
    _append(test_id, result, screenshot)
    return result


def _append(test_id, r, screenshot):
    REPORT.parent.mkdir(exist_ok=True)
    if not REPORT.exists():
        REPORT.write_text("# AI failure analysis\n\nAdvisory triage of failed tests. "
                          "A test engineer confirms every classification.\n", encoding="utf-8")
    block = [
        f"\n## {test_id}", f"*{datetime.now():%Y-%m-%d %H:%M}* · provider `{llm.provider()}`", "",
        f"- **Category:** {r.get('category')} (confidence: {r.get('confidence')})",
        f"- **Summary:** {r.get('summary')}",
        f"- **Likely root cause:** {r.get('likely_root_cause')}",
        f"- **Suggested next step:** {r.get('suggested_next_step')}",
    ]
    if screenshot:
        block.append(f"- **Screenshot:** `{screenshot}`")
    with REPORT.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(block) + "\n")
