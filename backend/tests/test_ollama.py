from joase_api import ollama


def test_finds_ollama_beside_its_models_and_copes_without_the_drive(tmp_path, monkeypatch):
    monkeypatch.setattr(ollama.shutil, "which", lambda name: None)
    monkeypatch.setenv("OLLAMA_MODELS", str(tmp_path / "models"))
    assert ollama.locate() is None
    monkeypatch.setattr(ollama, "running", lambda: False)
    assert ollama.start() is None
    (tmp_path / "ollama.exe").touch()
    assert ollama.locate() == str(tmp_path / "ollama.exe")
