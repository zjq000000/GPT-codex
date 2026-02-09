from pathlib import Path

from src.config import load_settings


def test_load_settings_from_env_file(tmp_path: Path, monkeypatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "COOKIE_FILE=cookies/custom.json\nHEADLESS=true\nOPENAI_MODEL=test-model\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("COOKIE_FILE", raising=False)
    monkeypatch.delenv("HEADLESS", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)

    settings = load_settings()

    assert settings.cookie_file == "cookies/custom.json"
    assert settings.headless is True
    assert settings.openai_model == "test-model"


def test_env_vars_override_env_file(tmp_path: Path, monkeypatch) -> None:
    (tmp_path / ".env").write_text("COOKIE_FILE=cookies/from-file.json\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("COOKIE_FILE", "cookies/from-env.json")

    settings = load_settings()

    assert settings.cookie_file == "cookies/from-env.json"
