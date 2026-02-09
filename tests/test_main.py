from pathlib import Path

from src.main import load_keywords


def test_load_keywords_from_single() -> None:
    assert load_keywords("关键词", None) == ["关键词"]


def test_load_keywords_from_file(tmp_path: Path) -> None:
    file = tmp_path / "keywords.txt"
    file.write_text("a\n\nb\n", encoding="utf-8")
    assert load_keywords(None, str(file)) == ["a", "b"]
