from pathlib import Path

from rationalizer_app.config import _load_environment


def test_loads_dotenv_when_present_and_prefers_process_environment(tmp_path: Path, monkeypatch):
    (tmp_path / ".env").write_text("RATIONALIZER_GENERATOR=ollama\nCUSTOM_SETTING=from_env_file\n")
    (tmp_path / ".env.example").write_text("RATIONALIZER_GENERATOR=mock\n")
    monkeypatch.setenv("CUSTOM_SETTING", "from_process")

    source = _load_environment(tmp_path)

    assert source == ".env"
    assert __import__("os").environ["RATIONALIZER_GENERATOR"] == "ollama"
    assert __import__("os").environ["CUSTOM_SETTING"] == "from_process"


def test_falls_back_to_example_and_warns_when_env_missing(tmp_path: Path, monkeypatch, caplog):
    (tmp_path / ".env.example").write_text("RATIONALIZER_GENERATOR=mock\n")
    monkeypatch.delenv("RATIONALIZER_GENERATOR", raising=False)

    source = _load_environment(tmp_path)

    assert source == ".env.example"
    assert __import__("os").environ["RATIONALIZER_GENERATOR"] == "mock"
    assert "did NOT use .env" in caplog.text
    assert ".env.example" in caplog.text


def test_warns_if_neither_environment_file_exists(tmp_path: Path, caplog):
    source = _load_environment(tmp_path)

    assert source is None
    assert "Neither .env nor .env.example was found" in caplog.text
