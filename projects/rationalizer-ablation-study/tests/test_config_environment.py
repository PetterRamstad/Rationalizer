import logging
import os
from pathlib import Path

from rationalizer_app import config


def test_loads_dotenv_when_present_and_preserves_process_environment(
    tmp_path: Path, monkeypatch
):
    env_file = tmp_path / ".env"
    env_file.write_text("RATIONALIZER_GENERATOR=ollama\nRATIONALIZER_DB=data/ollama-smoke.sqlite3\nCUSTOM_SETTING=from_env_file\n")
    (tmp_path / ".env.example").write_text("RATIONALIZER_GENERATOR=mock\n")
    monkeypatch.setenv("CUSTOM_SETTING", "from_process")
    calls = []

    def fake_load_dotenv(dotenv_path, override=False):
        calls.append((Path(dotenv_path).name, override))
        for line in Path(dotenv_path).read_text().splitlines():
            key, value = line.split("=", 1)
            if key not in os.environ:
                monkeypatch.setenv(key, value)

    monkeypatch.delenv("RATIONALIZER_GENERATOR", raising=False)
    monkeypatch.delenv("RATIONALIZER_DB", raising=False)
    monkeypatch.setattr(config, "load_dotenv", fake_load_dotenv)

    source = config._load_environment(tmp_path)

    assert source == ".env"
    assert calls == [(".env", False)]
    assert os.environ["RATIONALIZER_GENERATOR"] == "ollama"
    assert os.environ["RATIONALIZER_DB"] == "data/ollama-smoke.sqlite3"
    assert os.environ["CUSTOM_SETTING"] == "from_process"


def test_falls_back_to_example_and_warns_when_env_missing(
    tmp_path: Path, monkeypatch, caplog
):
    example = tmp_path / ".env.example"
    example.write_text("RATIONALIZER_GENERATOR=mock\n")
    monkeypatch.delenv("RATIONALIZER_GENERATOR", raising=False)
    calls = []

    def fake_load_dotenv(dotenv_path, override=False):
        calls.append((Path(dotenv_path).name, override))
        for line in Path(dotenv_path).read_text().splitlines():
            key, value = line.split("=", 1)
            if key not in os.environ:
                monkeypatch.setenv(key, value)

    monkeypatch.setattr(config, "load_dotenv", fake_load_dotenv)

    with caplog.at_level(logging.WARNING):
        source = config._load_environment(tmp_path)

    assert source == ".env.example"
    assert calls == [(".env.example", False)]
    assert os.environ["RATIONALIZER_GENERATOR"] == "mock"
    assert "did NOT use .env" in caplog.text
    assert ".env.example" in caplog.text


def test_warns_if_neither_environment_file_exists(tmp_path: Path, monkeypatch, caplog):
    monkeypatch.setattr(config, "load_dotenv", lambda **kwargs: None)

    with caplog.at_level(logging.WARNING):
        source = config._load_environment(tmp_path)

    assert source is None
    assert "Neither .env nor .env.example was found" in caplog.text
