"""Data access layer: Adzuna API client, SQLite cache, and local profile storage."""

from skillgap.data.adzuna_client import AdzunaAPIError, AdzunaClient
from skillgap.data.cache_store import CacheStore
from skillgap.data.profile_store import ProfileStore

__all__ = ["AdzunaAPIError", "AdzunaClient", "CacheStore", "ProfileStore"]
