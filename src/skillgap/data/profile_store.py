"""Local persistence for the user's personal skill profile."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from skillgap.models import UserProfile


class ProfileStore:
    """Save and load `UserProfile` as local JSON."""

    def __init__(self, profile_path: Path) -> None:
        self.profile_path = profile_path

    def load(self) -> UserProfile:
        """Load the stored user profile, or return a fresh default profile."""
        if not self.profile_path.exists():
            return UserProfile()
        raw_text = self.profile_path.read_text(encoding="utf-8")
        return UserProfile.model_validate_json(raw_text)

    def save(self, profile: UserProfile) -> UserProfile:
        """Persist `profile` to disk with an updated timestamp.

        TODO (Maksymilian / Darius - feature/profile-management):
        - Handle corrupted JSON backups gracefully
        - Optionally track saved target roles / search history
        """
        self.profile_path.parent.mkdir(parents=True, exist_ok=True)
        updated = profile.model_copy(update={"updated_at": datetime.now(UTC)})
        data = updated.model_dump(mode="json")
        self.profile_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return updated
