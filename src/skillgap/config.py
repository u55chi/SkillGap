"""Application configuration loaded from environment variables and defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class AppSettings:
    """Runtime settings for SkillGap."""

    adzuna_app_id: str = ""
    adzuna_app_key: str = ""
    country: str = "at"
    default_location: str = "Vienna"
    cache_ttl_hours: int = 12
    request_timeout_seconds: float = 10.0
    max_retries: int = 3
    db_path: Path = PROJECT_ROOT / "local_data" / "skillgap_cache.db"
    profile_path: Path = PROJECT_ROOT / "local_data" / "user_profile.json"
    skills_dictionary_path: Path = PROJECT_ROOT / "data" / "skills_dictionary.json"

    @property
    def has_adzuna_credentials(self) -> bool:
        """Return True when both Adzuna API credentials are configured."""
        return bool(self.adzuna_app_id and self.adzuna_app_key)


def load_settings(env_file: Path | None = None) -> AppSettings:
    """Load settings from `.env` (if present) and environment variables."""
    target_env = env_file or (PROJECT_ROOT / ".env")
    if target_env.exists():
        load_dotenv(dotenv_path=target_env, override=False)

    return AppSettings(
        adzuna_app_id=os.getenv("ADZUNA_APP_ID", "").strip(),
        adzuna_app_key=os.getenv("ADZUNA_APP_KEY", "").strip(),
        country=os.getenv("SKILLGAP_COUNTRY", "at").strip() or "at",
        default_location=os.getenv("SKILLGAP_DEFAULT_LOCATION", "Vienna").strip() or "Vienna",
        cache_ttl_hours=int(os.getenv("SKILLGAP_CACHE_TTL_HOURS", "12")),
        db_path=Path(
            os.getenv(
                "SKILLGAP_DB_PATH",
                str(PROJECT_ROOT / "local_data" / "skillgap_cache.db"),
            )
        ),
        profile_path=Path(
            os.getenv(
                "SKILLGAP_PROFILE_PATH",
                str(PROJECT_ROOT / "local_data" / "user_profile.json"),
            )
        ),
        skills_dictionary_path=PROJECT_ROOT / "data" / "skills_dictionary.json",
    )
