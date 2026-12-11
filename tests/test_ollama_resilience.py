"""Test Ollama recovery locally, without starting Ollama or using network."""
import json
from io import BytesIO
from urllib.error import HTTPError

import pytest

from lecture_slide_generator import teaching_unit_extractor as ex


def _err(code, reason="temporary model failure"):
    return HTTPError("http://127.0.0.1:11434/api/generate", code, "server error", {},
                     BytesIO(json.dumps({"error": reason}).encode()))


def _ok(payload=None):
    return BytesIO(json.dumps({"response": json.dumps(payload or {"units": []})}).encode())


def test_ollama_retries_500_then_succeeds(monkeypatch):
    import time
    calls = []
    def fake_open(req, timeout):
        calls.append(json.loads(req.data))
        if len(calls) == 1:
            raise _err(500)
        return _ok()
    monkeypatch.setattr(ex, "urlopen", fake_open)
    monkeypatch.setattr(time, "sleep", lambda _: None)
    monkeypatch.setenv("LECTURE_OLLAMA_RETRIES", "2")
    assert ex.ask_qwen("test") == {"units": []}
    assert len(calls) == 2
    assert calls[0]["options"]["num_predict"] == 1600


def test_ollama_persistent_500_has_real_error_and_bounded_attempts(monkeypatch):
    import time
    attempts = []
    def fake_open(req, timeout):
        attempts.append(1)
        raise _err(500, "internal generation failure")
    monkeypatch.setattr(ex, "urlopen", fake_open)
    monkeypatch.setattr(time, "sleep", lambda _: None)
    monkeypatch.setenv("LECTURE_OLLAMA_RETRIES", "2")
    with pytest.raises(RuntimeError, match="HTTP 500 after 3 attempt") as info:
        ex.ask_qwen("test")
    assert "internal generation failure" in str(info.value)
    assert len(attempts) == 3


def test_ollama_http_400_does_not_retry(monkeypatch):
    calls = []
    def fake_open(req, timeout):
        calls.append(1)
        raise _err(400, "invalid format")
    monkeypatch.setattr(ex, "urlopen", fake_open)
    with pytest.raises(RuntimeError, match="HTTP 400 after 1 attempt"):
        ex.ask_qwen("test")
    assert len(calls) == 1


def test_ollama_invalid_json_is_not_disguised_as_connection_error(monkeypatch):
    monkeypatch.setattr(ex, "urlopen", lambda req, timeout: BytesIO(b'{"response":"not json"}'))
    with pytest.raises(ValueError, match="invalid JSON"):
        ex.ask_qwen("test")
