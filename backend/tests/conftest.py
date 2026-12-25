import pytest

from joase_api import ai


@pytest.fixture(autouse=True)
def no_real_ollama(monkeypatch):
    """Tests never talk to an Ollama that happens to run on this PC."""
    monkeypatch.setattr(ai, "BASE", "http://127.0.0.1:9")
