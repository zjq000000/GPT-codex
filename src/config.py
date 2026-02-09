import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Settings:
    openai_api_key: str | None
    openai_base_url: str | None
    openai_model: str
    cookie_file: str
    headless: bool
    publish_url: str
    operation_delay_seconds: float


def _load_env_file(env_path: str = ".env") -> None:
    file = Path(env_path)
    if not file.exists():
        return

    for raw_line in file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", maxsplit=1)
        key = key.strip()
        if not key or key in os.environ:
            continue
        os.environ[key] = value.strip().strip('"').strip("'")


def _get_bool(key: str, default: bool) -> bool:
    value = os.getenv(key)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def load_settings() -> Settings:
    _load_env_file()
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        cookie_file=os.getenv("COOKIE_FILE", "cookies/baijiahao.cookies.json"),
        headless=_get_bool("HEADLESS", False),
        publish_url=os.getenv("PUBLISH_URL", "https://baijiahao.baidu.com/builder/rc/edit"),
        operation_delay_seconds=float(os.getenv("OPERATION_DELAY_SECONDS", "1.0")),
    )
