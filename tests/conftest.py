"""Shared pytest fixtures for SkillGap tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from skillgap.config import AppSettings
from skillgap.models import JobPosting, ProficiencyLevel, SkillDefinition, UserProfile, UserSkill


@pytest.fixture
def project_root() -> Path:
    """Return the repository root path."""
    return Path(__file__).resolve().parents[1]


@pytest.fixture
def test_settings(tmp_path: Path, project_root: Path) -> AppSettings:
    """Provide isolated temporary paths for SQLite cache and profile storage."""
    return AppSettings(
        adzuna_app_id="",
        adzuna_app_key="",
        db_path=tmp_path / "cache.db",
        profile_path=tmp_path / "profile.json",
        skills_dictionary_path=project_root / "data" / "skills_dictionary.json",
    )


@pytest.fixture
def sample_catalog() -> list[SkillDefinition]:
    """Provide a minimal deterministic skill dictionary for unit tests."""
    return [
        SkillDefinition(id="python", name="Python", category="Programming", aliases=["python"]),
        SkillDefinition(
            id="sql", name="SQL", category="Databases", aliases=["sql", "postgresql"]
        ),
        SkillDefinition(
            id="power_bi", name="Power BI", category="Data & Analytics", aliases=["power bi"]
        ),
        SkillDefinition(id="docker", name="Docker", category="Cloud & DevOps", aliases=["docker"]),
    ]


@pytest.fixture
def sample_postings() -> list[JobPosting]:
    """Provide sample job postings for domain and service tests."""
    return [
        JobPosting(
            id="1",
            title="Junior Data Analyst",
            company="Alpine GmbH",
            location="Vienna",
            description="Strong Python, SQL, and Power BI skills required.",
            salary_min=40000,
            salary_max=50000,
        ),
        JobPosting(
            id="2",
            title="BI Analyst",
            company="Danube AG",
            location="Graz",
            description="Experience with PostgreSQL and Power BI dashboards.",
            salary_min=45000,
            salary_max=55000,
        ),
        JobPosting(
            id="3",
            title="Data Engineer",
            company="Cloud AT",
            location="Vienna",
            description="Python, SQL, and Docker in production.",
            salary_min=55000,
            salary_max=65000,
        ),
    ]


@pytest.fixture
def sample_profile() -> UserProfile:
    """Provide a sample user profile with Python and SQL."""
    return UserProfile(
        name="Test Student",
        target_role="Data Analyst",
        target_location="Vienna",
        skills=[
            UserSkill(
                skill_id="python",
                skill_name="Python",
                proficiency=ProficiencyLevel.ADVANCED,
            ),
            UserSkill(
                skill_id="sql",
                skill_name="SQL",
                proficiency=ProficiencyLevel.ELEMENTARY,
            ),
        ],
    )
