"""Environment-backed runtime settings."""

from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Project settings loaded from environment variables."""

    supabase_url: str | None
    supabase_service_role_key: str | None
    environment: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            supabase_url=os.getenv("SUPABASE_URL"),
            supabase_service_role_key=os.getenv("SUPABASE_SERVICE_ROLE_KEY"),
            environment=os.getenv("KORDIX_ENV", "development"),
        )
