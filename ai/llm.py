"""Small, provider-independent LLM client.

Providers (set with the env variable LLM_PROVIDER):
  ollama  - local model via Ollama (default model: llama3.1), no data leaves the machine
  openai  - any OpenAI-compatible endpoint (LLM_BASE_URL, LLM_API_KEY, LLM_MODEL)
  mock    - deterministic offline answers, used in CI so the pipeline never depends on a model

Only the standard library is used, so the project has no extra AI dependencies.
"""
import json
import os
import urllib.request


class LLMError(RuntimeError):
    pass


def _post_json(url, payload, headers=None, timeout=120):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # network errors, timeouts, bad JSON
        raise LLMError(f"LLM request to {url} failed: {exc}") from exc


def provider():
    return os.environ.get("LLM_PROVIDER", "mock").lower()


def complete(system, user, *, json_mode=False):
    """Return the model's text answer for a system + user prompt."""
    name = provider()
    if name == "mock":
        from ai.mock_llm import mock_answer
        return mock_answer(system, user)

    if name == "ollama":
        base = os.environ.get("OLLAMA_URL", "http://localhost:11434")
        payload = {
            "model": os.environ.get("LLM_MODEL", "llama3.1"),
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "stream": False,
            "options": {"temperature": 0.2},
        }
        if json_mode:
            payload["format"] = "json"
        return _post_json(f"{base}/api/chat", payload)["message"]["content"]

    if name == "openai":
        base = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        payload = {
            "model": os.environ.get("LLM_MODEL", "gpt-4o-mini"),
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.2,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {os.environ.get('LLM_API_KEY', '')}"}
        return _post_json(f"{base}/chat/completions", payload, headers)["choices"][0]["message"]["content"]

    raise LLMError(f"Unknown LLM_PROVIDER '{name}' (use ollama, openai or mock)")


def complete_json(system, user):
    """Ask for JSON and parse it; tolerate models that wrap JSON in text or code fences."""
    text = complete(system, user, json_mode=True)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise LLMError(f"Model did not return JSON: {text[:200]}")
    return json.loads(text[start:end + 1])
