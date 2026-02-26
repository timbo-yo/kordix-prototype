"""Supabase client builder for future DB integration."""

from __future__ import annotations

from typing import Any

from core.config import Settings

try:
    from supabase import Client, create_client
except Exception:  # pragma: no cover - optional dependency for bootstrap stage
    Client = Any  # type: ignore[misc,assignment]
    create_client = None


class SupabaseConfigurationError(RuntimeError):
    """Raised when Supabase settings are missing or invalid."""


def build_supabase_client(settings: Settings) -> Client:
    """Build a Supabase client from environment settings.

    This is intentionally isolated so the rest of the codebase can be tested
    without requiring live credentials during bootstrap.
    """

    if not settings.supabase_url or not settings.supabase_service_role_key:
        raise SupabaseConfigurationError(
            "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in environment."
        )
    if create_client is None:
        raise SupabaseConfigurationError(
            "supabase package is not installed. Add dependency `supabase` before connecting."
        )
    return create_client(settings.supabase_url, settings.supabase_service_role_key)
