"""Tests for data persistence (SQLite cache and JSON user profile)."""

from __future__ import annotations

from skillgap.data.cache_store import CacheStore
from skillgap.data.profile_store import ProfileStore
from skillgap.models import JobPosting, SearchQuery, UserProfile


def test_cache_store_roundtrip(tmp_path) -> None:
    store = CacheStore(db_path=tmp_path / "cache.db", ttl_hours=12)
    query = SearchQuery(role="Data Analyst", location="Vienna")
    postings = [JobPosting(id="101", title="Data Analyst", description="Python and SQL")]

    assert store.get(query) is None
    store.set(query, postings)
    loaded = store.get(query)
    assert loaded is not None
    assert len(loaded) == 1
    assert loaded[0].id == "101"


def test_profile_store_default_and_save(tmp_path, sample_profile: UserProfile) -> None:
    store = ProfileStore(profile_path=tmp_path / "profile.json")
    default_profile = store.load()
    assert default_profile.skills == []

    saved = store.save(sample_profile)
    reloaded = store.load()
    assert reloaded.name == saved.name
    assert len(reloaded.skills) == 2
