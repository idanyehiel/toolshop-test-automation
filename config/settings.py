"""Environment settings.

Pick an environment with TEST_ENV (default: prod). BASE_URL / API_URL override single values for a one-off run.
Adding an environment = adding one entry to ENVIRONMENTS.
"""
import os
from dataclasses import dataclass

ENVIRONMENTS = {
    "prod": {
        "base_url": "https://practicesoftwaretesting.com",
        "api_url": "https://api.practicesoftwaretesting.com",
    },
    "local": {
        "base_url": "http://localhost:4200",
        "api_url": "http://localhost:8091",
    },
}


@dataclass(frozen=True)
class Settings:
    """Resolved URLs for the active environment."""
    env: str
    base_url: str
    api_url: str


def load_settings() -> Settings:
    """Settings for the environment chosen by TEST_ENV, with optional BASE_URL / API_URL overrides."""
    env = os.getenv("TEST_ENV", "prod")
    if env not in ENVIRONMENTS:
        raise ValueError(f"Unknown TEST_ENV '{env}'. Known: {', '.join(ENVIRONMENTS)}")
    values = ENVIRONMENTS[env]
    return Settings(
        env=env,
        base_url=os.getenv("BASE_URL", values["base_url"]).rstrip("/"),
        api_url=os.getenv("API_URL", values["api_url"]).rstrip("/"),
    )


settings = load_settings()
