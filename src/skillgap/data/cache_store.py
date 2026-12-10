"""SQLite cache store for Adzuna job search results."""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from skillgap.models import JobPosting, SearchQuery


class CacheStore:
    """Persist and retrieve cached job search responses in SQLite."""

    def __init__(self, db_path: Path, ttl_hours: int = 12) -> None:
        self.db_path = db_path
        self.ttl = timedelta(hours=ttl_hours)
        self._init_db()

    def _init_db(self) -> None:
        """Create the cache table if it does not yet exist."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS search_cache (
                    cache_key TEXT PRIMARY KEY,
                    payload_json TEXT NOT NULL,
                    cached_at TEXT NOT NULL
                )
                """
            )

    @staticmethod
    def build_key(query: SearchQuery) -> str:
        """Build a normalized deterministic cache key from a search query."""
        role = query.role.strip().lower()
        location = query.location.strip().lower()
        country = query.country.strip().lower()
        return f"{country}:{location}:{role}:{query.max_pages}:{query.results_per_page}"

    def get(self, query: SearchQuery, allow_expired: bool = False) -> list[JobPosting] | None:
        """Return cached postings for `query` if present and fresh (unless `allow_expired`).

        TODO (Maksymilian - feature/adzuna-client-and-cache):
        - Add cache hit/miss statistics and stale-cache fallback handling
        - Support invalidating or pruning expired entries
        """
        key = self.build_key(query)
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT payload_json, cached_at FROM search_cache WHERE cache_key = ?",
                (key,),
            ).fetchone()

        if row is None:
            return None

        payload_json, cached_at_raw = row
        cached_at = datetime.fromisoformat(cached_at_raw)
        if not allow_expired and datetime.now(UTC) - cached_at > self.ttl:
            return None

        raw_items = json.loads(payload_json)
        return [JobPosting.model_validate(item) for item in raw_items]

    def set(self, query: SearchQuery, postings: list[JobPosting]) -> None:
        """Store normalized job postings in SQLite for `query`."""
        key = self.build_key(query)
        payload = json.dumps([posting.model_dump(mode="json") for posting in postings])
        now_iso = datetime.now(UTC).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO search_cache (cache_key, payload_json, cached_at)
                VALUES (?, ?, ?)
                """,
                (key, payload, now_iso),
            )
