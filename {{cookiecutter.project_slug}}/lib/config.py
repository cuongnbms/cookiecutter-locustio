import os
from pathlib import Path

from dotenv import load_dotenv


def load_config(env: str = None):
    """Load config from .env file + host environment variables."""
    env = env or os.getenv("ENV", "dev")
    env_file = Path(__file__).parent.parent / "envs" / f".env.{env}"
    if env_file.exists():
        load_dotenv(env_file, override=False)
    return Settings()


class Settings:
    @property
    def host(self):
        return os.getenv("TARGET_HOST", "{{ cookiecutter.target_host }}")

    @property
    def token(self):
        return os.getenv("AUTH_TOKEN", "")


settings = load_config()
